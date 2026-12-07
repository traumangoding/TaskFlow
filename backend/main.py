"""Aplikasi FastAPI TaskFlow AI. Jalankan dari akar repositori:

    uvicorn backend.main:app --reload

Variabel lingkungan: DATABASE_URL (MySQL; tanpa ini dipakai SQLite lokal), MODEL_PATH,
CORS_ORIGINS (dipisah koma; bawaan http://localhost:5173,http://localhost:3000).
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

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


@app.get("/health", tags=["sistem"])
def health():
    return {"status": "ok", "model": klasifikasi.MODEL_PATH}


app.include_router(tasks.router)
app.include_router(lainnya.router)
