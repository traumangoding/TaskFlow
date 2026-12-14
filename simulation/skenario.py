"""Membaca dan memvalidasi berkas skenario (format: scenarios/README.md)."""
import glob
import json
import os
import re
from dataclasses import dataclass
from datetime import date, timedelta

from backend.graf import cari_siklus
from scheduler import Tugas

KATEGORI = {"BEL", "TUL", "PRA", "KOM", "ADM"}
MULAI = date(2027, 1, 4)  # tanggal acuan h = 0; tenggat skenario bersifat relatif sehingga tanggal ini tidak berpengaruh


@dataclass
class Skenario:
    id: str
    berkas: str
    kapasitas: int
    tugas: list[Tugas]           # kategori = kategori sebenarnya
    deskripsi: str = ""
    penyusun: str = ""


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip().lower())


def baca(path: str) -> Skenario:
    d = json.load(open(path, encoding="utf-8"))
    tugas = [Tugas(id=t["id"], nama=t["nama"], kategori=t["kategori"], tenggat=MULAI + timedelta(days=t["tenggat_hari"]),
                   kepentingan=t["kepentingan"], manfaat=t["manfaat"], durasi_menit=t["durasi_menit"],
                   prasyarat=frozenset(t.get("prasyarat", [])))
             for t in d["tugas"]]
    return Skenario(d["id"], path, d.get("kapasitas_harian_menit", 240), tugas, d.get("deskripsi", ""), d.get("penyusun", ""))


def validasi(sk: Skenario, kalimat_data: set[str] | None = None) -> tuple[list[str], list[str]]:
    """Kembalikan (galat, peringatan). Galat menghentikan simulasi."""
    galat, peringatan = [], []
    ids = [t.id for t in sk.tugas]
    if len(ids) != len(set(ids)):
        galat.append("id tugas ganda")
    if not 90 <= sk.kapasitas <= 1440:
        galat.append(f"kapasitas {sk.kapasitas} di luar 90-1440 (A3)")
    if not 5 <= len(sk.tugas) <= 10:
        peringatan.append(f"{len(sk.tugas)} tugas (rencana: 5-10)")
    for t in sk.tugas:
        if t.kategori not in KATEGORI:
            galat.append(f"tugas {t.id}: kategori '{t.kategori}' tidak valid")
        if not (1 <= t.kepentingan <= 3 and 1 <= t.manfaat <= 3):
            galat.append(f"tugas {t.id}: kepentingan/manfaat harus 1-3")
        if t.durasi_menit <= 0:
            galat.append(f"tugas {t.id}: durasi harus > 0")
        if t.tenggat < MULAI:
            galat.append(f"tugas {t.id}: tenggat_hari harus >= 0")
        hilang = t.prasyarat - set(ids)
        if hilang or t.id in t.prasyarat:
            galat.append(f"tugas {t.id}: prasyarat tidak valid {sorted(hilang | ({t.id} & t.prasyarat))}")
        if kalimat_data and _norm(t.nama) in kalimat_data:
            peringatan.append(f"tugas {t.id}: '{t.nama}' sama persis dengan kalimat di dataset (kebocoran)")
    siklus = cari_siklus({t.id: set(t.prasyarat) for t in sk.tugas})
    if siklus:
        galat.append(f"prasyarat membentuk siklus: {siklus}")
    return galat, peringatan


def kalimat_dataset() -> set[str]:
    import pandas as pd
    hasil = set()
    for f in ("data/processed/train.csv", "data/processed/test.csv"):
        if os.path.exists(f):
            hasil |= {_norm(k) for k in pd.read_csv(f, encoding="utf-8-sig")["kalimat"]}
    return hasil


def semua(folder: str = "scenarios") -> list[Skenario]:
    return [baca(p) for p in sorted(glob.glob(os.path.join(folder, "*.json")))]
