from django import forms
from django.db.models import Q

from .models import Kategori, Kelompok, Transaksi


def kategori_untuk(usaha):
    return Kategori.objects.filter(Q(usaha__isnull=True) | Q(usaha=usaha))


class TransaksiForm(forms.ModelForm):
    class Meta:
        model = Transaksi
        fields = ("tanggal", "kategori", "jumlah", "metode", "keterangan")
        widgets = {
            "tanggal": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "jumlah": forms.NumberInput(attrs={"inputmode": "numeric", "min": 1, "step": 1}),
        }

    def __init__(self, *args, usaha, arah=None, **kwargs):
        super().__init__(*args, **kwargs)
        qs = kategori_untuk(usaha)
        if arah == "masuk":
            qs = qs.filter(kelompok__in=[Kelompok.PENJUALAN, Kelompok.PENDAPATAN_LAIN, Kelompok.MODAL_PINJAMAN])
        elif arah == "keluar":
            qs = qs.exclude(kelompok__in=[Kelompok.PENJUALAN, Kelompok.PENDAPATAN_LAIN, Kelompok.MODAL_PINJAMAN])
        self.fields["kategori"].queryset = qs
        self.fields["kategori"].empty_label = "— pilih kategori —"


class KategoriForm(forms.ModelForm):
    class Meta:
        model = Kategori
        fields = ("nama", "kelompok")
