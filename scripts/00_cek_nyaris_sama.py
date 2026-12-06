"""Cari pasangan kalimat yang nyaris sama (risiko kebocoran train -> test).

Pasangan dengan kemiripan Jaccard kata >= 0.8 dicatat; kalimat KEDUA tiap pasangan
masuk ke data/interim/hapus_nyaris_sama.csv dan nanti dibuang oleh
scripts/03_buat_tasks_labeled.py. Lembar pelabel tidak diubah, jadi aman
dijalankan walau lembar sudah dibagikan.

Pemakaian (dari akar repositori): python scripts/00_cek_nyaris_sama.py
"""
import csv
import itertools
import re

AMBANG = 0.8
SRC = "data/interim/tasks_unlabeled.csv"
OUT = "data/interim/hapus_nyaris_sama.csv"


def token(s):
    return set(re.sub(r"[^a-z0-9 ]", " ", s.lower()).split())


rows = list(csv.DictReader(open(SRC, encoding="utf-8-sig")))
data = [(r["id"], r["kalimat"], token(r["kalimat"])) for r in rows]

pasangan = []
for a, b in itertools.combinations(data, 2):
    gab = a[2] | b[2]
    if gab and len(a[2] & b[2]) / len(gab) >= AMBANG:
        pasangan.append((a, b, len(a[2] & b[2]) / len(gab)))

with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["id_dibuang", "kalimat_dibuang", "id_dipertahankan", "kalimat_dipertahankan", "jaccard"])
    for a, b, j in pasangan:
        w.writerow([b[0], b[1], a[0], a[1], round(j, 3)])

print(f"{len(rows)} kalimat diperiksa, {len(pasangan)} pasangan nyaris sama -> {OUT}")
for a, b, j in pasangan:
    print(f"  buang {b[0]} '{b[1]}'  ~  simpan {a[0]} '{a[1]}'  ({j:.2f})")
