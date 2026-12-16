from django import template

register = template.Library()


@register.filter
def rupiah(nilai):
    """12500 -> 'Rp12.500'; -3000 -> '-Rp3.000'."""
    if nilai is None or nilai == "":
        return "—"
    try:
        n = int(nilai)
    except (TypeError, ValueError):
        return nilai
    tanda = "-" if n < 0 else ""
    return f"{tanda}Rp{abs(n):,}".replace(",", ".")


@register.filter
def persen_dari(nilai, maks):
    """Lebar batang grafik (0-100) relatif terhadap nilai maksimum."""
    try:
        maks = int(maks)
        return 0 if maks <= 0 else max(0, min(100, round(abs(int(nilai)) / maks * 100)))
    except (TypeError, ValueError):
        return 0
