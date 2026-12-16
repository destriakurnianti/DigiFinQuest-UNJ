from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "DigiFinQuest — Administrasi"
admin.site.site_title = "DigiFinQuest"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("akun/", include("accounts.urls")),
    path("kas/", include("pembukuan.urls")),
    path("hpp/", include("hpp.urls")),
    path("quest/", include("quest.urls")),
    path("pendamping/", include("pendampingan.urls")),
    path("", include("core.urls")),
]
