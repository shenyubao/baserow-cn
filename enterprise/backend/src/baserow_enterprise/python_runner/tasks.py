from baserow.config.celery import app

from .client import get_python_runner
from .models import PythonRuntimeImage


@app.task(queue="export")
def verify_python_runtime_image(image_id: int):
    image = PythonRuntimeImage.objects.get(pk=image_id)
    image.verification_status = PythonRuntimeImage.VerificationStatus.VERIFYING
    image.verification_error = ""
    image.save(
        update_fields=("verification_status", "verification_error", "updated_on")
    )
    try:
        result = get_python_runner().verify_image(image)
        image.digest = result["digest"]
        image.python_version = result.get("python_version", "")
        image.verification_status = PythonRuntimeImage.VerificationStatus.VERIFIED
        image.is_selectable = True
    except Exception as exc:
        image.verification_status = PythonRuntimeImage.VerificationStatus.FAILED
        image.verification_error = str(exc)[:1000]
        image.is_selectable = False
    image.save()
