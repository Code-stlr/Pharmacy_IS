# Demo account setup

Passwords are supplied privately through `DEMO_PASSWORD`; no shared login password is published here. Existing accounts keep their passwords when provisioning is repeated. This cleanup does not rotate credentials in an existing or hosted database.

## Local Docker demo

Set `DEMO_PASSWORD` in your ignored `.env` before starting the stack. Then run:

```powershell
docker compose exec backend python manage.py seed_demo --full
docker compose exec backend python manage.py create_demo_users
```

| Username | Role |
|---|---|
| `admin_demo` | Admin |
| `pharmacist_demo` | Pharmacist, assigned to Main Branch |
| `patient_demo` | Patient, linked to the fictional demo record |

The command creates missing accounts and never resets existing credentials. The legacy `--shared-demo` flag is accepted for compatibility but still requires your own `DEMO_PASSWORD`.

## Managed Neon staff demo

These are fictional login IDs, not project-managed mailboxes. They are prepared by an authorized operator and do not require personal Google accounts or account linking.

| Login ID | Role | Assigned branch |
|---|---|---|
| `admin@toppharmacy.com` | Admin | All branches |
| `aidaemp001_main@toppharmacy.com` | Pharmacist | Main Branch |
| `timuremp002_main@toppharmacy.com` | Pharmacist | Main Branch |
| `daniyaremp003_tolebi@toppharmacy.com` | Pharmacist | Branch Tole-Bi |
| `madinaemp004_tolebi@toppharmacy.com` | Pharmacist | Branch Tole-Bi |
| `armanemp005_tastak@toppharmacy.com` | Pharmacist | Branch Tastak |
| `aliyaemp006_tastak@toppharmacy.com` | Pharmacist | Branch Tastak |
| `diasemp007_dostyq@toppharmacy.com` | Pharmacist | Branch Dostyq |
| `saraemp008_dostyq@toppharmacy.com` | Pharmacist | Branch Dostyq |

With the intended Neon environment exported into the shell, Node installed, frontend dependencies installed, all four branches present and a private `DEMO_PASSWORD` set, run:

```powershell
cd src/backend
../../.venv/Scripts/python manage.py provision_demo_staff --shared-demo
```

The operator command validates the supplied password and uses Better Auth's installed password implementation. It writes the managed identity and pharmacy role/branch mapping in one transaction, rejects conflicting identities, and preserves existing accounts, passwords, patient records and stock. Back up the database before provisioning. Recheck the inspected managed schema when upgrading Better Auth.

Staff can use **My profile → Change password** with their current password. These login IDs have no project-managed mailbox, so email recovery is not available for them; forgotten passwords require authorized managed-auth recovery. Patients retain their email recovery flow.

Earlier verification is recorded in [Neon notes](docs/neon-auth.md). Use the credentials privately supplied by the operator for an existing hosted account. Previously published credentials can remain in Git history and must be rotated before relying on them for restricted access.
