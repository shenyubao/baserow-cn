import django.core.validators
import django.db.models.deletion
from django.db import migrations, models

import baserow.core.formula.field


class Migration(migrations.Migration):
    dependencies = [
        ("automation", "0029_alter_automationworkflowhistory_original_workflow"),
        ("baserow_enterprise", "0064_userskillconfig"),
        ("core", "0107_twofactorauthprovidermodel_totpauthprovidermodel_and_more"),
    ]

    operations = [
        migrations.CreateModel(
            name="PythonContainerRegistry",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=255)),
                ("url", models.URLField()),
                ("username", models.CharField(blank=True, db_default="", max_length=255)),
                ("encrypted_password", models.TextField(blank=True, db_default="")),
                ("created_on", models.DateTimeField(auto_now_add=True)),
                ("updated_on", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ("name", "id")},
        ),
        migrations.CreateModel(
            name="PythonRuntimeImage",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=255)),
                ("repository", models.CharField(max_length=512)),
                ("tag", models.CharField(max_length=255)),
                ("digest", models.CharField(blank=True, db_default="", max_length=255)),
                (
                    "python_executable",
                    models.CharField(
                        db_default="/usr/local/bin/python",
                        default="/usr/local/bin/python",
                        max_length=512,
                    ),
                ),
                ("python_version", models.CharField(blank=True, db_default="", max_length=64)),
                ("dependency_description", models.TextField(blank=True, db_default="")),
                ("image_version", models.CharField(blank=True, db_default="", max_length=255)),
                (
                    "resource_profile",
                    models.CharField(
                        choices=[("base", "Base"), ("data", "Data"), ("private", "Private")],
                        db_default="base",
                        default="base",
                        max_length=16,
                    ),
                ),
                ("timeout_seconds", models.PositiveSmallIntegerField(db_default=30, default=30)),
                ("allow_network", models.BooleanField(db_default=True, default=True)),
                ("is_system", models.BooleanField(db_default=False, default=False)),
                (
                    "verification_status",
                    models.CharField(
                        choices=[
                            ("pending", "Pending"),
                            ("verifying", "Verifying"),
                            ("verified", "Verified"),
                            ("failed", "Failed"),
                        ],
                        db_default="pending",
                        default="pending",
                        max_length=16,
                    ),
                ),
                ("verification_error", models.TextField(blank=True, db_default="")),
                ("is_selectable", models.BooleanField(db_default=False, default=False)),
                ("is_hidden", models.BooleanField(db_default=False, default=False)),
                ("is_emergency_blocked", models.BooleanField(db_default=False, default=False)),
                ("created_on", models.DateTimeField(auto_now_add=True)),
                ("updated_on", models.DateTimeField(auto_now=True)),
                (
                    "registry",
                    models.ForeignKey(
                        blank=True,
                        db_default=None,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="runtime_images",
                        to="baserow_enterprise.pythoncontainerregistry",
                    ),
                ),
            ],
            options={"ordering": ("-is_system", "name", "-id")},
        ),
        migrations.CreateModel(
            name="CorePythonCodeActionNode",
            fields=[
                (
                    "automationnode_ptr",
                    models.OneToOneField(
                        auto_created=True,
                        on_delete=django.db.models.deletion.CASCADE,
                        parent_link=True,
                        primary_key=True,
                        serialize=False,
                        to="automation.automationnode",
                    ),
                ),
            ],
            options={"abstract": False},
            bases=("automation.automationnode",),
        ),
        migrations.CreateModel(
            name="CorePythonCodeService",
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
                    "code",
                    models.TextField(
                        blank=True,
                        help_text="The Python code to execute.",
                        max_length=65536,
                        validators=[django.core.validators.MaxLengthValidator(65536)],
                    ),
                ),
                ("runtime_image_ref", models.CharField(blank=True, db_default="", max_length=768)),
                (
                    "runtime_image",
                    models.ForeignKey(
                        blank=True,
                        db_default=None,
                        null=True,
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="services",
                        to="baserow_enterprise.pythonruntimeimage",
                    ),
                ),
            ],
            options={"abstract": False},
            bases=("core.service",),
        ),
        migrations.CreateModel(
            name="CorePythonCodeServiceInjection",
            fields=[
                ("id", models.AutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                (
                    "name",
                    models.CharField(
                        help_text="The variable name to use in the Python context.",
                        max_length=255,
                    ),
                ),
                (
                    "formula",
                    baserow.core.formula.field.FormulaField(
                        blank=True,
                        help_text="The formula used to extract the variable value from the context.",
                    ),
                ),
                (
                    "service",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="injections",
                        to="baserow_enterprise.corepythoncodeservice",
                    ),
                ),
            ],
        ),
    ]
