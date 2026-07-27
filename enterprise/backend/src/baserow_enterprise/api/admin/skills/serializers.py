from rest_framework import serializers

from baserow_enterprise.assistant.models import UserSkillConfig


class UserSkillConfigSerializer(serializers.ModelSerializer):
    """Per-user skill allow/deny configuration."""

    user_id = serializers.IntegerField(read_only=True)
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = UserSkillConfig
        fields = ["id", "user_id", "username", "email", "allowlist", "denylist"]


class UserSkillConfigUpdateSerializer(serializers.Serializer):
    """Payload to set a user's skill allow/deny lists."""

    allowlist = serializers.ListField(
        child=serializers.CharField(max_length=255),
        required=False,
        default=list,
        help_text="Skill names explicitly allowed. Non-empty = denylist ignored.",
    )
    denylist = serializers.ListField(
        child=serializers.CharField(max_length=255),
        required=False,
        default=list,
        help_text="Skill names explicitly denied (used only when allowlist empty).",
    )


class AvailableSkillSerializer(serializers.Serializer):
    """A skill discovered on the server (read-only listing)."""

    name = serializers.CharField()
    description = serializers.CharField()
