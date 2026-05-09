# Django 6.0 le 2025-12-15 05:10 ma yo migration banaeko

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("category", "0002_alter_category_cat_img"),
    ]

    operations = [
        migrations.AlterField(
            model_name="category",
            name="cat_img",
            field=models.ImageField(blank=True, upload_to="uploads/category"),
        ),
    ]
