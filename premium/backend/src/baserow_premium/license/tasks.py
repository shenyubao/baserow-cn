from datetime import timedelta

from django.db import transaction

from baserow.config.celery import app


@app.task(bind=True, queue="export")
def license_check(self):
    """
    Periodic task that refreshes all license validity and usage information locally.
    """

    from .models import License
    from .policy import LocalOnlyLicenseHandler

    all_licenses = License.objects.all()

    if len(all_licenses) > 0:
        with transaction.atomic():
            LocalOnlyLicenseHandler.check_licenses(all_licenses)


# noinspection PyUnusedLocal
@app.on_after_finalize.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(timedelta(hours=1), license_check.s())
