# Frontend TaskFlow AI (React + Vite)

Versi fungsional sebelum desain Figma final. Semua fitur sudah tersambung ke backend;
tampilannya masih sementara.

## Menjalankan (pengembangan)

Butuh Node.js 20+ dan backend yang berjalan di port 8000 (lihat README utama).

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173, /api diteruskan ke http://localhost:8000
```

Backend di alamat lain: `BACKEND_URL=http://host:port npm run dev`.

## Build produksi

```bash
VITE_API_URL=https://alamat-backend npm run build   # hasil di dist/
```

Tambahkan alamat frontend ke `CORS_ORIGINS` di backend.

## Pengujian

```bash
npm test                          # uji unit (format tanggal, pesan galat)
node e2e/alur.mjs [folder_foto]   # uji ujung ke ujung; backend :8000 dan `npm run dev` harus berjalan
```

Uji ujung ke ujung mencakup: tebakan kategori AI beserta persentasenya, koreksi kategori,
prasyarat dan pencegahan siklus, tandai selesai, jadwal (pencicilan, peringatan terlambat),
validasi kapasitas 90–1440, isolasi sesi antarperamban, dan tampilan HP.

## Struktur

| Berkas | Isi |
|---|---|
| `src/api.js` | Semua panggilan API; header `X-Session-Id` |
| `src/sesi.js` | UUID sesi anonim di `localStorage` |
| `src/kategori.js` | Lima kategori (kode, nama, nama lengkap) |
| `src/format.js` | Format tanggal, durasi, sisa hari |
| `src/pages/Tugas.jsx` | Daftar tugas, saringan, tandai selesai, hapus |
| `src/components/FormTugas.jsx` | Form tambah/ubah, tebakan AI, koreksi kategori, prasyarat |
| `src/pages/Jadwal.jsx` | Jadwal per hari, blok fokus, peringatan, tidak terjadwal |
| `src/pages/Pengaturan.jsx` | Kapasitas harian, mulai sesi baru |
| `src/styles.css` | Seluruh gaya; **token desain di `:root`** |

## Menyesuaikan dengan desain Figma

1. Ganti nilai token di `:root` (`src/styles.css`): warna kategori, warna utama, huruf, radius, jarak.
2. Ubah tata letak per halaman di berkas `src/pages/` dan `src/components/`. Logika (pemanggilan
   API, validasi, alur koreksi) tidak perlu disentuh.
3. Jalankan ulang `node e2e/alur.mjs` untuk memastikan alurnya tetap jalan.

Warna kategori sekarang memakai palet Okabe-Ito, yang tetap terbedakan bagi penderita buta warna.
Setiap label kategori juga selalu menampilkan kodenya (BEL, TUL, …), jadi tidak bergantung pada warna saja.
