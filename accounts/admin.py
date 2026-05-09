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


class MyAdminSite(admin.AdminSite):
    index_title = "Analytics Dashboard"

    @staticmethod
    def _parse_date_param(value):
        if not value:
            return None
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _date_filter(field_name, start_date=None, end_date=None):
        date_q = Q()
        if start_date:
            date_q &= Q(**{f"{field_name}__date__gte": start_date})
        if end_date:
            date_q &= Q(**{f"{field_name}__date__lte": end_date})
        return date_q

    @staticmethod
    def _next_month(month_start):
        if month_start.month == 12:
            return month_start.replace(year=month_start.year + 1, month=1)
        return month_start.replace(month=month_start.month + 1)

    def index(self, request, extra_context=None):
        start_date_raw = request.GET.get("start_date", "").strip()
        end_date_raw = request.GET.get("end_date", "").strip()

        start_date = self._parse_date_param(start_date_raw)
        end_date = self._parse_date_param(end_date_raw)

        if start_date and end_date and start_date > end_date:
            start_date, end_date = end_date, start_date

        product_date_q = self._date_filter("created_at", start_date, end_date)
        order_date_q = self._date_filter("created_at", start_date, end_date)
        user_date_q = self._date_filter("date_joined", start_date, end_date)

        filtered_products = Product.objects.filter(product_date_q)
        filtered_orders = Order.objects.filter(order_date_q)
        filtered_users = Account.objects.filter(user_date_q)

        # Category distribution ko data
        category_data = (
            filtered_products.values("category__category_name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )
        category_labels = [
            item["category__category_name"] or "Uncategorized" for item in category_data
        ]
        category_counts = [item["count"] for item in category_data]

        # Product stock ko status
        products_in_stock = filtered_products.filter(
            stock__gt=0, is_available=True
        ).count()
        products_low_stock = filtered_products.filter(
            stock__lte=10, stock__gt=0, is_available=True
        ).count()
        products_out_of_stock = filtered_products.filter(
            Q(stock=0) | Q(is_available=False)
        ).count()

        # Order status ko distribution
        order_status_data = filtered_orders.values("status").annotate(count=Count("id"))
        order_labels = [item["status"] for item in order_status_data]
        order_counts = [item["count"] for item in order_status_data]

        # Mahina anusar orders
        today = datetime.now().date()
        monthly_orders = []
        month_labels = []

        if start_date or end_date:
            first_order_created_at = (
                filtered_orders.order_by("created_at")
                .values_list("created_at", flat=True)
                .first()
            )
            if start_date:
                monthly_start = start_date.replace(day=1)
            elif first_order_created_at:
                monthly_start = first_order_created_at.date().replace(day=1)
            else:
                monthly_start = today.replace(day=1)

            monthly_end = (end_date or today).replace(day=1)

            while monthly_start <= monthly_end:
                next_month = self._next_month(monthly_start)
                count = filtered_orders.filter(
                    created_at__date__gte=monthly_start,
                    created_at__date__lt=next_month,
                ).count()
                monthly_orders.append(count)
                month_labels.append(monthly_start.strftime("%b %Y"))
                monthly_start = next_month
        else:
            for i in range(5, -1, -1):
                month_date = today - timedelta(days=30 * i)
                month_start = month_date.replace(day=1)
                if i > 0:
                    next_month = today - timedelta(days=30 * (i - 1))
                    month_end = next_month.replace(day=1)
                else:
                    month_end = today + timedelta(days=1)

                count = filtered_orders.filter(
                    created_at__date__gte=month_start, created_at__date__lt=month_end
                ).count()
                monthly_orders.append(count)
                month_labels.append(month_start.strftime("%b %Y"))

        # User statistics
        total_users = filtered_users.count()
        active_users = filtered_users.filter(is_active=True).count()
        admin_users = filtered_users.filter(is_admin=True).count()

        if start_date or end_date:
            new_users_this_month = total_users
            new_users_label = "New Users (Range)"
        else:
            new_users_this_month = Account.objects.filter(
                date_joined__date__gte=today.replace(day=1)
            ).count()
            new_users_label = "New Users (Month)"

        # Orders anusar top products
        top_products_data = (
            OrderProduct.objects.filter(order__in=filtered_orders)
            .values("product__product_name")
            .annotate(total_ordered=Sum("quantity"))
            .order_by("-total_ordered")[:5]
        )
        top_product_names = [
            item["product__product_name"] for item in top_products_data
        ]
        top_product_quantities = [item["total_ordered"] for item in top_products_data]

        if start_date and end_date:
            filter_range_label = f"{start_date.isoformat()} to {end_date.isoformat()}"
        elif start_date:
            filter_range_label = f"From {start_date.isoformat()}"
        elif end_date:
            filter_range_label = f"Until {end_date.isoformat()}"
        else:
            filter_range_label = "All Time"

        if start_date or end_date:
            total_categories = filtered_products.values("category").distinct().count()
            orders_subtitle = f"Monthly order volume for {filter_range_label}"
        else:
            total_categories = Category.objects.count()
            orders_subtitle = "Monthly order volume"

        context = {
            # Category chart ko data
            "category_labels_json": json.dumps(category_labels),
            "category_counts_json": json.dumps(category_counts),
            # Stock status ko data
            "stock_labels_json": json.dumps(["In Stock", "Low Stock", "Out of Stock"]),
            "stock_counts_json": json.dumps(
                [products_in_stock, products_low_stock, products_out_of_stock]
            ),
            # Order status ko data
            "order_labels_json": json.dumps(order_labels),
            "order_counts_json": json.dumps(order_counts),
            # Monthly orders ko data
            "month_labels_json": json.dumps(month_labels),
            "monthly_orders_json": json.dumps(monthly_orders),
            # Top products ko data
            "top_product_names_json": json.dumps(top_product_names),
            "top_product_quantities_json": json.dumps(top_product_quantities),
            # Summary statistics
            "total_products": filtered_products.count(),
            "total_categories": total_categories,
            "total_orders": filtered_orders.count(),
            "total_users": total_users,
            "active_users": active_users,
            "admin_users": admin_users,
            "new_users_this_month": new_users_this_month,
            "new_users_label": new_users_label,
            "products_in_stock": products_in_stock,
            "products_low_stock": products_low_stock,
            # Date filter ko context
            "start_date_value": start_date.isoformat() if start_date else "",
            "end_date_value": end_date.isoformat() if end_date else "",
            "is_date_filtered": bool(start_date or end_date),
            "filter_range_label": filter_range_label,
            "orders_subtitle": orders_subtitle,
        }
        if extra_context:
            context.update(extra_context)
        return super().index(request, context)


admin_site = MyAdminSite(name="mycustomadmin")


class AccountAdmin(UserAdmin):
    list_display = (
        "email",
        "first_name",
        "last_name",
        "username",
        "last_login",
        "date_joined",
        "is_active",
        "is_superadmin",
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

    filter_horizontal = ()

    list_filter = ("is_active", "is_staff", "is_admin", "is_superadmin")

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
                    "is_superadmin",
                )
            },
        ),
        ("Important dates", {"fields": ("last_login", "date_joined")}),
    )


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


admin_site.register(Account, AccountAdmin)
admin_site.register(UserProfile, UserProfileAdmin)
