"""
Konten awal: kategori bawaan dan quest literasi.

PENTING untuk penggunaan riset: butir asesmen di bawah adalah DRAF yang ditulis
untuk keperluan pengembangan. Sebelum dipakai sebagai instrumen penelitian,
butir perlu divalidasi (uji validitas isi oleh pakar, uji coba, analisis butir
dan reliabilitas) dan sebaiknya diselaraskan dengan kerangka literasi keuangan
yang dirujuk dalam proposal penelitian.
"""

KATEGORI = [
    ("Penjualan tunai", "PENJUALAN"),
    ("Penjualan online / marketplace", "PENJUALAN"),
    ("Pelunasan piutang pelanggan", "PENJUALAN"),
    ("Pendapatan lain-lain", "PENDAPATAN_LAIN"),
    ("Setoran modal pemilik", "MODAL_PINJAMAN"),
    ("Terima pinjaman", "MODAL_PINJAMAN"),
    ("Bahan baku", "HPP"),
    ("Barang dagangan", "HPP"),
    ("Kemasan", "HPP"),
    ("Gaji / upah", "BEBAN_OPERASIONAL"),
    ("Sewa tempat", "BEBAN_OPERASIONAL"),
    ("Listrik, air, gas", "BEBAN_OPERASIONAL"),
    ("Transportasi & ongkir", "BEBAN_OPERASIONAL"),
    ("Pulsa & internet", "BEBAN_OPERASIONAL"),
    ("Promosi & iklan", "BEBAN_OPERASIONAL"),
    ("Biaya admin marketplace / bank", "BEBAN_OPERASIONAL"),
    ("Perawatan & perbaikan", "BEBAN_OPERASIONAL"),
    ("Bunga pinjaman", "BEBAN_BUNGA"),
    ("Angsuran pokok pinjaman", "ASET_ANGSURAN"),
    ("Pembelian peralatan", "ASET_ANGSURAN"),
    ("Ambil untuk kebutuhan pribadi (prive)", "PRIVE"),
]

# Format soal: (teks, [(pilihan, benar), ...], penjelasan, dimensi)
MODUL = [
    {
        "slug": "pisahkan-dompet",
        "judul": "Pisahkan dompet usaha dan dompet pribadi",
        "ringkasan": "Langkah pertama agar Anda tahu usaha benar-benar untung atau tidak.",
        "xp": 100,
        "materi": """Banyak usaha kecil tampak ramai pembeli, tetapi pemiliknya tidak tahu apakah usahanya untung. Penyebab paling umum: uang usaha dan uang rumah tangga bercampur dalam satu dompet atau satu rekening.

Jika bercampur, belanja dapur bisa terbayar dari uang hasil jualan, dan bahan baku bisa terbeli dari uang belanja keluarga. Akibatnya laba tidak bisa dihitung, dan modal usaha pelan-pelan habis tanpa disadari.

Cara memisahkan: (1) sediakan tempat uang atau rekening khusus usaha; (2) tetapkan gaji untuk diri sendiri dalam jumlah tetap; (3) setiap kali mengambil uang usaha untuk kebutuhan pribadi, catat sebagai PRIVE, bukan sebagai beban usaha.

Prive mengurangi kas usaha tetapi tidak mengurangi laba, karena bukan biaya untuk menjalankan usaha. Jika prive lebih besar dari laba, modal usaha sedang tergerus.""",
        "soal": [
            ("Bu Sari mengambil Rp200.000 dari kas warung untuk membayar SPP anak. Di DigiFinQuest, transaksi ini dicatat sebagai…",
             [("Beban operasional", False), ("Prive (ambil untuk keperluan pribadi)", True), ("Bahan baku", False), ("Tidak perlu dicatat", False)],
             "Pengeluaran untuk keperluan keluarga adalah prive. Ia mengurangi kas usaha, tetapi bukan biaya usaha.", "pencatatan"),
            ("Apa akibat utama bila uang usaha dan uang pribadi dicampur?",
             [("Pajak menjadi lebih kecil", False), ("Laba usaha tidak dapat diketahui dengan pasti", True), ("Penjualan otomatis turun", False), ("Tidak ada akibatnya untuk usaha kecil", False)],
             "Tanpa pemisahan, Anda tidak bisa membedakan uang hasil usaha dari uang keluarga, sehingga laba tidak terukur.", "pencatatan"),
            ("Cara yang dianjurkan agar pemilik tetap bisa memenuhi kebutuhan pribadi tanpa merusak keuangan usaha adalah…",
             [("Mengambil uang kas kapan saja diperlukan", False), ("Menetapkan gaji pemilik dalam jumlah tetap", True), ("Tidak mengambil uang sama sekali", False), ("Meminjam dari rentenir", False)],
             "Gaji tetap membuat pengeluaran pribadi terencana dan bisa dimasukkan dalam perhitungan biaya.", "perencanaan"),
            ("Laba usaha bulan ini Rp3 juta, sedangkan prive Rp4 juta. Apa artinya?",
             [("Usaha sangat sehat", False), ("Modal usaha berkurang Rp1 juta", True), ("Laba naik menjadi Rp7 juta", False), ("Tidak ada pengaruhnya", False)],
             "Prive di atas laba berarti sebagian modal ikut terambil. Jika terus terjadi, usaha akan kehabisan modal.", "laporan"),
        ],
    },
    {
        "slug": "catat-kas",
        "judul": "Mencatat kas harian",
        "ringkasan": "Uang masuk belum tentu laba. Kenali jenis transaksi Anda.",
        "xp": 100,
        "materi": """Pencatatan yang baik dilakukan setiap hari ada transaksi, bukan dikumpulkan di akhir bulan. Catatan yang ditunda cenderung lupa dan tidak akurat.

Tidak semua uang masuk adalah pendapatan. Uang pinjaman dan setoran modal menambah kas, tetapi bukan hasil penjualan dan bukan laba. Pinjaman harus dikembalikan.

Tidak semua uang keluar adalah biaya. Pembelian peralatan (misalnya kompor atau mesin jahit) dipakai bertahun-tahun, sehingga tidak dihitung habis sebagai biaya bulan itu. Angsuran pokok pinjaman juga bukan biaya; yang menjadi biaya hanyalah bunganya.

Simpan bukti transaksi seperti nota, struk, atau tangkapan layar transfer. Bukti ini berguna saat mengecek ulang dan saat mengajukan pembiayaan.""",
        "soal": [
            ("Pak Budi menerima pinjaman Rp10 juta dari bank. Bagaimana pengaruhnya terhadap laba bulan ini?",
             [("Laba naik Rp10 juta", False), ("Tidak memengaruhi laba, hanya menambah kas", True), ("Laba turun Rp10 juta", False), ("Laba naik sebesar bunga", False)],
             "Pinjaman menambah kas tetapi bukan pendapatan. Yang nantinya memengaruhi laba adalah bunganya.", "pencatatan"),
            ("Kapan sebaiknya transaksi dicatat?",
             [("Sebulan sekali", False), ("Saat akan mengajukan pinjaman", False), ("Setiap hari ada transaksi", True), ("Hanya untuk transaksi besar", False)],
             "Pencatatan harian mengurangi risiko lupa dan membuat laporan lebih akurat.", "pencatatan"),
            ("Angsuran pinjaman bulan ini Rp1.100.000, terdiri dari pokok Rp1.000.000 dan bunga Rp100.000. Berapa yang menjadi beban (biaya) dalam laba rugi?",
             [("Rp1.100.000", False), ("Rp1.000.000", False), ("Rp100.000", True), ("Rp0", False)],
             "Pokok pinjaman adalah pengembalian utang, bukan biaya. Hanya bunga yang menjadi beban.", "laporan"),
            ("Kas warung bertambah Rp2 juta bulan ini. Apakah pasti usaha untung Rp2 juta?",
             [("Ya, pasti", False), ("Belum tentu; bisa saja kenaikan kas berasal dari pinjaman atau modal", True), ("Ya, jika tidak ada prive", False), ("Tidak, kas selalu lebih kecil dari laba", False)],
             "Kas dan laba adalah dua hal berbeda. Lihat laporan laba rugi untuk mengetahui untung.", "laporan"),
        ],
    },
    {
        "slug": "hpp-harga-jual",
        "judul": "HPP dan harga jual",
        "ringkasan": "Hitung biaya per produk agar harga tidak asal ikut tetangga.",
        "xp": 120,
        "materi": """Harga Pokok Produksi (HPP) adalah total biaya untuk membuat satu unit produk. Rumus sederhananya: total biaya sekali produksi dibagi jumlah hasil.

Komponen yang sering terlupa: kemasan, gas atau listrik untuk produksi, ongkos kirim bahan, dan upah, termasuk upah pemilik sendiri. Bila upah sendiri tidak dihitung, harga tampak menguntungkan padahal Anda bekerja tanpa dibayar.

Harga jual minimal harus di atas HPP. Salah satu cara menetapkan harga adalah markup: HPP ditambah persentase tertentu. Hati-hati, markup berbeda dengan margin. Markup 40% di atas HPP Rp10.000 menghasilkan harga Rp14.000, tetapi margin terhadap harga jual hanya sekitar 28,6% (Rp4.000 ÷ Rp14.000).

Selain menghitung biaya, pertimbangkan harga pesaing dan kesediaan pelanggan membayar. Jika HPP Anda lebih tinggi daripada harga pasar, cari cara menekan biaya, bukan menjual rugi.""",
        "soal": [
            ("Satu adonan keripik membutuhkan biaya total Rp240.000 dan menghasilkan 60 bungkus. Berapa HPP per bungkus?",
             [("Rp2.400", False), ("Rp4.000", True), ("Rp6.000", False), ("Rp24.000", False)],
             "HPP = Rp240.000 ÷ 60 = Rp4.000 per bungkus.", "hpp_harga"),
            ("HPP Rp10.000 dan dijual dengan markup 50%. Berapa harga jualnya?",
             [("Rp10.500", False), ("Rp15.000", True), ("Rp20.000", False), ("Rp5.000", False)],
             "Harga = Rp10.000 × (1 + 50%) = Rp15.000.", "hpp_harga"),
            ("Pada harga Rp15.000 dengan HPP Rp10.000, berapa margin terhadap harga jual?",
             [("50%", False), ("33,3%", True), ("15%", False), ("66,7%", False)],
             "Margin = (Rp15.000 − Rp10.000) ÷ Rp15.000 ≈ 33,3%. Markup 50% tidak sama dengan margin 50%.", "hpp_harga"),
            ("Biaya mana yang paling sering terlupa saat UMKM menghitung HPP?",
             [("Bahan baku utama", False), ("Upah pemilik dan gas/listrik produksi", True), ("Harga jual", False), ("Jumlah pelanggan", False)],
             "Bahan utama biasanya dihitung, tetapi upah sendiri, energi, dan kemasan sering terlewat.", "hpp_harga"),
            ("Jika HPP lebih tinggi dari harga jual, apa yang terjadi saat penjualan meningkat?",
             [("Rugi makin kecil", False), ("Rugi makin besar", True), ("Otomatis untung karena volume", False), ("Tidak berpengaruh", False)],
             "Setiap unit terjual menambah rugi. Volume tidak menolong bila margin per unit negatif.", "hpp_harga"),
        ],
    },
    {
        "slug": "laba-rugi-arus-kas",
        "judul": "Membaca laba rugi dan arus kas",
        "ringkasan": "Untung di atas kertas, tapi kas kosong? Ini sebabnya.",
        "xp": 120,
        "materi": """Laporan laba rugi menjawab pertanyaan: apakah usaha menghasilkan keuntungan? Urutannya: penjualan dikurangi HPP menghasilkan laba kotor; laba kotor dikurangi beban operasional (sewa, gaji, listrik, promosi) menghasilkan laba operasional; lalu ditambah pendapatan lain dan dikurangi bunga menghasilkan laba bersih.

Laporan arus kas menjawab pertanyaan lain: dari mana uang datang dan ke mana uang pergi? Usaha bisa untung tetapi kekurangan kas, misalnya karena banyak pelanggan belum membayar (piutang), stok bahan menumpuk, atau prive terlalu besar.

Sebaliknya, kas bisa bertambah padahal usaha merugi, misalnya karena baru menerima pinjaman.

Bandingkan laporan beberapa bulan. Satu bulan saja bisa menyesatkan, misalnya bila Anda membeli bahan dalam jumlah besar untuk persediaan bulan berikutnya.""",
        "soal": [
            ("Penjualan Rp20 juta, HPP Rp12 juta, beban operasional Rp5 juta, bunga Rp500 ribu. Berapa laba bersih?",
             [("Rp8 juta", False), ("Rp3 juta", False), ("Rp2,5 juta", True), ("Rp20 juta", False)],
             "20 − 12 = 8 (laba kotor); 8 − 5 = 3 (laba operasional); 3 − 0,5 = 2,5 juta.", "laporan"),
            ("Usaha catering mencatat laba tinggi, tetapi kas hampir habis. Penyebab yang paling mungkin adalah…",
             [("Banyak pesanan belum dibayar pelanggan (piutang)", True), ("Harga jual terlalu tinggi", False), ("Terlalu sering mencatat", False), ("HPP terlalu kecil", False)],
             "Penjualan yang belum dibayar tetap dicatat sebagai pendapatan dalam akuntansi akrual, tetapi kasnya belum masuk.", "laporan"),
            ("Mengapa sebaiknya membandingkan laporan beberapa bulan, bukan satu bulan saja?",
             [("Agar laporan lebih panjang", False), ("Karena satu bulan bisa terdistorsi oleh pembelian stok besar atau musim", True), ("Karena aturan pajak mewajibkan", False), ("Tidak perlu dibandingkan", False)],
             "Pola beberapa bulan lebih menggambarkan kinerja sebenarnya daripada satu bulan.", "laporan"),
            ("Laba kotor diperoleh dari…",
             [("Penjualan dikurangi semua pengeluaran", False), ("Penjualan dikurangi HPP", True), ("Kas masuk dikurangi kas keluar", False), ("Laba bersih ditambah prive", False)],
             "Laba kotor = penjualan − HPP, sebelum beban operasional.", "laporan"),
        ],
    },
    {
        "slug": "pembiayaan-utang",
        "judul": "Pembiayaan dan utang yang sehat",
        "ringkasan": "Kapan meminjam, berapa kemampuan bayar, dan cara menghindari jebakan.",
        "xp": 120,
        "materi": """Pinjaman bisa membantu usaha tumbuh bila dipakai untuk kegiatan produktif yang menghasilkan arus kas, misalnya menambah alat produksi atau modal kerja untuk pesanan yang sudah pasti. Pinjaman untuk konsumsi pribadi atas nama usaha justru membebani.

Sebelum meminjam, hitung kemampuan bayar: angsuran bulanan sebaiknya jauh di bawah laba bersih rata-rata, dengan memperhitungkan bulan-bulan sepi.

Perhatikan cara bunga dihitung. Pada bunga flat, bunga dihitung dari pokok awal sepanjang masa pinjaman, walaupun pokok sudah berkurang. Pada bunga efektif (menurun), bunga dihitung dari sisa pokok. Dengan angka persen yang sama, bunga flat lebih mahal.

Waspadai pinjaman online ilegal: tanpa izin, meminta akses kontak di ponsel, biaya tersembunyi, dan penagihan yang mengancam. Pastikan pemberi pinjaman terdaftar dan berizin di Otoritas Jasa Keuangan (OJK) melalui kanal resmi OJK.

Catat penerimaan pinjaman sebagai “Terima pinjaman”, pembayaran pokok sebagai “Angsuran pokok pinjaman”, dan bunganya sebagai “Bunga pinjaman”.""",
        "soal": [
            ("Penggunaan pinjaman mana yang paling tepat untuk usaha?",
             [("Membeli ponsel baru untuk pribadi", False), ("Membeli oven tambahan untuk memenuhi pesanan yang sudah pasti", True), ("Membayar pinjaman lain yang menunggak", False), ("Biaya hajatan keluarga", False)],
             "Pinjaman produktif menghasilkan arus kas untuk membayar angsurannya.", "pembiayaan"),
            ("Dengan angka persentase yang sama per bulan, mana yang lebih mahal?",
             [("Bunga efektif/menurun", False), ("Bunga flat", True), ("Keduanya selalu sama", False), ("Tergantung warna brosur", False)],
             "Bunga flat dihitung dari pokok awal sepanjang masa pinjaman, sehingga total bunganya lebih besar.", "pembiayaan"),
            ("Laba bersih rata-rata Rp3 juta/bulan, tetapi pada bulan sepi hanya Rp1 juta. Angsuran mana yang paling aman?",
             [("Rp2,8 juta", False), ("Rp2 juta", False), ("Rp700 ribu", True), ("Rp3 juta", False)],
             "Angsuran harus tetap terbayar pada bulan sepi, bukan hanya pada bulan ramai.", "pembiayaan"),
            ("Tanda pinjaman online ilegal adalah…",
             [("Terdaftar dan berizin OJK", False), ("Meminta akses ke seluruh kontak di ponsel", True), ("Menjelaskan total biaya di awal", False), ("Memiliki layanan pengaduan resmi", False)],
             "Akses kontak sering dipakai untuk penagihan yang mempermalukan, ciri umum pinjol ilegal.", "pembiayaan"),
        ],
    },
    {
        "slug": "dana-cadangan-rencana",
        "judul": "Dana cadangan dan rencana keuangan",
        "ringkasan": "Siapkan bantalan untuk bulan sepi dan rencanakan pertumbuhan.",
        "xp": 140,
        "materi": """Pendapatan UMKM sering naik-turun: ramai saat musim tertentu, sepi di bulan lain. Dana cadangan usaha menjaga agar biaya tetap (sewa, gaji, angsuran) tetap terbayar saat sepi.

Patokan sederhana: sisihkan sebagian laba setiap bulan sampai cadangan cukup untuk beberapa bulan biaya tetap. Berapa bulan yang ideal bergantung pada seberapa fluktuatif usaha Anda.

Buat anggaran sederhana setiap awal bulan: perkiraan penjualan, belanja bahan, biaya tetap, gaji pemilik, angsuran, dan target tabungan. Di akhir bulan, bandingkan rencana dengan catatan sebenarnya di DigiFinQuest.

Tetapkan tujuan yang terukur, misalnya “menambah satu etalase dalam 6 bulan dengan menabung Rp500 ribu per bulan”. Tujuan yang terukur lebih mudah dipantau daripada tujuan umum seperti “ingin usaha besar”.""",
        "soal": [
            ("Fungsi utama dana cadangan usaha adalah…",
             [("Membeli barang mewah", False), ("Menutup biaya tetap saat penjualan sepi atau ada kejadian tak terduga", True), ("Membayar prive tambahan", False), ("Menaikkan laba di laporan", False)],
             "Cadangan menjaga kelangsungan usaha saat arus kas melemah.", "perencanaan"),
            ("Manakah tujuan keuangan yang paling terukur?",
             [("Ingin usaha maju", False), ("Menabung Rp500 ribu per bulan selama 6 bulan untuk membeli etalase", True), ("Ingin lebih banyak pelanggan", False), ("Ingin kaya", False)],
             "Tujuan terukur menyebut jumlah, waktu, dan kegunaan.", "perencanaan"),
            ("Anggaran bulanan paling berguna bila…",
             [("Dibuat lalu disimpan", False), ("Dibandingkan dengan catatan sebenarnya di akhir bulan", True), ("Hanya berisi target penjualan", False), ("Dibuat setahun sekali", False)],
             "Membandingkan rencana dengan realisasi menunjukkan pos yang perlu diperbaiki.", "perencanaan"),
            ("Biaya tetap bulanan Rp4 juta. Jika ingin cadangan untuk 3 bulan, berapa targetnya?",
             [("Rp4 juta", False), ("Rp7 juta", False), ("Rp12 juta", True), ("Rp1,3 juta", False)],
             "3 × Rp4 juta = Rp12 juta.", "perencanaan"),
        ],
    },
]

ASESMEN = {
    "slug": "asesmen-literasi",
    "judul": "Asesmen literasi keuangan UMKM",
    "ringkasan": "Tes awal dan tes akhir untuk mengukur kemajuan.",
    "xp": 0,
    "soal": [
        ("Uang usaha dipakai membeli beras untuk keluarga. Ini termasuk…",
         [("Beban operasional", False), ("Prive", True), ("HPP", False), ("Investasi", False)], "pencatatan"),
        ("Setoran modal dari tabungan pribadi ke usaha akan…",
         [("Menambah laba", False), ("Menambah kas, tidak menambah laba", True), ("Mengurangi laba", False), ("Tidak memengaruhi kas", False)], "pencatatan"),
        ("Pencatatan transaksi yang paling baik dilakukan…",
         [("Setiap ada transaksi, minimal setiap hari", True), ("Setiap akhir bulan", False), ("Ketika ingat", False), ("Setiap akhir tahun", False)], "pencatatan"),
        ("Biaya sekali produksi Rp300.000 menghasilkan 50 unit. HPP per unit adalah…",
         [("Rp3.000", False), ("Rp6.000", True), ("Rp15.000", False), ("Rp60.000", False)], "hpp_harga"),
        ("Harga jual Rp20.000 dan HPP Rp15.000. Margin terhadap harga jual adalah…",
         [("25%", True), ("33%", False), ("5%", False), ("75%", False)], "hpp_harga"),
        ("Menurunkan harga di bawah HPP untuk menarik pembeli dalam jangka panjang akan…",
         [("Meningkatkan laba karena volume naik", False), ("Menimbulkan kerugian yang makin besar seiring penjualan", True), ("Tidak berpengaruh", False), ("Menurunkan HPP", False)], "hpp_harga"),
        ("Penjualan Rp10 juta, HPP Rp6 juta, beban operasional Rp3 juta. Laba operasional adalah…",
         [("Rp4 juta", False), ("Rp1 juta", True), ("Rp7 juta", False), ("Rp10 juta", False)], "laporan"),
        ("Usaha untung tetapi kas menipis. Penjelasan yang paling mungkin adalah…",
         [("Laporan pasti salah", False), ("Ada piutang, stok menumpuk, atau prive besar", True), ("Harga jual terlalu tinggi", False), ("Pajak terlalu besar", False)], "laporan"),
        ("Dengan persentase yang sama, total bunga pinjaman lebih besar pada…",
         [("Bunga flat", True), ("Bunga efektif/menurun", False), ("Keduanya sama", False), ("Tidak dapat dibandingkan", False)], "pembiayaan"),
        ("Sebelum mengambil pinjaman, hal paling penting untuk dihitung adalah…",
         [("Kemampuan membayar angsuran pada bulan sepi", True), ("Besarnya plafon maksimal", False), ("Cepatnya pencairan", False), ("Hadiah dari pemberi pinjaman", False)], "pembiayaan"),
        ("Cara memastikan pinjaman online legal adalah…",
         [("Melihat jumlah iklannya", False), ("Memastikan terdaftar dan berizin OJK melalui kanal resmi OJK", True), ("Bertanya ke penagih", False), ("Melihat tampilan aplikasinya", False)], "pembiayaan"),
        ("Tujuan keuangan yang baik sebaiknya…",
         [("Umum agar fleksibel", False), ("Terukur: jumlah, waktu, dan kegunaan jelas", True), ("Disimpan dalam ingatan saja", False), ("Ditetapkan oleh pesaing", False)], "perencanaan"),
    ],
}
