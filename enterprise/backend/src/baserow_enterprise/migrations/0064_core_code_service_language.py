from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("baserow_enterprise", "0063_dingtalk_auth_provider"),
    ]

    operations = [
        migrations.AddField(
            model_name="corecodeservice",
            name="code_language",
            field=models.CharField(
                db_default="javascript",
                default="javascript",
                help_text="The language of the code to execute.",
                max_length=20,
                choices=[("javascript", "JavaScript"), ("python", "Python")],
            ),
        ),
    ]
