# Catatan pengembangan: batasan, risiko, dan langkah lanjut

Dokumen ini mencatat keputusan desain beserta kelemahannya, supaya tidak tampil lebih matang daripada kondisi sebenarnya.

## 1. Batasan metodologis aplikasi

- **Laba rugi berbasis kas.** Pembelian bahan diakui saat dibayar, bukan saat produk terjual. Bila stok menumpuk atau habis pada bulan tertentu, laba bulanan bisa bias. Tidak ada pencatatan persediaan, piutang, utang dagang, ataupun penyusutan.
- **HPP per batch.** Komponen tenaga kerja dan overhead dibebankan per produksi, sedangkan biaya tetap hanya dipakai untuk titik impas per produk. Alokasi biaya tetap ke banyak produk belum didukung.
- **Peringatan otomatis bersifat heuristik.** Ambangnya ditetapkan penulis kode dan bukan standar baku.

## 2. Risiko untuk penggunaan penelitian

- **Instrumen asesmen belum divalidasi** (lihat `docs/KISI-KISI-ASESMEN.md`). Dua belas butir di `core/data_awal.py` adalah draf. Sebelum dipakai mengumpulkan data penelitian, butir perlu uji validitas isi oleh pakar, uji coba, analisis butir, dan uji reliabilitas, serta diselaraskan dengan kerangka literasi keuangan yang dirujuk dalam proposal.
- **Efek pengujian ulang.** Pre-test dan post-test memakai butir yang sama. Kunci jawaban asesmen tidak ditampilkan, tetapi peserta tetap bisa mengingat soalnya. Pertimbangkan dua bentuk paralel yang setara.
- **Tanpa kelompok pembanding,** peningkatan skor pre→post tidak bisa diatribusikan ke platform. Desain kuasi-eksperimen dengan kelompok kontrol (misalnya pelatihan konvensional) akan jauh lebih kuat untuk publikasi.
- **Data perilaku bisa bias.** XP pencatatan dapat mendorong transaksi fiktif. Batas XP mengurangi insentif tersebut, tetapi tidak menghilangkannya. Jumlah hari mencatat lebih tepat dibaca sebagai proksi keterlibatan, bukan akurasi pembukuan.
- **Pseudonimisasi bukan anonimisasi.** ID dibuat dengan hash + garam. Pada sampel kecil, kombinasi sektor, tahun mulai, dan jumlah tenaga kerja masih berpotensi mengidentifikasi responden. Kota dan nama usaha sudah dikeluarkan dari ekspor.
- **Persetujuan etik.** Bila hasilnya akan dipublikasikan, perlu persetujuan komite etik penelitian dan naskah *informed consent* yang lebih lengkap daripada kotak centang di aplikasi.

## 3. Risiko produk dan operasional

- **Kepatuhan UU PDP (UU No. 27/2022).** Fitur persetujuan, unduh data, dan hapus akun sudah ada, tetapi naskah kebijakan privasi masih draf. Perlu ditetapkan pengendali data (universitas/program), prosedur insiden kebocoran, dan masa retensi. *Butuh tinjauan hukum.*
- **Keberlanjutan.** Produk jangka panjang membutuhkan server, domain, backup, pembaruan keamanan Django (5.2 LTS didukung sampai April 2028), dan penanggung jawab teknis setelah masa hibah berakhir. Ini sering menjadi titik gagal platform hasil program kampus.
- **Adopsi.** Pelaku usaha mikro cenderung berhenti mencatat setelah pendampingan selesai. Retensi pengguna 30/60/90 hari perlu diukur, bukan hanya jumlah pendaftar.
- **Lupa kata sandi.** Reset kata sandi lewat email belum aktif karena SMTP belum dikonfigurasi. Untuk sementara, admin mereset melalui `/admin`. Banyak UMKM tidak memakai email secara aktif, sehingga reset lewat WhatsApp/OTP perlu dipertimbangkan.

## 4. Rencana lanjutan (usulan prioritas)

1. Validasi instrumen asesmen dan susun bentuk paralel pre/post.
2. Uji kegunaan (usability) dengan 5–8 pelaku UMKM sasaran sebelum peluncuran program.
3. Reset kata sandi, lalu PWA/mode luring untuk sinyal yang lemah.
4. Pencatatan piutang/utang sederhana (bon pelanggan), yang sangat umum di warung.
5. Ringkasan untuk pengajuan pembiayaan (misalnya cetak laporan 6 bulan).
6. Dasbor agregat program: retensi, rata-rata skor, dan sebaran sektor.
