"""Terapkan revisi label pedoman v0.3 ke data/processed (tasks_labeled, train, test).

Pembagian latih/uji TIDAK diubah: kalimat tetap di berkas yang sama, hanya label_final yang diganti.
Aman dijalankan berulang. Urutan bila membangun ulang dari awal: 03 -> 04 -> 06.
"""
import pandas as pd

REVISI = "data/interim/revisi_label_v03.csv"
BERKAS = ["data/processed/tasks_labeled.csv", "data/processed/train.csv", "data/processed/test.csv"]

rev = pd.read_csv(REVISI)
for path in BERKAS:
    df = pd.read_csv(path, encoding="utf-8-sig")
    n = 0
    for r in rev.itertuples():
        m = df["id"] == r.id
        if not m.any():
            continue
        assert df.loc[m, "kalimat"].iloc[0] == r.kalimat, f"{r.id}: kalimat tidak cocok"
        lama = df.loc[m, "label_final"].iloc[0]
        assert lama in (r.label_lama, r.label_baru), f"{r.id}: label {lama} tidak terduga"
        if lama != r.label_baru:
            df.loc[m, "label_final"] = r.label_baru
            n += 1
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"{path}: {n} label diubah; {df['label_final'].value_counts().to_dict()}")
