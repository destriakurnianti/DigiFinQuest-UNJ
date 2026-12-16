import secrets

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Peran(models.TextChoices):
        UMKM = "UMKM", "Pelaku UMKM"
        PENDAMPING = "PENDAMPING", "Pendamping"

    peran = models.CharField(max_length=12, choices=Peran.choices, default=Peran.UMKM)
    no_hp = models.CharField("Nomor HP", max_length=20, blank=True)

    # Persetujuan pemrosesan data pribadi (UU No. 27/2022 tentang PDP).
    persetujuan_data_pada = models.DateTimeField(null=True, blank=True)
    # Persetujuan terpisah dan opsional untuk penggunaan data dalam penelitian.
    persetujuan_riset = models.BooleanField(default=False)

    # Kode yang diberikan pendamping kepada UMKM binaannya.
    kode_pendamping = models.CharField(max_length=8, unique=True, null=True, blank=True)

    @property
    def is_pendamping(self):
        return self.peran == self.Peran.PENDAMPING

    def save(self, *args, **kwargs):
        if self.is_pendamping and not self.kode_pendamping:
            self.kode_pendamping = self._kode_baru()
        super().save(*args, **kwargs)

    @staticmethod
    def _kode_baru():
        alfabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"  # tanpa huruf/angka yang mirip
        while True:
            kode = "".join(secrets.choice(alfabet) for _ in range(6))
            if not User.objects.filter(kode_pendamping=kode).exists():
                return kode

    def __str__(self):
        return self.get_full_name() or self.username


class Usaha(models.Model):
    class Sektor(models.TextChoices):
        KULINER = "KULINER", "Kuliner / makanan-minuman"
        FESYEN = "FESYEN", "Fesyen"
        KRIYA = "KRIYA", "Kriya / kerajinan"
        PERDAGANGAN = "PERDAGANGAN", "Perdagangan / toko"
        JASA = "JASA", "Jasa"
        PERTANIAN = "PERTANIAN", "Pertanian / perikanan"
        LAINNYA = "LAINNYA", "Lainnya"

    pemilik = models.OneToOneField(User, on_delete=models.CASCADE, related_name="usaha")
    nama = models.CharField("Nama usaha", max_length=120)
    sektor = models.CharField(max_length=12, choices=Sektor.choices)
    kota = models.CharField("Kota/kabupaten", max_length=80, blank=True)
    tahun_mulai = models.PositiveIntegerField("Tahun mulai usaha", null=True, blank=True)
    jumlah_karyawan = models.PositiveIntegerField("Jumlah tenaga kerja (termasuk pemilik)", default=1)
    saldo_awal = models.BigIntegerField(
        "Saldo kas awal usaha (Rp)",
        default=0,
        help_text="Uang usaha yang ada saat mulai mencatat. Jangan campur dengan uang pribadi.",
    )

    pendamping = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="binaan",
        limit_choices_to={"peran": User.Peran.PENDAMPING},
    )
    izin_pendamping = models.BooleanField(
        "Izinkan pendamping melihat ringkasan keuangan",
        default=False,
    )

    dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Usaha"

    def __str__(self):
        return self.nama
