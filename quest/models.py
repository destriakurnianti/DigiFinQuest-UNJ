from django.conf import settings
from django.db import models


class Modul(models.Model):
    class Tipe(models.TextChoices):
        MATERI = "MATERI", "Modul materi"
        ASESMEN = "ASESMEN", "Asesmen literasi (pre-test/post-test)"

    judul = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    tipe = models.CharField(max_length=8, choices=Tipe.choices, default=Tipe.MATERI)
    urutan = models.PositiveIntegerField(default=0)
    ringkasan = models.CharField(max_length=250, blank=True)
    materi = models.TextField(blank=True, help_text="Paragraf dipisah baris kosong.")
    xp = models.PositiveIntegerField("XP jika lulus", default=100)
    nilai_lulus = models.PositiveIntegerField(default=70)
    aktif = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Modul"
        ordering = ["tipe", "urutan"]

    def __str__(self):
        return self.judul


class Soal(models.Model):
    modul = models.ForeignKey(Modul, on_delete=models.CASCADE, related_name="soal")
    urutan = models.PositiveIntegerField(default=0)
    teks = models.TextField()
    penjelasan = models.TextField(blank=True, help_text="Ditampilkan setelah menjawab (modul materi saja).")
    # Dimensi literasi untuk analisis riset (mis. pengetahuan, perilaku, sikap).
    dimensi = models.CharField(max_length=40, blank=True)

    class Meta:
        verbose_name_plural = "Soal"
        ordering = ["urutan", "id"]

    def __str__(self):
        return self.teks[:60]


class Pilihan(models.Model):
    soal = models.ForeignKey(Soal, on_delete=models.CASCADE, related_name="pilihan")
    teks = models.CharField(max_length=250)
    benar = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "Pilihan"

    def __str__(self):
        return self.teks


class Percobaan(models.Model):
    class Jenis(models.TextChoices):
        LATIHAN = "LATIHAN", "Latihan modul"
        PRE = "PRE", "Pre-test"
        POST = "POST", "Post-test"

    pengguna = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="percobaan")
    modul = models.ForeignKey(Modul, on_delete=models.CASCADE, related_name="percobaan")
    jenis = models.CharField(max_length=8, choices=Jenis.choices, default=Jenis.LATIHAN)
    benar = models.PositiveIntegerField(default=0)
    total = models.PositiveIntegerField(default=0)
    selesai = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Percobaan"
        ordering = ["-selesai"]

    @property
    def skor(self):
        return round(self.benar / self.total * 100) if self.total else 0

    @property
    def lulus(self):
        return self.skor >= self.modul.nilai_lulus


class Jawaban(models.Model):
    percobaan = models.ForeignKey(Percobaan, on_delete=models.CASCADE, related_name="jawaban")
    soal = models.ForeignKey(Soal, on_delete=models.CASCADE)
    pilihan = models.ForeignKey(Pilihan, on_delete=models.CASCADE)

    class Meta:
        verbose_name_plural = "Jawaban"
        unique_together = [("percobaan", "soal")]
