"""Delete mapped sign-in credentials and pharmacy users in the caller's transaction."""
from django.conf import settings
from django.db import connection, transaction

from .models import NeonIdentity


@transaction.atomic
def delete_login_account(user):
    if settings.NEON_AUTH_URL:
        mapping = NeonIdentity.objects.select_for_update().filter(user=user).first()
        if mapping:
            # Ownership comes from the identity mapping, never from matching email addresses.
            # The managed schema cascades user deletion to credentials and all sessions.
            with connection.cursor() as cursor:
                cursor.execute('DELETE FROM neon_auth."user" WHERE id=%s', [mapping.subject])
    user.delete()
