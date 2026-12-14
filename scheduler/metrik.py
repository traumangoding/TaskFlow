"""Metrik simulasi (spesifikasi bagian 7, G4-G7)."""
from scheduler.models import Jadwal, Tugas


def perpindahan_kategori(jadwal: Jadwal, kategori: dict[int, str] | None = None) -> int:
    """(i) Pasangan blok berurutan dalam satu hari yang kategorinya berbeda (G4).

    kategori: peta tugas_id -> kategori sebenarnya (G5). Tanpa peta dipakai kategori di jadwal.
    Dihitung per sesi berurutan: sesi sekategori yang bersebelahan tidak pernah menambah hitungan,
    sehingga hasilnya sama dengan menghitung per blok, dan tetap benar bila kategori sebenarnya
    berbeda dari kategori yang dipakai saat menyusun blok.
    """
    total = 0
    for hari in jadwal.hari:
        urutan = [kategori[s.tugas_id] if kategori else s.kategori for s in hari.sesi]
        total += sum(a != b for a, b in zip(urutan, urutan[1:]))
    return total


def tugas_terlambat(jadwal: Jadwal, tugas: list[Tugas]) -> set[int]:
    """(ii) Sesi terakhir setelah tanggal tenggat, atau ada sesi tidak terjadwal (G6)."""
    tenggat = {t.id: t.tenggat for t in tugas if not t.selesai}
    terakhir = {}
    for hari in jadwal.hari:
        for s in hari.sesi:
            terakhir[s.tugas_id] = hari.tanggal
    hasil = {d["tugas_id"] for d in jadwal.tidak_terjadwal}
    hasil |= {i for i, tgl in terakhir.items() if tgl > tenggat[i]}
    return hasil


def pelanggaran_prasyarat(jadwal: Jadwal, tugas: list[Tugas]) -> list[tuple[int, int]]:
    """(iii) Pasangan (tugas, prasyarat) yang dilanggar (G7).

    Dilanggar bila sesi pertama tugas ditempatkan sebelum sesi terakhir prasyarat, atau tugas
    sudah dimulai padahal prasyarat masih punya sesi tidak terjadwal. Prasyarat selesai = terpenuhi.
    """
    aktif = {t.id: t for t in tugas if not t.selesai}
    pertama, terakhir = {}, {}
    for h, hari in enumerate(jadwal.hari):
        for j, s in enumerate(hari.sesi):
            posisi = (hari.tanggal, j)
            pertama.setdefault(s.tugas_id, posisi)
            terakhir[s.tugas_id] = posisi
    belum_tuntas = {d["tugas_id"] for d in jadwal.tidak_terjadwal}
    hasil = []
    for i, t in sorted(aktif.items()):
        if i not in pertama:
            continue
        for p in sorted(t.prasyarat):
            if p not in aktif or p == i:
                continue
            if p in belum_tuntas or p not in terakhir or pertama[i] < terakhir[p]:
                hasil.append((i, p))
    return hasil
