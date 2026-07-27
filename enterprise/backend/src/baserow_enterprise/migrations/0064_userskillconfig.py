from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.db import migrations, models

import baserow.core.fields


class Migration(migrations.Migration):
    dependencies = [
        ("baserow_enterprise", "0063_dingtalk_auth_provider"),
        ("core", "0115_alter_userprofile_language"),
    ]

    operations = [
        migrations.CreateModel(
            name="UserSkillConfig",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("created_on", models.DateTimeField(auto_now_add=True)),
                ("updated_on", baserow.core.fields.SyncedDateTimeField(auto_now=True)),
                (
                    "allowlist",
                    ArrayField(
                        base_field=models.CharField(max_length=255),
                        db_default=[],
                        default=list,
                        blank=True,
                        help_text=(
                            "Skill names explicitly allowed. When non-empty, only "
                            "these skills are available and the denylist is ignored."
                        ),
                    ),
                ),
                (
                    "denylist",
                    ArrayField(
                        base_field=models.CharField(max_length=255),
                        db_default=[],
                        default=list,
                        blank=True,
                        help_text=(
                            "Skill names explicitly denied (used only when allowlist "
                            "is empty)."
                        ),
                    ),
                ),
                (
                    "user",
                    models.OneToOneField(
                        on_delete=models.CASCADE,
                        related_name="skill_config",
                        to=settings.AUTH_USER_MODEL,
                        help_text="The user this skill configuration applies to.",
                    ),
                ),
            ],
            options={
                "indexes": [
                    models.Index(fields=["user"], name="baserow_ent_user_id_b8acff_idx")
                ],
            },
        ),
    ]
