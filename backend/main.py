"""Aplikasi FastAPI TaskFlow AI. Jalankan dari akar repositori:

    uvicorn backend.main:app --reload

Variabel lingkungan: DATABASE_URL (MySQL; tanpa ini dipakai SQLite lokal), MODEL_PATH,
CORS_ORIGINS (dipisah koma; bawaan http://localhost:5173,http://localhost:3000),
FRONTEND_DIST (folder hasil `npm run build`; bawaan frontend/dist).

Setiap endpoint tersedia di dua alamat: tanpa awalan (mis. /tasks) dan dengan awalan /api
(mis. /api/tasks). Frontend memakai /api. Bila folder FRONTEND_DIST ada, halaman frontend
disajikan di / sehingga satu server cukup untuk backend dan frontend.
"""
import os
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend import klasifikasi
from backend.db import Base, engine
from backend.routers import lainnya, tasks


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)  # aman bila tabel sudah dibuat lewat backend/schema.sql
    klasifikasi.muat_model()  # muat model sekali saat aplikasi mulai
    yield


app = FastAPI(title="TaskFlow AI", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


sistem = APIRouter(tags=["sistem"])


@sistem.get("/health")
def health():
    return {"status": "ok", "model": klasifikasi.MODEL_PATH}


for r in (sistem, tasks.router, lainnya.router):
    app.include_router(r)
    app.include_router(r, prefix="/api", include_in_schema=False)


def pasang_frontend(aplikasi: FastAPI, folder: str) -> bool:
    """Sajikan frontend hasil build di / (dipasang paling akhir agar tidak menutupi endpoint API)."""
    if not os.path.isfile(os.path.join(folder, "index.html")):
        return False
    aplikasi.mount("/", StaticFiles(directory=folder, html=True), name="frontend")
    return True


pasang_frontend(app, os.environ.get("FRONTEND_DIST", "frontend/dist"))
