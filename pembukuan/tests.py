from datetime import date

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from accounts.models import Usaha, User

from . import laporan as lap
from .models import Kategori, Transaksi


def buat_usaha(username="a", **kw):
    u = User.objects.create_user(username=username, password="sandi-uji-123")
    return u, Usaha.objects.create(pemilik=u, nama=f"Usaha {username}", sektor="KULINER", **kw)


class LaporanTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("muat_data_awal", verbosity=0)
        cls.user, cls.usaha = buat_usaha(saldo_awal=1_000_000)
        cls.k = {k.nama: k for k in Kategori.objects.filter(usaha=None)}

    def catat(self, nama, jumlah, tgl=date(2026, 3, 10)):
        Transaksi.objects.create(usaha=self.usaha, kategori=self.k[nama], jumlah=jumlah, tanggal=tgl)

    def test_laba_rugi_memisahkan_modal_prive_dan_angsuran(self):
        self.catat("Penjualan tunai", 20_000_000)
        self.catat("Bahan baku", 12_000_000)
        self.catat("Sewa tempat", 5_000_000)
        self.catat("Bunga pinjaman", 500_000)
        self.catat("Terima pinjaman", 10_000_000)  # bukan pendapatan
        self.catat("Angsuran pokok pinjaman", 1_000_000)  # bukan beban
        self.catat("Ambil untuk kebutuhan pribadi (prive)", 2_000_000)  # bukan beban

        lr = lap.laba_rugi(self.usaha, date(2026, 3, 1), date(2026, 4, 1))
        self.assertEqual(lr.laba_kotor, 8_000_000)
        self.assertEqual(lr.laba_operasional, 3_000_000)
        self.assertEqual(lr.laba_bersih, 2_500_000)
        self.assertEqual(lr.kas_masuk, 30_000_000)
        self.assertEqual(lr.kas_keluar, 20_500_000)
        self.assertEqual(lr.margin_laba_bersih, 12.5)
        self.assertEqual(lr.rasio_prive, 80.0)
        self.assertEqual(lap.saldo_kas(self.usaha), 1_000_000 + 9_500_000)

    def test_peringatan_pinjaman_dianggap_laba(self):
        self.catat("Terima pinjaman", 5_000_000)
        self.catat("Bahan baku", 1_000_000)
        pesan = lap.peringatan(lap.laba_rugi(self.usaha, date(2026, 3, 1), date(2026, 4, 1)))
        self.assertTrue(any("modal/pinjaman" in p for p in pesan))

    def test_batas_periode_eksklusif(self):
        self.catat("Penjualan tunai", 100, tgl=date(2026, 3, 31))
        self.catat("Penjualan tunai", 200, tgl=date(2026, 4, 1))
        self.assertEqual(lap.laba_rugi(self.usaha, date(2026, 3, 1), date(2026, 4, 1)).pendapatan, 100)

    def test_tambah_bulan_lintas_tahun(self):
        self.assertEqual(lap.tambah_bulan(date(2026, 11, 1), 3), date(2027, 2, 1))
        self.assertEqual(lap.tambah_bulan(date(2026, 1, 1), -1), date(2025, 12, 1))


class IsolasiDataTest(TestCase):
    """Pengguna tidak boleh melihat atau mengubah data usaha lain."""

    @classmethod
    def setUpTestData(cls):
        call_command("muat_data_awal", verbosity=0)
        cls.ua, cls.a = buat_usaha("a")
        cls.ub, cls.b = buat_usaha("b")
        kat_b = Kategori.objects.create(usaha=cls.b, nama="Rahasia B", kelompok="PENJUALAN")
        cls.trx_b = Transaksi.objects.create(usaha=cls.b, kategori=kat_b, jumlah=999)
        cls.kat_b = kat_b

    def setUp(self):
        self.client.force_login(self.ua)

    def test_tidak_bisa_ubah_atau_hapus_transaksi_lain(self):
        self.assertEqual(self.client.get(reverse("pembukuan:ubah", args=[self.trx_b.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("pembukuan:hapus", args=[self.trx_b.pk])).status_code, 404)
        self.assertTrue(Transaksi.objects.filter(pk=self.trx_b.pk).exists())

    def test_kategori_usaha_lain_tidak_bisa_dipakai(self):
        r = self.client.post(
            reverse("pembukuan:tambah"),
            {"tanggal": "2026-03-01", "kategori": self.kat_b.pk, "jumlah": 1000, "metode": "TUNAI"},
        )
        self.assertEqual(r.status_code, 200)  # form ditolak
        self.assertFalse(Transaksi.objects.filter(usaha=self.a).exists())

    def test_daftar_hanya_milik_sendiri(self):
        r = self.client.get(reverse("pembukuan:daftar") + "?bulan=" + self.trx_b.tanggal.strftime("%Y-%m"))
        self.assertNotContains(r, "Rahasia B")

    def test_ekspor_csv_hanya_milik_sendiri(self):
        r = self.client.get(reverse("pembukuan:ekspor"))
        self.assertNotIn("Rahasia B", r.content.decode())


class AlurTransaksiTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("muat_data_awal", verbosity=0)
        cls.user, cls.usaha = buat_usaha()

    def test_catat_lalu_tampil(self):
        self.client.force_login(self.user)
        k = Kategori.objects.get(usaha=None, nama="Penjualan tunai")
        r = self.client.post(
            reverse("pembukuan:tambah") + "?arah=masuk",
            {"tanggal": "2026-03-05", "kategori": k.pk, "jumlah": 125000, "metode": "QRIS", "keterangan": "pesanan arisan"},
        )
        self.assertRedirects(r, reverse("pembukuan:daftar"))
        r = self.client.get(reverse("pembukuan:daftar") + "?bulan=2026-03")
        self.assertContains(r, "pesanan arisan")
        self.assertContains(r, "Rp125.000")

    def test_arah_keluar_tidak_menawarkan_kategori_penjualan(self):
        self.client.force_login(self.user)
        r = self.client.get(reverse("pembukuan:tambah") + "?arah=keluar")
        self.assertNotContains(r, "Penjualan tunai")
        self.assertContains(r, "prive")

    def test_jumlah_nol_ditolak(self):
        self.client.force_login(self.user)
        k = Kategori.objects.get(usaha=None, nama="Penjualan tunai")
        self.client.post(reverse("pembukuan:tambah"), {"tanggal": "2026-03-05", "kategori": k.pk, "jumlah": 0, "metode": "TUNAI"})
        self.assertFalse(Transaksi.objects.exists())

    def test_halaman_laporan_dan_beranda(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("pembukuan:laporan") + "?bulan=2026-03").status_code, 200)
        self.assertEqual(self.client.get(reverse("pembukuan:laporan") + "?bulan=ngawur").status_code, 200)
        self.assertEqual(self.client.get(reverse("beranda")).status_code, 200)


class FormatTanggalTest(TestCase):
    def test_input_tanggal_berformat_iso(self):
        user, _ = buat_usaha("t")
        self.client.force_login(user)
        r = self.client.get(reverse("pembukuan:tambah"))
        from django.utils import timezone
        self.assertContains(r, f'value="{timezone.localdate().isoformat()}"')
