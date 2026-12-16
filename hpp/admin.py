from django.contrib import admin

from .models import KomponenBiaya, Produk


class KomponenInline(admin.TabularInline):
    model = KomponenBiaya
    extra = 0


@admin.register(Produk)
class ProdukAdmin(admin.ModelAdmin):
    list_display = ("nama", "usaha", "hasil_per_produksi", "harga_jual")
    inlines = [KomponenInline]
