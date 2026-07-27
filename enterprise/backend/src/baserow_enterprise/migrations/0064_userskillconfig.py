from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.db import migrations, models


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
                ("updated_on", models.DateTimeField(auto_now=True)),
                (
                    "allowlist",
                    ArrayField(
                        base_field=models.CharField(max_length=255),
                        db_default=[],
                        default=list,
                        blank=True,
                    ),
                ),
                (
                    "denylist",
                    ArrayField(
                        base_field=models.CharField(max_length=255),
                        db_default=[],
                        default=list,
                        blank=True,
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
                    models.Index(fields=["user"], name="user_skill_config_user_idx")
                ],
            },
        ),
    ]
