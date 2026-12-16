from django.contrib import admin

from .models import Kategori, Transaksi


@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ("nama", "kelompok", "usaha")
    list_filter = ("kelompok", ("usaha", admin.EmptyFieldListFilter))


@admin.register(Transaksi)
class TransaksiAdmin(admin.ModelAdmin):
    list_display = ("tanggal", "usaha", "kategori", "jumlah", "metode")
    list_filter = ("kategori__kelompok", "metode")
    date_hierarchy = "tanggal"
