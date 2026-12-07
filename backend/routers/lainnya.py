"""Endpoint klasifikasi, pengaturan, dan jadwal."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import klasifikasi
from backend.db import KAPASITAS_BAWAAN, Pengaturan, get_db
from backend.deps import session_id
from backend.schemas import ClassifyKeluar, ClassifyMasuk, PengaturanData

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
def schedule(sid: str = Depends(session_id)):
    # Penjadwal (paket scheduler/) belum dibangun: menunggu docs/spesifikasi_penjadwal.md (Hari 8–14).
    raise HTTPException(501, "Penjadwal belum tersedia")
