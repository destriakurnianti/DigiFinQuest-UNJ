"""
Mekanika gamifikasi.

XP diberikan untuk (1) lulus modul materi dan (2) perilaku mencatat transaksi.
Komponen kedua penting: tujuan platform adalah perubahan perilaku, bukan
sekadar skor kuis. Batas XP pencatatan mencegah pengguna "memanen" XP dengan
transaksi palsu, meskipun risiko itu tidak sepenuhnya hilang.
"""

from dataclasses import dataclass

from django.db.models import Count

from .models import Modul, Percobaan

LEVEL = [
    (0, "Pemula"),
    (150, "Pencatat"),
    (400, "Pengelola"),
    (750, "Perencana"),
    (1200, "Juragan"),
    (1800, "Maestro Keuangan"),
]

XP_PER_HARI_MENCATAT = 5
BATAS_XP_PENCATATAN = 300
XP_PRETEST = 25
XP_POSTTEST = 100
SLUG_ASESMEN = "asesmen-literasi"


@dataclass
class StatusModul:
    modul: Modul
    status: str  # "lulus" | "terbuka" | "terkunci"
    skor_terbaik: int | None


def _percobaan(user, jenis=None):
    qs = Percobaan.objects.filter(pengguna=user).select_related("modul")
    if jenis:
        qs = qs.filter(jenis=jenis)
    return qs


def status_modul(user):
    terbaik = {}
    for p in _percobaan(user, Percobaan.Jenis.LATIHAN):
        terbaik[p.modul_id] = max(terbaik.get(p.modul_id, 0), p.skor)

    # Modul pertama baru terbuka setelah pre-test, agar skor awal tidak
    # tercemar materi (penting untuk desain pre-post).
    a = asesmen()
    pre_selesai = a is None or _percobaan(user, Percobaan.Jenis.PRE).exists()
    hasil, sebelumnya_lulus = [], pre_selesai
    for m in Modul.objects.filter(tipe=Modul.Tipe.MATERI, aktif=True):
        skor = terbaik.get(m.id)
        if skor is not None and skor >= m.nilai_lulus:
            status = "lulus"
        elif sebelumnya_lulus:
            status = "terbuka"
        else:
            status = "terkunci"
        hasil.append(StatusModul(m, status, skor))
        sebelumnya_lulus = status == "lulus"
    return hasil


def asesmen():
    return Modul.objects.filter(tipe=Modul.Tipe.ASESMEN, aktif=True, slug=SLUG_ASESMEN).first()


def status_asesmen(user, daftar_modul=None):
    daftar_modul = daftar_modul if daftar_modul is not None else status_modul(user)
    pre = _percobaan(user, Percobaan.Jenis.PRE).first()
    post = _percobaan(user, Percobaan.Jenis.POST).first()
    semua_lulus = bool(daftar_modul) and all(s.status == "lulus" for s in daftar_modul)
    return {
        "modul": asesmen(),
        "pre": pre,
        "post": post,
        "boleh_pre": pre is None,
        "boleh_post": pre is not None and post is None and semua_lulus,
    }


def hari_mencatat_total(user):
    usaha = getattr(user, "usaha", None)
    if usaha is None:
        return 0
    return usaha.transaksi.values("tanggal").distinct().count()


def hitung_xp(user, daftar_modul=None, st_asesmen=None):
    daftar_modul = daftar_modul if daftar_modul is not None else status_modul(user)
    st_asesmen = st_asesmen or status_asesmen(user, daftar_modul)
    xp_modul = sum(s.modul.xp for s in daftar_modul if s.status == "lulus")
    xp_catat = min(hari_mencatat_total(user) * XP_PER_HARI_MENCATAT, BATAS_XP_PENCATATAN)
    xp_asesmen = (XP_PRETEST if st_asesmen["pre"] else 0) + (XP_POSTTEST if st_asesmen["post"] else 0)
    return {"modul": xp_modul, "pencatatan": xp_catat, "asesmen": xp_asesmen, "total": xp_modul + xp_catat + xp_asesmen}


def level(xp):
    idx = max(i for i, (batas, _) in enumerate(LEVEL) if xp >= batas)
    nama = LEVEL[idx][1]
    berikut = LEVEL[idx + 1][0] if idx + 1 < len(LEVEL) else None
    awal = LEVEL[idx][0]
    persen = 100 if berikut is None else round((xp - awal) / (berikut - awal) * 100)
    return {"nomor": idx + 1, "nama": nama, "xp_berikut": berikut, "persen": persen}


def lencana(user, daftar_modul=None):
    daftar_modul = daftar_modul if daftar_modul is not None else status_modul(user)
    usaha = getattr(user, "usaha", None)
    hasil = []

    def tambah(kode, nama, syarat, dapat):
        hasil.append({"kode": kode, "nama": nama, "syarat": syarat, "dapat": dapat})

    n_trx = usaha.transaksi.count() if usaha else 0
    hari = hari_mencatat_total(user)
    n_produk = usaha.produk.annotate(k=Count("komponen")).filter(k__gt=0).count() if usaha else 0
    ada_prive = usaha.transaksi.filter(kategori__kelompok="PRIVE").exists() if usaha else False

    tambah("langkah-pertama", "Langkah Pertama", "Mencatat transaksi pertama", n_trx >= 1)
    tambah("pencatat-rajin", "Pencatat Rajin", "Mencatat pada 20 hari berbeda", hari >= 20)
    tambah("pisah-dompet", "Pisah Dompet", "Mencatat prive secara terpisah dari beban usaha", ada_prive)
    tambah("paham-hpp", "Paham HPP", "Menghitung HPP minimal satu produk", n_produk >= 1)
    tambah(
        "tamat-quest",
        "Tamat Quest",
        "Lulus semua modul materi",
        bool(daftar_modul) and all(s.status == "lulus" for s in daftar_modul),
    )
    return hasil


def ringkasan(user):
    daftar = status_modul(user)
    st = status_asesmen(user, daftar)
    xp = hitung_xp(user, daftar, st)
    return {
        "modul": daftar,
        "asesmen": st,
        "xp": xp,
        "level": level(xp["total"]),
        "lencana": lencana(user, daftar),
        "lulus": sum(1 for s in daftar if s.status == "lulus"),
    }
