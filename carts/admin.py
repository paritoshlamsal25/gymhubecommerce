# 📂 carts/admin.py

from django.contrib import admin
from .models import Cart, CartItem

# VITAL: Import the custom Admin Site instance from the accounts app!
from accounts.admin import admin_site


# Register your models here.
class CartItemAdmin(admin.ModelAdmin):  # Renamed CartAdmin to CartItemAdmin for clarity
    list_display = (
        "product",
        "cart",
        "quantity",
        "is_active",
    )


# 🛑 CRITICAL CHANGE: Register your models with the custom site!
# Old: admin.site.register(Cart)
# Old: admin.site.register(CartItem, CartAdmin)

admin_site.register(Cart)  # <-- CHANGED!
admin_site.register(CartItem, CartItemAdmin)  # <-- CHANGED!
