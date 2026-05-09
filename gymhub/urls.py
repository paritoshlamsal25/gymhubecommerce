# [project]/urls.py

"""
URL configuration for gymhub project.
... (rest of the comments)
"""

from django.contrib import admin
from django.urls import path, include
from . import views
from django.conf.urls.static import static
from django.conf import settings

# Important import: accounts app bata custom site object lyaune
from accounts.admin import admin_site

urlpatterns = [
    # Yo path imported custom admin site sanga thik sanga jodiyeko cha
    path("securelogin/", admin_site.urls),
    path("", views.home, name="home"),
    path("store/", include("store.urls")),
    path("cart/", include("carts.urls")),
    path("accounts/", include("accounts.urls")),
    path("orders/", include("orders.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
