"""Cek kemajuan satu lembar pelabel tanpa membandingkan dengan pelabel lain.

Pemakaian: python scripts/cek_lembar.py data/interim/lembar_pelabel1.csv
Aman dijalankan oleh pelabel sendiri: tidak membaca lembar pelabel lain atau kunci sementara.
"""
import sys

import pandas as pd

LABEL = ["BEL", "TUL", "PRA", "KOM", "ADM"]
df = pd.read_csv(sys.argv[1], encoding="utf-8-sig", dtype=str, keep_default_na=False)
df["label"] = df["label"].str.strip().str.upper()

terisi = df[df.label != ""]
salah = terisi[~terisi.label.isin(LABEL)]
print(f"{sys.argv[1]}: {len(terisi)}/{len(df)} terisi ({len(terisi) / len(df):.0%})")
print("Sebaran label:", terisi.label.value_counts().to_dict())
print("Baris dengan catatan:", (df.catatan.str.strip() != "").sum())
if len(salah):
    print(f"\n{len(salah)} label tidak valid (harus {'/'.join(LABEL)}):")
    print(salah[["id", "kalimat", "label"]].to_string(index=False))
    sys.exit(1)
print("Semua label valid.")
