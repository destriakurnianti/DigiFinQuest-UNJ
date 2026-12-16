from django.urls import path

from . import views

app_name = "pembukuan"

urlpatterns = [
    path("", views.daftar, name="daftar"),
    path("tambah/", views.tambah, name="tambah"),
    path("<int:pk>/ubah/", views.ubah, name="ubah"),
    path("<int:pk>/hapus/", views.hapus, name="hapus"),
    path("laporan/", views.laporan, name="laporan"),
    path("ekspor.csv", views.ekspor_csv, name="ekspor"),
    path("kategori/", views.kategori, name="kategori"),
]
