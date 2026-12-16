# Panduan pemasangan purwarupa (untuk uji kebergunaan)

Tujuan: penguji dari luar tim bisa membuka satu tautan dan memakai TaskFlow AI (Gerbang 3).

## Bentuk aplikasi

Satu server menyajikan semuanya:

| Alamat | Isi |
|---|---|
| `/` | Halaman frontend (React hasil build) |
| `/api/...` | Endpoint backend yang dipakai frontend (`/api/tasks`, `/api/schedule`, …) |
| `/docs` | Dokumentasi API |

Basis data: MySQL (sesuai proposal). Tanpa `DATABASE_URL`, server memakai SQLite di dalam
kontainer, yang datanya hilang bila kontainer dibuat ulang.

Tiap penguji otomatis mendapat sesi sendiri lewat peramban, jadi data antarpenguji tidak bercampur.

## Pilihan tempat memasang

Tim yang memilih, karena terkait akun dan biaya. Ketiganya memakai `Dockerfile` di akar repositori.

| Pilihan | Cocok bila | Langkah singkat |
|---|---|---|
| **A. VPS / server kampus** | Ada mesin Linux dengan Docker | `docker compose up -d --build` (aplikasi + MySQL sekaligus) |
| **B. Layanan PaaS** (mis. Railway, Render, Fly.io) | Tidak ada server; butuh HTTPS otomatis | Hubungkan repositori, pilih *Dockerfile*, tambahkan MySQL dari layanan yang sama, isi `DATABASE_URL` |
| **C. Laptop anggota + terowongan** (mis. Cloudflare Tunnel, ngrok) | Darurat atau uji singkat | Jalankan seperti A di laptop, lalu buka terowongan ke port 8000. Laptop harus menyala selama uji |

Saran: **B** bila ada akun dengan kuota gratis atau dana, karena HTTPS dan alamat tetap langsung tersedia.
**A** bila kampus menyediakan server.

### A. VPS dengan Docker Compose

```bash
git clone <repo> && cd TaskFlow
git checkout claude/inspiring-keller-zob8u4      # atau main setelah digabung
cp .env.contoh .env                               # lalu ganti kedua sandi di .env
docker compose up -d --build
docker compose logs -f app                        # tunggu "Uvicorn running"
```

Buka `http://<alamat-server>:8000`. Skema tabel dibuat otomatis dari `backend/schema.sql` saat MySQL pertama kali dijalankan.

### B. Layanan PaaS

1. Buat proyek baru dari repositori GitHub; layanan akan mendeteksi `Dockerfile`.
2. Tambahkan basis data MySQL dari layanan yang sama.
3. Isi variabel lingkungan aplikasi:
   `DATABASE_URL=mysql+pymysql://<user>:<sandi>@<host>:<port>/<nama_db>?charset=utf8mb4`
4. Port: image membaca variabel `PORT` dari layanan (bawaan 8000).
5. Tabel, termasuk batasan `CHECK` (kapasitas 90–1.440, kepentingan dan manfaat 1–3), dibuat otomatis
   saat aplikasi pertama kali mulai. `backend/schema.sql` tidak perlu dijalankan.

## Periksa setelah dipasang

1. `https://<alamat>/api/health` menjawab `{"status":"ok", ...}`.
2. Buka `https://<alamat>` dari HP dan laptop yang berbeda. Tambah satu tugas di HP; tugas itu **tidak**
   boleh terlihat di laptop (sesi terpisah).
3. Dari komputer pengembang, jalankan uji ujung ke ujung terhadap alamat itu:

   ```bash
   cd frontend && FRONTEND_URL=https://<alamat> node e2e/alur.mjs
   ```

4. Sebelum uji kebergunaan, hapus data percobaan, atau biarkan saja: data tiap penguji terpisah per sesi.

## Catatan

- **Sudah diuji di sini:** aplikasi dijalankan hanya dari berkas yang disalin `Dockerfile` (backend, ml, scheduler,
  model aplikasi, frontend hasil build), lalu uji ujung ke ujung lulus terhadap satu server itu.
  `docker-compose.yml` lolos `docker compose config`.
- **Belum diuji di sini:** `docker build` sampai selesai, karena gambar dasar tidak bisa diunduh dari lingkungan
  pengembangan ini (Docker Hub membatasi unduhan anonim). Bila hal yang sama terjadi saat memasang (galat 429),
  ganti `FROM node:22-slim` dan `FROM python:3.13-slim` dengan
  `public.ecr.aws/docker/library/node:22-slim` dan `public.ecr.aws/docker/library/python:3.13-slim`.
- Jangan commit `.env`; berkas itu sudah ada di `.gitignore`.
- Ukuran image cukup besar (scikit-learn, pandas, matplotlib). Bila layanan membatasi ukuran,
  `matplotlib`, `scipy`, dan `pytest` tidak dibutuhkan server dan bisa dibuang dari image.
