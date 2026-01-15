# 🌐 [your_project]/urls.py

"""
URL configuration for gymhub project.
... (rest of the comments)
"""

from django.contrib import admin
from django.urls import path, include
from . import views
from django.conf.urls.static import static
from django.conf import settings

# VITAL IMPORT: Import the custom site object from the accounts app
from accounts.admin import admin_site

urlpatterns = [
    # This path is now correctly linked to the imported custom admin site
    path("securelogin/", admin_site.urls),
    path("", views.home, name="home"),
    path("store/", include("store.urls")),
    path("cart/", include("carts.urls")),
    path("accounts/", include("accounts.urls")),
    path("orders/", include("orders.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
