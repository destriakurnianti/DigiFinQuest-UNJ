from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from accounts.models import Usaha, User

from .models import KomponenBiaya, Produk


class HitungHPPTest(TestCase):
    def setUp(self):
        u = User.objects.create_user("p", password="sandi-uji-123")
        self.usaha = Usaha.objects.create(pemilik=u, nama="X", sektor="KULINER")
        self.user = u

    def produk(self, biaya, hasil, **kw):
        p = Produk.objects.create(usaha=self.usaha, nama="Keripik", hasil_per_produksi=hasil, **kw)
        for b in biaya:
            KomponenBiaya.objects.create(produk=p, nama="x", biaya=b)
        return p

    def test_hpp_dan_harga_saran(self):
        p = self.produk([240_000], 60, markup_persen=Decimal("40"))
        self.assertEqual(p.hpp_per_unit, 4_000)
        self.assertEqual(p.harga_saran, 6_000)  # 5.600 -> dibulatkan ke atas kelipatan 500

    def test_pembulatan_ke_atas_tidak_turun(self):
        p = self.produk([12_345], 10, markup_persen=Decimal("0"))  # HPP 1.235 (dibulatkan)
        self.assertEqual(p.hpp_per_unit, 1_235)
        self.assertEqual(p.harga_saran, 1_300)  # di bawah 2.000 -> kelipatan 100

    def test_margin_bukan_markup(self):
        p = self.produk([100_000], 10, harga_jual=15_000)
        self.assertEqual(p.margin_persen_harga, 33.3)
        self.assertEqual(p.margin_kontribusi, 5_000)

    def test_titik_impas(self):
        p = self.produk([447_000], 60, harga_jual=10_000, biaya_tetap_bulanan=2_500_000)
        self.assertEqual(p.hpp_per_unit, 7_450)
        self.assertEqual(p.titik_impas_unit, 981)  # 2.500.000 / 2.550, dibulatkan ke atas

    def test_titik_impas_tidak_ada_jika_rugi_per_unit(self):
        p = self.produk([100_000], 10, harga_jual=9_000, biaya_tetap_bulanan=1_000_000)
        self.assertIsNone(p.titik_impas_unit)

    def test_form_simpan_dengan_komponen(self):
        self.client.force_login(self.user)
        data = {
            "nama": "Kue", "satuan": "pcs", "hasil_per_produksi": 20, "markup_persen": "50",
            "harga_jual": "", "biaya_tetap_bulanan": 0,
            "komponen-TOTAL_FORMS": 3, "komponen-INITIAL_FORMS": 0, "komponen-MIN_NUM_FORMS": 0, "komponen-MAX_NUM_FORMS": 1000,
            "komponen-0-jenis": "BAHAN", "komponen-0-nama": "Tepung", "komponen-0-biaya": 50_000,
            "komponen-1-jenis": "KEMASAN", "komponen-1-nama": "Mika", "komponen-1-biaya": 10_000,
        }
        r = self.client.post(reverse("hpp:baru"), data)
        p = Produk.objects.get()
        self.assertRedirects(r, reverse("hpp:detail", args=[p.pk]))
        self.assertEqual(p.hpp_per_unit, 3_000)
        self.assertContains(self.client.get(reverse("hpp:detail", args=[p.pk])), "Rp3.000")

    def test_produk_usaha_lain_404(self):
        lain = User.objects.create_user("q", password="sandi-uji-123")
        u2 = Usaha.objects.create(pemilik=lain, nama="Y", sektor="JASA")
        p = Produk.objects.create(usaha=u2, nama="Rahasia")
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("hpp:detail", args=[p.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("hpp:hapus", args=[p.pk])).status_code, 404)
