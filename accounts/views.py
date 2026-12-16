import json

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.serializers.json import DjangoJSONEncoder
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import HapusAkunForm, HubungkanPendampingForm, PersetujuanRisetForm, RegistrasiForm, UsahaForm


def registrasi(request):
    if request.user.is_authenticated:
        return redirect("beranda")
    form = RegistrasiForm(request.POST or None)
    if form.is_valid():
        user = form.save(commit=False)
        user.persetujuan_data_pada = timezone.now()
        user.persetujuan_riset = form.cleaned_data["persetujuan_riset"]
        user.save()
        login(request, user)
        messages.success(request, "Akun berhasil dibuat. Sekarang isi profil usaha Anda.")
        return redirect("accounts:profil_usaha")
    return render(request, "accounts/registrasi.html", {"form": form})


@login_required
def profil_usaha(request):
    if request.user.is_pendamping:
        return redirect("pendampingan:daftar")
    usaha = getattr(request.user, "usaha", None)
    form = UsahaForm(request.POST or None, instance=usaha)
    if form.is_valid():
        obj = form.save(commit=False)
        obj.pemilik = request.user
        obj.save()
        messages.success(request, "Profil usaha tersimpan.")
        return redirect("beranda")
    return render(request, "accounts/profil_usaha.html", {"form": form, "baru": usaha is None})


@login_required
def pengaturan(request):
    user = request.user
    usaha = getattr(user, "usaha", None)
    form_pendamping = HubungkanPendampingForm(request.POST if "hubungkan" in request.POST else None)
    form_riset = PersetujuanRisetForm(request.POST if "riset" in request.POST else None, instance=user)

    if "hubungkan" in request.POST and usaha and form_pendamping.is_valid():
        usaha.pendamping = form_pendamping.pendamping
        usaha.izin_pendamping = True
        usaha.save(update_fields=["pendamping", "izin_pendamping"])
        messages.success(request, f"Terhubung dengan pendamping {usaha.pendamping}.")
        return redirect("accounts:pengaturan")
    if "riset" in request.POST and form_riset.is_valid():
        form_riset.save()
        messages.success(request, "Preferensi penelitian diperbarui.")
        return redirect("accounts:pengaturan")

    return render(
        request,
        "accounts/pengaturan.html",
        {"usaha": usaha, "form_pendamping": form_pendamping, "form_riset": form_riset},
    )


@login_required
@require_POST
def putus_pendamping(request):
    usaha = getattr(request.user, "usaha", None)
    if usaha:
        usaha.pendamping = None
        usaha.izin_pendamping = False
        usaha.save(update_fields=["pendamping", "izin_pendamping"])
        messages.success(request, "Akses pendamping telah dicabut.")
    return redirect("accounts:pengaturan")


@login_required
def unduh_data(request):
    """Hak akses data subjek: seluruh data milik pengguna dalam format JSON."""
    u = request.user
    data = {
        "akun": {
            "username": u.username,
            "nama": u.get_full_name(),
            "email": u.email,
            "no_hp": u.no_hp,
            "terdaftar": u.date_joined,
            "persetujuan_data_pada": u.persetujuan_data_pada,
            "persetujuan_riset": u.persetujuan_riset,
        },
        "percobaan_quest": list(u.percobaan.values("modul__judul", "jenis", "benar", "total", "selesai")),
    }
    usaha = getattr(u, "usaha", None)
    if usaha:
        data["usaha"] = {
            "nama": usaha.nama,
            "sektor": usaha.sektor,
            "kota": usaha.kota,
            "tahun_mulai": usaha.tahun_mulai,
            "jumlah_karyawan": usaha.jumlah_karyawan,
            "saldo_awal": usaha.saldo_awal,
            "pendamping": str(usaha.pendamping) if usaha.pendamping else None,
        }
        data["transaksi"] = list(
            usaha.transaksi.values("tanggal", "kategori__nama", "kategori__kelompok", "jumlah", "metode", "keterangan")
        )
        data["produk"] = [
            {
                "nama": p.nama,
                "hasil_per_produksi": p.hasil_per_produksi,
                "harga_jual": p.harga_jual,
                "komponen": list(p.komponen.values("jenis", "nama", "biaya")),
            }
            for p in usaha.produk.prefetch_related("komponen")
        ]
        data["catatan_pendampingan"] = list(usaha.catatan_pendampingan.values("tanggal", "temuan", "saran"))
    resp = HttpResponse(
        json.dumps(data, cls=DjangoJSONEncoder, ensure_ascii=False, indent=2),
        content_type="application/json; charset=utf-8",
    )
    resp["Content-Disposition"] = 'attachment; filename="data-saya-digifinquest.json"'
    return resp


@login_required
def hapus_akun(request):
    form = HapusAkunForm(request.user, request.POST or None)
    if form.is_valid():
        user = request.user
        logout(request)
        user.delete()  # CASCADE: usaha, transaksi, produk, percobaan ikut terhapus
        messages.success(request, "Akun dan seluruh data Anda telah dihapus.")
        return redirect("landing")
    return render(request, "accounts/hapus_akun.html", {"form": form})
