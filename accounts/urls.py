from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("daftar/", views.registrasi, name="registrasi"),
    path("usaha/", views.profil_usaha, name="profil_usaha"),
    path("pengaturan/", views.pengaturan, name="pengaturan"),
    path("pengaturan/putus-pendamping/", views.putus_pendamping, name="putus_pendamping"),
    path("data-saya/", views.unduh_data, name="unduh_data"),
    path("hapus/", views.hapus_akun, name="hapus_akun"),
    path(
        "ganti-sandi/",
        auth_views.PasswordChangeView.as_view(
            template_name="accounts/form_sederhana.html",
            success_url="/akun/pengaturan/",
            extra_context={"judul": "Ganti kata sandi"},
        ),
        name="ganti_sandi",
    ),
]
