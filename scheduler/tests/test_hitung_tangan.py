"""Contoh hitung tangan, docs/spesifikasi_penjadwal.md bagian 8."""
from datetime import date

import pytest

from scheduler import Tugas, schedule_baseline, susun_jadwal
from scheduler.metrik import pelanggaran_prasyarat, perpindahan_kategori, tugas_terlambat
from scheduler.priority import skor
from scheduler.splitting import cicil

MULAI = date(2026, 12, 14)  # Senin, h = 0
TUGAS = [
    Tugas(1, "tulis laporan praktikum", "TUL", date(2026, 12, 17), 3, 2, 200),
    Tugas(2, "baca jurnal untuk makalah", "BEL", date(2026, 12, 16), 2, 3, 60),
    Tugas(3, "tulis makalah bab 2", "TUL", date(2026, 12, 18), 2, 2, 80, frozenset({2})),
    Tugas(4, "bayar UKT", "ADM", date(2026, 12, 15), 3, 1, 20),
    Tugas(5, "hubungi dosen pembimbing", "KOM", date(2026, 12, 21), 1, 1, 30),
]


def ringkas(jadwal):
    """[[ (kategori, [(tugas, sesi_ke, menit), ...]), ...blok ], ...hari]"""
    return [[(b.kategori, [(s.tugas_id, s.sesi_ke, s.durasi_menit) for s in b.sesi]) for b in h.blok]
            for h in jadwal.hari]


def test_8_1_pencicilan():
    assert cicil(200) == [70, 70, 60]
    assert [cicil(t.durasi_menit) for t in TUGAS[1:]] == [[60], [80], [20], [30]]


@pytest.mark.parametrize("h,harapan", [
    (0, {1: 0.6857, 2: 0.7071, 3: 0.4643, 4: 0.7286, 5: 0.0}),
    (1, {1: 0.7571, 3: 0.5357, 5: 0.0714}),
])
def test_8_2_skor(h, harapan):
    for t in TUGAS:
        if t.id in harapan:
            assert round(skor(t, MULAI, h), 4) == harapan[t.id]


def test_8_3_8_4_jadwal():
    j = susun_jadwal(TUGAS, MULAI, 240)
    assert [h.tanggal for h in j.hari] == [date(2026, 12, 14), date(2026, 12, 15)]
    assert ringkas(j) == [
        [("ADM", [(4, 1, 20)]), ("BEL", [(2, 1, 60)]), ("TUL", [(1, 1, 70)]), ("TUL", [(1, 2, 70)])],
        [("TUL", [(1, 3, 60)]), ("TUL", [(3, 1, 80)]), ("KOM", [(5, 1, 30)])],
    ]
    assert [h.terpakai_menit for h in j.hari] == [220, 170]
    assert j.pengecualian == [{"tugas_id": 4, "jenis": "blok_pendek", "tanggal": "2026-12-14", "durasi_menit": 20}]
    assert j.peringatan == [] and j.tidak_terjadwal == []


def test_8_5_baseline():
    j = schedule_baseline(TUGAS, MULAI, 240)
    assert ringkas(j) == [
        [("ADM", [(4, 1, 20)]), ("BEL", [(2, 1, 60)]), ("TUL", [(3, 1, 80)]), ("KOM", [(5, 1, 30)])],
        [("TUL", [(1, 1, 200)])],
    ]


def test_8_6_metrik():
    utama, dasar = susun_jadwal(TUGAS, MULAI, 240), schedule_baseline(TUGAS, MULAI, 240)
    assert perpindahan_kategori(utama) == 3 and perpindahan_kategori(dasar) == 3
    assert tugas_terlambat(utama, TUGAS) == set() == tugas_terlambat(dasar, TUGAS)
    assert pelanggaran_prasyarat(utama, TUGAS) == [] == pelanggaran_prasyarat(dasar, TUGAS)


def test_keluaran_json():
    d = susun_jadwal(TUGAS, MULAI, 240).to_dict()
    assert d["mulai"] == "2026-12-14" and d["hari"][0]["terpakai_menit"] == 220
    assert d["hari"][0]["blok"][0]["sesi"][0] == {"tugas_id": 4, "nama": "bayar UKT", "kategori": "ADM",
                                                   "sesi_ke": 1, "dari": 1, "durasi_menit": 20,
                                                   "berisiko_terlambat": False}
