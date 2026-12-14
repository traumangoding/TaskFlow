"""Struktur data penjadwal."""
from dataclasses import dataclass, field
from datetime import date

KAPASITAS_BAWAAN = 240
RENTANG_HARI = 30          # A5
BLOK_MAKS = 90             # B1, D5
BLOK_PENDEK = 25           # B6


@dataclass(frozen=True)
class Tugas:
    id: int
    nama: str
    kategori: str            # c(t): kategori_final
    tenggat: date            # D(t): tanggal saja (C1)
    kepentingan: int         # I(t) 1-3
    manfaat: int             # B(t) 1-3
    durasi_menit: int        # d(t) > 0
    prasyarat: frozenset[int] = frozenset()
    selesai: bool = False


@dataclass
class Sesi:
    tugas_id: int
    nama: str
    kategori: str
    sesi_ke: int
    dari: int
    durasi_menit: int
    berisiko_terlambat: bool = False


@dataclass
class Blok:
    kategori: str
    sesi: list[Sesi] = field(default_factory=list)

    @property
    def durasi_menit(self) -> int:
        return sum(s.durasi_menit for s in self.sesi)


@dataclass
class Hari:
    tanggal: date
    blok: list[Blok] = field(default_factory=list)

    @property
    def sesi(self) -> list[Sesi]:
        return [s for b in self.blok for s in b.sesi]

    @property
    def terpakai_menit(self) -> int:
        return sum(b.durasi_menit for b in self.blok)


@dataclass
class Jadwal:
    mulai: date
    kapasitas_harian_menit: int
    hari: list[Hari] = field(default_factory=list)
    peringatan: list[dict] = field(default_factory=list)
    tidak_terjadwal: list[dict] = field(default_factory=list)
    pengecualian: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Keluaran JSON sesuai spesifikasi bagian 6 (H1)."""
        return {
            "mulai": self.mulai.isoformat(),
            "kapasitas_harian_menit": self.kapasitas_harian_menit,
            "hari": [{
                "tanggal": h.tanggal.isoformat(),
                "terpakai_menit": h.terpakai_menit,
                "blok": [{"kategori": b.kategori, "durasi_menit": b.durasi_menit,
                          "sesi": [vars(s).copy() for s in b.sesi]} for b in h.blok],
            } for h in self.hari],
            "peringatan": self.peringatan,
            "tidak_terjadwal": self.tidak_terjadwal,
            "pengecualian": self.pengecualian,
        }
