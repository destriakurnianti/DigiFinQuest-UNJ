from django import forms
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.models import Usaha
from core.akses import pendamping_required
from pembukuan import laporan as lap
from quest import progres

from .models import CatatanPendampingan


class CatatanForm(forms.ModelForm):
    class Meta:
        model = CatatanPendampingan
        fields = ("tanggal", "temuan", "saran")
        widgets = {
            "tanggal": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "temuan": forms.Textarea(attrs={"rows": 3}),
            "saran": forms.Textarea(attrs={"rows": 3}),
        }


def _binaan(user):
    return Usaha.objects.filter(pendamping=user, izin_pendamping=True).select_related("pemilik")


@pendamping_required
def daftar(request):
    bulan = lap.awal_bulan(timezone.localdate())
    akhir = lap.tambah_bulan(bulan, 1)
    baris = []
    for u in _binaan(request.user):
        lr = lap.laba_rugi(u, bulan, akhir)
        r = progres.ringkasan(u.pemilik)
        baris.append(
            {
                "usaha": u,
                "lr": lr,
                "hari": lap.hari_mencatat(u, bulan, akhir),
                "level": r["level"],
                "lulus": r["lulus"],
                "total_modul": len(r["modul"]),
                "peringatan": len(lap.peringatan(lr)),
            }
        )
    return render(request, "pendampingan/daftar.html", {"baris": baris, "bulan": bulan})


@pendamping_required
def detail(request, pk):
    usaha = get_object_or_404(_binaan(request.user), pk=pk)
    bulan = lap.awal_bulan(timezone.localdate())
    lr = lap.laba_rugi(usaha, bulan, lap.tambah_bulan(bulan, 1))
    tren = lap.tren_bulanan(usaha, bulan, 6)
    form = CatatanForm(request.POST or None)
    if form.is_valid():
        c = form.save(commit=False)
        c.usaha = usaha
        c.pendamping = request.user
        c.save()
        messages.success(request, "Catatan pendampingan tersimpan.")
        return redirect("pendampingan:detail", pk=usaha.pk)
    return render(
        request,
        "pendampingan/detail.html",
        {
            "usaha": usaha,
            "lr": lr,
            "tren": tren,
            "maks_tren": max([max(abs(x.pendapatan), abs(x.laba_bersih)) for x in tren] + [1]),
            "saldo": lap.saldo_kas(usaha),
            "peringatan": lap.peringatan(lr),
            "r": progres.ringkasan(usaha.pemilik),
            "catatan": usaha.catatan_pendampingan.all()[:20],
            "form": form,
        },
    )
