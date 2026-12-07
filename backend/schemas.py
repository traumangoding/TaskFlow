"""Bentuk JSON permintaan dan respons API."""
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Kategori = Literal["BEL", "TUL", "PRA", "KOM", "ADM"]


class TugasMasuk(BaseModel):
    nama: str = Field(min_length=1, max_length=255)
    tenggat: datetime
    kepentingan: int = Field(ge=1, le=3)
    manfaat: int = Field(ge=1, le=3)
    durasi_menit: int = Field(gt=0, le=10_000)
    prasyarat_ids: list[int] = Field(default_factory=list)
    selesai: bool = False


class TugasKeluar(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nama: str
    kategori_prediksi: Kategori
    kategori_final: Kategori
    tenggat: datetime
    kepentingan: int
    manfaat: int
    durasi_menit: int
    selesai: bool
    prasyarat_ids: list[int]


class KoreksiMasuk(BaseModel):
    kategori: Kategori


class ClassifyMasuk(BaseModel):
    teks: str = Field(min_length=1, max_length=255)


class ClassifyKeluar(BaseModel):
    kategori: Kategori
    probabilitas: dict[str, float] | None = None


class PengaturanData(BaseModel):
    kapasitas_harian_menit: int = Field(ge=30, le=1440)
