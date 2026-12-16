# Uji kebergunaan TaskFlow AI (SUS): draf protokol

Status: **draf untuk disetujui tim** (16 Desember 2026). Setelah disetujui, jangan ubah skenario
dan butir SUS di tengah pengujian, agar semua penguji mendapat perlakuan sama.

Jadwal rencana: persiapan selesai Hari 21 (20 Des), uji Hari 22–25 (21–24 Des), skor Hari 23–25.

## 1. Penguji

- **Jumlah:** 5–10 mahasiswa aktif. Usahakan minimal 8 agar rata-rata SUS cukup stabil.
- **Kriteria:**
  - Bukan anggota tim.
  - Tidak ikut menyusun dataset atau skenario simulasi.
  - Belum pernah melihat aplikasi.
- **Sebaran:** usahakan dari jurusan dan angkatan yang berbeda.
- **Data yang dicatat:** kode penguji (P01, P02, …), semester, dan perangkat (laptop/HP). Jangan catat nama, NIM, atau kontak di berkas hasil.
- **Waktu:** sekitar 20 menit per orang (5 menit pengantar, 10 menit tugas, 5 menit kuesioner).

## 2. Persiapan per penguji

1. Buka aplikasi di peramban penguji dari alamat purwarupa (`docs/panduan_pemasangan.md`).
2. Pastikan daftar tugas kosong. Bila tidak, buka **Pengaturan → Mulai sesi baru**.
3. Siapkan kartu skenario (bagian 4) dalam bentuk cetak atau di layar lain.
4. Siapkan pencatat waktu dan lembar pengamatan (bagian 6).

Seminggu sebelum uji, periksa lagi tebakan AI untuk ketujuh tugas di bagian 4. Bila model dilatih
ulang, tebakannya bisa berubah.

## 3. Naskah pengantar (dibacakan pemandu)

> Terima kasih sudah bersedia membantu. Yang diuji hari ini adalah aplikasinya, bukan kamu, jadi
> tidak ada jawaban yang salah. Kalau ada yang membingungkan, itu masukan berharga untuk kami.
>
> TaskFlow AI membantu menyusun jadwal belajar. Kamu menulis tugas, AI menebak jenis tugasnya,
> lalu aplikasi menyusun jadwal yang mengelompokkan tugas sejenis.
>
> Saya akan memberimu kartu berisi beberapa tugas mahasiswa. Kerjakan langkah-langkah di kartu
> sendiri. Silakan ucapkan apa yang kamu pikirkan sambil mengerjakan. Saya tidak akan membantu
> kecuali kamu benar-benar buntu. Setelah selesai, kamu mengisi kuesioner 10 butir.
>
> Tidak ada data pribadi yang kami simpan. Kamu boleh berhenti kapan saja. Apakah kamu bersedia?

Catat persetujuan lisan di lembar pengamatan sebelum mulai.

## 4. Kartu skenario (diberikan kepada penguji)

> Bayangkan ini daftar tugasmu minggu ini. Masukkan ke TaskFlow AI, lalu susun jadwalnya.
>
> | No | Tugas | Tenggat | Durasi | Kepentingan | Manfaat belajar |
> |---|---|---|---|---|---|
> | 1 | susun bab 2 laporan praktikum basis data | 3 hari lagi | 150 menit | Tinggi | Besar |
> | 2 | latihan soal kalkulus untuk kuis besok | besok | 60 menit | Tinggi | Besar |
> | 3 | unggah laporan praktikum ke LMS | 4 hari lagi | 15 menit | Tinggi | Sedikit |
> | 4 | diskusi pembagian tugas proyek dengan kelompok | 2 hari lagi | 45 menit | Sedang | Sedang |
> | 5 | bayar uang kas himpunan | 5 hari lagi | 10 menit | Rendah | Sedikit |
> | 6 | rancang tampilan halaman login di Figma | 5 hari lagi | 120 menit | Sedang | Besar |
> | 7 | baca jurnal untuk tinjauan pustaka | 6 hari lagi | 90 menit | Sedang | Besar |
>
> Langkah:
> 1. **(T1)** Masukkan ketujuh tugas di atas. Jam tenggat boleh dibiarkan seperti bawaan.
> 2. **(T2)** Tugas 3 baru bisa dikerjakan setelah tugas 1 selesai. Atur hal itu di aplikasi.
> 3. **(T3)** Periksa jenis (kategori) setiap tugas. Kalau menurutmu ada yang salah, ganti.
> 4. **(T4)** Kamu sudah membayar uang kas himpunan. Tandai tugas itu selesai.
> 5. **(T5)** Kamu hanya punya waktu belajar 3 jam sehari. Atur di aplikasi.
> 6. **(T6)** Buka jadwal, lalu jawab: hari apa kamu mengerjakan bagian terakhir tugas 1?
>    Adakah tugas yang berisiko terlambat?

Catatan untuk tim (tidak diberikan kepada penguji):

- **T1 dan T3:** tugas 3 saat ini ditebak AI sebagai **Menulis (TUL)**, padahal menurut pedoman masuk
  **Administrasi (ADM)**. Catat di kolom `koreksi_kategori` apakah penguji mengoreksinya tanpa diminta.
  Ini menunjukkan apakah fitur koreksi mudah ditemukan. Tebakan untuk enam tugas lainnya sesuai pedoman.
- **T2:** fitur prasyarat.
- **T4 dan T5:** fitur tandai selesai dan pengaturan kapasitas.
- **T6:** apakah penguji memahami tampilan jadwal. Bila semua langkah dikerjakan dengan benar
  (kapasitas 180 menit, tugas 5 selesai), penjadwal saat ini menghasilkan jadwal 3 hari. Tugas 1 dicicil
  2 × 75 menit, dan sesi terakhirnya jatuh pada **lusa** (hari ke-3, dihitung dari hari uji). **Tidak ada**
  tugas yang berisiko terlambat. Jawaban "lusa" dan "tidak ada" dihitung benar. Bila penguji salah
  memasukkan data, periksa jawabannya langsung di layar.

## 5. Kuesioner SUS (diisi penguji setelah T1–T6)

Skala: 1 = Sangat tidak setuju, 2 = Tidak setuju, 3 = Netral, 4 = Setuju, 5 = Sangat setuju.
Isi setiap butir; bila ragu, pilih 3.

| No | Pernyataan |
|---|---|
| 1 | Saya berpikir akan menggunakan sistem ini lagi. |
| 2 | Saya merasa sistem ini rumit untuk digunakan. |
| 3 | Saya merasa sistem ini mudah digunakan. |
| 4 | Saya membutuhkan bantuan dari orang lain atau teknisi dalam menggunakan sistem ini. |
| 5 | Saya merasa fitur-fitur sistem ini berjalan dengan semestinya. |
| 6 | Saya merasa ada banyak hal yang tidak konsisten (tidak serasi) pada sistem ini. |
| 7 | Saya merasa orang lain akan memahami cara menggunakan sistem ini dengan cepat. |
| 8 | Saya merasa sistem ini membingungkan. |
| 9 | Saya merasa tidak ada hambatan dalam menggunakan sistem ini. |
| 10 | Saya perlu membiasakan diri terlebih dahulu sebelum menggunakan sistem ini. |

Butir di atas mengikuti adaptasi SUS berbahasa Indonesia yang umum dirujuk (Sharfina & Santoso, 2016).
**Cocokkan dulu kata per kata dengan artikel aslinya**, lalu cantumkan sitasinya di daftar pustaka.
Jangan mengganti "sistem ini" dengan kata lain, karena kalimatnya sudah divalidasi dalam bentuk itu.

Dua pertanyaan terbuka sesudah SUS (tidak dihitung dalam skor):

1. Bagian mana yang paling membantu?
2. Bagian mana yang paling membingungkan atau perlu diperbaiki?

Formulir bisa dibuat di Google Forms dengan 10 pertanyaan skala linear 1–5 dalam urutan di atas.
Urutan butir tidak boleh diacak.

## 6. Lembar pengamatan (diisi pemandu)

Isi satu baris per penguji di `data/sus/jawaban_sus.csv`. Templatnya ada di
`data/sus/jawaban_sus_templat.csv`.

| Kolom | Isi |
|---|---|
| `penguji` | P01, P02, … |
| `tanggal`, `semester`, `perangkat` | mis. 2026-12-21, 3, laptop |
| `t1`–`t6` | `berhasil` (sendiri), `dibantu` (pemandu memberi petunjuk), atau `gagal` |
| `durasi_menit` | Waktu dari mulai T1 sampai selesai T6 |
| `koreksi_kategori` | `ya` bila penguji mengoreksi kategori tugas 3 tanpa diminta, `tidak` bila tidak |
| `q1`–`q10` | Jawaban SUS 1–5, disalin dari formulir |
| `catatan` | Komentar spontan, kebingungan yang teramati, jawaban dua pertanyaan terbuka (singkat) |

Aturan bantuan: pemandu baru membantu bila penguji diam atau buntu lebih dari 2 menit, atau
meminta bantuan. Tugas yang dibantu dicatat `dibantu`.

## 7. Menghitung hasil

```bash
python -m simulation.sus     # membaca data/sus/jawaban_sus.csv
```

Keluaran:

- `results/sus_skor.csv`: skor per penguji.
- `results/sus_ringkasan.md`: rata-rata ± simpangan baku, median, IK 95%, jumlah penguji ≥ 68, uji t satu sampel terhadap 68, dan rekap T1–T6.

Rumus (persamaan 10 proposal): butir ganjil menyumbang (x − 1), butir genap (5 − x); jumlahnya
dikali 2,5. Contoh hitung tangan ada di `simulation/tests/test_sus.py`.

**Cara melaporkan:** rata-rata ± simpangan baku dan IK 95%, dibandingkan dengan 68. Dengan 5–10
penguji, IK-nya lebar. Tulis "rata-rata di atas/di bawah 68" hanya bila IK-nya juga di atas/di bawah 68.

## 8. Keterbatasan yang ditulis di artikel

- Penguji sedikit dan direkrut dari lingkungan tim (*convenience sample*).
- Satu skenario buatan tim, satu kali pemakaian; SUS mengukur kesan pertama, bukan pemakaian jangka panjang.
- Tampilan yang diuji adalah versi yang dipakai saat uji. Catat apakah itu tampilan sementara atau desain Figma final.
