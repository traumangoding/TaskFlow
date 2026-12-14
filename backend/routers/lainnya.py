"""Endpoint klasifikasi, pengaturan, dan jadwal."""
from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend import klasifikasi
from backend.db import KAPASITAS_BAWAAN, Pengaturan, Tugas, get_db
from backend.deps import session_id
from backend.schemas import ClassifyKeluar, ClassifyMasuk, PengaturanData
from scheduler import Tugas as TugasJadwal
from scheduler import susun_jadwal

router = APIRouter()


@router.post("/classify", response_model=ClassifyKeluar, tags=["klasifikasi"])
def classify(data: ClassifyMasuk):
    kategori, proba = klasifikasi.prediksi(data.teks)
    return ClassifyKeluar(kategori=kategori, probabilitas=proba)


@router.get("/settings", response_model=PengaturanData, tags=["pengaturan"])
def lihat_pengaturan(sid: str = Depends(session_id), db: Session = Depends(get_db)):
    p = db.get(Pengaturan, sid)
    return PengaturanData(kapasitas_harian_menit=p.kapasitas_harian_menit if p else KAPASITAS_BAWAAN)


@router.put("/settings", response_model=PengaturanData, tags=["pengaturan"])
def ubah_pengaturan(data: PengaturanData, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    p = db.get(Pengaturan, sid) or Pengaturan(session_id=sid)
    p.kapasitas_harian_menit = data.kapasitas_harian_menit
    db.add(p)
    db.commit()
    return data


@router.post("/schedule", tags=["jadwal"])
def schedule(mulai: date | None = Query(None, description="Hari h = 0; bawaan hari ini"),
             sid: str = Depends(session_id), db: Session = Depends(get_db)):
    """Susun jadwal multihari (docs/spesifikasi_penjadwal.md). Jadwal tidak disimpan (H2)."""
    baris = db.scalars(select(Tugas).where(Tugas.session_id == sid)).all()
    tugas = [TugasJadwal(id=t.id, nama=t.nama, kategori=t.kategori_final, tenggat=t.tenggat.date(),
                         kepentingan=t.kepentingan, manfaat=t.manfaat, durasi_menit=t.durasi_menit,
                         prasyarat=frozenset(t.prasyarat_ids), selesai=t.selesai) for t in baris]
    p = db.get(Pengaturan, sid)
    kapasitas = p.kapasitas_harian_menit if p else KAPASITAS_BAWAAN
    return susun_jadwal(tugas, mulai or date.today(), kapasitas).to_dict()
