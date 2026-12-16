from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import Usaha, User


class RegistrasiForm(UserCreationForm):
    first_name = forms.CharField(label="Nama lengkap", max_length=150)
    persetujuan_data = forms.BooleanField(
        label="Saya menyetujui pemrosesan data pribadi dan data usaha saya sesuai Kebijakan Privasi.",
        required=True,
    )
    persetujuan_riset = forms.BooleanField(
        label=(
            "(Opsional) Saya bersedia data saya digunakan untuk penelitian dalam bentuk anonim/tersamarkan. "
            "Menolak tidak memengaruhi akses saya."
        ),
        required=False,
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "no_hp", "email")
        labels = {"username": "Nama pengguna", "email": "Email (opsional)"}


class UsahaForm(forms.ModelForm):
    class Meta:
        model = Usaha
        fields = ("nama", "sektor", "kota", "tahun_mulai", "jumlah_karyawan", "saldo_awal")


class HubungkanPendampingForm(forms.Form):
    kode = forms.CharField(label="Kode pendamping", max_length=8)
    izin = forms.BooleanField(
        label="Saya mengizinkan pendamping ini melihat ringkasan keuangan dan progres belajar saya.",
        required=True,
    )

    def clean_kode(self):
        kode = self.cleaned_data["kode"].strip().upper()
        try:
            self.pendamping = User.objects.get(kode_pendamping=kode, peran=User.Peran.PENDAMPING, is_active=True)
        except User.DoesNotExist:
            raise forms.ValidationError("Kode pendamping tidak ditemukan.")
        return kode


class PersetujuanRisetForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("persetujuan_riset",)
        labels = {"persetujuan_riset": "Data saya boleh digunakan untuk penelitian (anonim/tersamarkan)"}


class HapusAkunForm(forms.Form):
    password = forms.CharField(label="Kata sandi untuk konfirmasi", widget=forms.PasswordInput)

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_password(self):
        if not self.user.check_password(self.cleaned_data["password"]):
            raise forms.ValidationError("Kata sandi salah.")
        return self.cleaned_data["password"]
