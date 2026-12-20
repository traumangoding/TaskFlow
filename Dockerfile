# Gambar dasar diambil dari cermin resmi Docker di public.ecr.aws (menghindari batas unduhan Docker Hub, galat 429).
# Satu image berisi backend FastAPI + frontend React hasil build.
#   docker build -t taskflow-ai .
#   docker run -p 8000:8000 -e DATABASE_URL="mysql+pymysql://user:sandi@host/taskflow?charset=utf8mb4" taskflow-ai
# Tanpa DATABASE_URL dipakai SQLite di dalam kontainer (data hilang bila kontainer dihapus).

FROM public.ecr.aws/docker/library/node:22-slim AS frontend
WORKDIR /frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM public.ecr.aws/docker/library/python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
# Hanya paket server (tanpa pandas, matplotlib, pytest) agar image lebih kecil
COPY requirements-server.txt ./
RUN pip install --no-cache-dir -r requirements-server.txt
COPY backend/ backend/
COPY ml/ ml/
COPY scheduler/ scheduler/
COPY models/taskflow_app.joblib models/taskflow_app.joblib
COPY --from=frontend /frontend/dist frontend/dist
RUN useradd --create-home taskflow && chown -R taskflow /app
USER taskflow
EXPOSE 8000
# PORT diisi otomatis oleh sebagian layanan hosting (mis. Railway, Render)
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
