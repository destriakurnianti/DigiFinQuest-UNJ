import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import Usaha, User
from core import data_awal
from hpp.models import KomponenBiaya, Produk
from pembukuan.models import Kategori, Transaksi
from quest.models import Modul, Pilihan, Soal


class Command(BaseCommand):
    help = "Memuat kategori bawaan dan konten quest. Aman dijalankan berulang."

    def add_arguments(self, parser):
        parser.add_argument(
            "--perbarui-soal",
            action="store_true",
            help="Ganti soal modul dengan versi terbaru, HANYA untuk modul yang belum pernah dikerjakan.",
        )
        parser.add_argument("--demo", action="store_true", help="Buat akun demo UMKM dan pendamping (jangan di produksi).")

    @transaction.atomic
    def handle(self, *args, **opt):
        n = 0
        for nama, kelompok in data_awal.KATEGORI:
            _, dibuat = Kategori.objects.get_or_create(usaha=None, nama=nama, defaults={"kelompok": kelompok})
            n += dibuat
        self.stdout.write(f"Kategori bawaan baru: {n}")

        for i, d in enumerate(data_awal.MODUL, start=1):
            self._modul(d, Modul.Tipe.MATERI, i, opt["perbarui_soal"])
        self._modul(data_awal.ASESMEN, Modul.Tipe.ASESMEN, 0, opt["perbarui_soal"])

        if opt["demo"]:
            self._demo()
        self.stdout.write(self.style.SUCCESS("Selesai."))

    def _modul(self, d, tipe, urutan, perbarui):
        m, dibuat = Modul.objects.update_or_create(
            slug=d["slug"],
            defaults={
                "judul": d["judul"],
                "tipe": tipe,
                "urutan": urutan,
                "ringkasan": d.get("ringkasan", ""),
                "materi": d.get("materi", ""),
                "xp": d.get("xp", 100),
            },
        )
        if m.soal.exists():
            if not perbarui:
                return
            if m.percobaan.exists():
                self.stdout.write(self.style.WARNING(f"Lewati soal '{m.slug}': sudah ada percobaan peserta."))
                return
            m.soal.all().delete()
        for j, butir in enumerate(d["soal"], start=1):
            if tipe == Modul.Tipe.ASESMEN:
                teks, pilihan, dimensi = butir
                penjelasan = ""
            else:
                teks, pilihan, penjelasan, dimensi = butir
            s = Soal.objects.create(modul=m, urutan=j, teks=teks, penjelasan=penjelasan, dimensi=dimensi)
            Pilihan.objects.bulk_create([Pilihan(soal=s, teks=t, benar=b) for t, b in pilihan])
        self.stdout.write(f"Modul {'baru' if dibuat else 'diperbarui'}: {m.judul} ({len(d['soal'])} soal)")

    def _demo(self):
        pendamping, _ = User.objects.get_or_create(
            username="pendamping_demo",
            defaults={"first_name": "Pendamping Demo", "peran": User.Peran.PENDAMPING},
        )
        pendamping.set_password("demo12345")
        pendamping.save()

        umkm, _ = User.objects.get_or_create(
            username="umkm_demo",
            defaults={"first_name": "Bu Sari", "persetujuan_data_pada": timezone.now()},
        )
        umkm.set_password("demo12345")
        umkm.save()
        usaha, _ = Usaha.objects.get_or_create(
            pemilik=umkm,
            defaults={
                "nama": "Keripik Sari",
                "sektor": Usaha.Sektor.KULINER,
                "kota": "Jakarta Timur",
                "tahun_mulai": 2021,
                "jumlah_karyawan": 2,
                "saldo_awal": 2_000_000,
                "pendamping": pendamping,
                "izin_pendamping": True,
            },
        )
        if not usaha.transaksi.exists():
            k = {x.nama: x for x in Kategori.objects.filter(usaha=None)}
            rng = random.Random(42)
            hari_ini = timezone.localdate()
            trx = []
            for h in range(150, -1, -1):
                tgl = hari_ini - timedelta(days=h)
                if rng.random() < 0.8:
                    trx.append(Transaksi(usaha=usaha, tanggal=tgl, kategori=k["Penjualan tunai"], jumlah=rng.randrange(250, 550) * 1000))
                if tgl.weekday() == 0:
                    trx.append(Transaksi(usaha=usaha, tanggal=tgl, kategori=k["Bahan baku"], jumlah=rng.randrange(700, 1100) * 1000))
                    trx.append(Transaksi(usaha=usaha, tanggal=tgl, kategori=k["Kemasan"], jumlah=rng.randrange(80, 150) * 1000))
                if tgl.day == 1:
                    trx.append(Transaksi(usaha=usaha, tanggal=tgl, kategori=k["Sewa tempat"], jumlah=1_000_000))
                    trx.append(Transaksi(usaha=usaha, tanggal=tgl, kategori=k["Gaji / upah"], jumlah=1_500_000))
                    trx.append(Transaksi(usaha=usaha, tanggal=tgl, kategori=k["Ambil untuk kebutuhan pribadi (prive)"], jumlah=1_500_000))
                if tgl.day == 15:
                    trx.append(Transaksi(usaha=usaha, tanggal=tgl, kategori=k["Listrik, air, gas"], jumlah=rng.randrange(250, 400) * 1000))
            Transaksi.objects.bulk_create(trx)
        if not usaha.produk.exists():
            p = Produk.objects.create(
                usaha=usaha, nama="Keripik singkong 200 g", satuan="bungkus", hasil_per_produksi=60,
                harga_jual=10_000, biaya_tetap_bulanan=2_500_000,
            )
            KomponenBiaya.objects.bulk_create([
                KomponenBiaya(produk=p, jenis="BAHAN", nama="Singkong 25 kg", biaya=125_000),
                KomponenBiaya(produk=p, jenis="BAHAN", nama="Minyak goreng 5 L", biaya=90_000),
                KomponenBiaya(produk=p, jenis="BAHAN", nama="Bumbu", biaya=35_000),
                KomponenBiaya(produk=p, jenis="KEMASAN", nama="Standing pouch + label", biaya=72_000),
                KomponenBiaya(produk=p, jenis="OVERHEAD", nama="Gas", biaya=25_000),
                KomponenBiaya(produk=p, jenis="TENAGA", nama="Upah produksi", biaya=100_000),
            ])
        self.stdout.write(self.style.WARNING("Akun demo: umkm_demo / pendamping_demo, sandi demo12345"))
