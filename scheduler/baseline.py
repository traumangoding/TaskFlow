"""Baseline pembanding (spesifikasi bagian 7, G1-G3).

Urutan tenggat terdekat (seri -> id), prasyarat diabaikan, tanpa pencicilan, tanpa batching,
setiap tugas satu blok. Tidak muat -> tugas berikutnya yang muat boleh mengisi sisa (sama dengan D6).
Tugas dengan d(t) > kapasitas dimulai di hari kosong dan mengalir ke hari berikutnya (catatan G2).
"""
from datetime import date, timedelta

from scheduler.models import KAPASITAS_BAWAAN, RENTANG_HARI, Blok, Hari, Jadwal, Sesi, Tugas
from scheduler.planner import aktif, lengkapi_peringatan


def schedule_baseline(tugas: list[Tugas], mulai: date, kapasitas: int = KAPASITAS_BAWAAN,
                      rentang: int = RENTANG_HARI) -> Jadwal:
    t_aktif, _ = aktif(tugas)
    antre = sorted(t_aktif.values(), key=lambda t: (t.tenggat, t.id))
    sisa_tugas = {t.id: t.durasi_menit for t in antre}
    potong_ke = {t.id: 0 for t in antre}
    jadwal = Jadwal(mulai=mulai, kapasitas_harian_menit=kapasitas)

    for h in range(rentang):
        if not any(sisa_tugas.values()):
            break
        tanggal = mulai + timedelta(days=h)
        sisa, sesi_hari = kapasitas, []
        for t in antre:
            d = sisa_tugas[t.id]
            if d == 0:
                continue
            panjang = t.durasi_menit > kapasitas
            if panjang and (potong_ke[t.id] > 0 or sisa == kapasitas):  # mengalir: mulai di hari kosong
                taruh = min(d, sisa)
            elif not panjang and d <= sisa:
                taruh = d
            else:
                continue
            potong_ke[t.id] += 1
            sesi_hari.append(Sesi(t.id, t.nama, t.kategori, potong_ke[t.id], 1, taruh,
                                  berisiko_terlambat=tanggal > t.tenggat))
            sisa_tugas[t.id] -= taruh
            sisa -= taruh
            if sisa == 0:
                break
        if sesi_hari:
            jadwal.hari.append(Hari(tanggal, [Blok(s.kategori, [s]) for s in sesi_hari]))  # tanpa penggabungan

    jumlah_potong = {i: potong_ke[i] + (1 if sisa_tugas[i] else 0) for i in potong_ke}
    for hari in jadwal.hari:
        for s in hari.sesi:
            s.dari = jumlah_potong[s.tugas_id]
    for t in antre:
        if sisa_tugas[t.id]:
            jadwal.tidak_terjadwal.append({"tugas_id": t.id, "sesi_ke": potong_ke[t.id] + 1,
                                           "durasi_menit": sisa_tugas[t.id]})
    lengkapi_peringatan(jadwal, t_aktif)
    return jadwal
