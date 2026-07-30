import base64
import hashlib
import os

from baserow.config.settings.utils import enum_member_by_value, str_to_bool
from baserow_enterprise.secure_file_serve.constants import SecureFileServePermission


def setup(settings):
    """
    This function is called after Baserow as setup its own Django settings file but
    before Django starts. Read and modify provided settings object as appropriate
    just like you would in a normal Django settings file. E.g.:

    settings.INSTALLED_APPS += ["some_custom_plugin_dep"]
    for db, value in settings.DATABASES:
        value['engine'] = 'some custom engine'
    """

    settings_module = os.environ.get("DJANGO_SETTINGS_MODULE", "")
    if settings_module.endswith(".test"):
        default_python_runner_secret = "test_hardcoded_secret_key"
    elif settings_module.endswith(".dev"):
        default_python_runner_secret = "dev_hardcoded_secret_key"
    else:
        default_python_runner_secret = os.environ.get("SECRET_KEY", "")

    settings.BASEROW_ENTERPRISE_USER_SOURCE_COUNTING_TASK_INTERVAL_MINUTES = int(
        os.getenv("BASEROW_ENTERPRISE_USER_SOURCE_COUNTING_TASK_INTERVAL_MINUTES", "")
        or 15
    )

    settings.BASEROW_ENTERPRISE_USER_SOURCE_COUNTING_CACHE_TTL_SECONDS = int(
        # Default TTL is 120 minutes: 60 seconds * 120
        os.getenv("BASEROW_ENTERPRISE_USER_SOURCE_COUNTING_CACHE_TTL_SECONDS") or 7200
    )

    settings.BASEROW_ENTERPRISE_AUDIT_LOG_CLEANUP_INTERVAL_MINUTES = int(
        os.getenv("BASEROW_ENTERPRISE_AUDIT_LOG_CLEANUP_INTERVAL_MINUTES", "")
        or 24 * 60
    )

    settings.BASEROW_ENTERPRISE_AUDIT_LOG_RETENTION_DAYS = int(
        os.getenv("BASEROW_ENTERPRISE_AUDIT_LOG_RETENTION_DAYS", "") or 365
    )

    # Set this to True to enable users to login with auth providers different than
    # the one they were originally created with.
    settings.BASEROW_ALLOW_MULTIPLE_SSO_PROVIDERS_FOR_SAME_ACCOUNT = bool(
        os.getenv("BASEROW_ALLOW_MULTIPLE_SSO_PROVIDERS_FOR_SAME_ACCOUNT", False)
    )

    settings.BASEROW_SSO_ALLOW_PRIVATE_ADDRESS = str_to_bool(
        os.getenv("BASEROW_SSO_ALLOW_PRIVATE_ADDRESS") or "true"
    )

    serve_files_through_backend_permission = (
        os.getenv("BASEROW_SERVE_FILES_THROUGH_BACKEND_PERMISSION", "")
        or SecureFileServePermission.DISABLED.value
    )

    settings.BASEROW_SERVE_FILES_THROUGH_BACKEND_PERMISSION = enum_member_by_value(
        SecureFileServePermission, serve_files_through_backend_permission
    )

    # If the expire seconds is not set to a number greater than zero, the signature will
    # never expire.
    settings.BASEROW_SERVE_FILES_THROUGH_BACKEND_EXPIRE_SECONDS = (
        int(os.getenv("BASEROW_SERVE_FILES_THROUGH_BACKEND_EXPIRE_SECONDS", "") or 0)
        or None
    )

    serve_files_through_backend = bool(
        os.getenv("BASEROW_SERVE_FILES_THROUGH_BACKEND", False)
    )
    if serve_files_through_backend:
        settings.STORAGES["default"]["BACKEND"] = (
            "baserow_enterprise.secure_file_serve.storage.EnterpriseFileStorage"
        )

    settings.BASEROW_SERVE_FILES_THROUGH_BACKEND = serve_files_through_backend

    settings.BASEROW_ENTERPRISE_PERIODIC_DATA_SYNC_CHECK_INTERVAL_MINUTES = int(
        os.getenv("BASEROW_ENTERPRISE_PERIODIC_DATA_SYNC_CHECK_INTERVAL_MINUTES", "")
        or 1
    )
    settings.BASEROW_ENTERPRISE_MAX_PERIODIC_DATA_SYNC_CONSECUTIVE_ERRORS = int(
        os.getenv("BASEROW_ENTERPRISE_MAX_PERIODIC_DATA_SYNC_CONSECUTIVE_ERRORS", "")
        or 4
    )

    settings.ENTERPRISE_CODE_RUNNER_WASMTIME_EXECUTABLE = os.getenv(
        "BASEROW_ENTERPRISE_CODE_RUNNER_WASMTIME_EXECUTABLE", "wasmtime"
    )
    settings.ENTERPRISE_CODE_RUNNER_DEFAULT_TYPE = os.getenv(
        "BASEROW_ENTERPRISE_CODE_RUNNER_DEFAULT_TYPE", "wasmtime_quickjs"
    )
    settings.ENTERPRISE_CODE_RUNNER_QUICKJS_WASM_PATH = os.getenv(
        "BASEROW_ENTERPRISE_CODE_RUNNER_QUICKJS_WASM_PATH",
        "/usr/local/lib/baserow/qjs.wasm",
    )
    settings.ENTERPRISE_CODE_RUNNER_TIMEOUT_SECONDS = int(
        os.getenv("BASEROW_ENTERPRISE_CODE_RUNNER_TIMEOUT_SECONDS", "") or 5
    )
    settings.ENTERPRISE_CODE_RUNNER_MEMORY_LIMIT_BYTES = int(
        os.getenv("BASEROW_ENTERPRISE_CODE_RUNNER_MEMORY_LIMIT_BYTES", "")
        or 16 * 1024 * 1024
    )
    settings.ENTERPRISE_CODE_RUNNER_FUEL_LIMIT = int(
        os.getenv("BASEROW_ENTERPRISE_CODE_RUNNER_FUEL_LIMIT", "") or 1_000_000_000
    )
    settings.ENTERPRISE_PYTHON_RUNNER_URL = os.getenv(
        "BASEROW_ENTERPRISE_PYTHON_RUNNER_URL", ""
    ) or "http://python-runner:8080"
    settings.ENTERPRISE_PYTHON_RUNNER_SHARED_SECRET = os.getenv(
        "BASEROW_ENTERPRISE_PYTHON_RUNNER_SHARED_SECRET", ""
    ) or default_python_runner_secret
    _python_runner_encryption_keys = [
        key.strip()
        for key in os.getenv(
            "BASEROW_ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS", ""
        ).split(",")
        if key.strip()
    ]
    if not _python_runner_encryption_keys and default_python_runner_secret:
        derived_key = hashlib.sha256(
            f"{default_python_runner_secret}:python-runner-registry".encode()
        ).digest()
        _python_runner_encryption_keys = [
            base64.urlsafe_b64encode(derived_key).decode()
        ]
    settings.ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS = (
        _python_runner_encryption_keys
    )
    settings.ENTERPRISE_PYTHON_SYSTEM_IMAGE_REPOSITORY = os.getenv(
        "BASEROW_ENTERPRISE_PYTHON_SYSTEM_IMAGE_REPOSITORY", ""
    ) or "ssybb1988/baserow-python-runtime"

    # AI Assistant settings
    settings.BASEROW_ENTERPRISE_ASSISTANT_LLM_MODEL = os.getenv(
        "BASEROW_ENTERPRISE_ASSISTANT_LLM_MODEL", ""
    )
    _temp_raw = os.getenv("BASEROW_ENTERPRISE_ASSISTANT_LLM_TEMPERATURE", "")
    settings.BASEROW_ENTERPRISE_ASSISTANT_LLM_TEMPERATURE = (
        float(_temp_raw) if _temp_raw else None
    )

    # Backward compatibility: bridge old UDSPY_LM_MODEL to the new setting.
    # Credential fallback (UDSPY_LM_API_KEY, UDSPY_LM_OPENAI_COMPATIBLE_BASE_URL)
    # is handled at model-creation time in retrying_model._resolve_model().
    _udspy_model = os.getenv("UDSPY_LM_MODEL", "")
    if _udspy_model and not settings.BASEROW_ENTERPRISE_ASSISTANT_LLM_MODEL:
        settings.BASEROW_ENTERPRISE_ASSISTANT_LLM_MODEL = _udspy_model

    # Bridge old AWS_REGION_NAME to boto3's standard AWS_DEFAULT_REGION.
    _aws_region = os.getenv("AWS_REGION_NAME", "")
    if _aws_region:
        os.environ.setdefault("AWS_DEFAULT_REGION", _aws_region)
