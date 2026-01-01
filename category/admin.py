from django.contrib import admin
from .models import Category


class AdminCategory(admin.ModelAdmin):
    prepopulated_fields = {"slug": ("category_name",)}


# Register your models here.
admin.site.register(Category, AdminCategory)
