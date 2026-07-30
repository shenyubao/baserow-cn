from rest_framework import serializers

from baserow_enterprise.python_runner.models import PythonRuntimeImage


class SelectablePythonRuntimeImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PythonRuntimeImage
        fields = (
            "id",
            "name",
            "python_version",
            "dependency_description",
            "image_version",
            "resource_profile",
            "timeout_seconds",
            "allow_network",
            "is_system",
        )
