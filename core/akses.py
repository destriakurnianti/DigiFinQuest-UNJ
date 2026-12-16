from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect


def usaha_required(view):
    """Hanya untuk pelaku UMKM yang sudah mengisi profil usaha; menyuntikkan `usaha`."""

    @login_required
    @wraps(view)
    def _w(request, *args, **kwargs):
        if request.user.is_pendamping:
            return redirect("pendampingan:daftar")
        usaha = getattr(request.user, "usaha", None)
        if usaha is None:
            messages.info(request, "Lengkapi profil usaha Anda terlebih dahulu.")
            return redirect("accounts:profil_usaha")
        return view(request, *args, usaha=usaha, **kwargs)

    return _w


def pendamping_required(view):
    @login_required
    @wraps(view)
    def _w(request, *args, **kwargs):
        if not request.user.is_pendamping:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return _w
