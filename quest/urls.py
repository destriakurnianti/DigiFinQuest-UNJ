from django.urls import path

from . import views

app_name = "quest"

urlpatterns = [
    path("", views.peta, name="peta"),
    path("modul/<slug:slug>/", views.modul, name="modul"),
    path("hasil/<int:pk>/", views.hasil, name="hasil"),
]
