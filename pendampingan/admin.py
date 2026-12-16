from django.contrib import admin

from .models import CatatanPendampingan


@admin.register(CatatanPendampingan)
class CatatanAdmin(admin.ModelAdmin):
    list_display = ("usaha", "pendamping", "tanggal")
    list_filter = ("pendamping",)
