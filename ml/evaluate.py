"""Evaluasi akhir pada data/processed/test.csv. Jalankan SEKALI, setelah model dipilih lewat CV.

Pemakaian (dari akar repositori): python -m ml.evaluate
Keluaran di results/: evaluasi_test.csv (semua kandidat), laporan_per_kategori.csv,
matriks_kebingungan_<model>.png, salah_prediksi.csv, kata_berbobot.csv
"""
import glob
import json
import os
import sys

import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (ConfusionMatrixDisplay, accuracy_score, classification_report,
                             f1_score, precision_score, recall_score)

LABEL = ["BEL", "TUL", "PRA", "KOM", "ADM"]
PENANDA = "results/.test_sudah_dipakai"


def main():
    if os.path.exists(PENANDA) and "--paksa" not in sys.argv:
        sys.exit("Data uji sudah pernah dipakai untuk evaluasi (results/.test_sudah_dipakai). "
                 "Jangan menyetel model berdasarkan skor uji. Tambahkan --paksa hanya untuk membuat ulang gambar/tabel.")
    df = pd.read_csv("data/processed/test.csv", encoding="utf-8-sig")
    X, y = df["kalimat"], df["label_final"]
    terpilih = json.load(open("results/model_terpilih.json"))["model"]

    baris = []
    for path in sorted(glob.glob("models/kandidat_*.joblib")):
        nama = os.path.basename(path)[len("kandidat_"):-len(".joblib")]
        model = joblib.load(path)
        pred = model.predict(X)
        baris.append({"model": nama, "terpilih": nama == terpilih,
                      "akurasi": accuracy_score(y, pred),
                      "presisi_makro": precision_score(y, pred, average="macro"),
                      "recall_makro": recall_score(y, pred, average="macro"),
                      "f1_makro": f1_score(y, pred, average="macro")})
        fig, ax = plt.subplots(figsize=(5.2, 4.6), dpi=200)
        ConfusionMatrixDisplay.from_predictions(y, pred, labels=LABEL, cmap="Blues", colorbar=False, ax=ax)
        ax.set_xlabel("Prediksi"); ax.set_ylabel("Label sebenarnya")
        ax.set_title(f"Matriks kebingungan: {nama.replace('_', ' ')}")
        fig.tight_layout(); fig.savefig(f"results/matriks_kebingungan_{nama}.png"); plt.close(fig)

        if nama == terpilih:
            rep = pd.DataFrame(classification_report(y, pred, labels=LABEL, output_dict=True)).T.round(4)
            rep.to_csv("results/laporan_per_kategori.csv")
            salah = df.assign(prediksi=pred)[pred != y]
            salah.to_csv("results/salah_prediksi.csv", index=False, encoding="utf-8-sig")
            pasang = salah.apply(lambda r: f"{r.label_final} -> {r.prediksi}", axis=1).value_counts()
            kata_berbobot(model)
            print(f"Laporan per kategori ({nama}):\n{rep.to_string()}\n")
            print(f"Salah prediksi: {len(salah)} dari {len(df)}. Pasangan tersering (benar -> prediksi):")
            print(pasang.head(6).to_string() + "\n")

    hasil = pd.DataFrame(baris).round(4)
    hasil.to_csv("results/evaluasi_test.csv", index=False)
    print("Evaluasi pada test.csv:\n" + hasil.to_string(index=False))
    open(PENANDA, "w").write("test.csv dipakai untuk evaluasi akhir\n")


def kata_berbobot(model, n=10):
    vocab = np.array(model.named_steps["tfidf"].get_feature_names_out())
    clf = model.named_steps["clf"]
    bobot = clf.feature_log_prob_ if hasattr(clf, "feature_log_prob_") else clf.coef_
    rows = [{"kategori": k, "kata_teratas": ", ".join(vocab[np.argsort(bobot[i])[::-1][:n]])}
            for i, k in enumerate(clf.classes_)]
    pd.DataFrame(rows).to_csv("results/kata_berbobot.csv", index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
