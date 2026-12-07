"""CRUD tugas, validasi prasyarat, dan koreksi kategori."""
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend import klasifikasi
from backend.db import KoreksiKategori, Prasyarat, Tugas, get_db
from backend.deps import session_id
from backend.graf import cari_siklus
from backend.schemas import KoreksiMasuk, TugasKeluar, TugasMasuk

router = APIRouter(prefix="/tasks", tags=["tugas"])


def _ambil(db: Session, sid: str, tugas_id: int) -> Tugas:
    t = db.get(Tugas, tugas_id)
    if t is None or t.session_id != sid:
        raise HTTPException(404, f"Tugas {tugas_id} tidak ditemukan")
    return t


def _validasi_prasyarat(db: Session, sid: str, tugas_id: int | None, prasyarat_ids: list[int]) -> list[int]:
    ids = sorted(set(prasyarat_ids))
    if tugas_id is not None and tugas_id in ids:
        raise HTTPException(422, "Tugas tidak boleh menjadi prasyarat dirinya sendiri")
    ada = set(db.scalars(select(Tugas.id).where(Tugas.session_id == sid, Tugas.id.in_(ids)))) if ids else set()
    hilang = [i for i in ids if i not in ada]
    if hilang:
        raise HTTPException(422, f"Prasyarat tidak ditemukan: {hilang}")
    if tugas_id is not None:  # tugas baru tidak mungkin membentuk siklus: belum ada yang bergantung padanya
        tepi: dict[int, set[int]] = {}
        for t_id, p_id in db.execute(select(Prasyarat.tugas_id, Prasyarat.prasyarat_id)
                                     .join(Tugas, Tugas.id == Prasyarat.tugas_id).where(Tugas.session_id == sid)):
            tepi.setdefault(t_id, set()).add(p_id)
        tepi[tugas_id] = set(ids)
        siklus = cari_siklus(tepi)
        if siklus:
            raise HTTPException(422, f"Prasyarat membentuk siklus: {' -> '.join(map(str, siklus + [siklus[0]]))}")
    return ids


@router.post("", response_model=TugasKeluar, status_code=201)
def buat_tugas(data: TugasMasuk, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    ids = _validasi_prasyarat(db, sid, None, data.prasyarat_ids)
    kategori, _ = klasifikasi.prediksi(data.nama)
    t = Tugas(session_id=sid, kategori_prediksi=kategori, kategori_final=kategori,
              **data.model_dump(exclude={"prasyarat_ids"}))
    t.prasyarat = [Prasyarat(prasyarat_id=i) for i in ids]
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


@router.get("", response_model=list[TugasKeluar])
def daftar_tugas(sid: str = Depends(session_id), db: Session = Depends(get_db)):
    return db.scalars(select(Tugas).where(Tugas.session_id == sid).order_by(Tugas.id)).all()


@router.get("/{tugas_id}", response_model=TugasKeluar)
def lihat_tugas(tugas_id: int, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    return _ambil(db, sid, tugas_id)


@router.put("/{tugas_id}", response_model=TugasKeluar)
def ubah_tugas(tugas_id: int, data: TugasMasuk, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    t = _ambil(db, sid, tugas_id)
    ids = _validasi_prasyarat(db, sid, tugas_id, data.prasyarat_ids)
    if data.nama != t.nama:
        kategori, _ = klasifikasi.prediksi(data.nama)
        dikoreksi = t.kategori_final != t.kategori_prediksi
        t.kategori_prediksi = kategori
        if not dikoreksi:  # koreksi pengguna dipertahankan
            t.kategori_final = kategori
    for k, v in data.model_dump(exclude={"prasyarat_ids"}).items():
        setattr(t, k, v)
    t.prasyarat = [Prasyarat(prasyarat_id=i) for i in ids]
    db.commit()
    db.refresh(t)
    return t


@router.delete("/{tugas_id}", status_code=204)
def hapus_tugas(tugas_id: int, sid: str = Depends(session_id), db: Session = Depends(get_db)):
    t = _ambil(db, sid, tugas_id)
    db.delete(t)  # baris prasyarat yang menunjuk tugas ini ikut terhapus (ON DELETE CASCADE)
    db.commit()
    return Response(status_code=204)


@router.patch("/{tugas_id}/kategori", response_model=TugasKeluar)
def koreksi_kategori(tugas_id: int, data: KoreksiMasuk, sid: str = Depends(session_id),
                     db: Session = Depends(get_db)):
    t = _ambil(db, sid, tugas_id)
    db.add(KoreksiKategori(tugas_id=t.id, kategori_prediksi=t.kategori_prediksi, kategori_koreksi=data.kategori))
    t.kategori_final = data.kategori
    db.commit()
    db.refresh(t)
    return t
