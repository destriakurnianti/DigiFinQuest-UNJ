"""
Perhitungan laporan keuangan sederhana berbasis kas.

Batasan metodologis (perlu disampaikan ke pengguna dan dalam publikasi):
- Pembelian bahan baku/barang dagangan dicatat sebagai HPP pada saat kas
  keluar, bukan saat barang terjual. Tanpa pencatatan persediaan, laba per
  bulan bisa bias bila stok menumpuk atau habis di bulan tertentu.
- Tidak ada penyusutan aset; pembelian peralatan tidak masuk laba rugi.
"""

from dataclasses import dataclass, field
from datetime import date

from django.db.models import Count, Sum

from .models import KELOMPOK_MASUK, Kelompok, Transaksi


def _sum(qs):
    return qs.aggregate(t=Sum("jumlah"))["t"] or 0


def awal_bulan(d):
    return d.replace(day=1)


def tambah_bulan(d, n):
    bulan = d.month - 1 + n
    return date(d.year + bulan // 12, bulan % 12 + 1, 1)


@dataclass
class LabaRugi:
    mulai: date
    akhir: date  # eksklusif
    per_kelompok: dict = field(default_factory=dict)
    rincian: dict = field(default_factory=dict)

    def k(self, kelompok):
        return self.per_kelompok.get(kelompok, 0)

    @property
    def pendapatan(self):
        return self.k(Kelompok.PENJUALAN) + self.k(Kelompok.PENDAPATAN_LAIN)

    @property
    def laba_kotor(self):
        return self.k(Kelompok.PENJUALAN) - self.k(Kelompok.HPP)

    @property
    def laba_operasional(self):
        return self.laba_kotor - self.k(Kelompok.BEBAN_OPERASIONAL)

    @property
    def laba_bersih(self):
        return self.laba_operasional + self.k(Kelompok.PENDAPATAN_LAIN) - self.k(Kelompok.BEBAN_BUNGA)

    @property
    def kas_masuk(self):
        return sum(v for k, v in self.per_kelompok.items() if k in KELOMPOK_MASUK)

    @property
    def kas_keluar(self):
        return sum(v for k, v in self.per_kelompok.items() if k not in KELOMPOK_MASUK)

    @property
    def arus_kas_bersih(self):
        return self.kas_masuk - self.kas_keluar

    @property
    def margin_laba_bersih(self):
        """Persentase laba bersih terhadap penjualan; None jika belum ada penjualan."""
        penjualan = self.k(Kelompok.PENJUALAN)
        if not penjualan:
            return None
        return round(self.laba_bersih / penjualan * 100, 1)

    @property
    def rasio_prive(self):
        """Prive sebagai persentase laba bersih; None jika laba tidak positif."""
        if self.laba_bersih <= 0:
            return None
        return round(self.k(Kelompok.PRIVE) / self.laba_bersih * 100, 1)


def laba_rugi(usaha, mulai, akhir):
    qs = Transaksi.objects.filter(usaha=usaha, tanggal__gte=mulai, tanggal__lt=akhir)
    per_kelompok = {
        r["kategori__kelompok"]: r["t"]
        for r in qs.values("kategori__kelompok").annotate(t=Sum("jumlah"))
    }
    rincian = {}
    for r in qs.values("kategori__kelompok", "kategori__nama").annotate(t=Sum("jumlah")).order_by("-t"):
        rincian.setdefault(r["kategori__kelompok"], []).append((r["kategori__nama"], r["t"]))
    return LabaRugi(mulai=mulai, akhir=akhir, per_kelompok=per_kelompok, rincian=rincian)


def saldo_kas(usaha, per_tanggal=None):
    qs = Transaksi.objects.filter(usaha=usaha)
    if per_tanggal:
        qs = qs.filter(tanggal__lte=per_tanggal)
    masuk = _sum(qs.filter(kategori__kelompok__in=KELOMPOK_MASUK))
    keluar = _sum(qs.exclude(kategori__kelompok__in=KELOMPOK_MASUK))
    return usaha.saldo_awal + masuk - keluar


def tren_bulanan(usaha, bulan_akhir, jumlah_bulan=6):
    """Laba rugi untuk N bulan terakhir, urut dari terlama."""
    hasil = []
    mulai = tambah_bulan(awal_bulan(bulan_akhir), -(jumlah_bulan - 1))
    for i in range(jumlah_bulan):
        m = tambah_bulan(mulai, i)
        hasil.append(laba_rugi(usaha, m, tambah_bulan(m, 1)))
    return hasil


def hari_mencatat(usaha, mulai, akhir):
    """Jumlah hari berbeda yang memiliki catatan — indikator kedisiplinan."""
    return (
        Transaksi.objects.filter(usaha=usaha, tanggal__gte=mulai, tanggal__lt=akhir)
        .values("tanggal")
        .distinct()
        .count()
    )


def peringatan(lr: LabaRugi):
    """Pesan diagnostik sederhana. Ambangnya heuristik, bukan standar baku."""
    pesan = []
    if lr.k(Kelompok.PENJUALAN) == 0 and lr.kas_keluar > 0:
        pesan.append("Belum ada penjualan tercatat bulan ini, tetapi sudah ada pengeluaran.")
    if lr.laba_bersih < 0 and lr.k(Kelompok.PENJUALAN) > 0:
        pesan.append("Usaha merugi pada periode ini. Periksa HPP dan harga jual di menu HPP.")
    if lr.k(Kelompok.PRIVE) > 0 and lr.laba_bersih <= 0:
        pesan.append("Ada pengambilan pribadi (prive) padahal usaha belum laba — ini menggerus modal.")
    elif lr.rasio_prive is not None and lr.rasio_prive > 100:
        pesan.append("Pengambilan pribadi melebihi laba bersih — modal usaha berkurang.")
    if lr.k(Kelompok.MODAL_PINJAMAN) > 0 and lr.arus_kas_bersih > 0 and lr.laba_bersih <= 0:
        pesan.append("Kas bertambah karena modal/pinjaman, bukan karena laba. Jangan dianggap keuntungan.")
    return pesan


def jumlah_transaksi(usaha):
    return Transaksi.objects.filter(usaha=usaha).aggregate(n=Count("id"))["n"]
