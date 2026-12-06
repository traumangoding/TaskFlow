"""Validasi label AI terhadap label manusia pada sampel acak, tanpa menimpa berkas lain.

Pemakaian (dari akar repositori):
  python scripts/05_validasi_manusia.py data/interim/lembar_validasi_manusia.csv [lembar_validasi_lain.csv ...]

Tiap lembar validasi (label manusia) dibandingkan dengan lembar_pelabel1 (AI 1) dan
lembar_pelabel2 (AI 2); bila ada lebih dari satu lembar manusia, antarmanusia juga dibandingkan.
Keluaran: data/interim/validasi_hasil.txt dan data/interim/validasi_berbeda.csv
"""
import itertools
import sys

import pandas as pd
from sklearn.metrics import cohen_kappa_score

LABEL = ["BEL", "TUL", "PRA", "KOM", "ADM"]


def baca(path):
    df = pd.read_csv(path, encoding="utf-8-sig", dtype=str, keep_default_na=False)
    df["label"] = df["label"].str.strip().str.upper()
    salah = df[(df.label != "") & ~df.label.isin(LABEL)]
    if len(salah):
        sys.exit(f"{path}: label tidak valid pada id {', '.join(salah.id)}")
    return df[df.label != ""].set_index("id")


manusia = {f"Manusia{i + 1}": baca(p) for i, p in enumerate(sys.argv[1:])}
ai = {"AI1 (Opus)": baca("data/interim/lembar_pelabel1.csv"), "AI2 (Sonnet)": baca("data/interim/lembar_pelabel2.csv")}
ids = sorted(set.intersection(*(set(d.index) for d in manusia.values())))
semua = {**manusia, **ai}

baris = [f"Sampel validasi: {len(ids)} kalimat", ""]
pasangan = [(m, a) for m in manusia for a in ai] + list(itertools.combinations(manusia, 2)) + [tuple(ai)]
for x, y in pasangan:
    a, b = semua[x].loc[ids, "label"], semua[y].loc[ids, "label"]
    baris.append(f"{x:>13} vs {y:<13} kesepakatan {(a == b).mean():.3f}  kappa {cohen_kappa_score(a, b, labels=LABEL):.3f}")

pertama = next(iter(manusia))
m1 = semua[pertama].loc[ids, "label"]
baris += ["", f"Tabel silang {pertama} (baris) vs AI1 (kolom):",
          pd.crosstab(m1, ai["AI1 (Opus)"].loc[ids, "label"]).reindex(index=LABEL, columns=LABEL, fill_value=0).to_string()]
teks = "\n".join(baris)
print(teks)
open("data/interim/validasi_hasil.txt", "w", encoding="utf-8").write(teks + "\n")

beda = pd.DataFrame({"kalimat": semua[pertama].loc[ids, "kalimat"],
                     **{k: v.loc[ids, "label"] for k, v in semua.items()}})
beda = beda[beda.nunique(axis=1) > 2]  # kalimat + minimal dua label berbeda
beda.to_csv("data/interim/validasi_berbeda.csv", encoding="utf-8-sig")
print(f"\n{len(beda)} kalimat dengan label tidak seragam -> data/interim/validasi_berbeda.csv")
