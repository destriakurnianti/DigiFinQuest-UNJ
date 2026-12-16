from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from accounts.models import Usaha


class Kelompok(models.TextChoices):
    """
    Kelompok menentukan arah kas dan apakah pos masuk ke laporan laba rugi.

    Pembedaan ini sengaja ditampilkan ke pengguna karena kekeliruan paling
    umum pada UMKM adalah menganggap semua uang masuk sebagai laba dan
    mencampur pengambilan pribadi (prive) dengan beban usaha.
    """

    PENJUALAN = "PENJUALAN", "Penjualan"
    PENDAPATAN_LAIN = "PENDAPATAN_LAIN", "Pendapatan lain"
    MODAL_PINJAMAN = "MODAL_PINJAMAN", "Modal masuk / terima pinjaman"
    HPP = "HPP", "Bahan baku / barang dagangan"
    BEBAN_OPERASIONAL = "BEBAN_OPERASIONAL", "Beban operasional"
    BEBAN_BUNGA = "BEBAN_BUNGA", "Bunga & biaya pinjaman"
    ASET_ANGSURAN = "ASET_ANGSURAN", "Beli peralatan / angsuran pokok"
    PRIVE = "PRIVE", "Ambil untuk keperluan pribadi (prive)"


KELOMPOK_MASUK = {Kelompok.PENJUALAN, Kelompok.PENDAPATAN_LAIN, Kelompok.MODAL_PINJAMAN}
KELOMPOK_LABA_RUGI = {
    Kelompok.PENJUALAN,
    Kelompok.PENDAPATAN_LAIN,
    Kelompok.HPP,
    Kelompok.BEBAN_OPERASIONAL,
    Kelompok.BEBAN_BUNGA,
}


class Kategori(models.Model):
    usaha = models.ForeignKey(
        Usaha,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="kategori",
        help_text="Kosong = kategori bawaan untuk semua usaha.",
    )
    nama = models.CharField(max_length=60)
    kelompok = models.CharField(max_length=20, choices=Kelompok.choices)

    class Meta:
        verbose_name_plural = "Kategori"
        ordering = ["kelompok", "nama"]

    @property
    def is_masuk(self):
        return self.kelompok in KELOMPOK_MASUK

    def __str__(self):
        return f"{self.nama} ({self.get_kelompok_display()})"


class Transaksi(models.Model):
    class Metode(models.TextChoices):
        TUNAI = "TUNAI", "Tunai"
        TRANSFER = "TRANSFER", "Transfer bank"
        QRIS = "QRIS", "QRIS"
        EWALLET = "EWALLET", "Dompet digital"

    usaha = models.ForeignKey(Usaha, on_delete=models.CASCADE, related_name="transaksi")
    tanggal = models.DateField(default=timezone.localdate)
    # RESTRICT (bukan PROTECT) agar penghapusan akun tetap bisa berjalan lewat CASCADE
    # dari Usaha, sementara kategori yang masih dipakai tidak bisa dihapus sendirian.
    kategori = models.ForeignKey(Kategori, on_delete=models.RESTRICT, related_name="transaksi")
    jumlah = models.BigIntegerField("Jumlah (Rp)", validators=[MinValueValidator(1)])
    metode = models.CharField(max_length=10, choices=Metode.choices, default=Metode.TUNAI)
    keterangan = models.CharField(max_length=200, blank=True)
    dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Transaksi"
        ordering = ["-tanggal", "-id"]
        indexes = [models.Index(fields=["usaha", "tanggal"])]

    @property
    def is_masuk(self):
        return self.kategori.is_masuk

    def __str__(self):
        return f"{self.tanggal} {self.kategori.nama} Rp{self.jumlah:,}"
