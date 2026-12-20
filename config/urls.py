from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("apps.analytics.urls")),
    path("account/", include("apps.accounts.urls")),
    path("academics/", include("apps.academics.urls")),
]
