# Django 6.0 le 2025-12-14 13:33 ma yo migration banaeko

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("category", "0001_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="category",
            name="cat_img",
            field=models.ImageField(blank=True, upload_to="uploads/"),
        ),
    ]
