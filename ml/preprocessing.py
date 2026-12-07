"""Pra-pemrosesan teks tugas: satu pintu `preprocess(teks)`.

Urutan: case folding -> hapus angka dan tanda baca -> tokenisasi -> normalisasi
kata tidak baku -> hapus stopword (Sastrawi) -> stemming (Sastrawi).

`preprocess_ringan(teks)` berhenti setelah normalisasi (tanpa stopword dan stemming).
Mana yang dipakai model dipilih lewat validasi silang di ml/train.py.

Modul ini dirujuk oleh Pipeline yang disimpan dengan joblib (lewat nama
`ml.preprocessing.preprocess_batch`), jadi jalankan pelatihan dan API dari akar repositori.
"""
import re
from functools import lru_cache

from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

# Kata tidak baku -> baku. Disusun dari data latih dan bahasa chat mahasiswa umum.
NORMALISASI = {
    "bikin": "buat", "bkin": "buat", "kerjain": "kerjakan", "ngerjain": "kerjakan",
    "kumpulin": "kumpulkan", "siapin": "siapkan", "nyiapin": "siapkan", "lanjutin": "lanjutkan",
    "beresin": "bereskan", "benerin": "perbaiki", "selesaiin": "selesaikan", "rapihin": "rapikan",
    "bareng": "bersama", "barengan": "bersama", "biar": "agar", "ngobrol": "bicara",
    "nyari": "cari", "nyatet": "catat", "nulis": "tulis", "ngetik": "ketik", "ngoding": "koding",
    "coding": "koding", "pake": "pakai", "pakek": "pakai", "udah": "sudah", "udh": "sudah",
    "gak": "tidak", "ga": "tidak", "nggak": "tidak", "tdk": "tidak", "aja": "saja",
    "yg": "yang", "dgn": "dengan", "utk": "untuk", "tgs": "tugas", "krn": "karena",
    "dosbing": "dosen pembimbing", "ppt": "presentasi", "design": "desain", "pdf": "dokumen",
}

_stopword = set(StopWordRemoverFactory().get_stop_words())
_stemmer = StemmerFactory().create_stemmer()


def _token_normal(teks):
    teks = re.sub(r"[^a-z\s]", " ", str(teks).lower())  # case folding; hapus angka, tanda baca, simbol
    token = []
    for kata in teks.split():
        token.extend(NORMALISASI.get(kata, kata).split())
    return token


@lru_cache(maxsize=None)
def preprocess(teks: str) -> str:
    """Pra-pemrosesan penuh: normalisasi + hapus stopword + stemming Sastrawi."""
    token = [k for k in _token_normal(teks) if k not in _stopword and len(k) > 1]
    return " ".join(_stemmer.stem(k) for k in token)


@lru_cache(maxsize=None)
def preprocess_ringan(teks: str) -> str:
    """Pra-pemrosesan ringan: case folding, hapus angka/tanda baca, normalisasi kata tidak baku."""
    return " ".join(_token_normal(teks))


def preprocess_batch(daftar_teks):
    """Versi batch (penuh) untuk FunctionTransformer di Pipeline scikit-learn."""
    return [preprocess(t) for t in daftar_teks]


def preprocess_ringan_batch(daftar_teks):
    """Versi batch (ringan) untuk FunctionTransformer di Pipeline scikit-learn."""
    return [preprocess_ringan(t) for t in daftar_teks]
