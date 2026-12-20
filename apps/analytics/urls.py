from django.urls import path

from .views import dashboard, landing, predict_view

app_name = "analytics"

urlpatterns = [
    path("", landing, name="landing"),
    path("dashboard/", dashboard, name="dashboard"),
    path("predict/", predict_view, name="predict"),
]
