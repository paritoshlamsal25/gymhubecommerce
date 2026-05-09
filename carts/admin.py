from django.contrib import admin
from .models import Cart, CartItem
from accounts.admin import admin_site


# Yaha models register garne thau ho.
class CartItemAdmin(admin.ModelAdmin):
    list_display = (
        "product",
        "cart",
        "quantity",
        "is_active",
    )


admin_site.register(Cart)
admin_site.register(CartItem, CartItemAdmin)
