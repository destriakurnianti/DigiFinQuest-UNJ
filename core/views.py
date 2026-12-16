import csv
import hashlib

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from accounts.models import User
from pembukuan import laporan as lap
from quest import progres
from quest.models import Modul, Percobaan

from .akses import usaha_required


def landing(request):
    if request.user.is_authenticated:
        return redirect("beranda")
    return render(request, "core/landing.html")


def privasi(request):
    return render(request, "core/privasi.html")


@usaha_required
def beranda(request, usaha):
    hari_ini = timezone.localdate()
    bulan = lap.awal_bulan(hari_ini)
    lr = lap.laba_rugi(usaha, bulan, lap.tambah_bulan(bulan, 1))
    return render(
        request,
        "core/beranda.html",
        {
            "usaha": usaha,
            "lr": lr,
            "saldo": lap.saldo_kas(usaha),
            "peringatan": lap.peringatan(lr),
            "hari_mencatat": lap.hari_mencatat(usaha, bulan, lap.tambah_bulan(bulan, 1)),
            "hari_berjalan": hari_ini.day,
            "terakhir": usaha.transaksi.select_related("kategori")[:5],
            "r": progres.ringkasan(request.user),
        },
    )


def pseudonim(user_id):
    """ID tersamarkan yang stabil selama RESEARCH_SALT tidak diubah."""
    return hashlib.sha256(f"{settings.RESEARCH_SALT}:{user_id}".encode()).hexdigest()[:12]


def _skor_dimensi(percobaan):
    hasil = {}
    if percobaan is None:
        return hasil
    for j in percobaan.jawaban.select_related("soal", "pilihan"):
        d = j.soal.dimensi or "umum"
        benar, total = hasil.get(d, (0, 0))
        hasil[d] = (benar + int(j.pilihan.benar), total + 1)
    return {d: round(b / t * 100) for d, (b, t) in hasil.items()}


@staff_member_required
def ekspor_riset(request):
    """
    Data penelitian tersamarkan, hanya untuk peserta yang memberi persetujuan riset.
    Catatan: pseudonimisasi bukan anonimisasi penuh; kombinasi sektor+kota+tahun
    pada sampel kecil masih berpotensi mengidentifikasi responden.
    """
    asesmen = Modul.objects.filter(tipe=Modul.Tipe.ASESMEN, slug=progres.SLUG_ASESMEN).first()
    dimensi = sorted(set(asesmen.soal.exclude(dimensi="").values_list("dimensi", flat=True))) if asesmen else []

    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = 'attachment; filename="data-riset-digifinquest.csv"'
    resp.write("﻿")
    w = csv.writer(resp, delimiter=";")
    w.writerow(
        ["id_peserta", "sektor", "tahun_mulai", "jumlah_tenaga_kerja", "terhubung_pendamping",
         "skor_pre", "tgl_pre", "skor_post", "tgl_post"]
        + [f"pre_{d}" for d in dimensi]
        + [f"post_{d}" for d in dimensi]
        + ["modul_lulus", "jumlah_transaksi", "hari_mencatat", "xp_total"]
    )
    peserta = User.objects.filter(peran=User.Peran.UMKM, persetujuan_riset=True, usaha__isnull=False).select_related("usaha")
    for u in peserta:
        pre = u.percobaan.filter(jenis=Percobaan.Jenis.PRE).first()
        post = u.percobaan.filter(jenis=Percobaan.Jenis.POST).first()
        dpre, dpost = _skor_dimensi(pre), _skor_dimensi(post)
        r = progres.ringkasan(u)
        w.writerow(
            [
                pseudonim(u.pk),
                u.usaha.sektor,
                u.usaha.tahun_mulai or "",
                u.usaha.jumlah_karyawan,
                int(u.usaha.pendamping_id is not None and u.usaha.izin_pendamping),
                pre.skor if pre else "",
                pre.selesai.date().isoformat() if pre else "",
                post.skor if post else "",
                post.selesai.date().isoformat() if post else "",
            ]
            + [dpre.get(d, "") for d in dimensi]
            + [dpost.get(d, "") for d in dimensi]
            + [r["lulus"], lap.jumlah_transaksi(u.usaha), progres.hari_mencatat_total(u), r["xp"]["total"]]
        )
    return resp
