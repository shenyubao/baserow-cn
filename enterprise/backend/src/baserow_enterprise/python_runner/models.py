from django.core.exceptions import ValidationError
from django.db import models


class PythonContainerRegistry(models.Model):
    name = models.CharField(max_length=255)
    url = models.URLField()
    username = models.CharField(max_length=255, blank=True, db_default="")
    encrypted_password = models.TextField(blank=True, db_default="")
    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name", "id")

    def clean(self):
        if not self.url.startswith("https://"):
            raise ValidationError(
                {"url": "Only HTTPS container registries are supported."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)


class PythonRuntimeImage(models.Model):
    class ResourceProfile(models.TextChoices):
        BASE = "base", "Base"
        DATA = "data", "Data"
        PRIVATE = "private", "Private"

    class VerificationStatus(models.TextChoices):
        PENDING = "pending", "Pending"
        VERIFYING = "verifying", "Verifying"
        VERIFIED = "verified", "Verified"
        FAILED = "failed", "Failed"

    name = models.CharField(max_length=255)
    registry = models.ForeignKey(
        PythonContainerRegistry,
        null=True,
        blank=True,
        db_default=None,
        on_delete=models.PROTECT,
        related_name="runtime_images",
    )
    repository = models.CharField(max_length=512)
    tag = models.CharField(max_length=255)
    digest = models.CharField(max_length=255, blank=True, db_default="")
    python_executable = models.CharField(
        max_length=512, default="/usr/local/bin/python", db_default="/usr/local/bin/python"
    )
    python_version = models.CharField(max_length=64, blank=True, db_default="")
    dependency_description = models.TextField(blank=True, db_default="")
    image_version = models.CharField(max_length=255, blank=True, db_default="")
    resource_profile = models.CharField(
        max_length=16,
        choices=ResourceProfile.choices,
        default=ResourceProfile.BASE,
        db_default=ResourceProfile.BASE,
    )
    timeout_seconds = models.PositiveSmallIntegerField(default=30, db_default=30)
    allow_network = models.BooleanField(default=True, db_default=True)
    is_system = models.BooleanField(default=False, db_default=False)
    verification_status = models.CharField(
        max_length=16,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
        db_default=VerificationStatus.PENDING,
    )
    verification_error = models.TextField(blank=True, db_default="")
    is_selectable = models.BooleanField(default=False, db_default=False)
    is_hidden = models.BooleanField(default=False, db_default=False)
    is_emergency_blocked = models.BooleanField(default=False, db_default=False)
    created_on = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-is_system", "name", "-id")

    @property
    def canonical_reference(self):
        return f"{self.repository}@{self.digest}" if self.digest else ""

    def clean(self):
        if self.timeout_seconds > 120:
            raise ValidationError({"timeout_seconds": "The maximum timeout is 120 seconds."})
        if self.pk:
            previous = type(self).objects.filter(pk=self.pk).only(
                "digest", "verification_status"
            ).first()
            if (
                previous
                and previous.verification_status == self.VerificationStatus.VERIFIED
                and previous.digest != self.digest
            ):
                raise ValidationError({"digest": "A verified digest cannot be changed."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)
