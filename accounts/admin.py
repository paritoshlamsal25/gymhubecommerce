# 📂 accounts/admin.py (FINAL VERSION)

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.db.models import Count, Sum, Q
from django.utils.html import format_html
from .models import Account, UserProfile
from store.models import Product
from category.models import Category
from orders.models import Order, OrderProduct
from datetime import datetime, timedelta
import json


# ----------------------------------------------------
# 1. DEFINE THE CUSTOM ADMIN SITE (The Chart Logic)
# ----------------------------------------------------
class MyAdminSite(admin.AdminSite):
    index_title = "Analytics Dashboard"

    def index(self, request, extra_context=None):
        # Category Distribution Data
        category_data = (
            Product.objects.values("category__category_name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )
        category_labels = [
            item["category__category_name"] or "Uncategorized" for item in category_data
        ]
        category_counts = [item["count"] for item in category_data]

        # Product Stock Status
        products_in_stock = Product.objects.filter(
            stock__gt=0, is_available=True
        ).count()
        products_low_stock = Product.objects.filter(
            stock__lte=10, stock__gt=0, is_available=True
        ).count()
        products_out_of_stock = Product.objects.filter(
            Q(stock=0) | Q(is_available=False)
        ).count()

        # Order Status Distribution
        order_status_data = Order.objects.values("status").annotate(count=Count("id"))
        order_labels = [item["status"] for item in order_status_data]
        order_counts = [item["count"] for item in order_status_data]

        # Monthly Orders (Last 6 Months)
        today = datetime.now()
        monthly_orders = []
        month_labels = []
        for i in range(5, -1, -1):
            month_date = today - timedelta(days=30 * i)
            month_start = month_date.replace(day=1)
            if i > 0:
                next_month = today - timedelta(days=30 * (i - 1))
                month_end = next_month.replace(day=1)
            else:
                month_end = today

            count = Order.objects.filter(
                created_at__gte=month_start, created_at__lt=month_end
            ).count()
            monthly_orders.append(count)
            month_labels.append(month_start.strftime("%b %Y"))

        # User Statistics
        total_users = Account.objects.count()
        active_users = Account.objects.filter(is_active=True).count()
        admin_users = Account.objects.filter(is_admin=True).count()
        new_users_this_month = Account.objects.filter(
            date_joined__gte=today.replace(day=1)
        ).count()

        # Top Products by Orders
        top_products_data = (
            OrderProduct.objects.values("product__product_name")
            .annotate(total_ordered=Sum("quantity"))
            .order_by("-total_ordered")[:5]
        )
        top_product_names = [
            item["product__product_name"] for item in top_products_data
        ]
        top_product_quantities = [item["total_ordered"] for item in top_products_data]

        context = {
            # Category Chart Data
            "category_labels_json": json.dumps(category_labels),
            "category_counts_json": json.dumps(category_counts),
            # Stock Status Data
            "stock_labels_json": json.dumps(["In Stock", "Low Stock", "Out of Stock"]),
            "stock_counts_json": json.dumps(
                [products_in_stock, products_low_stock, products_out_of_stock]
            ),
            # Order Status Data
            "order_labels_json": json.dumps(order_labels),
            "order_counts_json": json.dumps(order_counts),
            # Monthly Orders Data
            "month_labels_json": json.dumps(month_labels),
            "monthly_orders_json": json.dumps(monthly_orders),
            # Top Products Data
            "top_product_names_json": json.dumps(top_product_names),
            "top_product_quantities_json": json.dumps(top_product_quantities),
            # Summary Statistics
            "total_products": Product.objects.count(),
            "total_categories": Category.objects.count(),
            "total_orders": Order.objects.count(),
            "total_users": total_users,
            "active_users": active_users,
            "admin_users": admin_users,
            "new_users_this_month": new_users_this_month,
            "products_in_stock": products_in_stock,
            "products_low_stock": products_low_stock,
        }
        if extra_context:
            context.update(extra_context)
        return super().index(request, context)


# ----------------------------------------------------
# 2. INSTANTIATE THE CUSTOM SITE
# ----------------------------------------------------
admin_site = MyAdminSite(name="mycustomadmin")


# ----------------------------------------------------
# 3. ACCOUNT ADMIN CLASS (Fixed for fields & AbstractBaseUser)
# ----------------------------------------------------
class AccountAdmin(UserAdmin):
    list_display = (
        "email",
        "first_name",
        "last_name",
        "username",
        "last_login",
        "date_joined",
        "is_active",
        "is_superadmin",  # Use your field name
    )
    list_display_links = (
        "email",
        "first_name",
        "last_name",
    )
    readonly_fields = (
        "date_joined",
        "last_login",
    )
    ordering = ("-date_joined",)

    # FIXES FOR ERRORS E019, E116: Clearing inherited settings from UserAdmin
    filter_horizontal = ()
    # Must use your model's fields
    list_filter = ("is_active", "is_staff", "is_admin", "is_superadmin")

    # CRITICAL FIX: Explicitly define fieldsets, using your model's field names
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("first_name", "last_name", "username", "phone")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_admin",
                    "is_staff",
                    "is_superadmin",  # Use your field name
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )


# ----------------------------------------------------
# 4. USER PROFILE ADMIN CLASS
# ----------------------------------------------------
class UserProfileAdmin(admin.ModelAdmin):
    def thumbnail(self, object):
        if object.profile_picture:
            return format_html(
                '<img src="{}" width="30" style="border-radius:50%;">',
                object.profile_picture.url,
            )
        return ""

    thumbnail.short_description = "Profile Picture"
    list_display = ("thumbnail", "user", "city", "state", "country")


# ----------------------------------------------------
# 5. RE-REGISTER MODELS (Using the custom admin_site)
# ----------------------------------------------------
admin_site.register(Account, AccountAdmin)
admin_site.register(UserProfile, UserProfileAdmin)
