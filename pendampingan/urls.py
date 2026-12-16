from django.urls import path

from . import views

app_name = "pendampingan"

urlpatterns = [
    path("", views.daftar, name="daftar"),
    path("usaha/<int:pk>/", views.detail, name="detail"),
]
