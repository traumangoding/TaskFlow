"""Penjadwal utama: aturan (c) urutan harian dan (d) peringatan. Spesifikasi bagian 5."""
from datetime import date, timedelta

from scheduler.models import BLOK_MAKS, BLOK_PENDEK, KAPASITAS_BAWAAN, RENTANG_HARI, Blok, Hari, Jadwal, Sesi, Tugas
from scheduler.priority import BOBOT, sisa_hari, skor
from scheduler.splitting import cicil


def aktif(tugas: list[Tugas]) -> tuple[dict[int, Tugas], dict[int, set[int]]]:
    """Tugas yang dijadwalkan (D8) dan prasyarat yang masih harus ditunggu (E3).

    Prasyarat yang selesai atau tidak ada di masukan dianggap terpenuhi.
    """
    t_aktif = {t.id: t for t in tugas if not t.selesai}
    tunggu = {i: {p for p in t.prasyarat if p in t_aktif and p != i} for i, t in t_aktif.items()}
    return t_aktif, tunggu


def susun_jadwal(tugas: list[Tugas], mulai: date, kapasitas: int = KAPASITAS_BAWAAN,
                 rentang: int = RENTANG_HARI, bobot: tuple[float, float, float] = BOBOT) -> Jadwal:
    if kapasitas < BLOK_MAKS:
        raise ValueError(f"kapasitas harian minimal {BLOK_MAKS} menit (A3)")
    t_aktif, tunggu = aktif(tugas)
    potongan = {i: cicil(t.durasi_menit) for i, t in t_aktif.items()}
    jumlah_ditempatkan = {i: 0 for i in t_aktif}  # sesi ke-1..k sudah ditempatkan

    def siap(i: int) -> bool:
        # B4: sesi berikutnya pasti k-1 sudah ditempatkan; D1/E1/E2: semua sesi prasyarat sudah ditempatkan
        return (jumlah_ditempatkan[i] < len(potongan[i])
                and all(jumlah_ditempatkan[p] == len(potongan[p]) for p in tunggu[i]))

    jadwal = Jadwal(mulai=mulai, kapasitas_harian_menit=kapasitas)
    for h in range(rentang):
        if all(jumlah_ditempatkan[i] == len(potongan[i]) for i in t_aktif):
            break
        tanggal = mulai + timedelta(days=h)
        s_hari = {i: skor(t, mulai, h, bobot) for i, t in t_aktif.items()}  # C4
        r_hari = {i: sisa_hari(t.tenggat, mulai, h) for i, t in t_aktif.items()}
        urutan = lambda i: (-s_hari[i], t_aktif[i].tenggat, i)  # noqa: E731  C5 (nomor sesi otomatis: satu sesi siap per tugas)
        sisa, kategori_sebelumnya, sesi_hari = kapasitas, None, []
        while True:
            kandidat = [i for i in t_aktif if siap(i) and potongan[i][jumlah_ditempatkan[i]] <= sisa]  # D6
            if not kandidat:
                break
            mendesak = [i for i in kandidat if r_hari[i] <= 1]                                       # D2
            sekategori = [i for i in kandidat if t_aktif[i].kategori == kategori_sebelumnya]
            pilih = min(mendesak or sekategori or kandidat, key=urutan)                               # D3, D4
            t, k = t_aktif[pilih], jumlah_ditempatkan[pilih]
            sesi_hari.append(Sesi(t.id, t.nama, t.kategori, k + 1, len(potongan[pilih]), potongan[pilih][k],
                                  berisiko_terlambat=tanggal > t.tenggat))                         # F1
            jumlah_ditempatkan[pilih] += 1
            sisa -= potongan[pilih][k]
            kategori_sebelumnya = t.kategori
        if sesi_hari:
            jadwal.hari.append(Hari(tanggal, gabung_blok(sesi_hari)))

    for i, t in t_aktif.items():  # F2
        for k in range(jumlah_ditempatkan[i], len(potongan[i])):
            jadwal.tidak_terjadwal.append({"tugas_id": i, "sesi_ke": k + 1, "durasi_menit": potongan[i][k]})
    lengkapi_peringatan(jadwal, t_aktif)
    for hari in jadwal.hari:  # B6
        for b in hari.blok:
            if b.durasi_menit < BLOK_PENDEK:
                for s in b.sesi:
                    jadwal.pengecualian.append({"tugas_id": s.tugas_id, "jenis": "blok_pendek",
                                                "tanggal": hari.tanggal.isoformat(), "durasi_menit": b.durasi_menit})
    return jadwal


def gabung_blok(sesi: list[Sesi]) -> list[Blok]:
    """D5: sesi berurutan sekategori digabung selama total <= 90 menit."""
    blok: list[Blok] = []
    for s in sesi:
        if blok and blok[-1].kategori == s.kategori and blok[-1].durasi_menit + s.durasi_menit <= BLOK_MAKS:
            blok[-1].sesi.append(s)
        else:
            blok.append(Blok(s.kategori, [s]))
    return blok


def lengkapi_peringatan(jadwal: Jadwal, t_aktif: dict[int, Tugas]) -> None:
    """F1/F2: satu peringatan per tugas berisiko terlambat."""
    terakhir: dict[int, date] = {}
    for hari in jadwal.hari:
        for s in hari.sesi:
            terakhir[s.tugas_id] = hari.tanggal
    tak = {d["tugas_id"] for d in jadwal.tidak_terjadwal}
    for i, t in sorted(t_aktif.items()):
        if i in tak:
            jadwal.peringatan.append({"tugas_id": i, "jenis": "berisiko_terlambat",
                                      "pesan": f"Tidak muat dalam {RENTANG_HARI} hari; tenggat {t.tenggat.isoformat()}"})
        elif i in terakhir and terakhir[i] > t.tenggat:
            jadwal.peringatan.append({"tugas_id": i, "jenis": "berisiko_terlambat",
                                      "pesan": f"Sesi terakhir {terakhir[i].isoformat()}, tenggat {t.tenggat.isoformat()}"})
