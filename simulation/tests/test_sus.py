import pandas as pd
import pytest

from simulation.sus import baca, ringkas, skor_sus


def test_skor_batas():
    assert skor_sus([5, 1] * 5) == 100.0  # setuju penuh pada butir positif, tidak setuju pada butir negatif
    assert skor_sus([1, 5] * 5) == 0.0
    assert skor_sus([3] * 10) == 50.0


def test_skor_contoh_hitung_tangan():
    # ganjil: 4,4,5,4,3 -> 3+3+4+3+2 = 15 ; genap: 2,1,2,1,2 -> 3+4+3+4+3 = 17 ; (15+17)*2,5 = 80
    assert skor_sus([4, 2, 4, 1, 5, 2, 4, 1, 3, 2]) == 80.0


def test_jawaban_tidak_valid():
    with pytest.raises(ValueError):
        skor_sus([3] * 9)
    with pytest.raises(ValueError):
        skor_sus([3] * 9 + [6])


def test_baca_dan_ringkas(tmp_path):
    p = tmp_path / "j.csv"
    pd.DataFrame({"penguji": ["P01", "P02", "P03"], **{f"q{i}": [4, 3, 5] if i % 2 else [2, 3, 1] for i in range(1, 11)},
                  "t1": ["berhasil", "dibantu", "berhasil"], "durasi_menit": [14, 18, 12]}).to_csv(p, index=False)
    df = baca(str(p))
    assert list(df.skor_sus) == [75.0, 50.0, 100.0]
    teks = ringkas(df)
    assert "75.0 ± 25.0" in teks and "2 dari 3" in teks and "| t1 | 2 | 1 | 0 | 0 |" in teks


def test_kolom_kosong_ditolak(tmp_path):
    p = tmp_path / "j.csv"
    pd.DataFrame({"penguji": ["P01"], **{f"q{i}": [None if i == 4 else 3] for i in range(1, 11)}}).to_csv(p, index=False)
    with pytest.raises(ValueError, match="P01"):
        baca(str(p))
