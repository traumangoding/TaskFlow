"""Pencicilan, persamaan (7) dan aturan B1-B3."""
import math

from scheduler.models import BLOK_MAKS


def cicil(durasi_menit: int) -> list[int]:
    """Pecah durasi menjadi sesi. d <= 90: satu sesi. d > 90: n = ceil(d/90) sesi,
    panjang L = 5*ceil(d/(5n)), sesi terakhir = sisa. Setiap sesi <= 90 menit.

    >>> cicil(200)
    [70, 70, 60]
    """
    if durasi_menit <= 0:
        raise ValueError("durasi harus > 0")
    if durasi_menit <= BLOK_MAKS:
        return [durasi_menit]
    n = math.ceil(durasi_menit / BLOK_MAKS)
    panjang = 5 * math.ceil(durasi_menit / (5 * n))
    return [panjang] * (n - 1) + [durasi_menit - panjang * (n - 1)]
