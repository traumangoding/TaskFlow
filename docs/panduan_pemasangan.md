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

### B. Railway (pilihan tim)

Repositori sudah berisi `railway.json`: Railway otomatis membangun dari `Dockerfile` dan memeriksa
`/api/health` sebelum versi baru dipakai.

1. Masuk ke railway.com dengan akun GitHub.
2. **New Project → Deploy from GitHub repo**, pilih repositori TaskFlow, lalu izinkan aksesnya.
3. Buka layanan aplikasi → **Settings → Source**: pilih branch `main`, atau
   `claude/inspiring-keller-zob8u4` bila belum digabung.
4. Di proyek yang sama: **New → Database → MySQL**.
5. Layanan aplikasi → **Variables → New Variable**:
   nama `DATABASE_URL`, nilai `${{MySQL.MYSQL_URL}}` (rujukan ke basis data, sandi tidak perlu diketik).
   Awalan `mysql://` diubah otomatis oleh backend ke `mysql+pymysql://`.
   Bila nama layanan basis datanya bukan `MySQL`, sesuaikan bagian itu.
6. **Settings → Networking → Generate Domain**. Alamatnya berbentuk `https://<nama>.up.railway.app`.
7. Tunggu tab **Deployments** berstatus aktif. Tabel dibuat otomatis saat aplikasi pertama kali mulai,
   termasuk batasan `CHECK`; `backend/schema.sql` tidak perlu dijalankan.

Bila build gagal, salin pesan galat dari **Deployments → Build Logs**.

### Layanan PaaS lain

Langkahnya sama: bangun dari `Dockerfile`, tambahkan MySQL, isi `DATABASE_URL`.
Image membaca variabel `PORT` dari layanan (bawaan 8000).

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
- **Sudah diuji di sini:** server dijalankan di venv bersih yang hanya berisi `requirements-server.txt`
  (paket yang dipakai `Dockerfile`), lalu uji ujung ke ujung lulus.
- **Belum diuji di sini:** `docker build` sampai selesai, karena Docker tidak tersedia di lingkungan pengembangan ini.
  Gambar dasar diambil dari `public.ecr.aws/docker/library/` untuk menghindari batas unduhan Docker Hub (galat 429).
- Jangan commit `.env`; berkas itu sudah ada di `.gitignore`.
- Image hanya memasang `requirements-server.txt` (tanpa pandas, matplotlib, pytest). `requirements.txt` tetap dipakai
  untuk pelatihan model, simulasi, dan uji.
