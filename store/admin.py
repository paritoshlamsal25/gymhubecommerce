# 📂 store/admin.py (Finalized Code)

from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count
from .models import Product

# VITAL: Import the custom Admin Site instance from the accounts app!
from accounts.admin import admin_site

# Assuming you have a Category model in the store app as well
# from .models import Category


class ProductAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("product_name",)}

    list_display = (
        "image_thumbnail",
        "product_name",
        "price",
        "stock",
        "category",
        "modified_at",
        "is_available",
    )

    def image_thumbnail(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 50px; height:50px; object-fit: cover; border-radius: 4px;" />',
                obj.image.url,
            )
        return "No Image"

    image_thumbnail.short_description = "Image"


# 🛑 CRITICAL CHANGE: Register your models with the custom site!
# Old: admin.site.register(Product, ProductAdmin)

admin_site.register(Product, ProductAdmin)  # <-- CHANGED!

# If you have other models in the 'store' app, register them here too:
# admin_site.register(Category)
