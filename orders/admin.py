from django.contrib import admin
from .models import Payment, Order, OrderProduct


from accounts.admin import admin_site


admin_site.register(Payment)
admin_site.register(Order)
admin_site.register(OrderProduct)
