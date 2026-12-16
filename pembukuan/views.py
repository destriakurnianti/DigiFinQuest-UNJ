import csv
from datetime import date, timedelta

from django.contrib import messages
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from core.akses import usaha_required

from . import laporan as lap
from .forms import KategoriForm, TransaksiForm, kategori_untuk
from .models import KELOMPOK_MASUK, Kelompok, Transaksi


def bulan_dari_request(request):
    """Membaca ?bulan=YYYY-MM; bawaan bulan berjalan."""
    nilai = request.GET.get("bulan", "")
    try:
        th, bl = nilai.split("-")
        return date(int(th), int(bl), 1)
    except (ValueError, TypeError):
        return lap.awal_bulan(timezone.localdate())


def _nav_bulan(mulai):
    return {
        "bulan": mulai,
        "bulan_sebelum": lap.tambah_bulan(mulai, -1).strftime("%Y-%m"),
        "bulan_sesudah": lap.tambah_bulan(mulai, 1).strftime("%Y-%m"),
        "bulan_param": mulai.strftime("%Y-%m"),
    }


@usaha_required
def daftar(request, usaha):
    mulai = bulan_dari_request(request)
    akhir = lap.tambah_bulan(mulai, 1)
    trx = usaha.transaksi.filter(tanggal__gte=mulai, tanggal__lt=akhir).select_related("kategori")
    lr = lap.laba_rugi(usaha, mulai, akhir)
    return render(
        request,
        "pembukuan/daftar.html",
        {"transaksi": trx, "lr": lr, "kelompok_masuk": KELOMPOK_MASUK, **_nav_bulan(mulai)},
    )


@usaha_required
def tambah(request, usaha):
    arah = request.GET.get("arah")
    form = TransaksiForm(request.POST or None, usaha=usaha, arah=arah)
    if form.is_valid():
        t = form.save(commit=False)
        t.usaha = usaha
        t.save()
        messages.success(request, "Transaksi tersimpan.")
        if "lagi" in request.POST:
            return redirect(f"{request.path}?arah={arah or ''}")
        return redirect("pembukuan:daftar")
    return render(request, "pembukuan/form_transaksi.html", {"form": form, "arah": arah})


@usaha_required
def ubah(request, pk, usaha):
    obj = get_object_or_404(Transaksi, pk=pk, usaha=usaha)
    form = TransaksiForm(request.POST or None, instance=obj, usaha=usaha)
    if form.is_valid():
        form.save()
        messages.success(request, "Transaksi diperbarui.")
        return redirect(f"{reverse('pembukuan:daftar')}?bulan={obj.tanggal:%Y-%m}")
    return render(request, "pembukuan/form_transaksi.html", {"form": form, "obj": obj})


@usaha_required
@require_POST
def hapus(request, pk, usaha):
    obj = get_object_or_404(Transaksi, pk=pk, usaha=usaha)
    bulan = obj.tanggal.strftime("%Y-%m")
    obj.delete()
    messages.success(request, "Transaksi dihapus.")
    return redirect(f"{reverse('pembukuan:daftar')}?bulan={bulan}")


@usaha_required
def laporan(request, usaha):
    mulai = bulan_dari_request(request)
    akhir = lap.tambah_bulan(mulai, 1)
    lr = lap.laba_rugi(usaha, mulai, akhir)
    tren = lap.tren_bulanan(usaha, mulai, 6)
    maks_tren = max([max(abs(x.pendapatan), abs(x.laba_bersih)) for x in tren] + [1])
    return render(
        request,
        "pembukuan/laporan.html",
        {
            "lr": lr,
            "K": Kelompok,
            "tren": tren,
            "maks_tren": maks_tren,
            "saldo_akhir": lap.saldo_kas(usaha, per_tanggal=akhir - timedelta(days=1)),
            "peringatan": lap.peringatan(lr),
            "hari_mencatat": lap.hari_mencatat(usaha, mulai, akhir),
            **_nav_bulan(mulai),
        },
    )


@usaha_required
def ekspor_csv(request, usaha):
    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = 'attachment; filename="transaksi.csv"'
    resp.write("﻿")  # BOM agar Excel membaca UTF-8 dengan benar
    w = csv.writer(resp, delimiter=";")
    w.writerow(["Tanggal", "Arah", "Kelompok", "Kategori", "Jumlah", "Metode", "Keterangan"])
    for t in usaha.transaksi.select_related("kategori").order_by("tanggal", "id"):
        w.writerow(
            [
                t.tanggal.isoformat(),
                "Masuk" if t.is_masuk else "Keluar",
                t.kategori.get_kelompok_display(),
                t.kategori.nama,
                t.jumlah,
                t.get_metode_display(),
                t.keterangan,
            ]
        )
    return resp


@usaha_required
def kategori(request, usaha):
    form = KategoriForm(request.POST or None)
    if form.is_valid():
        k = form.save(commit=False)
        k.usaha = usaha
        k.save()
        messages.success(request, f"Kategori “{k.nama}” ditambahkan.")
        return redirect("pembukuan:kategori")
    return render(
        request,
        "pembukuan/kategori.html",
        {"form": form, "kategori": kategori_untuk(usaha), "usaha": usaha},
    )
