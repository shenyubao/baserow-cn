from django.db import models

from baserow.core.formula.field import FormulaField
from baserow.core.integrations.models import Integration
from baserow.core.services.models import Service


class DingTalkCustomRobotIntegration(Integration):
    webhook_url = models.URLField(
        max_length=2048,
        default="",
        db_default="",
        help_text="The DingTalk custom robot webhook URL.",
    )
    secret = models.CharField(
        max_length=255,
        blank=True,
        default="",
        db_default="",
        help_text="The optional DingTalk custom robot signing secret.",
    )


class DingTalkSendMessageService(Service):
    class MessageType(models.TextChoices):
        TEXT = "text", "Text"
        MARKDOWN = "markdown", "Markdown"

    message_type = models.CharField(
        max_length=16,
        choices=MessageType.choices,
        default=MessageType.TEXT,
        db_default=MessageType.TEXT,
        help_text="The DingTalk message type.",
    )
    title = FormulaField(
        db_default="",
        help_text="The title used by Markdown messages.",
    )
    text = FormulaField(
        db_default="",
        help_text="The message content.",
    )
    baserow_user_ids = FormulaField(
        db_default="",
        help_text="Baserow workspace user IDs or collaborator objects to mention.",
    )
    at_mobiles = FormulaField(
        db_default="",
        help_text="DingTalk mobile numbers to mention.",
    )
    at_user_ids = FormulaField(
        db_default="",
        help_text="DingTalk user IDs to mention.",
    )
    is_at_all = models.BooleanField(
        default=False,
        db_default=False,
        help_text="Whether the message should mention everyone.",
    )
