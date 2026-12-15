"""Simulasi penjadwal vs baseline pada semua skenario (rencana Hari 17-19).

Pemakaian (dari akar repositori):
    python -m simulation.simulate --cek                 # validasi skenario saja
    python -m simulation.simulate                       # scenarios/*.json -> results/simulasi.csv
    python -m simulation.simulate --folder scenarios/contoh --keluaran results/contoh

Penjadwal memakai kategori PREDIKSI model (seperti di aplikasi). Metrik perpindahan kategori
dihitung dengan kategori SEBENARNYA sebagai hasil utama (G5), versi prediksi sebagai tambahan.
"""
import argparse
import dataclasses
import os
import sys

import pandas as pd

from scheduler import schedule_baseline, susun_jadwal
from scheduler.metrik import pelanggaran_prasyarat, perpindahan_kategori, tugas_terlambat
from simulation.skenario import MULAI, kalimat_dataset, semua, validasi

METODE = {"penjadwal": susun_jadwal, "baseline": schedule_baseline}


def prediksi_kategori(skenario_list):
    import joblib
    model = joblib.load(os.environ.get("MODEL_PATH", "models/taskflow_app.joblib"))
    nama = [t.nama for sk in skenario_list for t in sk.tugas]
    pred = iter(model.predict(nama)) if nama else iter([])
    return {(sk.id, t.id): str(next(pred)) for sk in skenario_list for t in sk.tugas}


def jalankan(skenario_list, prediksi):
    baris, ringkasan = [], []
    for sk in skenario_list:
        asli = {t.id: t.kategori for t in sk.tugas}
        pred = {t.id: prediksi[(sk.id, t.id)] for t in sk.tugas}
        tugas_pred = [dataclasses.replace(t, kategori=pred[t.id]) for t in sk.tugas]
        for metode, fungsi in METODE.items():
            j = fungsi(tugas_pred, MULAI, sk.kapasitas)
            nilai = {
                "perpindahan_kategori": perpindahan_kategori(j, asli),           # utama (G5)
                "perpindahan_kategori_prediksi": perpindahan_kategori(j, pred),  # tambahan
                "tugas_terlambat": len(tugas_terlambat(j, sk.tugas)),
                "pelanggaran_prasyarat": len(pelanggaran_prasyarat(j, sk.tugas)),
                "sesi_tidak_terjadwal": len(j.tidak_terjadwal),
                "jumlah_hari": len(j.hari),
            }
            baris += [{"skenario": sk.id, "metode": metode, "metrik": m, "nilai": v} for m, v in nilai.items()]
        ringkasan.append({
            "skenario": sk.id, "penyusun": sk.penyusun, "jumlah_tugas": len(sk.tugas),
            "kapasitas": sk.kapasitas, "total_durasi_menit": sum(t.durasi_menit for t in sk.tugas),
            "tugas_berprasyarat": sum(bool(t.prasyarat) for t in sk.tugas),
            "tugas_lebih_90_menit": sum(t.durasi_menit > 90 for t in sk.tugas),
            "tenggat_terjauh_hari": max((t.tenggat - MULAI).days for t in sk.tugas),
            "prediksi_benar": sum(asli[i] == pred[i] for i in asli),
        })
    return pd.DataFrame(baris), pd.DataFrame(ringkasan)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", default="scenarios")
    ap.add_argument("--keluaran", default="results")
    ap.add_argument("--cek", action="store_true", help="hanya validasi skenario")
    a = ap.parse_args(argv)

    skenario_list = semua(a.folder)
    if not skenario_list:
        sys.exit(f"Tidak ada skenario di {a.folder}/*.json (format: scenarios/README.md)")
    data = kalimat_dataset()
    ada_galat = False
    for sk in skenario_list:
        galat, peringatan = validasi(sk, data)
        for g in galat:
            print(f"GALAT     {sk.berkas}: {g}")
        for p in peringatan:
            print(f"PERINGATAN {sk.berkas}: {p}")
        ada_galat |= bool(galat)
    print(f"{len(skenario_list)} skenario diperiksa" + (" (minimal 20 untuk Gerbang 3)" if len(skenario_list) < 20 else ""))
    if ada_galat:
        sys.exit(1)
    if a.cek:
        return

    hasil, ringkasan = jalankan(skenario_list, prediksi_kategori(skenario_list))
    os.makedirs(a.keluaran, exist_ok=True)
    hasil.to_csv(os.path.join(a.keluaran, "simulasi.csv"), index=False)
    ringkasan.to_csv(os.path.join(a.keluaran, "skenario_ringkasan.csv"), index=False)
    tabel = hasil.pivot_table(index="metrik", columns="metode", values="nilai", aggfunc="sum")
    print("\nTotal per metrik:\n" + tabel.to_string())
    print(f"\n-> {a.keluaran}/simulasi.csv, {a.keluaran}/skenario_ringkasan.csv")


if __name__ == "__main__":
    main()
