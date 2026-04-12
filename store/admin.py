from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count
from .models import Product


from accounts.admin import admin_site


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


admin_site.register(Product, ProductAdmin)
