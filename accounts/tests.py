from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from pembukuan.models import Kategori, Transaksi
from quest.models import Percobaan

from .models import Usaha, User


class RegistrasiTest(TestCase):
    def test_registrasi_wajib_persetujuan(self):
        data = {"username": "warung", "first_name": "Bu A", "no_hp": "0812", "email": "",
                "password1": "Kuat-Sekali-99", "password2": "Kuat-Sekali-99"}
        r = self.client.post(reverse("accounts:registrasi"), data)
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.exists())

        data["persetujuan_data"] = "on"
        r = self.client.post(reverse("accounts:registrasi"), data)
        self.assertRedirects(r, reverse("accounts:profil_usaha"))
        u = User.objects.get()
        self.assertIsNotNone(u.persetujuan_data_pada)
        self.assertFalse(u.persetujuan_riset)
        self.assertEqual(u.peran, User.Peran.UMKM)

    def test_beranda_mengarahkan_ke_profil_usaha(self):
        u = User.objects.create_user("x", password="sandi-uji-123")
        self.client.force_login(u)
        self.assertRedirects(self.client.get(reverse("beranda")), reverse("accounts:profil_usaha"))


class PendampingTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("muat_data_awal", verbosity=0)
        cls.p = User.objects.create_user("p", password="sandi-uji-123", peran=User.Peran.PENDAMPING)
        cls.u = User.objects.create_user("u", password="sandi-uji-123")
        cls.usaha = Usaha.objects.create(pemilik=cls.u, nama="Warung U", sektor="KULINER")

    def test_kode_otomatis(self):
        self.assertEqual(len(self.p.kode_pendamping), 6)
        self.assertIsNone(self.u.kode_pendamping)

    def test_pendamping_tidak_melihat_tanpa_izin(self):
        self.client.force_login(self.p)
        self.assertNotContains(self.client.get(reverse("pendampingan:daftar")), "Warung U")
        self.assertEqual(self.client.get(reverse("pendampingan:detail", args=[self.usaha.pk])).status_code, 404)

    def test_hubungkan_lalu_cabut(self):
        self.client.force_login(self.u)
        r = self.client.post(reverse("accounts:pengaturan"), {"hubungkan": "1", "kode": self.p.kode_pendamping.lower(), "izin": "on"})
        self.assertRedirects(r, reverse("accounts:pengaturan"))
        self.usaha.refresh_from_db()
        self.assertEqual(self.usaha.pendamping, self.p)

        self.client.force_login(self.p)
        self.assertContains(self.client.get(reverse("pendampingan:daftar")), "Warung U")
        r = self.client.post(reverse("pendampingan:detail", args=[self.usaha.pk]),
                             {"tanggal": "2026-03-01", "temuan": "Prive belum dicatat", "saran": "Pisahkan rekening"})
        self.assertEqual(self.usaha.catatan_pendampingan.count(), 1)

        self.client.force_login(self.u)
        self.client.post(reverse("accounts:putus_pendamping"))
        self.client.force_login(self.p)
        self.assertEqual(self.client.get(reverse("pendampingan:detail", args=[self.usaha.pk])).status_code, 404)

    def test_umkm_tidak_bisa_akses_halaman_pendamping(self):
        self.client.force_login(self.u)
        self.assertEqual(self.client.get(reverse("pendampingan:daftar")).status_code, 403)

    def test_kode_salah(self):
        self.client.force_login(self.u)
        r = self.client.post(reverse("accounts:pengaturan"), {"hubungkan": "1", "kode": "ZZZZZZ", "izin": "on"})
        self.assertContains(r, "tidak ditemukan")


class PrivasiTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("muat_data_awal", verbosity=0)

    def setUp(self):
        self.u = User.objects.create_user("u", password="sandi-uji-123", persetujuan_riset=True)
        self.usaha = Usaha.objects.create(pemilik=self.u, nama="Rahasia Dagang", sektor="KULINER")
        Transaksi.objects.create(usaha=self.usaha, kategori=Kategori.objects.get(nama="Penjualan tunai"), jumlah=5000)
        Kategori.objects.create(usaha=self.usaha, nama="Kategori sendiri", kelompok="PENJUALAN")

    def test_unduh_data(self):
        self.client.force_login(self.u)
        r = self.client.get(reverse("accounts:unduh_data"))
        self.assertEqual(r.json()["usaha"]["nama"], "Rahasia Dagang")
        self.assertEqual(len(r.json()["transaksi"]), 1)

    def test_hapus_akun_menghapus_semua_data(self):
        self.client.force_login(self.u)
        self.client.post(reverse("accounts:hapus_akun"), {"password": "salah"})
        self.assertTrue(User.objects.filter(pk=self.u.pk).exists())
        r = self.client.post(reverse("accounts:hapus_akun"), {"password": "sandi-uji-123"})
        self.assertRedirects(r, reverse("landing"))
        self.assertFalse(User.objects.filter(pk=self.u.pk).exists())
        self.assertFalse(Transaksi.objects.exists())
        self.assertFalse(Kategori.objects.filter(nama="Kategori sendiri").exists())
        self.assertTrue(Kategori.objects.filter(usaha=None).exists())

    @override_settings(RESEARCH_SALT="uji")
    def test_ekspor_riset_tersamarkan_dan_berbasis_persetujuan(self):
        lain = User.objects.create_user("tolak", password="sandi-uji-123", persetujuan_riset=False)
        Usaha.objects.create(pemilik=lain, nama="Tidak Setuju", sektor="JASA")
        Percobaan.objects.create(pengguna=self.u, modul_id=Percobaan._meta.get_field("modul").related_model.objects.get(slug="asesmen-literasi").pk, jenis="PRE", benar=6, total=12)

        admin = User.objects.create_superuser("admin", password="sandi-uji-123")
        self.client.force_login(admin)
        isi = self.client.get(reverse("ekspor_riset")).content.decode("utf-8-sig")
        baris = isi.strip().splitlines()
        self.assertEqual(len(baris), 2)  # header + 1 peserta yang setuju
        self.assertNotIn("Rahasia Dagang", isi)
        self.assertNotIn("Tidak Setuju", isi)
        self.assertNotIn(";u;", isi)
        self.assertIn(";50;", baris[1])  # skor pre

    def test_ekspor_riset_hanya_staf(self):
        self.client.force_login(self.u)
        self.assertNotEqual(self.client.get(reverse("ekspor_riset")).status_code, 200)
