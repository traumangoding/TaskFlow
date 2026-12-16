# TaskFlow AI

Klasifikasi tugas mahasiswa (5 kategori) dan penjadwal berbasis kategori. PKM-AI Kelompok 11.

## Tahap 1: pelabelan data

Data: 1.913 kalimat tugas unik (`data/raw/todo_list_mahasiswa_final.md`, hanya-baca).
Label: `BEL` belajar, `TUL` menulis, `PRA` praktik, `KOM` komunikasi, `ADM` administrasi. Lihat `docs/pedoman_label.md`.

Semua skrip dijalankan dari akar repositori. Pasang dulu: `pip install -r requirements.txt`.

| Langkah | Siapa | Perintah / berkas | Hasil |
|---|---|---|---|
| 0. Buat lembar (sudah) | A1 | `python scripts/01_buat_lembar.py` | `data/interim/lembar_pelabel{1,2}.csv` |
| 1. Cek kalimat nyaris sama (sudah) | A1 | `python scripts/00_cek_nyaris_sama.py` | `data/interim/hapus_nyaris_sama.csv` (10 kalimat dibuang saat penggabungan) |
| 2. Putuskan pertanyaan terbuka di pedoman, kirim ke dosen | Semua | `docs/pedoman_label.md` | Pedoman v0.2 |
| 3. Percobaan: label 50 kalimat pertama, sendiri-sendiri | A1, A2 | `tools/alat_label.html` | 50 baris pertama tiap lembar terisi |
| 4. Kappa percobaan | A1 | `python scripts/02_hitung_kappa.py data/interim/lembar_pelabel1.csv data/interim/lembar_pelabel2.csv 50` | Kappa + `kalimat_berbeda_percobaan.csv`; perbaiki pedoman |
| 5. Pelabelan penuh, sendiri-sendiri | A1, A2 | `tools/alat_label.html`; cek: `python scripts/cek_lembar.py <lembar>` | Dua lembar lengkap |
| 6. Kappa final | A1 | perintah langkah 4 tanpa `50` | `kappa_final.txt`, `kalimat_berbeda.csv` |
| 7. Diskusikan kalimat berbeda, isi kolom `label_final` dan `alasan` | A1, A2, K | `data/interim/kalimat_berbeda.csv` | Semua baris berbeda punya `label_final` |
| 8. Gabungkan + cek Gerbang 1 | A1 | `python scripts/03_buat_tasks_labeled.py` | `data/processed/tasks_labeled.csv` |
| 9. Bagi 80:20 berstrata, SEKALI | A1 | `python scripts/04_bagi_data.py` | `train.csv`, `test.csv` |
| 10. Revisi label pedoman v0.3 (pembagian tidak berubah) | A1 | `python scripts/06_revisi_label.py` | 18 label di `tasks_labeled.csv`, `train.csv`, `test.csv` diganti sesuai `data/interim/revisi_label_v03.csv` |

### Alat pelabelan

Buka `tools/alat_label.html` di peramban (tanpa internet, tanpa server), pilih lembar sendiri, tekan `1`–`5` untuk memberi label.
Pekerjaan tersimpan otomatis di peramban, tetapi tetap tekan **Simpan CSV** secara berkala dan ganti berkas lembar di `data/interim/` dengan hasil unduhan.

Aturan independensi: pelabel tidak melihat lembar pelabel lain atau `data/interim/kunci_sementara.csv` (pengelompokan berkas sumber) sampai pelabelan selesai.
Bila repositori ini dibagikan ke pelabel, ingat bahwa `kunci_sementara.csv` ikut terbawa; bagikan lembar saja bila perlu.

## Tahap 2: model klasifikasi

```bash
python -m pytest ml/tests -q
python -m ml.train      # CV + GridSearchCV pada train.csv, simpan models/taskflow_clf.joblib (terpilih) dan models/taskflow_app.joblib (aplikasi)
python -m ml.evaluate   # evaluasi SEKALI pada test.csv
```

Hasil (label pedoman v0.3, 15 Desember 2026): regresi logistik terpilih (pra-pemrosesan penuh, TF-IDF kata), akurasi CV 0,870, akurasi uji 0,879; SVM linear sebagai pembanding, uji 0,900. Riwayat putaran dan hasil v0.2 (`results/arsip_v02/`) di `docs/hasil_model.md` bagian 5; draf artikel di `docs/draf_artikel_klasifikasi.md`.
Muat model dari akar repositori: `joblib.load("models/taskflow_app.joblib").predict(["bikin laporan praktikum"])`.

## Frontend (React)

```bash
cd frontend && npm install && npm run dev   # http://localhost:5173 (backend harus berjalan di :8000)
```

Halaman Tugas, Jadwal, dan Pengaturan sudah tersambung ke API. Tampilannya masih sementara
sampai desain Figma final; rincian dan cara menyesuaikannya di `frontend/README.md`.

## Pemasangan purwarupa dan uji kebergunaan

- **Satu server untuk semuanya:** backend menyajikan frontend hasil build di `/` dan API di `/api`.
  Pasang dengan `Dockerfile` (layanan PaaS) atau `docker compose up -d --build` (VPS, termasuk MySQL).
  Rinciannya ada di `docs/panduan_pemasangan.md`.
- **Uji kebergunaan (SUS):** protokol, kartu skenario, butir SUS, dan lembar pengamatan ada di
  `docs/uji_kebergunaan.md`. Skor dihitung dengan `python -m simulation.sus`.

## Backend (FastAPI + MySQL)

Siapkan basis data sekali (MySQL 8 atau MariaDB 10.6+):

```bash
mysql -u root -p < backend/schema.sql
mysql -u root -p -e "CREATE USER 'taskflow'@'localhost' IDENTIFIED BY 'ganti_sandi'; GRANT ALL ON taskflow.* TO 'taskflow'@'localhost';"
```

Jalankan dari akar repositori (model dimuat dari `models/taskflow_app.joblib`, regresi logistik dengan probabilitas):

```bash
export DATABASE_URL="mysql+pymysql://taskflow:ganti_sandi@localhost/taskflow?charset=utf8mb4"
uvicorn backend.main:app --reload
```

Tanpa `DATABASE_URL`, backend memakai SQLite lokal (`taskflow_dev.db`), cukup untuk mencoba UI. Dokumentasi interaktif: http://localhost:8000/docs.
Setiap permintaan ke `/tasks` dan `/settings` wajib membawa header `X-Session-Id` berisi UUID yang dibuat peramban sekali lalu disimpan di `localStorage`.

| Endpoint | Fungsi |
|---|---|
| `GET /health` | Cek layanan |
| `POST /classify` `{"teks"}` | Kategori + probabilitas per kategori |
| `POST /tasks` | Buat tugas; kategori diprediksi otomatis; prasyarat divalidasi (harus ada, satu sesi, tanpa siklus) |
| `GET /tasks`, `GET /tasks/{id}` | Daftar / detail tugas sesi ini |
| `PUT /tasks/{id}` | Ubah tugas; siklus diperiksa ulang; ganti nama = prediksi ulang, koreksi pengguna dipertahankan |
| `DELETE /tasks/{id}` | Hapus tugas beserta prasyarat yang menunjuknya |
| `PATCH /tasks/{id}/kategori` `{"kategori"}` | Koreksi kategori, dicatat di `koreksi_kategori` |
| `GET/PUT /settings` | Kapasitas fokus harian (bawaan 240 menit) |
| `POST /schedule?mulai=YYYY-MM-DD` | Jadwal multihari (hari → blok → sesi) + peringatan berisiko terlambat; `mulai` bawaan hari ini |

Uji (SQLite; atau MySQL lewat `TEST_DATABASE_URL`):

```bash
python -m pytest backend/tests -q
```

## Penjadwal

Paket Python murni `scheduler/`, dipakai oleh `POST /schedule` dan nanti oleh `simulation/simulate.py`. Aturannya di `docs/spesifikasi_penjadwal.md` v1.0.

| Modul | Isi |
|---|---|
| `scheduler/splitting.py` | Pencicilan, persamaan (7) |
| `scheduler/priority.py` | Urgensi dan skor prioritas, persamaan (8)–(9) |
| `scheduler/planner.py` | `susun_jadwal()`: urutan harian, batching, penggabungan blok, peringatan |
| `scheduler/baseline.py` | `schedule_baseline()`: tenggat terdekat, keluaran berformat sama |
| `scheduler/metrik.py` | Perpindahan kategori, tugas terlambat, pelanggaran prasyarat |

```bash
python -m pytest scheduler/tests -q   # contoh hitung tangan + 500 skenario acak
```

## Simulasi dan analisis statistik

Skenario asli: `scenarios/s01.json` … (minimal 20; format dan aturan di `scenarios/README.md`). `scenarios/contoh/` hanya untuk menguji skrip.

```bash
python -m simulation.simulate --cek   # validasi: format, siklus, kebocoran kalimat dari dataset
python -m simulation.simulate         # -> results/simulasi.csv, results/skenario_ringkasan.csv
python -m simulation.analisis         # -> results/analisis.csv, analisis.md, grafik_selisih.png
```

Penjadwal memakai kategori prediksi model (seperti aplikasi). Perpindahan kategori dihitung dengan kategori sebenarnya sebagai hasil utama (G5).
Uji: Shapiro-Wilk pada selisih → uji t berpasangan atau Wilcoxon, Cohen's d_z, koreksi Holm untuk dua metrik utama (perpindahan kategori, tugas terlambat).
