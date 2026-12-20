"""Koneksi basis data dan model ORM (cerminan backend/schema.sql).

DATABASE_URL contoh MySQL: mysql+pymysql://taskflow:sandi@localhost:3306/taskflow?charset=utf8mb4
Awalan mysql:// (format Railway) diubah otomatis ke mysql+pymysql://.
Tanpa DATABASE_URL dipakai SQLite lokal (taskflow_dev.db), hanya untuk pengembangan dan uji.
"""
import os
from datetime import datetime

from sqlalchemy import (Boolean, CheckConstraint, DateTime, Enum, ForeignKey, Integer, SmallInteger, String,
                        create_engine, event, func)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker

KATEGORI = ("BEL", "TUL", "PRA", "KOM", "ADM")
KAPASITAS_BAWAAN = 240



def rapikan_url(url: str) -> str:
    """Terima URL MySQL apa adanya dari layanan hosting (mis. MYSQL_URL Railway: mysql://...)."""
    if url.startswith("mysql://"):
        url = "mysql+pymysql://" + url[len("mysql://"):]
    if url.startswith("mysql+pymysql://") and "charset=" not in url:
        url += ("&" if "?" in url else "?") + "charset=utf8mb4"
    return url


DATABASE_URL = rapikan_url(os.environ.get("DATABASE_URL", "sqlite:///taskflow_dev.db"))


def buat_engine(url: str):
    if url.startswith("sqlite"):
        engine = create_engine(url, connect_args={"check_same_thread": False})

        @event.listens_for(engine, "connect")
        def _fk_on(dbapi_conn, _):  # SQLite mematikan foreign key secara bawaan
            dbapi_conn.execute("PRAGMA foreign_keys=ON")
        return engine
    return create_engine(url, pool_pre_ping=True, pool_recycle=3600)


engine = buat_engine(DATABASE_URL)
SessionLokal = sessionmaker(bind=engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


EnumKategori = Enum(*KATEGORI, name="kategori", native_enum=True)


class Prasyarat(Base):
    __tablename__ = "prasyarat"
    tugas_id: Mapped[int] = mapped_column(ForeignKey("tugas.id", ondelete="CASCADE"), primary_key=True)
    prasyarat_id: Mapped[int] = mapped_column(ForeignKey("tugas.id", ondelete="CASCADE"), primary_key=True)
    __table_args__ = (CheckConstraint("tugas_id <> prasyarat_id", name="ck_prasyarat_diri"),)


class Tugas(Base):
    __tablename__ = "tugas"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(String(36), index=True)
    nama: Mapped[str] = mapped_column(String(255))
    kategori_prediksi: Mapped[str] = mapped_column(EnumKategori)
    kategori_final: Mapped[str] = mapped_column(EnumKategori)
    tenggat: Mapped[datetime] = mapped_column(DateTime)
    kepentingan: Mapped[int] = mapped_column(SmallInteger)
    manfaat: Mapped[int] = mapped_column(SmallInteger)
    durasi_menit: Mapped[int] = mapped_column(Integer)
    selesai: Mapped[bool] = mapped_column(Boolean, default=False)
    dibuat: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    prasyarat: Mapped[list["Prasyarat"]] = relationship(
        foreign_keys=[Prasyarat.tugas_id], cascade="all, delete-orphan", passive_deletes=True, lazy="selectin")

    __table_args__ = (
        CheckConstraint("kepentingan BETWEEN 1 AND 3", name="ck_kepentingan"),
        CheckConstraint("manfaat BETWEEN 1 AND 3", name="ck_manfaat"),
        CheckConstraint("durasi_menit > 0", name="ck_durasi"),
    )

    @property
    def prasyarat_ids(self) -> list[int]:
        return sorted(p.prasyarat_id for p in self.prasyarat)


class KoreksiKategori(Base):
    __tablename__ = "koreksi_kategori"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tugas_id: Mapped[int] = mapped_column(ForeignKey("tugas.id", ondelete="CASCADE"))
    kategori_prediksi: Mapped[str] = mapped_column(EnumKategori)
    kategori_koreksi: Mapped[str] = mapped_column(EnumKategori)
    waktu: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class Pengaturan(Base):
    __tablename__ = "pengaturan"
    session_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    kapasitas_harian_menit: Mapped[int] = mapped_column(Integer, default=KAPASITAS_BAWAAN)
    __table_args__ = (CheckConstraint("kapasitas_harian_menit BETWEEN 90 AND 1440", name="ck_kapasitas"),)


def get_db():
    db = SessionLokal()
    try:
        yield db
    finally:
        db.close()
