from django.contrib import messages
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from core.akses import usaha_required

from .forms import KomponenFormSet, ProdukForm
from .models import Produk


@usaha_required
def daftar(request, usaha):
    produk = usaha.produk.prefetch_related("komponen")
    return render(request, "hpp/daftar.html", {"produk": produk})


@usaha_required
def form(request, usaha, pk=None):
    obj = get_object_or_404(Produk, pk=pk, usaha=usaha) if pk else Produk(usaha=usaha)
    pform = ProdukForm(request.POST or None, instance=obj)
    fset = KomponenFormSet(request.POST or None, instance=obj)
    if request.method == "POST" and pform.is_valid() and fset.is_valid():
        with transaction.atomic():
            produk = pform.save(commit=False)
            produk.usaha = usaha
            produk.save()
            fset.instance = produk
            fset.save()
        messages.success(request, "Perhitungan HPP tersimpan.")
        return redirect("hpp:detail", pk=produk.pk)
    return render(request, "hpp/form.html", {"form": pform, "fset": fset, "obj": obj if pk else None})


@usaha_required
def detail(request, pk, usaha):
    p = get_object_or_404(Produk.objects.prefetch_related("komponen"), pk=pk, usaha=usaha)
    per_jenis = {}
    for k in p.komponen.all():
        per_jenis.setdefault(k.get_jenis_display(), 0)
        per_jenis[k.get_jenis_display()] += k.biaya
    return render(request, "hpp/detail.html", {"p": p, "per_jenis": per_jenis})


@usaha_required
@require_POST
def hapus(request, pk, usaha):
    get_object_or_404(Produk, pk=pk, usaha=usaha).delete()
    messages.success(request, "Produk dihapus.")
    return redirect("hpp:daftar")
