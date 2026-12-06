"""Hitung Cohen's Kappa antara dua pelabel.

Pemakaian (dari akar repositori):
  Percobaan 50 baris pertama:
    python scripts/02_hitung_kappa.py data/interim/lembar_pelabel1.csv data/interim/lembar_pelabel2.csv 50
  Final (semua baris):
    python scripts/02_hitung_kappa.py data/interim/lembar_pelabel1.csv data/interim/lembar_pelabel2.csv
  Final tanpa 50 baris percobaan (kappa pada kalimat yang belum dibahas, laporkan juga):
    python scripts/02_hitung_kappa.py data/interim/lembar_pelabel1.csv data/interim/lembar_pelabel2.csv --lewati 50

Keluaran:
  - percobaan -> data/interim/kalimat_berbeda_percobaan.csv
  - final     -> data/interim/kalimat_berbeda.csv   (+ data/interim/kappa_final.txt)
Berkas kalimat berbeda punya kolom label_final dan alasan yang KOSONG:
isi saat diskusi (Ketua menengahi bila buntu), lalu jalankan 03_buat_tasks_labeled.py.
"""
import sys

import pandas as pd
from sklearn.metrics import cohen_kappa_score

LABEL = ["BEL", "TUL", "PRA", "KOM", "ADM"]


def baca(path):
    df = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    df["label"] = df["label"].str.strip().str.upper()
    salah = df[(df["label"] != "") & ~df["label"].isin(LABEL)]
    if len(salah):
        print(f"PERINGATAN {path}: {len(salah)} label tidak dikenal (harus {'/'.join(LABEL)}):")
        print(salah[["id", "kalimat", "label"]].head(20).to_string(index=False))
        sys.exit(1)
    return df


arg = sys.argv[1:]
lewati = 0
if "--lewati" in arg:
    j = arg.index("--lewati"); lewati = int(arg[j + 1]); del arg[j:j + 2]
a, b = baca(arg[0]), baca(arg[1])
n = int(arg[2]) if len(arg) > 2 else None
if n:
    a, b = a.head(n), b.head(n)
if lewati:
    a, b = a.iloc[lewati:], b.iloc[lewati:]
    print(f"{lewati} baris pertama (percobaan) tidak dihitung.")

m = a.merge(b, on="id", suffixes=("_1", "_2"))
kosong = m[(m.label_1 == "") | (m.label_2 == "")]
if len(kosong):
    print(f"PERINGATAN: {len(kosong)} baris belum dilabeli salah satu pelabel; baris ini dilewati.")
    print("  contoh id:", ", ".join(kosong.id.head(10)))
m = m[(m.label_1 != "") & (m.label_2 != "")]
if m.empty:
    sys.exit("Belum ada baris yang dilabeli kedua pelabel.")

kappa = cohen_kappa_score(m.label_1, m.label_2, labels=LABEL)
print("Jumlah kalimat dibandingkan:", len(m))
print("Kesepakatan mentah:", round((m.label_1 == m.label_2).mean(), 3))
print("Cohen's Kappa:", round(kappa, 3), "(target >= 0,61)", "LULUS" if kappa >= 0.61 else "BELUM")

print("\nTabel silang (baris=pelabel 1, kolom=pelabel 2):")
print(pd.crosstab(m.label_1, m.label_2).reindex(index=LABEL, columns=LABEL, fill_value=0))

print("\nKesepakatan per kategori (dari baris yang dilabeli kategori itu oleh salah satu pelabel):")
for k in LABEL:
    sub = m[(m.label_1 == k) | (m.label_2 == k)]
    if len(sub):
        print(f"  {k}: {(sub.label_1 == sub.label_2).mean():.2f} dari {len(sub)} baris")

print("\nPasangan yang paling sering tertukar (perjelas di pedoman):")
beda = m[m.label_1 != m.label_2].copy()
pasang = beda.apply(lambda r: " vs ".join(sorted([r.label_1, r.label_2])), axis=1)
for p, c in pasang.value_counts().head(5).items():
    print(f"  {p}: {c}")

out = beda[["id", "kalimat_1", "label_1", "catatan_1", "label_2", "catatan_2"]].rename(columns={"kalimat_1": "kalimat"})
out["label_final"] = ""
out["alasan"] = ""
nama = "data/interim/kalimat_berbeda_percobaan.csv" if n else "data/interim/kalimat_berbeda.csv"
if not lewati:
    out.to_csv(nama, index=False, encoding="utf-8-sig")
    print(f"\nKalimat berbeda disimpan: {len(out)} -> {nama}")

if lewati:
    print(f"Kappa tanpa {lewati} baris percobaan: {kappa:.4f} (kalimat_berbeda.csv & kappa_final.txt tidak ditimpa)")
    sys.exit()
if not n:
    with open("data/interim/kappa_final.txt", "w", encoding="utf-8") as f:
        f.write(f"n={len(m)}\nkesepakatan_mentah={(m.label_1 == m.label_2).mean():.4f}\nkappa={kappa:.4f}\n")
    print("Nilai kappa final dicatat -> data/interim/kappa_final.txt")
