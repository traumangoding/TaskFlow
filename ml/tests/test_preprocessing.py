"""Uji unit preprocess(): 20 kalimat contoh. Jalankan: python -m pytest ml/tests -q"""
import pytest

from ml.preprocessing import preprocess, preprocess_batch, preprocess_ringan

CONTOH = [
    ("Baca Bab 3 buku Struktur Data!", "baca bab buku struktur data"),
    ("bikin laporan praktikum", "buat lapor praktikum"),
    ("kerjain tugas kalkulus", "kerja tugas kalkulus"),
    ("kumpulin tugas GSLC", "kumpul tugas gslc"),
    ("siapin pertanyaan buat dosen tamu", "siap tanya buat dosen tamu"),
    ("belajar bareng teman sebelum UTS", "ajar sama teman uts"),
    ("pelajari konsep OSI layer per layer", "ajar konsep osi layer per layer"),
    ("hubungi dosen pembimbing via email", "hubung dosen bimbing via email"),
    ("bayar UKT semester 5 sebelum tgl 20", "bayar ukt semester tgl"),
    ("tulis surat lamaran magang", "tulis surat lamar magang"),
    ("perbaiki tampilan mobile yang berantakan", "baik tampil mobile beranta"),
    ("ikut rapat panitia jam 19.00", "ikut rapat panitia jam"),
    ("design poster", "desain poster"),
    ("revisi proposal", "revisi proposal"),
    ("merge cabang fitur ke main", "merge cabang fitur main"),
    ("latihan soal integral tak tentu", "latih soal integral tak"),
    ("cek nilai di portal akademik", "cek nilai portal akademik"),
    ("balas chat kelompok yg belum dibalas", "balas chat kelompok balas"),
    ("isi saldo e-money", "isi saldo money"),
    ("   ", ""),
]


@pytest.mark.parametrize("masukan,harapan", CONTOH)
def test_preprocess(masukan, harapan):
    assert preprocess(masukan) == harapan


def test_batch_sama_dengan_satuan():
    teks = [m for m, _ in CONTOH]
    assert preprocess_batch(teks) == [preprocess(t) for t in teks]


def test_tanpa_angka_dan_tanda_baca():
    hasil = preprocess("Kerjakan PR no. 1-5, hal. 120!!")
    assert not any(ch.isdigit() for ch in hasil) and "," not in hasil and "!" not in hasil


def test_ringan_tanpa_stem_dan_stopword():
    assert preprocess_ringan("Bikin laporan praktikum ke-3 yg rapi!") == "buat laporan praktikum ke yang rapi"
