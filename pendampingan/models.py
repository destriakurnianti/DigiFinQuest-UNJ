from django.conf import settings
from django.db import models
from django.utils import timezone

from accounts.models import Usaha


class CatatanPendampingan(models.Model):
    usaha = models.ForeignKey(Usaha, on_delete=models.CASCADE, related_name="catatan_pendampingan")
    pendamping = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    tanggal = models.DateField(default=timezone.localdate)
    temuan = models.TextField("Temuan / masalah")
    saran = models.TextField("Saran / tindak lanjut", blank=True)
    dibuat = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Catatan pendampingan"
        ordering = ["-tanggal", "-id"]

    def __str__(self):
        return f"{self.usaha} — {self.tanggal}"
