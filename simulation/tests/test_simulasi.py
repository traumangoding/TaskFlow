import json

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from simulation import analisis, simulate
from simulation.skenario import baca, validasi


def test_holm():
    assert analisis.holm([0.01, 0.04]) == pytest.approx([0.02, 0.04])
    assert analisis.holm([0.04, 0.01]) == pytest.approx([0.04, 0.02])
    assert analisis.holm([0.03, 0.02]) == pytest.approx([0.04, 0.04])   # monoton
    assert analisis.holm([0.6, 0.9]) == pytest.approx([1.0, 1.0])       # dibatasi 1


def test_uji_t_berpasangan_dan_dz():
    rng = np.random.default_rng(42)
    b = rng.normal(6, 2, 25).round()
    p = b - rng.normal(1.5, 1, 25).round()
    r = analisis.uji_berpasangan(b, p)
    d = b - p
    assert r["shapiro_p"] == pytest.approx(stats.shapiro(d).pvalue)
    uji = stats.ttest_rel(b, p) if r["shapiro_p"] >= 0.05 else stats.wilcoxon(b, p)
    assert r["p"] == pytest.approx(uji.pvalue)
    assert r["d_z"] == pytest.approx(d.mean() / d.std(ddof=1))


def test_wilcoxon_bila_tidak_normal():
    b = np.array([5, 5, 5, 5, 5, 5, 5, 5, 5, 30], float)
    p = np.array([4, 4, 4, 4, 4, 4, 4, 4, 5, 4], float)
    r = analisis.uji_berpasangan(b, p)
    assert r["shapiro_p"] < 0.05 and r["uji"] == "Wilcoxon"


def test_selisih_konstan_tidak_error():
    r = analisis.uji_berpasangan(np.zeros(20), np.zeros(20))
    assert r["p"] == 1.0 and np.isnan(r["d_z"])


def test_analisis_tabel_lengkap():
    rng = np.random.default_rng(0)
    baris = []
    for s in range(25):
        for metode, geser in (("baseline", 2), ("penjadwal", 0)):
            for m in ("perpindahan_kategori", "tugas_terlambat", "pelanggaran_prasyarat"):
                baris.append({"skenario": f"s{s:02d}", "metode": metode, "metrik": m,
                              "nilai": int(rng.integers(0, 4)) + (geser if m != "pelanggaran_prasyarat" else 0)})
    h = analisis.analisis(pd.DataFrame(baris))
    utama = h[h.jenis == "utama"]
    assert list(utama.metrik) == analisis.METRIK_UTAMA
    assert utama.p_holm.notna().all() and (utama.p_holm >= utama.p).all()


def tulis(tmp_path, nama, isi):
    f = tmp_path / nama
    f.write_text(json.dumps(isi), encoding="utf-8")
    return str(f)


def tugas(i, **ubah):
    return {"id": i, "nama": f"tugas contoh nomor {i}", "kategori": "BEL", "tenggat_hari": 2, "kepentingan": 2,
            "manfaat": 2, "durasi_menit": 30, "prasyarat": [], **ubah}


def test_validasi_menangkap_galat(tmp_path):
    sk = baca(tulis(tmp_path, "x.json", {"id": "x", "kapasitas_harian_menit": 60, "tugas": [
        tugas(1, prasyarat=[2]), tugas(2, prasyarat=[1]), tugas(3, kategori="XYZ"), tugas(4, prasyarat=[9]),
        tugas(5, nama="baca jurnal untuk makalah")]}))
    galat, peringatan = validasi(sk, {"baca jurnal untuk makalah"})
    teks = " ".join(galat)
    assert "kapasitas" in teks and "siklus" in teks and "XYZ" in teks and "[9]" in teks
    assert any("kebocoran" in p for p in peringatan)


def test_simulasi_skenario_contoh(tmp_path):
    simulate.main(["--folder", "scenarios/contoh", "--keluaran", str(tmp_path)])
    df = pd.read_csv(tmp_path / "simulasi.csv")
    assert len(df) == 3 * 2 * 6
    pj = df[(df.metode == "penjadwal") & (df.metrik == "pelanggaran_prasyarat")]
    assert (pj.nilai == 0).all()
    analisis.main(["--masukan", str(tmp_path / "simulasi.csv"), "--keluaran", str(tmp_path)])
    assert (tmp_path / "analisis.csv").exists() and (tmp_path / "grafik_selisih.png").exists()


def test_konversi_teks_skenario():
    from simulation.konversi_skenario import periksa_tambahan, urai
    teks = """SKENARIO s07
Penyusun: XY
Deskripsi: uji
Kapasitas:

1 | baca bab dua | BEL | H+2* | 3 | 2* | 60* | -
2 | tulis ringkasan | TUL | H+1 | 2 | 2 | 45 | 1, 3
3 | unggah | ADM | H+3 | 3 | 1 | 10 | -
"""
    (sk,) = urai(teks, "uji")
    assert sk["id_asal"] == "s07" and sk["kapasitas_harian_menit"] == 240 and sk["kapasitas_bawaan"]
    t1, t2, _ = sk["tugas"]
    assert t1["tenggat_hari"] == 2 and t1["perkiraan"] == ["tenggat_hari", "manfaat", "durasi_menit"]
    assert t2["prasyarat"] == [1, 3] and t2["perkiraan"] == []
    catatan = periksa_tambahan(sk)
    assert len(catatan) == 2  # tugas 2 (H+1) bergantung pada 1 (H+2) dan 3 (H+3)
