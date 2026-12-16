from django.contrib import admin

from .models import Modul, Percobaan, Pilihan, Soal


class SoalInline(admin.StackedInline):
    model = Soal
    extra = 0
    show_change_link = True


class PilihanInline(admin.TabularInline):
    model = Pilihan
    extra = 4


@admin.register(Modul)
class ModulAdmin(admin.ModelAdmin):
    list_display = ("judul", "tipe", "urutan", "xp", "nilai_lulus", "aktif")
    list_editable = ("urutan", "aktif")
    prepopulated_fields = {"slug": ("judul",)}
    inlines = [SoalInline]


@admin.register(Soal)
class SoalAdmin(admin.ModelAdmin):
    list_display = ("__str__", "modul", "dimensi", "urutan")
    list_filter = ("modul", "dimensi")
    inlines = [PilihanInline]


@admin.register(Percobaan)
class PercobaanAdmin(admin.ModelAdmin):
    list_display = ("pengguna", "modul", "jenis", "benar", "total", "selesai")
    list_filter = ("jenis", "modul")
