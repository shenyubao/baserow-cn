from cryptography.fernet import Fernet, MultiFernet
from django.conf import settings


def get_registry_fernet() -> MultiFernet:
    keys = getattr(settings, "ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS", [])
    if not keys:
        raise RuntimeError("Python runner encryption keys are not configured.")
    return MultiFernet([Fernet(key.encode()) for key in keys])


def encrypt_registry_secret(value: str) -> str:
    if not value:
        return ""
    return get_registry_fernet().encrypt(value.encode()).decode()


def decrypt_registry_secret(value: str) -> str:
    if not value:
        return ""
    return get_registry_fernet().decrypt(value.encode()).decode()
