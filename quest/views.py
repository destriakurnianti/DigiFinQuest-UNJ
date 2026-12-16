import hashlib

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from . import progres
from .models import Jawaban, Modul, Percobaan


def urutan_acak(user_id, pilihan):
    """
    Urutan pilihan diacak per peserta agar posisi kunci jawaban tidak bisa ditebak,
    tetapi stabil (deterministik) untuk peserta yang sama saat halaman dimuat ulang.
    """
    return sorted(pilihan, key=lambda p: hashlib.sha256(f"{user_id}:{p.pk}".encode()).hexdigest())


@login_required
def peta(request):
    return render(request, "quest/peta.html", {"r": progres.ringkasan(request.user)})


def _jenis_percobaan(user, modul):
    """Menentukan jenis percobaan yang sah atau melempar 404 jika modul terkunci."""
    if modul.tipe == Modul.Tipe.ASESMEN:
        st = progres.status_asesmen(user)
        if st["boleh_pre"]:
            return Percobaan.Jenis.PRE
        if st["boleh_post"]:
            return Percobaan.Jenis.POST
        raise Http404("Asesmen belum/tidak tersedia.")
    status = {s.modul.id: s.status for s in progres.status_modul(user)}
    if status.get(modul.id, "terkunci") == "terkunci":
        raise Http404("Modul masih terkunci.")
    return Percobaan.Jenis.LATIHAN


@login_required
def modul(request, slug):
    m = get_object_or_404(Modul, slug=slug, aktif=True)
    jenis = _jenis_percobaan(request.user, m)
    soal = list(m.soal.prefetch_related("pilihan"))
    for s in soal:
        s.opsi = urutan_acak(request.user.pk, s.pilihan.all())

    if request.method == "POST":
        jawaban = {}
        for s in soal:
            pid = request.POST.get(f"soal_{s.id}")
            pilihan = next((p for p in s.pilihan.all() if str(p.id) == pid), None)
            if pilihan is None:
                messages.error(request, "Semua soal wajib dijawab.")
                dipilih = {pl.id for x in soal for pl in x.pilihan.all() if str(pl.id) == request.POST.get(f"soal_{x.id}")}
                return render(request, "quest/modul.html", {"m": m, "soal": soal, "jenis": jenis, "dipilih": dipilih})
            jawaban[s] = pilihan
        with transaction.atomic():
            p = Percobaan.objects.create(
                pengguna=request.user,
                modul=m,
                jenis=jenis,
                total=len(soal),
                benar=sum(1 for pl in jawaban.values() if pl.benar),
            )
            Jawaban.objects.bulk_create([Jawaban(percobaan=p, soal=s, pilihan=pl) for s, pl in jawaban.items()])
        return redirect("quest:hasil", pk=p.pk)

    return render(request, "quest/modul.html", {"m": m, "soal": soal, "jenis": jenis})


@login_required
def hasil(request, pk):
    p = get_object_or_404(Percobaan.objects.select_related("modul"), pk=pk, pengguna=request.user)
    jawaban = p.jawaban.select_related("soal", "pilihan").prefetch_related("soal__pilihan")
    # Pada asesmen, kunci jawaban tidak ditampilkan agar post-test tetap valid.
    tampilkan_kunci = p.jenis == Percobaan.Jenis.LATIHAN
    return render(request, "quest/hasil.html", {"p": p, "jawaban": jawaban, "tampilkan_kunci": tampilkan_kunci})
