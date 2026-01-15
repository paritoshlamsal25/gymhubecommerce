# 📂 orders/admin.py

from django.contrib import admin
from .models import Payment, Order, OrderProduct

# VITAL: Import the custom Admin Site instance from the accounts app!
from accounts.admin import admin_site


# Optional: You can define custom Admin classes here if needed,
# but for now, we'll just register the models.

# 🛑 CRITICAL CHANGE: Register your models with the custom site!
# Old: admin.site.register(Payment)
# Old: admin.site.register(Order)
# Old: admin.site.register(OrderProduct)

admin_site.register(Payment)  # <-- CHANGED!
admin_site.register(Order)  # <-- CHANGED!
admin_site.register(OrderProduct)  # <-- CHANGED!
