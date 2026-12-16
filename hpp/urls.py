from django.urls import path

from . import views

app_name = "hpp"

urlpatterns = [
    path("", views.daftar, name="daftar"),
    path("baru/", views.form, name="baru"),
    path("<int:pk>/", views.detail, name="detail"),
    path("<int:pk>/ubah/", views.form, name="ubah"),
    path("<int:pk>/hapus/", views.hapus, name="hapus"),
]
