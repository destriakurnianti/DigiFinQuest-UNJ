from django import forms
from django.forms import inlineformset_factory

from .models import KomponenBiaya, Produk


class ProdukForm(forms.ModelForm):
    class Meta:
        model = Produk
        fields = ("nama", "satuan", "hasil_per_produksi", "markup_persen", "harga_jual", "biaya_tetap_bulanan")


class KomponenForm(forms.ModelForm):
    class Meta:
        model = KomponenBiaya
        fields = ("jenis", "nama", "biaya")

    def has_changed(self):
        # Baris baru yang nama dan biayanya kosong dianggap tidak diisi,
        # walaupun pilihan "jenis" ikut terkirim.
        if self.instance.pk is None and not self.data.get(self.add_prefix("nama")) and not self.data.get(self.add_prefix("biaya")):
            return False
        return super().has_changed()


KomponenFormSet = inlineformset_factory(
    Produk,
    KomponenBiaya,
    form=KomponenForm,
    extra=3,
    can_delete=True,
)
