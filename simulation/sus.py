"""Skor System Usability Scale (SUS) dan ringkasan uji kebergunaan.

    python -m simulation.sus                          # baca data/sus/jawaban_sus.csv
    python -m simulation.sus --masukan berkas.csv

Masukan: satu baris per penguji. Kolom wajib: penguji, q1..q10 (1-5).
Kolom opsional: t1..t6 (berhasil / dibantu / gagal) dan durasi_menit.
Keluaran: results/sus_skor.csv dan results/sus_ringkasan.md.

Skor (persamaan 10 proposal): butir ganjil menyumbang (x - 1), butir genap (5 - x);
jumlahnya dikali 2,5 sehingga rentangnya 0-100. Ambang rata-rata umum: 68.
"""
import argparse
import math
import os

import pandas as pd
from scipy import stats

BUTIR = [f"q{i}" for i in range(1, 11)]
AMBANG = 68
HASIL_TUGAS = ("berhasil", "dibantu", "gagal")


def skor_sus(jawaban: list[int]) -> float:
    if len(jawaban) != 10:
        raise ValueError("SUS harus 10 butir")
    if any(not isinstance(x, (int,)) or not 1 <= x <= 5 for x in jawaban):
        raise ValueError("Setiap jawaban harus bilangan bulat 1-5")
    total = sum((x - 1) if i % 2 == 0 else (5 - x) for i, x in enumerate(jawaban))
    return total * 2.5


def baca(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    kurang = [k for k in ["penguji", *BUTIR] if k not in df.columns]
    if kurang:
        raise ValueError(f"Kolom tidak ada: {kurang}")
    if df[BUTIR].isna().any().any():
        raise ValueError("Ada jawaban SUS yang kosong: " + ", ".join(df.loc[df[BUTIR].isna().any(axis=1), "penguji"].astype(str)))
    df["skor_sus"] = [skor_sus([int(x) for x in r]) for r in df[BUTIR].itertuples(index=False)]
    return df


def ringkas(df: pd.DataFrame) -> str:
    s = df["skor_sus"]
    n = len(s)
    baris = [
        "# Hasil uji kebergunaan (SUS)",
        "",
        "| Ukuran | Nilai |",
        "|---|---|",
        f"| Jumlah penguji | {n} |",
        f"| Rata-rata ± simpangan baku | {s.mean():.1f} ± {s.std(ddof=1):.1f} |" if n > 1 else f"| Skor | {s.mean():.1f} |",
        f"| Median (min–maks) | {s.median():.1f} ({s.min():.1f}–{s.max():.1f}) |",
        f"| Penguji dengan skor ≥ {AMBANG} | {(s >= AMBANG).sum()} dari {n} |",
    ]
    if n >= 3:
        t = stats.t.ppf(0.975, n - 1)
        se = s.std(ddof=1) / math.sqrt(n)
        baris.append(f"| IK 95% rata-rata | {s.mean() - t * se:.1f}–{s.mean() + t * se:.1f} |")
        uji = stats.ttest_1samp(s, AMBANG)
        baris.append(f"| Uji t satu sampel terhadap {AMBANG} | t({n - 1}) = {uji.statistic:.2f}, p = {uji.pvalue:.3f} |")
    baris += ["", f"Pembanding: skor SUS {AMBANG} adalah rata-rata umum. Dengan penguji sedikit, "
              "laporkan IK 95% dan jangan menyimpulkan lebih dari yang didukung datanya.", ""]

    kolom_tugas = [k for k in df.columns if k.startswith("t") and k[1:].isdigit()]
    if kolom_tugas:
        baris += ["## Penyelesaian tugas uji", "", "| Tugas | Berhasil | Dibantu | Gagal | Kosong |", "|---|---|---|---|---|"]
        for k in kolom_tugas:
            v = df[k].fillna("").str.strip().str.lower()
            salah = sorted(set(v) - set(HASIL_TUGAS) - {""})
            if salah:
                raise ValueError(f"Kolom {k}: nilai harus berhasil/dibantu/gagal, ditemukan {salah}")
            baris.append(f"| {k} | " + " | ".join(str((v == h).sum()) for h in HASIL_TUGAS) + f" | {(v == '').sum()} |")
        baris.append("")
    if "durasi_menit" in df.columns and df["durasi_menit"].notna().any():
        d = df["durasi_menit"].dropna()
        baris += [f"Durasi sesi: median {d.median():.0f} menit (rentang {d.min():.0f}–{d.max():.0f}).", ""]
    return "\n".join(baris)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--masukan", default="data/sus/jawaban_sus.csv")
    ap.add_argument("--keluaran", default="results")
    a = ap.parse_args()
    df = baca(a.masukan)
    os.makedirs(a.keluaran, exist_ok=True)
    df[["penguji", "skor_sus"]].to_csv(os.path.join(a.keluaran, "sus_skor.csv"), index=False)
    teks = ringkas(df)
    open(os.path.join(a.keluaran, "sus_ringkasan.md"), "w", encoding="utf-8").write(teks + "\n")
    print(teks)


if __name__ == "__main__":
    main()
