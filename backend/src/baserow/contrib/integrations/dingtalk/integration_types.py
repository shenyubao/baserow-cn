from typing import Any, Dict

from rest_framework import serializers

from baserow.contrib.integrations.dingtalk.models import (
    DingTalkCustomRobotIntegration,
)
from baserow.contrib.integrations.dingtalk.validators import (
    validate_dingtalk_webhook_url,
)
from baserow.core.integrations.registries import IntegrationType
from baserow.core.integrations.types import IntegrationDict
from baserow.core.models import Application


class DingTalkCustomRobotIntegrationType(IntegrationType):
    type = "dingtalk_custom_robot"
    model_class = DingTalkCustomRobotIntegration

    class SerializedDict(IntegrationDict):
        webhook_url: str
        secret: str

    serializer_field_names = ["webhook_url", "secret"]
    allowed_fields = ["webhook_url", "secret"]
    sensitive_fields = ["webhook_url", "secret"]
    request_serializer_field_names = ["webhook_url", "secret"]
    request_serializer_field_overrides = {
        "webhook_url": serializers.URLField(
            max_length=2048,
            validators=[validate_dingtalk_webhook_url],
            help_text="The DingTalk custom robot webhook URL.",
        ),
        "secret": serializers.CharField(
            max_length=255,
            required=False,
            allow_blank=True,
            help_text="The optional DingTalk custom robot signing secret.",
        ),
    }

    def import_serialized(
        self,
        application: Application,
        serialized_values: Dict[str, Any],
        id_mapping: Dict,
        files_zip=None,
        storage=None,
        cache=None,
    ) -> DingTalkCustomRobotIntegration:
        serialized_values["webhook_url"] = serialized_values.get("webhook_url") or ""
        serialized_values["secret"] = serialized_values.get("secret") or ""
        return super().import_serialized(
            application,
            serialized_values,
            id_mapping,
            files_zip=files_zip,
            storage=storage,
            cache=cache,
        )
