import time
from datetime import date
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

import jwt
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIClient

from .models import Allergy, Branch, Doctor, Medication, Category, NeonIdentity, Patient, Prescription, PrescriptionLine


@override_settings(NEON_AUTH_URL="https://auth.example.test/neondb/auth", NEON_AUTH_ISSUER="", NEON_AUTH_AUDIENCE="")
class NeonAuthTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        # Only the disposable test database gets these managed-schema fixtures.
        with connection.cursor() as cursor:
            cursor.execute('CREATE SCHEMA neon_auth')
            cursor.execute('''CREATE TABLE neon_auth."user" (
                id uuid PRIMARY KEY, email text, name text, "emailVerified" boolean,
                banned boolean DEFAULT false, "banExpires" timestamptz)''')
            cursor.execute('''CREATE TABLE neon_auth.session (
                id uuid PRIMARY KEY, "userId" uuid REFERENCES neon_auth."user"(id) ON DELETE CASCADE,
                "expiresAt" timestamptz, "createdAt" timestamptz DEFAULT CURRENT_TIMESTAMP)''')
            cursor.execute('''CREATE TABLE neon_auth.account (
                id uuid PRIMARY KEY, "userId" uuid REFERENCES neon_auth."user"(id) ON DELETE CASCADE)''')
        cls.branch = Branch.objects.get_or_create(code="MAIN", defaults={"name": "Main"})[0]
        cls.legacy = get_user_model().objects.create_user(username="old_staff", password="Legacy-strong-5938!")
        cls.legacy.groups.add(Group.objects.get_or_create(name="Admin")[0])

    def setUp(self):
        self.key = Ed25519PrivateKey.generate()
        self.subject, self.session_id = str(uuid4()), str(uuid4())
        with connection.cursor() as cursor:
            cursor.execute('INSERT INTO neon_auth."user" (id,email,name,"emailVerified") VALUES (%s,%s,%s,true)',
                           [self.subject, "verified@example.test", "Verified Test"])
            cursor.execute('INSERT INTO neon_auth.session (id,"userId","expiresAt") VALUES (%s,%s,CURRENT_TIMESTAMP + INTERVAL \'1 day\')',
                           [self.session_id, self.subject])
        self.jwks = patch("pharmacy.neon_auth.jwks_client", return_value=SimpleNamespace(
            get_signing_key_from_jwt=lambda _: SimpleNamespace(key=self.key.public_key())))
        self.jwks.start()
        self.addCleanup(self.jwks.stop)
        self.client = APIClient()
        self.authorize()

    def authorize(self, **changes):
        now = int(time.time())
        claims = dict(sub=self.subject, iat=now, exp=now + 900, iss="https://auth.example.test", aud="https://auth.example.test") | changes
        self.token = jwt.encode(claims, self.key, algorithm="EdDSA", headers={"kid": "test"})
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.token, HTTP_X_NEON_SESSION=self.session_id)

    def complete(self, **changes):
        return self.client.post("/api/auth/complete/", dict(full_name="Test Patient", date_of_birth="2000-01-01", preferred_branch=self.branch.pk) | changes, format="json")

    def test_new_verified_user_gets_only_patient_role_and_scoped_profile(self):
        self.authorize(role="Admin", email="spoofed@example.test")
        result = self.complete(role="Admin")
        self.assertEqual(result.status_code, 201, result.data)
        self.assertEqual(result.data["role"], "Patient")
        self.assertEqual(result.data["email"], "verified@example.test")
        user = NeonIdentity.objects.get(subject=self.subject).user
        self.assertFalse(user.has_usable_password())
        self.assertEqual(Patient.objects.get(user=user).date_of_birth, date(2000, 1, 1))
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 200)
        self.assertEqual(self.client.get("/api/admin/users/").status_code, 403)
        self.assertEqual(self.complete().data["id"], user.pk)
        self.assertEqual(Patient.objects.filter(user=user).count(), 1)

    def test_signature_issuer_audience_expiry_and_missing_claims_rejected(self):
        for changes in ({"iss": "https://evil.test"}, {"aud": "wrong"}, {"exp": int(time.time()) - 1}, {"sub": "malformed"}):
            self.authorize(**changes)
            self.assertEqual(self.complete().status_code, 403)
        self.authorize()
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + self.token[:-8] + "tampered", HTTP_X_NEON_SESSION=self.session_id)
        self.assertEqual(self.complete().status_code, 403)
        self.assertEqual(NeonIdentity.objects.count(), 0)

    def test_unverified_banned_or_revoked_session_cannot_complete_or_access(self):
        self.complete()
        with connection.cursor() as cursor:
            cursor.execute('UPDATE neon_auth."user" SET "emailVerified"=false')
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        with connection.cursor() as cursor:
            cursor.execute('UPDATE neon_auth."user" SET "emailVerified"=true,banned=true')
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        with connection.cursor() as cursor:
            cursor.execute('UPDATE neon_auth."user" SET banned=false')
            cursor.execute('DELETE FROM neon_auth.session')
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        self.assertEqual(self.complete().status_code, 403)

    def test_unmapped_session_requires_setup_and_legacy_cookie_is_not_accepted(self):
        result = self.client.get("/api/auth/me/")
        self.assertEqual(result.status_code, 401)
        self.assertEqual(result.data["code"], "account_setup_required")
        self.assertEqual(self.client.get("/api/branches/").status_code, 200)
        self.client.credentials()
        self.client.force_login(self.legacy)
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        for endpoint in ("login", "register"):
            self.assertEqual(self.client.post(f"/api/auth/{endpoint}/", {}).status_code, 410)

    def test_legacy_link_preserves_id_role_and_records_and_disables_old_password(self):
        patient = Patient.objects.create(reference="LEGACY", full_name="Legacy", date_of_birth="2000-01-01", user=self.legacy)
        response = self.client.post("/api/auth/link-legacy/", {"username": "old_staff", "password": "Legacy-strong-5938!"})
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["id"], self.legacy.pk)
        self.assertEqual(response.data["role"], "Admin")
        patient.refresh_from_db()
        self.assertEqual(patient.user_id, self.legacy.pk)
        self.legacy.refresh_from_db()
        self.assertFalse(self.legacy.has_usable_password())
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 200)

    def test_wrong_legacy_password_rate_limit_is_shared_and_never_links(self):
        for _ in range(5):
            result = self.client.post("/api/auth/link-legacy/", {"username": "old_staff", "password": "wrong"})
            self.assertEqual(result.status_code, 400)
        result = self.client.post("/api/auth/link-legacy/", {"username": "old_staff", "password": "Legacy-strong-5938!"})
        self.assertEqual(result.status_code, 429)
        self.assertIn("Retry-After", result)
        self.assertFalse(NeonIdentity.objects.exists())

    def test_date_validation_inactive_user_and_csrf(self):
        self.assertEqual(self.complete(date_of_birth="2999-01-01").status_code, 400)
        self.assertFalse(NeonIdentity.objects.exists())
        client = APIClient(enforce_csrf_checks=True)
        client.credentials(HTTP_AUTHORIZATION="Bearer " + self.token, HTTP_X_NEON_SESSION=self.session_id)
        self.assertEqual(client.post("/api/auth/complete/", {}).status_code, 403)
        self.complete()
        user = NeonIdentity.objects.get().user
        user.is_active = False
        user.save()
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_managed_email_and_password_are_not_changed_by_local_profile_or_admin(self):
        self.client.post("/api/auth/link-legacy/", {"username": "old_staff", "password": "Legacy-strong-5938!"})
        self.assertEqual(self.client.patch("/api/auth/me/", {"email": "other@example.test"}).status_code, 400)
        response = self.client.patch(f"/api/admin/users/{self.legacy.pk}/", {"password": "New-strong-5938!"})
        self.assertEqual(response.status_code, 400)

    def test_signup_email_check_includes_managed_unlinked_unverified_and_legacy_users(self):
        client = APIClient()
        for email, expected in ((" VERIFIED@EXAMPLE.TEST ", {"exists": True, "verified": True}),
                                ("new@example.test", {"exists": False, "verified": False})):
            result = client.post("/api/auth/email-status/", {"email": email})
            self.assertEqual(result.status_code, 200)
            self.assertEqual(result.data, expected)
        with connection.cursor() as cursor:
            cursor.execute('UPDATE neon_auth."user" SET "emailVerified"=false')
        self.assertEqual(client.post("/api/auth/email-status/", {"email": "verified@example.test"}).data,
                         {"exists": True, "verified": False})
        self.legacy.email = "legacy@example.test"
        self.legacy.save()
        self.assertTrue(client.post("/api/auth/email-status/", {"email": "LEGACY@example.test"}).data["exists"])
        self.assertEqual(client.post("/api/auth/email-status/", {"email": "invalid"}).status_code, 400)
        self.assertFalse(NeonIdentity.objects.exists())
        csrf_client = APIClient(enforce_csrf_checks=True)
        self.assertEqual(csrf_client.post("/api/auth/email-status/", {"email": "verified@example.test"}).status_code, 403)

    def test_signup_lookup_is_rate_limited(self):
        client = APIClient()
        for _ in range(20):
            self.assertEqual(client.post("/api/auth/email-status/", {"email": "new@example.test"}).status_code, 200)
        self.assertEqual(client.post("/api/auth/email-status/", {"email": "other@example.test"}).status_code, 429)

    def test_patient_can_delete_only_own_login_with_sessions_revoked_and_history_preserved(self):
        self.complete()
        user = NeonIdentity.objects.get().user
        patient = Patient.objects.get(user=user)
        doctor = Doctor.objects.create(full_name="Test Doctor", license_number="TEST-DEL")
        prescription = Prescription.objects.create(reference="KEEP", patient=patient, doctor=doctor, issued_on="2026-01-01", valid_until="2026-12-31")
        with connection.cursor() as cursor:
            cursor.execute('INSERT INTO neon_auth.account VALUES (%s,%s)', [uuid4(), self.subject])
            cursor.execute('INSERT INTO neon_auth.session (id,"userId","expiresAt") VALUES (%s,%s,CURRENT_TIMESTAMP + INTERVAL \'1 day\')', [uuid4(), self.subject])
        self.assertEqual(self.client.delete("/api/auth/account/", {"confirmation": "wrong@example.test"}, format="json").status_code, 400)
        self.assertEqual(self.client.delete("/api/auth/account/", {"confirmation": user.email, "user_id": self.legacy.pk}, format="json").status_code, 204)
        self.assertFalse(get_user_model().objects.filter(pk=user.pk).exists())
        self.assertTrue(get_user_model().objects.filter(pk=self.legacy.pk).exists())
        patient.refresh_from_db()
        self.assertIsNone(patient.user_id)
        self.assertTrue(Prescription.objects.filter(pk=prescription.pk, patient=patient).exists())
        self.assertFalse(NeonIdentity.objects.filter(subject=self.subject).exists())
        with connection.cursor() as cursor:
            for table in ('"user"', 'session', 'account'):
                cursor.execute('SELECT count(*) FROM neon_auth.' + table)
                self.assertEqual(cursor.fetchone()[0], 0)
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)
        self.assertFalse(APIClient().post("/api/auth/email-status/", {"email": user.email}).data["exists"])

    def test_patient_deletion_requires_authentication_csrf_and_recent_sign_in(self):
        self.complete()
        self.assertEqual(APIClient().delete("/api/auth/account/", {}).status_code, 401)
        csrf_client = APIClient(enforce_csrf_checks=True)
        csrf_client.credentials(HTTP_AUTHORIZATION="Bearer " + self.token, HTTP_X_NEON_SESSION=self.session_id)
        self.assertEqual(csrf_client.delete("/api/auth/account/", {"confirmation": "verified@example.test"}).status_code, 403)
        with connection.cursor() as cursor:
            cursor.execute('UPDATE neon_auth.session SET "createdAt"=CURRENT_TIMESTAMP - INTERVAL \'16 minutes\'')
        response = self.client.delete("/api/auth/account/", {"confirmation": "verified@example.test"}, format="json")
        self.assertEqual(response.status_code, 409)
        self.assertEqual(response.data["code"], "delete_recent_login_required")
        self.assertTrue(NeonIdentity.objects.exists())

    def test_staff_cannot_delete_themselves_and_failed_deletion_rolls_back(self):
        from django.db.models.deletion import ProtectedError
        self.complete()
        user = NeonIdentity.objects.get().user
        for group in ("Admin", "Pharmacist"):
            user.groups.add(Group.objects.get_or_create(name=group)[0])
            self.assertEqual(self.client.delete("/api/auth/account/", {"confirmation": user.email}).status_code, 403)
            user.groups.remove(Group.objects.get(name=group))
        with patch.object(get_user_model(), "delete", side_effect=ProtectedError("History", [])):
            self.assertEqual(self.client.delete("/api/auth/account/", {"confirmation": user.email}).status_code, 409)
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 200)

    @override_settings(NEON_AUTH_URL="")
    def test_legacy_patient_deletion_requires_password_and_preserves_patient_record(self):
        self.legacy.groups.set([Group.objects.get_or_create(name="Patient")[0]])
        patient = Patient.objects.create(reference="KEEP-LOCAL", user=self.legacy, full_name="Local Patient", date_of_birth="2000-01-01")
        self.client.credentials()
        self.client.force_login(self.legacy)
        payload = {"confirmation": self.legacy.username, "password": "wrong"}
        self.assertEqual(self.client.delete("/api/auth/account/", payload).status_code, 400)
        payload["password"] = "Legacy-strong-5938!"
        self.assertEqual(self.client.delete("/api/auth/account/", payload).status_code, 204)
        patient.refresh_from_db()
        self.assertIsNone(patient.user_id)
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 403)

    def admin_deletion_target(self):
        self.complete()
        caller = NeonIdentity.objects.get(subject=self.subject).user
        caller.groups.add(Group.objects.get_or_create(name="Admin")[0])
        target = get_user_model().objects.create_user(username="delete-target", email="different-local@example.test")
        target.groups.add(Group.objects.get_or_create(name="Patient")[0])
        subject = str(uuid4())
        with connection.cursor() as cursor:
            cursor.execute('INSERT INTO neon_auth."user" (id,email,name,"emailVerified") VALUES (%s,%s,%s,true)', [subject, "delete-target@example.test", "Delete Target"])
            cursor.execute('INSERT INTO neon_auth.session (id,"userId","expiresAt") VALUES (%s,%s,CURRENT_TIMESTAMP + INTERVAL \'1 day\')', [uuid4(), subject])
            cursor.execute('INSERT INTO neon_auth.account VALUES (%s,%s)', [uuid4(), subject])
        NeonIdentity.objects.create(user=target, subject=subject)
        return target, subject

    def test_admin_deletion_removes_mapped_login_and_sessions_and_releases_email(self):
        target, subject = self.admin_deletion_target()
        self.assertEqual(self.client.delete(f"/api/admin/users/{target.pk}/").status_code, 204)
        self.assertFalse(get_user_model().objects.filter(pk=target.pk).exists())
        self.assertFalse(NeonIdentity.objects.filter(subject=subject).exists())
        with connection.cursor() as cursor:
            cursor.execute('SELECT count(*) FROM neon_auth."user" WHERE id=%s', [subject])
            self.assertEqual(cursor.fetchone()[0], 0)
            for table in ("session", "account"):
                cursor.execute(f'SELECT count(*) FROM neon_auth.{table} WHERE "userId"=%s', [subject])
                self.assertEqual(cursor.fetchone()[0], 0)
        result = APIClient().post("/api/auth/email-status/", {"email": "delete-target@example.test"})
        self.assertEqual(result.data, {"exists": False, "verified": False})
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 200)

    def test_admin_protected_and_failed_deletion_preserve_both_accounts(self):
        from django.db.models.deletion import ProtectedError
        target, subject = self.admin_deletion_target()
        patient = Patient.objects.create(reference="PROTECTED-DELETE", user=target, full_name="Protected", date_of_birth="2000-01-01")
        self.assertEqual(self.client.delete(f"/api/admin/users/{target.pk}/").status_code, 409)
        patient.delete()
        with patch.object(get_user_model(), "delete", side_effect=ProtectedError("History", [])):
            self.assertEqual(self.client.delete(f"/api/admin/users/{target.pk}/").status_code, 409)
        self.assertTrue(NeonIdentity.objects.filter(subject=subject, user=target).exists())
        with connection.cursor() as cursor:
            cursor.execute('SELECT count(*) FROM neon_auth.session WHERE "userId"=%s', [subject])
            self.assertEqual(cursor.fetchone()[0], 1)
        caller = NeonIdentity.objects.get(subject=self.subject).user
        caller.groups.set([Group.objects.get(name="Patient")])
        self.assertEqual(self.client.delete(f"/api/admin/users/{target.pk}/").status_code, 403)

    def test_admin_never_deletes_an_unlinked_managed_identity_by_email(self):
        target, subject = self.admin_deletion_target()
        NeonIdentity.objects.filter(user=target).delete()
        target.email = "delete-target@example.test"
        target.save()
        self.assertEqual(self.client.delete(f"/api/admin/users/{target.pk}/").status_code, 204)
        with connection.cursor() as cursor:
            cursor.execute('SELECT count(*) FROM neon_auth."user" WHERE id=%s', [subject])
            self.assertEqual(cursor.fetchone()[0], 1)

    def test_list_queries_do_not_grow_with_each_patient_or_prescription_line(self):
        self.complete()
        user = NeonIdentity.objects.get().user
        user.groups.add(Group.objects.get_or_create(name="Admin")[0])
        doctor = Doctor.objects.create(full_name="Query Doctor", license_number="QUERY")
        category = Category.objects.create(name="Query category")
        medication = Medication.objects.create(category=category, name="Sample", strength="10mg", dosage_form="tablet", active_ingredient="sample", unit="tablet")
        allergy = Allergy.objects.create(name="Query allergy")
        for index in range(8):
            patient = Patient.objects.create(reference=f"QUERY-{index}", full_name="Query Patient", date_of_birth="2000-01-01")
            patient.allergies.add(allergy)
            prescription = Prescription.objects.create(reference=f"RX-{index}", patient=patient, doctor=doctor, issued_on="2026-01-01", valid_until="2026-12-31")
            PrescriptionLine.objects.create(prescription=prescription, medication=medication, quantity_prescribed=10, directions="Test")
        for endpoint in ("patients", "prescriptions"):
            with CaptureQueriesContext(connection) as queries:
                response = self.client.get(f"/api/{endpoint}/")
            self.assertEqual(response.status_code, 200)
            self.assertLessEqual(len(queries), 12, [query["sql"] for query in queries])
            if endpoint == "prescriptions":
                self.assertTrue(all(record["lines"][0]["remaining"] == 10 for record in response.data))
