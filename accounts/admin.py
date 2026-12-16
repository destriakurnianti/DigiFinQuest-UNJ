from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Usaha, User


@admin.register(User)
class PenggunaAdmin(UserAdmin):
    list_display = ("username", "first_name", "peran", "kode_pendamping", "persetujuan_riset", "date_joined")
    list_filter = ("peran", "persetujuan_riset", "is_staff", "is_active")
    fieldsets = UserAdmin.fieldsets + (
        ("DigiFinQuest", {"fields": ("peran", "no_hp", "kode_pendamping", "persetujuan_data_pada", "persetujuan_riset")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (("DigiFinQuest", {"fields": ("peran", "first_name", "no_hp")}),)
    readonly_fields = ("kode_pendamping", "persetujuan_data_pada")


@admin.register(Usaha)
class UsahaAdmin(admin.ModelAdmin):
    list_display = ("nama", "pemilik", "sektor", "kota", "pendamping", "izin_pendamping", "dibuat")
    list_filter = ("sektor", "izin_pendamping")
    search_fields = ("nama", "pemilik__username", "kota")
