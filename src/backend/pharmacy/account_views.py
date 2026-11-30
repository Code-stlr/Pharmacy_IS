"""Signup guidance and patient-owned login deletion; clinical history is retained."""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model, logout
from django.db import connection, transaction
from django.db.models.deletion import ProtectedError
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from drf_spectacular.utils import extend_schema
from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .branches import role
from .accounts import delete_login_account
from .models import NeonIdentity, Patient
from .neon_account_views import consume_rate


class EmailCheck(serializers.Serializer):
    email = serializers.EmailField(max_length=254)


class EmailStatus(serializers.Serializer):
    exists = serializers.BooleanField()
    verified = serializers.BooleanField()


@method_decorator(csrf_protect, name="dispatch")
class EmailStatusView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    @extend_schema(request=EmailCheck, responses=EmailStatus)
    def post(self, request):
        consume_rate("signup-check-ip:" + request.META.get("REMOTE_ADDR", ""), 20, 300)
        data = EmailCheck(data=request.data)
        data.is_valid(raise_exception=True)
        email = data.validated_data["email"].lower()
        if settings.NEON_AUTH_URL:
            with connection.cursor() as cursor:
                cursor.execute('SELECT "emailVerified" FROM neon_auth."user" WHERE lower(email)=%s', [email])
                managed = cursor.fetchone()
            if managed is not None:
                return Response({"exists": True, "verified": managed[0] is True})
        exists = get_user_model().objects.filter(email__iexact=email).exists()
        return Response({"exists": exists, "verified": exists})


class DeleteConfirmation(serializers.Serializer):
    confirmation = serializers.CharField(max_length=254)
    password = serializers.CharField(max_length=128, required=False, write_only=True, trim_whitespace=False)


class DeleteAccountView(APIView):
    @extend_schema(request=DeleteConfirmation, responses={204: None, 409: dict})
    def delete(self, request):
        data = DeleteConfirmation(data=request.data)
        data.is_valid(raise_exception=True)
        try:
            with transaction.atomic():
                user = get_user_model().objects.select_for_update().get(pk=request.user.pk)
                # Check the current database role, including staff flags, inside the transaction.
                if not user.is_active or user.is_staff or user.is_superuser or role(user) != "Patient":
                    raise PermissionDenied()
                expected = user.email if settings.NEON_AUTH_URL else user.username
                if data.validated_data["confirmation"].casefold() != expected.casefold():
                    return Response({"code": "delete_confirmation_mismatch"}, status=400)
                if settings.NEON_AUTH_URL:
                    mapping = NeonIdentity.objects.select_for_update().get(user=user)
                    if mapping.subject != request.auth["subject"]:
                        raise PermissionDenied()
                    with connection.cursor() as cursor:
                        cursor.execute('SELECT "createdAt" FROM neon_auth.session WHERE id=%s AND "userId"=%s FOR UPDATE',
                                       [request.headers.get("X-Neon-Session"), mapping.subject])
                        session = cursor.fetchone()
                        if not session or session[0] < timezone.now() - timedelta(minutes=15):
                            return Response({"code": "delete_recent_login_required"}, status=409)
                elif not user.check_password(data.validated_data.get("password", "")):
                    return Response({"code": "invalid_credentials"}, status=400)
                list(Patient.objects.select_for_update().filter(user=user))
                delete_login_account(user)  # Patient.user becomes NULL; clinical history remains intact.
        except ProtectedError:
            return Response({"code": "protected_record"}, status=409)
        logout(request)
        return Response(status=204)
