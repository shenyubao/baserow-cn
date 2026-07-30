from django.core.management.base import BaseCommand

from baserow_enterprise.python_runner.crypto import (
    decrypt_registry_secret,
    encrypt_registry_secret,
)
from baserow_enterprise.python_runner.models import PythonContainerRegistry


class Command(BaseCommand):
    help = "Re-encrypt Python registry credentials with the primary Fernet key."

    def handle(self, *args, **options):
        count = 0
        for registry in PythonContainerRegistry.objects.exclude(encrypted_password=""):
            registry.encrypted_password = encrypt_registry_secret(
                decrypt_registry_secret(registry.encrypted_password)
            )
            registry.save(update_fields=("encrypted_password", "updated_on"))
            count += 1
        self.stdout.write(self.style.SUCCESS(f"Re-encrypted {count} credentials."))
