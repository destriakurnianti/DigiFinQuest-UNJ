from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from accounts.models import Usaha, User

from . import progres
from .models import Modul, Percobaan


def jawab(client, modul, benar=True):
    data = {}
    for s in modul.soal.all():
        p = s.pilihan.filter(benar=benar).first()
        data[f"soal_{s.id}"] = p.id
    return client.post(reverse("quest:modul", args=[modul.slug]), data)


class QuestTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("muat_data_awal", verbosity=0)
        cls.user = User.objects.create_user("q", password="sandi-uji-123")
        Usaha.objects.create(pemilik=cls.user, nama="X", sektor="JASA")
        cls.materi = list(Modul.objects.filter(tipe=Modul.Tipe.MATERI))
        cls.asesmen = Modul.objects.get(slug=progres.SLUG_ASESMEN)

    def setUp(self):
        self.client.force_login(self.user)

    def test_modul_terkunci_sebelum_pretest(self):
        st = progres.status_modul(self.user)
        self.assertEqual(st[0].status, "terkunci")
        self.assertEqual(self.client.get(reverse("quest:modul", args=[self.materi[0].slug])).status_code, 404)

    def test_alur_lengkap_pre_modul_post(self):
        r = jawab(self.client, self.asesmen, benar=False)
        pre = Percobaan.objects.get(jenis="PRE")
        self.assertRedirects(r, reverse("quest:hasil", args=[pre.pk]))
        self.assertEqual(pre.skor, 0)

        # Pre-test tidak bisa diulang; post-test belum terbuka
        self.assertEqual(self.client.get(reverse("quest:modul", args=[self.asesmen.slug])).status_code, 404)

        # Modul berurutan: modul 2 terkunci sampai modul 1 lulus
        self.assertEqual(self.client.get(reverse("quest:modul", args=[self.materi[1].slug])).status_code, 404)
        jawab(self.client, self.materi[0], benar=False)
        self.assertEqual(progres.status_modul(self.user)[0].status, "terbuka")
        for m in self.materi:
            jawab(self.client, m, benar=True)
        self.assertTrue(all(s.status == "lulus" for s in progres.status_modul(self.user)))

        jawab(self.client, self.asesmen, benar=True)
        post = Percobaan.objects.get(jenis="POST")
        self.assertEqual(post.skor, 100)

        r = progres.ringkasan(self.user)
        self.assertEqual(r["xp"]["modul"], sum(m.xp for m in self.materi))
        self.assertEqual(r["xp"]["asesmen"], progres.XP_PRETEST + progres.XP_POSTTEST)
        self.assertTrue(next(l for l in r["lencana"] if l["kode"] == "tamat-quest")["dapat"])

    def test_kunci_jawaban_asesmen_tidak_ditampilkan(self):
        jawab(self.client, self.asesmen, benar=False)
        pre = Percobaan.objects.get(jenis="PRE")
        benar = self.asesmen.soal.first().pilihan.get(benar=True).teks
        self.assertNotContains(self.client.get(reverse("quest:hasil", args=[pre.pk])), benar)

    def test_soal_tidak_lengkap_ditolak(self):
        r = self.client.post(reverse("quest:modul", args=[self.asesmen.slug]), {})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Percobaan.objects.exists())

    def test_hasil_milik_orang_lain_404(self):
        lain = User.objects.create_user("lain", password="sandi-uji-123")
        p = Percobaan.objects.create(pengguna=lain, modul=self.asesmen, jenis="PRE", total=1)
        self.assertEqual(self.client.get(reverse("quest:hasil", args=[p.pk])).status_code, 404)

    def test_level(self):
        self.assertEqual(progres.level(0)["nama"], "Pemula")
        self.assertEqual(progres.level(150)["nomor"], 2)
        self.assertIsNone(progres.level(99999)["xp_berikut"])


class UrutanPilihanTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("muat_data_awal", verbosity=0)

    def test_acak_per_peserta_tetapi_stabil(self):
        from .views import urutan_acak

        soal = Modul.objects.get(slug=progres.SLUG_ASESMEN).soal.all()
        urut = lambda uid: [[p.pk for p in urutan_acak(uid, s.pilihan.all())] for s in soal]
        self.assertEqual(urut(1), urut(1))
        self.assertNotEqual(urut(1), urut(2))
        # Posisi kunci tersebar, tidak lagi menumpuk di A/B
        posisi = set()
        for uid in range(1, 6):
            for s in soal:
                posisi.add([p.benar for p in urutan_acak(uid, s.pilihan.all())].index(True))
        self.assertEqual(posisi, {0, 1, 2, 3})
