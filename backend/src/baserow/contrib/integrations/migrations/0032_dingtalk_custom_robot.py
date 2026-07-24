import django.db.models.deletion
from django.db import migrations, models

import baserow.core.formula.field


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0116_userprofile_phone"),
        ("integrations", "0031_corestartworkflowservice"),
    ]

    operations = [
        migrations.CreateModel(
            name="DingTalkCustomRobotIntegration",
            fields=[
                (
                    "integration_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        serialize=False,
                        to="core.integration",
                    ),
                ),
                (
                    "webhook_url",
                    models.URLField(
                        db_default="",
                        default="",
                        help_text="The DingTalk custom robot webhook URL.",
                        max_length=2048,
                    ),
                ),
                (
                    "secret",
                    models.CharField(
                        blank=True,
                        db_default="",
                        default="",
                        help_text="The optional DingTalk custom robot signing secret.",
                        max_length=255,
                    ),
                ),
            ],
            bases=("core.integration",),
        ),
        migrations.CreateModel(
            name="DingTalkSendMessageService",
            fields=[
                (
                    "service_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        serialize=False,
                        to="core.service",
                    ),
                ),
                (
                    "message_type",
                    models.CharField(
                        choices=[("text", "Text"), ("markdown", "Markdown")],
                        db_default="text",
                        default="text",
                        help_text="The DingTalk message type.",
                        max_length=16,
                    ),
                ),
                (
                    "title",
                    baserow.core.formula.field.FormulaField(
                        db_default="",
                        help_text="The title used by Markdown messages.",
                    ),
                ),
                (
                    "text",
                    baserow.core.formula.field.FormulaField(
                        db_default="",
                        help_text="The message content.",
                    ),
                ),
                (
                    "baserow_user_ids",
                    baserow.core.formula.field.FormulaField(
                        db_default="",
                        help_text="Baserow workspace user IDs or collaborator objects to mention.",
                    ),
                ),
                (
                    "at_mobiles",
                    baserow.core.formula.field.FormulaField(
                        db_default="",
                        help_text="DingTalk mobile numbers to mention.",
                    ),
                ),
                (
                    "at_user_ids",
                    baserow.core.formula.field.FormulaField(
                        db_default="",
                        help_text="DingTalk user IDs to mention.",
                    ),
                ),
                (
                    "is_at_all",
                    models.BooleanField(
                        db_default=False,
                        default=False,
                        help_text="Whether the message should mention everyone.",
                    ),
                ),
            ],
            bases=("core.service",),
        ),
    ]
