from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("blog", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="post",
            name="excerpt",
            field=models.CharField(
                blank=True,
                help_text="Short summary shown on listing pages.",
                max_length=300,
            ),
        ),
    ]
