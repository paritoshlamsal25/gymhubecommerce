from django.contrib import admin
from .models import Category


from accounts.admin import admin_site


class AdminCategory(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("category_name",)}


admin_site.register(Category, AdminCategory)
