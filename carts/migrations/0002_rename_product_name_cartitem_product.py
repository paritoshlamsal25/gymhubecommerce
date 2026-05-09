# Django 6.0 le 2025-12-17 06:27 ma yo migration banaeko

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("carts", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="cartitem",
            old_name="product_name",
            new_name="product",
        ),
    ]
