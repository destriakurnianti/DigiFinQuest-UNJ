import math
from decimal import ROUND_HALF_UP, Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from accounts.models import Usaha


def _bulat(x):
    return int(Decimal(x).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


class Produk(models.Model):
    usaha = models.ForeignKey(Usaha, on_delete=models.CASCADE, related_name="produk")
    nama = models.CharField(max_length=100)
    satuan = models.CharField(max_length=20, default="pcs")
    hasil_per_produksi = models.PositiveIntegerField(
        "Jumlah hasil per sekali produksi",
        default=1,
        validators=[MinValueValidator(1)],
        help_text="Misal satu adonan menghasilkan 40 bungkus, isi 40.",
    )
    markup_persen = models.DecimalField(
        "Target markup (%) di atas HPP",
        max_digits=6,
        decimal_places=1,
        default=Decimal("40"),
        validators=[MinValueValidator(0), MaxValueValidator(1000)],
    )
    harga_jual = models.BigIntegerField("Harga jual saat ini (Rp/satuan)", null=True, blank=True)
    biaya_tetap_bulanan = models.BigIntegerField(
        "Biaya tetap bulanan yang dibebankan ke produk ini (Rp)",
        default=0,
        help_text="Sewa, gaji tetap, listrik abonemen, dsb. Dipakai untuk titik impas.",
    )
    diperbarui = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Produk"
        ordering = ["nama"]

    def __str__(self):
        return self.nama

    # --- Perhitungan ---------------------------------------------------------
    @property
    def total_biaya_produksi(self):
        return sum(k.biaya for k in self.komponen.all())

    @property
    def hpp_per_unit(self):
        return _bulat(Decimal(self.total_biaya_produksi) / self.hasil_per_produksi)

    @property
    def harga_saran(self):
        """Harga = HPP x (1 + markup). Dibulatkan ke atas ke kelipatan Rp500."""
        mentah = Decimal(self.hpp_per_unit) * (1 + self.markup_persen / 100)
        kelipatan = 500 if mentah >= 2000 else 100
        return math.ceil(mentah / kelipatan) * kelipatan

    @property
    def margin_kontribusi(self):
        if not self.harga_jual:
            return None
        return self.harga_jual - self.hpp_per_unit

    @property
    def margin_persen_harga(self):
        """Margin terhadap harga jual (bukan markup). Sering tertukar oleh pelaku usaha."""
        if not self.harga_jual:
            return None
        return round((self.harga_jual - self.hpp_per_unit) / self.harga_jual * 100, 1)

    @property
    def titik_impas_unit(self):
        """Unit per bulan agar biaya tetap tertutup; None jika margin <= 0 atau tanpa biaya tetap."""
        m = self.margin_kontribusi
        if not self.biaya_tetap_bulanan or m is None or m <= 0:
            return None
        return -(-self.biaya_tetap_bulanan // m)  # pembulatan ke atas


class KomponenBiaya(models.Model):
    class Jenis(models.TextChoices):
        BAHAN = "BAHAN", "Bahan baku"
        KEMASAN = "KEMASAN", "Kemasan"
        TENAGA = "TENAGA", "Tenaga kerja langsung"
        OVERHEAD = "OVERHEAD", "Overhead (gas, listrik produksi, dll.)"

    produk = models.ForeignKey(Produk, on_delete=models.CASCADE, related_name="komponen")
    jenis = models.CharField(max_length=10, choices=Jenis.choices, default=Jenis.BAHAN)
    nama = models.CharField(max_length=80)
    biaya = models.BigIntegerField("Biaya per sekali produksi (Rp)", validators=[MinValueValidator(0)])

    class Meta:
        verbose_name_plural = "Komponen biaya"
        ordering = ["jenis", "id"]

    def __str__(self):
        return f"{self.nama}: Rp{self.biaya:,}"
