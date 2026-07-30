from django.conf import settings
from django.core.checks import Error, register


@register()
def check_python_runner_configuration(app_configs, **kwargs):
    if not getattr(settings, "ENTERPRISE_PYTHON_RUNNER_ENABLED", False):
        return []
    required = {
        "BASEROW_ENTERPRISE_PYTHON_RUNNER_URL": getattr(
            settings, "ENTERPRISE_PYTHON_RUNNER_URL", ""
        ),
        "BASEROW_ENTERPRISE_PYTHON_RUNNER_SHARED_SECRET": getattr(
            settings, "ENTERPRISE_PYTHON_RUNNER_SHARED_SECRET", ""
        ),
        "BASEROW_ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS": getattr(
            settings, "ENTERPRISE_PYTHON_RUNNER_ENCRYPTION_KEYS", []
        ),
    }
    missing = [name for name, value in required.items() if not value]
    if not missing:
        return []
    return [
        Error(
            f"Python runner is enabled but these settings are missing: {', '.join(missing)}.",
            id="baserow_enterprise.E001",
        )
    ]
