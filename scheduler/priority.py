"""Urgensi dan skor prioritas, persamaan (8)-(9) dan aturan C1-C2."""
from datetime import date, timedelta

from scheduler.models import Tugas

BOBOT = (0.5, 0.3, 0.2)  # w1, w2, w3 (C3: tidak disetel pada skenario uji)


def sisa_hari(tenggat: date, mulai: date, h: int) -> int:
    """r = tanggal tenggat - tanggal hari ke-h, dibatasi minimal 0 (C1, C2)."""
    return max(0, (tenggat - (mulai + timedelta(days=h))).days)


def urgensi(r: int) -> float:
    """U = 1 - min(r, 7)/7 (8)."""
    return 1 - min(r, 7) / 7


def skor(t: Tugas, mulai: date, h: int, bobot: tuple[float, float, float] = BOBOT) -> float:
    """S = w1*U + w2*(I-1)/2 + w3*(B-1)/2 (9)."""
    w1, w2, w3 = bobot
    return (w1 * urgensi(sisa_hari(t.tenggat, mulai, h))
            + w2 * (t.kepentingan - 1) / 2
            + w3 * (t.manfaat - 1) / 2)
