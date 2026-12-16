# DigiFinQuest

Platform web untuk UMKM yang menggabungkan **pembukuan kas sederhana**, **kalkulator HPP dan harga jual**, dan **quest literasi keuangan** bergaya gim. Platform juga menyediakan **dasbor pendamping** dan **ekspor data riset tersamarkan** untuk kegiatan pengabdian dan penelitian.

## Fitur

| Modul | Isi |
|---|---|
| Catat kas | Uang masuk/keluar dengan 8 kelompok yang memisahkan penjualan, modal/pinjaman, HPP, beban, bunga, aset/angsuran pokok, dan prive. Ekspor CSV. |
| Laporan | Laba rugi bulanan (basis kas), arus kas, saldo, margin, rasio prive terhadap laba, tren 6 bulan, dan peringatan otomatis (misalnya kas naik karena pinjaman, bukan laba). |
| HPP | Rincian biaya per produksi (bahan, kemasan, tenaga, overhead), HPP per unit, harga saran berdasarkan markup, margin terhadap harga jual, dan titik impas. |
| Quest | 6 modul berurutan beserta kuis, XP (dari modul **dan** kebiasaan mencatat), level, lencana, serta pre-test/post-test. Modul terbuka setelah pre-test selesai. |
| Pendamping | UMKM memasukkan kode pendamping dan memberi izin. Pendamping melihat ringkasan, bukan rincian transaksi, dan dapat menulis catatan pendampingan. Izin bisa dicabut kapan saja. |
| Privasi | Persetujuan data wajib, persetujuan riset terpisah dan opsional, unduh semua data (JSON), dan hapus akun beserta seluruh datanya. |
| Riset | Admin/staf mengunduh CSV berisi skor pre/post per dimensi, modul lulus, dan intensitas pencatatan, **hanya** untuk peserta yang menyetujui riset, dengan ID tersamarkan. |

## Menjalankan secara lokal

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py muat_data_awal --demo   # kategori, modul, asesmen, akun demo
python manage.py createsuperuser          # untuk /admin
python manage.py runserver
```

Akun demo (`--demo`, **jangan dipakai di produksi**): `umkm_demo` dan `pendamping_demo`, sandi `demo12345`.

Akun pendamping dibuat melalui `/admin` dengan peran *Pendamping*; kode 6 karakter dibuat otomatis.

Uji otomatis: `python manage.py test`

## Produksi

1. Salin `.env.example` dan isi nilainya. `DJANGO_DEBUG=false` mewajibkan `DJANGO_SECRET_KEY`.
2. Pasang `psycopg[binary]` dan `gunicorn`; isi `DB_*` untuk PostgreSQL.
3. `python manage.py migrate && python manage.py collectstatic && python manage.py muat_data_awal`
4. Jalankan dengan `gunicorn config.wsgi` di belakang proxy HTTPS. Berkas statis disajikan oleh web server (nginx) dari `staticfiles/`.
5. Jadwalkan **backup basis data harian**. Data keuangan pengguna tidak boleh hilang.

Lihat `docs/CATATAN-PENGEMBANGAN.md` untuk batasan, risiko, dan rencana lanjutan.

## Struktur

```
config/        pengaturan & URL
accounts/      pengguna (UMKM/pendamping), profil usaha, persetujuan, privasi
pembukuan/     kategori, transaksi, laporan.py (logika laba rugi & arus kas)
hpp/           produk & komponen biaya
quest/         modul, soal, percobaan; progres.py (XP, level, lencana, buka-kunci)
pendampingan/  dasbor & catatan pendamping
core/          beranda, ekspor riset, data_awal.py (konten), perintah muat_data_awal
```
