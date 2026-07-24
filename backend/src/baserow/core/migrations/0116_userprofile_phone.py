from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0115_alter_userprofile_language"),
    ]

    operations = [
        migrations.AddField(
            model_name="userprofile",
            name="phone",
            field=models.CharField(
                blank=True,
                db_default="",
                default="",
                help_text="The user's private phone number.",
                max_length=32,
            ),
        ),
    ]
