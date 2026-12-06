"""Gabungkan dua lembar pelabel + hasil diskusi menjadi data/processed/tasks_labeled.csv.

Syarat:
  1. Kedua lembar terisi lengkap.
  2. python scripts/02_hitung_kappa.py ... (tanpa angka 50) sudah dijalankan.
  3. Kolom label_final di data/interim/kalimat_berbeda.csv sudah diisi semua hasil diskusi.

Kalimat yang disepakati kedua pelabel memakai label bersama; kalimat berbeda memakai
label_final hasil diskusi. Kalimat di data/interim/hapus_nyaris_sama.csv dibuang.
Lalu dicek kriteria Gerbang 1. Pemakaian: python scripts/03_buat_tasks_labeled.py
"""
import os
import sys

import pandas as pd

LABEL = ["BEL", "TUL", "PRA", "KOM", "ADM"]


def baca(path):
    return pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)


a = baca("data/interim/lembar_pelabel1.csv")
b = baca("data/interim/lembar_pelabel2.csv")
m = a.merge(b, on="id", suffixes=("_1", "_2"))
for c in ("label_1", "label_2"):
    m[c] = m[c].str.strip().str.upper()

kosong = m[(m.label_1 == "") | (m.label_2 == "")]
if len(kosong):
    sys.exit(f"{len(kosong)} baris belum dilabeli lengkap, mis. {', '.join(kosong.id.head(5))}")

beda = baca("data/interim/kalimat_berbeda.csv")
beda["label_final"] = beda["label_final"].str.strip().str.upper()
belum = beda[~beda.label_final.isin(LABEL)]
if len(belum):
    sys.exit(f"{len(belum)} kalimat berbeda belum punya label_final valid, mis. {', '.join(belum.id.head(5))}")

id_beda_sekarang = set(m.loc[m.label_1 != m.label_2, "id"])
if id_beda_sekarang != set(beda.id):
    sys.exit("kalimat_berbeda.csv tidak cocok dengan lembar saat ini. Jalankan ulang 02_hitung_kappa.py "
             "(tanpa angka 50), lalu salin label_final hasil diskusi ke berkas baru.")

final = dict(zip(beda.id, beda.label_final))
m["label_final"] = [final.get(i, l1) for i, l1 in zip(m.id, m.label_1)]

hapus_path = "data/interim/hapus_nyaris_sama.csv"
hapus = set(baca(hapus_path).id_dibuang) if os.path.exists(hapus_path) else set()
out = m[~m.id.isin(hapus)][["id", "kalimat_1", "label_final"]].rename(columns={"kalimat_1": "kalimat"})

os.makedirs("data/processed", exist_ok=True)
out.to_csv("data/processed/tasks_labeled.csv", index=False, encoding="utf-8-sig")
print(f"Tersimpan {len(out)} kalimat -> data/processed/tasks_labeled.csv "
      f"({len(m) - len(out)} nyaris sama dibuang, {len(beda)} diputuskan lewat diskusi)")

sebaran = out.label_final.value_counts().reindex(LABEL, fill_value=0)
print("\nSebaran kategori:\n" + sebaran.to_string())

print("\nGerbang 1:")
print(f"  [{'x' if out.kalimat.nunique() >= 500 else ' '}] >= 500 kalimat unik ({out.kalimat.nunique()})")
print(f"  [{'x' if sebaran.min() >= 100 else ' '}] >= 100 per kategori (terkecil {sebaran.min()})")
if os.path.exists("data/interim/kappa_final.txt"):
    kappa = float(dict(l.strip().split("=") for l in open("data/interim/kappa_final.txt"))["kappa"])
    print(f"  [{'x' if kappa >= 0.61 else ' '}] kappa >= 0,61 ({kappa:.3f})")
