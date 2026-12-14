"""Analisis statistik hasil simulasi (rencana Hari 19-20, proposal "Analisis Data").

Pemakaian: python -m simulation.analisis [--masukan results/simulasi.csv] [--keluaran results]

Untuk dua metrik utama (perpindahan kategori, tugas terlambat), per skenario dihitung selisih
d = baseline - penjadwal (positif = penjadwal lebih baik). Lalu:
  - rata-rata ± simpangan baku tiap metode,
  - Shapiro-Wilk pada selisih (alfa 0,05),
  - normal -> uji t berpasangan; tidak normal -> uji peringkat bertanda Wilcoxon,
  - Cohen's d_z = rata-rata selisih / simpangan baku selisih,
  - koreksi Holm atas dua nilai p.
Pelanggaran prasyarat dilaporkan deskriptif (target penjadwal = 0).
"""
import argparse
import os

import numpy as np
import pandas as pd
from scipy import stats

METRIK_UTAMA = ["perpindahan_kategori", "tugas_terlambat"]
METRIK_DESKRIPTIF = ["perpindahan_kategori_prediksi", "pelanggaran_prasyarat", "sesi_tidak_terjadwal"]
ALFA = 0.05


def holm(p: list[float]) -> list[float]:
    """Nilai p terkoreksi Holm-Bonferroni (monoton, maksimal 1)."""
    m = len(p)
    urut = np.argsort(p)
    hasil, maks = [0.0] * m, 0.0
    for r, i in enumerate(urut):
        maks = max(maks, min(1.0, (m - r) * p[i]))
        hasil[i] = maks
    return hasil


def uji_berpasangan(baseline: np.ndarray, penjadwal: np.ndarray) -> dict:
    d = baseline - penjadwal
    n = len(d)
    out = {"n": n, "rata_baseline": baseline.mean(), "sd_baseline": baseline.std(ddof=1),
           "rata_penjadwal": penjadwal.mean(), "sd_penjadwal": penjadwal.std(ddof=1),
           "rata_selisih": d.mean(), "sd_selisih": d.std(ddof=1)}
    if n < 3 or np.allclose(d, d[0]):
        # Shapiro-Wilk butuh n >= 3 dan variasi; selisih konstan tidak dapat diuji
        out.update(shapiro_p=np.nan, uji="tidak dapat diuji (selisih konstan atau n < 3)", statistik=np.nan,
                   p=1.0 if np.allclose(d, 0) else np.nan, d_z=np.nan)
        return out
    out["shapiro_p"] = stats.shapiro(d).pvalue
    if out["shapiro_p"] >= ALFA:
        r = stats.ttest_rel(baseline, penjadwal)
        out.update(uji="t berpasangan", statistik=r.statistic, p=r.pvalue)
    else:
        r = stats.wilcoxon(baseline, penjadwal, zero_method="wilcox")
        out.update(uji="Wilcoxon", statistik=r.statistic, p=r.pvalue)
    out["d_z"] = d.mean() / d.std(ddof=1)
    return out


def analisis(df: pd.DataFrame) -> pd.DataFrame:
    lebar = df.pivot_table(index=["skenario", "metrik"], columns="metode", values="nilai").reset_index()
    baris = []
    for m in METRIK_UTAMA + METRIK_DESKRIPTIF:
        sub = lebar[lebar.metrik == m].sort_values("skenario")
        if sub.empty:
            continue
        b, p = sub["baseline"].to_numpy(float), sub["penjadwal"].to_numpy(float)
        if m in METRIK_UTAMA:
            baris.append({"metrik": m, "jenis": "utama", **uji_berpasangan(b, p)})
        else:
            baris.append({"metrik": m, "jenis": "deskriptif", "n": len(b),
                          "rata_baseline": b.mean(), "sd_baseline": b.std(ddof=1) if len(b) > 1 else np.nan,
                          "rata_penjadwal": p.mean(), "sd_penjadwal": p.std(ddof=1) if len(p) > 1 else np.nan,
                          "total_baseline": b.sum(), "total_penjadwal": p.sum()})
    hasil = pd.DataFrame(baris)
    utama = hasil["jenis"] == "utama"
    p_uji = hasil.loc[utama, "p"].fillna(1.0).tolist()
    hasil.loc[utama, "p_holm"] = holm(p_uji) if p_uji else []
    hasil.loc[utama, "signifikan"] = hasil.loc[utama, "p_holm"] < ALFA
    return hasil


def grafik(df: pd.DataFrame, path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator
    fig, axes = plt.subplots(1, len(METRIK_UTAMA), figsize=(9, 4), dpi=200)
    lebar = df.pivot_table(index=["skenario", "metrik"], columns="metode", values="nilai").reset_index()
    judul = {"perpindahan_kategori": "Perpindahan kategori", "tugas_terlambat": "Tugas terlambat"}
    for ax, m in zip(axes, METRIK_UTAMA):
        sub = lebar[lebar.metrik == m]
        for _, r in sub.iterrows():
            ax.plot([0, 1], [r["baseline"], r["penjadwal"]], color="#9aa5b1", linewidth=1, alpha=0.8)
        ax.scatter(np.zeros(len(sub)), sub["baseline"], color="#7b8794", zorder=3, s=18)
        ax.scatter(np.ones(len(sub)), sub["penjadwal"], color="#1f3a8a", zorder=3, s=18)
        ax.set_xticks([0, 1], ["Baseline", "Penjadwal"])
        ax.set_xlim(-0.4, 1.4)
        ax.set_title(judul[m])
        ax.set_ylabel("Jumlah per skenario")
        ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Hasil berpasangan per skenario")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def fmt(x, nd=2):
    return "–" if pd.isna(x) else f"{x:.{nd}f}".replace(".", ",")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--masukan", default="results/simulasi.csv")
    ap.add_argument("--keluaran", default="results")
    a = ap.parse_args(argv)
    df = pd.read_csv(a.masukan)
    hasil = analisis(df)
    os.makedirs(a.keluaran, exist_ok=True)
    hasil.to_csv(os.path.join(a.keluaran, "analisis.csv"), index=False)
    grafik(df, os.path.join(a.keluaran, "grafik_selisih.png"))

    utama = hasil[hasil.jenis == "utama"]
    md = ["| Metrik | n | Baseline (rata ± sd) | Penjadwal (rata ± sd) | Shapiro-Wilk p | Uji | p | p Holm | d_z |",
          "|---|---|---|---|---|---|---|---|---|"]
    for _, r in utama.iterrows():
        md.append(f"| {r.metrik} | {r.n} | {fmt(r.rata_baseline)} ± {fmt(r.sd_baseline)} | "
                  f"{fmt(r.rata_penjadwal)} ± {fmt(r.sd_penjadwal)} | {fmt(r.shapiro_p, 3)} | {r.uji} | "
                  f"{fmt(r.p, 4)} | {fmt(r.p_holm, 4)} | {fmt(r.d_z)} |")
    for _, r in hasil[hasil.jenis == "deskriptif"].iterrows():
        md.append(f"| {r.metrik} (deskriptif) | {r.n} | {fmt(r.rata_baseline)} ± {fmt(r.sd_baseline)} | "
                  f"{fmt(r.rata_penjadwal)} ± {fmt(r.sd_penjadwal)} | | | | | |")
    teks = "\n".join(md)
    open(os.path.join(a.keluaran, "analisis.md"), "w", encoding="utf-8").write(teks + "\n")
    print(teks)
    print(f"\n-> {a.keluaran}/analisis.csv, analisis.md, grafik_selisih.png")


if __name__ == "__main__":
    main()
