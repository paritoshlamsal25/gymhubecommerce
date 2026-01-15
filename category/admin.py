# 📂 category/admin.py

from django.contrib import admin
from .models import Category

# VITAL: Import the custom Admin Site instance from the accounts app!
from accounts.admin import admin_site


class AdminCategory(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("category_name",)}


# 🛑 CRITICAL CHANGE: Register your models with the custom site!
# Old: admin.site.register(Category, AdminCategory)

admin_site.register(Category, AdminCategory)  # <-- CHANGED!
