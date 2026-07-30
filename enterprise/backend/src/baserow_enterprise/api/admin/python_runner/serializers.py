from rest_framework import serializers

from baserow_enterprise.python_runner.crypto import encrypt_registry_secret
from baserow_enterprise.python_runner.models import (
    PythonContainerRegistry,
    PythonRuntimeImage,
)


class PythonContainerRegistrySerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = PythonContainerRegistry
        fields = ("id", "name", "url", "username", "password", "created_on", "updated_on")
        read_only_fields = ("id", "created_on", "updated_on")

    def validate_url(self, value):
        if not value.startswith("https://"):
            raise serializers.ValidationError(
                "Only HTTPS container registries are supported."
            )
        return value

    def create(self, validated_data):
        password = validated_data.pop("password", "")
        return PythonContainerRegistry.objects.create(
            encrypted_password=encrypt_registry_secret(password), **validated_data
        )

    def update(self, instance, validated_data):
        if "password" in validated_data:
            instance.encrypted_password = encrypt_registry_secret(
                validated_data.pop("password")
            )
        return super().update(instance, validated_data)


class PythonRuntimeImageSerializer(serializers.ModelSerializer):
    canonical_reference = serializers.CharField(read_only=True)

    class Meta:
        model = PythonRuntimeImage
        fields = (
            "id", "name", "registry", "repository", "tag", "digest",
            "canonical_reference", "python_executable", "python_version",
            "dependency_description", "image_version", "resource_profile",
            "timeout_seconds", "allow_network", "is_system",
            "verification_status", "verification_error", "is_selectable",
            "is_hidden", "is_emergency_blocked", "created_on", "updated_on",
        )
        read_only_fields = (
            "id", "digest", "verification_status", "verification_error",
            "created_on", "updated_on",
        )
