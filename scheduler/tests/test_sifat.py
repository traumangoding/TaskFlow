"""Uji berbasis sifat pada 500 skenario acak (rencana Hari 15): berlaku untuk semua skenario."""
import random
from datetime import date, timedelta

import pytest

from scheduler import Tugas, schedule_baseline, susun_jadwal
from scheduler.metrik import pelanggaran_prasyarat
from scheduler.models import BLOK_MAKS

MULAI = date(2026, 12, 14)
KAT = ["BEL", "TUL", "PRA", "KOM", "ADM"]


def skenario(seed):
    rnd = random.Random(seed)
    n = rnd.randint(1, 15)
    tugas = []
    for i in range(1, n + 1):
        # prasyarat hanya ke id lebih kecil -> tanpa siklus, seperti dijamin backend (E4)
        pras = frozenset(rnd.sample(range(1, i), k=min(i - 1, rnd.choice([0, 0, 1, 2])))) if i > 1 else frozenset()
        tugas.append(Tugas(i, f"tugas {i}", rnd.choice(KAT), MULAI + timedelta(days=rnd.randint(-2, 20)),
                           rnd.randint(1, 3), rnd.randint(1, 3), rnd.choice([10, 20, 30, 45, 60, 90, 91, 120, 200, 300, 500]),
                           pras, selesai=rnd.random() < 0.1))
    rnd.shuffle(tugas)
    return tugas, rnd.choice([90, 120, 180, 240, 300, 480])


SEEDS = range(500)


def susun_per_tugas(jadwal):
    hasil = {}
    for hari in jadwal.hari:
        for s in hari.sesi:
            hasil.setdefault(s.tugas_id, []).append(s)
    return hasil


@pytest.mark.parametrize("seed", SEEDS)
def test_penjadwal_utama(seed):
    tugas, K = skenario(seed)
    j = susun_jadwal(tugas, MULAI, K)
    aktif = {t.id: t for t in tugas if not t.selesai}
    per_tugas = susun_per_tugas(j)

    assert pelanggaran_prasyarat(j, tugas) == []                              # nol pelanggaran prasyarat
    assert all(h.terpakai_menit <= K for h in j.hari)                         # kapasitas harian tidak terlampaui
    assert len(j.hari) <= 30 and len({h.tanggal for h in j.hari}) == len(j.hari)
    assert set(per_tugas) <= set(aktif)                                       # tugas selesai tidak dijadwalkan
    for h in j.hari:
        for b in h.blok:
            assert b.durasi_menit <= BLOK_MAKS and {s.kategori for s in b.sesi} == {b.kategori}
    tidak = {}
    for d in j.tidak_terjadwal:
        tidak.setdefault(d["tugas_id"], []).append(d)
    for i, t in aktif.items():
        sesi = per_tugas.get(i, [])
        assert [s.sesi_ke for s in sesi] == list(range(1, len(sesi) + 1))    # sesi k tidak mendahului k-1
        total = sum(s.durasi_menit for s in sesi) + sum(d["durasi_menit"] for d in tidak.get(i, []))
        assert total == t.durasi_menit                                        # total menit sesi = durasi tugas
        assert all(s.durasi_menit <= BLOK_MAKS for s in sesi)


@pytest.mark.parametrize("seed", range(100))
def test_deterministik_dan_bebas_urutan_masukan(seed):
    tugas, K = skenario(seed)
    a = susun_jadwal(tugas, MULAI, K).to_dict()
    b = susun_jadwal(list(reversed(tugas)), MULAI, K).to_dict()
    assert a == b
    assert schedule_baseline(tugas, MULAI, K).to_dict() == schedule_baseline(list(reversed(tugas)), MULAI, K).to_dict()


@pytest.mark.parametrize("seed", SEEDS)
def test_baseline(seed):
    tugas, K = skenario(seed)
    j = schedule_baseline(tugas, MULAI, K)
    aktif = {t.id: t for t in tugas if not t.selesai}
    per_tugas = susun_per_tugas(j)
    assert all(h.terpakai_menit <= K for h in j.hari)
    assert all(len(b.sesi) == 1 for h in j.hari for b in h.blok)              # tanpa penggabungan
    for i, t in aktif.items():
        sesi = per_tugas.get(i, [])
        sisa = sum(d["durasi_menit"] for d in j.tidak_terjadwal if d["tugas_id"] == i)
        assert sum(s.durasi_menit for s in sesi) + sisa == t.durasi_menit
        if t.durasi_menit <= K:
            assert len(sesi) <= 1                                             # utuh satu blok (G2)


def test_tugas_lebih_panjang_dari_kapasitas_di_baseline_mengalir():
    t = [Tugas(1, "skripsi", "TUL", MULAI + timedelta(days=5), 3, 3, 500)]
    j = schedule_baseline(t, MULAI, 240)
    assert [[(s.sesi_ke, s.dari, s.durasi_menit) for s in h.sesi] for h in j.hari] == \
        [[(1, 3, 240)], [(2, 3, 240)], [(3, 3, 20)]]


def test_siklus_tidak_membuat_macet():
    t = [Tugas(1, "a", "BEL", MULAI, 1, 1, 30, frozenset({2})), Tugas(2, "b", "BEL", MULAI, 1, 1, 30, frozenset({1}))]
    j = susun_jadwal(t, MULAI, 240)
    assert j.hari == [] and {d["tugas_id"] for d in j.tidak_terjadwal} == {1, 2}


def test_kapasitas_di_bawah_90_ditolak():
    with pytest.raises(ValueError):
        susun_jadwal([], MULAI, 60)


def test_tidak_muat_30_hari_masuk_tidak_terjadwal_dan_peringatan():
    t = [Tugas(i, f"t{i}", "PRA", MULAI + timedelta(days=40), 1, 1, 90) for i in range(1, 35)]
    j = susun_jadwal(t, MULAI, 90)
    assert len(j.hari) == 30 and len(j.tidak_terjadwal) == 4
    assert {p["tugas_id"] for p in j.peringatan} == {d["tugas_id"] for d in j.tidak_terjadwal}


def test_prasyarat_selesai_dianggap_terpenuhi():
    t = [Tugas(1, "a", "BEL", MULAI, 1, 1, 30, selesai=True), Tugas(2, "b", "TUL", MULAI, 1, 1, 30, frozenset({1}))]
    j = susun_jadwal(t, MULAI, 240)
    assert [s.tugas_id for h in j.hari for s in h.sesi] == [2]
