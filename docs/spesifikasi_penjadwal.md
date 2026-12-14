# Spesifikasi Penjadwal TaskFlow AI

Versi 1.0 · 14 Desember 2026 · Status: **disetujui tim** (A1–H2)

Dokumen ini mengunci aturan penjadwal sebelum paket `scheduler/` dan `simulation/` ditulis. Ubah hanya dengan alasan tertulis di bagian [Riwayat perubahan](#9-riwayat-perubahan).
Isian keputusan (40 butir, kode A1–H2) ada di [Lampiran](#10-lampiran-isian-formulir-keputusan): 39 Ya, 1 Tidak (A3). Isian disusun berdasarkan tujuan penelitian, yaitu:
1. mengurangi perpindahan kategori lewat *task batching*;
2. nol pelanggaran prasyarat;
3. lebih sedikit tugas terlambat dibanding baseline;
4. perbandingan dengan baseline yang adil;
5. aturan cukup sederhana untuk selesai di Minggu 2–3.

Proposal (halaman 7–8) tetap menjadi acuan. Dokumen ini hanya memutuskan kasus yang belum diatur proposal.

## 1. Masukan

| Simbol | Kolom `tugas` | Keterangan |
|---|---|---|
| c(t) | `kategori_final` | BEL, TUL, PRA, KOM, ADM (prediksi model, bisa dikoreksi pengguna) |
| D(t) | `tenggat` | Hanya **tanggalnya** yang dipakai; jam diabaikan (C1) |
| I(t) | `kepentingan` | 1–3 |
| B(t) | `manfaat` | Manfaat belajar, 1–3 |
| d(t) | `durasi_menit` | > 0 |
| P(t) | tabel `prasyarat` | Himpunan prasyarat; dijamin bebas siklus oleh backend (E4) |
| | `selesai` | Tugas selesai tidak dijadwalkan (D8) dan, sebagai prasyarat, dianggap terpenuhi (E3) |
| K | `pengaturan.kapasitas_harian_menit` | Bawaan 240, batas **90–1.440** menit, per `session_id` (A1–A3) |

## 2. Hari dan rentang (A4–A6)

- Hari penjadwalan h = 0, 1, 2, … dengan h = 0 adalah **hari ini** (tanggal saat `POST /schedule` dipanggil).
- Paling lama **30 hari** (h = 0 … 29). Setelah itu penjadwal berhenti; sesi yang tersisa masuk daftar tidak terjadwal (F2).
- Semua hari dijadwalkan, termasuk Sabtu dan Minggu, dengan kapasitas K yang sama.
- Jeda atau istirahat antarblok tidak dimodelkan (D7). Ini dinyatakan sebagai keterbatasan.

## 3. Pencicilan, persamaan (7) (B1–B6)

Dari proposal: tugas dengan d(t) > 90 menit dipecah menjadi n sesi

$$n = \left\lceil \frac{d(t)}{90} \right\rceil \tag{7}$$

dengan panjang sesi sama yang dibulatkan ke atas ke kelipatan 5 menit, dan sesi terakhir mengambil sisa. Sesi ke-k hanya dapat dikerjakan setelah sesi ke-(k−1).

Aturan pelaksanaan:

- **B1.** d(t) ≤ 90 menjadi satu sesi berdurasi d(t), tanpa pembulatan.
- **B3.** Untuk d(t) > 90: L = 5·⌈d(t)/(5n)⌉. Sesi 1 … n−1 berdurasi L, dan sesi n berdurasi d(t) − (n−1)·L.
  - Karena d(t)/n ≤ 90, berlaku L ≤ 90.
  - Karena d(t) > 90(n−1), sesi terakhir selalu ≥ 1 menit.
  - Jadi **setiap sesi ≤ 90 menit**.
- **B4, B5.** Sesi ke-k boleh dijadwalkan di hari yang sama dengan sesi ke-(k−1), asal sesudahnya.
- **B6.** Tugas < 25 menit **tidak** mendapat perlakuan khusus di algoritma: ia ikut digabung lewat batching (D4) dan penggabungan blok (D5). Bila di hari itu tidak ada sesi sekategori di sebelahnya, ia tetap menjadi blok pendek dan dicatat di `pengecualian`.

Mengapa kapasitas minimal 90 menit (A3): karena setiap sesi ≤ 90 menit, setiap sesi pasti muat di hari yang masih kosong. Dengan begitu tidak ada sesi yang tertunda selamanya, dan penjadwal pasti berhenti. Dengan batas lama (30 menit), sesi 70 menit tidak akan pernah muat.

## 4. Skor prioritas, persamaan (8)–(9) (C1–C5)

Dari proposal: pada hari h dengan sisa hari r = D(t) − h,

$$U(t,h) = 1 - \frac{\min(r, 7)}{7} \tag{8}$$

$$S(t,h) = w_1\,U(t,h) + w_2\,\frac{I(t)-1}{2} + w_3\,\frac{B(t)-1}{2}, \qquad w_1 + w_2 + w_3 = 1 \tag{9}$$

dengan w₁ = 0,5; w₂ = 0,3; w₃ = 0,2. Ketiga suku berada di rentang 0–1.

Aturan pelaksanaan:

- **C1.** r = (tanggal D(t) − tanggal hari ke-h) dalam hari kalender. Contoh: bila hari ini 14 Des dan tenggat 17 Des pukul 23.59, maka pada h = 0 nilai r = 3.
- **C2.** r dibatasi minimal 0: r = max(0, r). Tugas yang tenggatnya sudah lewat mendapat U = 1, tidak dianggap galat.
- **C3.** Bobot 0,5 / 0,3 / 0,2 **tidak disetel** pada skenario uji. Analisis sensitivitas bobot (bila ada) dilaporkan terpisah dari hasil utama.
- **C4.** S dihitung ulang di awal setiap hari h. Semua sesi dari tugas yang sama memakai skor tugasnya.
- **C5.** Urutan pemenang bila ada yang sama: S lebih besar → tanggal D(t) lebih awal → `id` tugas lebih kecil → nomor sesi k lebih kecil. Urutan ini dipakai di **setiap** pemilihan (D3, D4), sehingga hasil penjadwal deterministik.

## 5. Algoritma harian, aturan (c) dan (d) (D1–D8, E1–E3, F1–F2)

Sebuah sesi disebut **siap** pada suatu saat bila:
- **(D1, E1, E2, E3)** setiap prasyarat p ∈ P(t) sudah selesai, atau **semua** sesi p sudah ditempatkan sebelumnya, boleh di hari yang sama asal lebih awal; dan
- **(B4)** sesi ke-(k−1) dari tugas yang sama sudah ditempatkan sebelumnya.

```
untuk h = 0 .. 29:
    sisa ← K;  kategori_sebelumnya ← kosong          # batching tidak berlanjut antarhari
    hitung S(t, h) untuk semua tugas yang belum habis terjadwal (C4)
    ulangi:
        kandidat ← sesi siap dengan durasi ≤ sisa     # D6: sesi tidak dipecah lagi
        bila kandidat kosong: hentikan hari ini
        mendesak ← kandidat dengan r ≤ 1              # D2
        bila mendesak ada:            pilih terbaik(mendesak)                         # D3
        lain bila ada kandidat berkategori = kategori_sebelumnya: pilih terbaik(itu)   # D4
        lain:                         pilih terbaik(kandidat)                         # D4
        tempatkan sesi; sisa ← sisa − durasi; kategori_sebelumnya ← c(t)
    bila semua sesi sudah ditempatkan: selesai
sesi yang belum ditempatkan → tidak_terjadwal (F2)
```

`terbaik(X)` memakai urutan C5. Catatan:

- **D6.** Sesi yang tidak muat di sisa kapasitas tidak dipecah, tetapi sesi lain yang muat boleh mengisi sisa itu. Karena setiap sesi ≤ 90 ≤ K, setiap sesi siap pasti muat di awal suatu hari.
- **D5. Penggabungan blok** dilakukan setelah urutan sesi hari itu jadi. Sesi berurutan sekategori digabung ke blok yang sedang berjalan selama total durasinya ≤ 90 menit. Bila melebihi, mulai blok baru dengan kategori yang sama. Dua blok berurutan yang sekategori **tidak** dihitung sebagai perpindahan kategori (G4).
- **F1. Berisiko terlambat**: sesi yang ditempatkan pada tanggal setelah tanggal D(t), termasuk tugas yang tenggatnya sudah lewat sejak h = 0.
- **F2.** Sesi yang tidak tertempatkan dalam 30 hari masuk `tidak_terjadwal`, dan tugasnya ditandai berisiko terlambat.

## 6. Keluaran `POST /schedule` (H1–H2)

Jadwal tidak disimpan di basis data. Ia dihitung ulang dari tabel `tugas`, `prasyarat`, dan `pengaturan` setiap kali diminta.

```json
{
  "mulai": "2026-12-14",
  "kapasitas_harian_menit": 240,
  "hari": [
    {
      "tanggal": "2026-12-14",
      "terpakai_menit": 220,
      "blok": [
        {"kategori": "ADM", "durasi_menit": 20,
         "sesi": [{"tugas_id": 4, "nama": "bayar UKT", "sesi_ke": 1, "dari": 1, "durasi_menit": 20, "berisiko_terlambat": false}]}
      ]
    }
  ],
  "peringatan": [{"tugas_id": 9, "jenis": "berisiko_terlambat", "pesan": "Sesi terakhir 2026-12-19, tenggat 2026-12-18"}],
  "tidak_terjadwal": [{"tugas_id": 12, "sesi_ke": 3, "durasi_menit": 60}],
  "pengecualian": [{"tugas_id": 4, "jenis": "blok_pendek", "durasi_menit": 20}]
}
```

## 7. Baseline dan metrik simulasi (G1–G7)

**Baseline** (`schedule_baseline()`, keluaran berformat sama):
- **G1.** Tugas diurutkan menurut tanggal tenggat terdekat (seri → `id` terkecil). Prasyarat diabaikan, tidak ada pencicilan, tidak ada batching, dan setiap tugas menjadi satu blok sendiri tanpa penggabungan.
- **G2 (Ya, dengan catatan).** Tugas tetap utuh satu blok. Bila tidak muat di sisa kapasitas, tugas pindah ke hari berikutnya. Kapasitas diperlakukan sama seperti D6: tugas berikutnya dalam urutan yang muat boleh mengisi sisa. Ada dua catatan:
  1. **Tugas dengan d(t) > K** tidak akan pernah muat utuh. Tugas ini dimulai pada hari kosong berikutnya dan mengalir ke hari-hari sesudahnya, dengan potongan per hari maksimal K. Setiap potongan harian menjadi satu blok. Tanpa aturan ini, baseline tidak pernah berhenti.
  2. Batas 30 hari dan daftar `tidak_terjadwal` berlaku sama.
- **G3.** Kapasitas K sama dengan penjadwal utama di setiap skenario.

**Metrik**, dihitung oleh `simulation/simulate.py` untuk kedua metode:
- **(i) Perpindahan kategori (G4).** Jumlah pasangan blok berurutan **dalam satu hari** yang kategorinya berbeda. Pergantian antarhari tidak dihitung.
- **(G5)** Metrik (i) dihitung dengan **kategori sebenarnya** (label tim di skenario) sebagai hasil utama. Versi dengan kategori prediksi model dilaporkan sebagai tambahan.
- **(ii) Tugas terlambat (G6, Ya, dengan catatan).** Tugas dihitung terlambat bila sesi terakhirnya jatuh pada tanggal **setelah** tanggal tenggat. Catatan:
  1. Hari yang sama dengan tenggat dihitung tepat waktu, karena jam diabaikan (C1).
  2. Tugas di `tidak_terjadwal` dihitung terlambat.
  3. Tugas yang tenggatnya sudah lewat sejak h = 0 dihitung terlambat di kedua metode. Skenario sebaiknya tidak memuat tugas seperti ini.
- **(iii) Pelanggaran prasyarat (G7).** Jumlah pasangan (tugas, prasyarat) dengan sesi pertama tugas ditempatkan sebelum sesi terakhir prasyaratnya selesai. Urutan dibandingkan dengan (tanggal, posisi dalam hari). Target untuk penjadwal utama adalah 0.

## 8. Contoh hitung tangan

Skenario: hari ini **Senin, 14 Desember 2026** (h = 0), K = 240 menit.

| Tugas | Kategori | d(t) | Tenggat | I | B | Prasyarat |
|---|---|---|---|---|---|---|
| T1 tulis laporan praktikum | TUL | 200 | 17 Des | 3 | 2 | – |
| T2 baca jurnal untuk makalah | BEL | 60 | 16 Des | 2 | 3 | – |
| T3 tulis makalah bab 2 | TUL | 80 | 18 Des | 2 | 2 | T2 |
| T4 bayar UKT | ADM | 20 | 15 Des | 3 | 1 | – |
| T5 hubungi dosen pembimbing | KOM | 30 | 21 Des | 1 | 1 | – |

### 8.1 Pencicilan (7)

T1: n = ⌈200/90⌉ = ⌈2,22⌉ = 3. Lalu L = 5·⌈200/15⌉ = 5·⌈13,33⌉ = 5·14 = 70. Jadi sesinya **70 + 70 + 60** (sesi terakhir 200 − 2·70 = 60).
Tugas lain ≤ 90 menit, jadi masing-masing satu sesi.

### 8.2 Skor pada h = 0 (8)–(9)

| Tugas | r | U = 1 − min(r,7)/7 | 0,5·U | 0,3·(I−1)/2 | 0,2·(B−1)/2 | **S** |
|---|---|---|---|---|---|---|
| T1 | 3 | 4/7 = 0,5714 | 0,2857 | 0,3000 | 0,1000 | **0,6857** |
| T2 | 2 | 5/7 = 0,7143 | 0,3571 | 0,1500 | 0,2000 | **0,7071** |
| T3 | 4 | 3/7 = 0,4286 | 0,2143 | 0,1500 | 0,1000 | **0,4643** |
| T4 | 1 | 6/7 = 0,8571 | 0,4286 | 0,3000 | 0,0000 | **0,7286** |
| T5 | 7 | 0 | 0 | 0 | 0 | **0,0000** |

### 8.3 Hari 0 (Senin 14 Des), sisa 240

| Langkah | Sesi siap dan muat | Aturan | Dipilih | Sisa |
|---|---|---|---|---|
| 1 | T1·1, T2, T4, T5 (T3 belum siap: T2 belum terjadwal) | T4 mendesak (r = 1) → D2 | T4 (ADM, 20) | 220 |
| 2 | T1·1, T2, T5 | tidak ada yang mendesak dan tidak ada ADM; skor tertinggi T2 0,7071 → D4 | T2 (BEL, 60) | 160 |
| 3 | T1·1, T3 (siap: T2 sudah lebih awal, E1), T5 | tidak ada BEL; skor tertinggi T1 0,6857 | T1·1 (TUL, 70) | 90 |
| 4 | T1·2 (B5), T3, T5 | batching TUL: T1·2 (0,6857) > T3 (0,4643) | T1·2 (TUL, 70) | 20 |
| 5 | tidak ada yang muat (T1·3 60, T3 80, T5 30) | D6 | hari selesai | 20 |

Blok (D5): [ADM 20: T4] [BEL 60: T2] [TUL 70: T1·1] [TUL 70: T1·2]. T1·1 dan T1·2 tidak digabung karena 70 + 70 = 140 > 90.
T4 = 20 menit < 25 tanpa sesi ADM lain di hari itu, jadi dicatat di `pengecualian` (B6).

### 8.4 Hari 1 (Selasa 15 Des), sisa 240

Skor dihitung ulang (C4): T1 r = 2 → S = 0,5·5/7 + 0,3 + 0,1 = **0,7571**; T3 r = 3 → S = 0,5·4/7 + 0,15 + 0,1 = **0,5357**; T5 r = 6 → S = 0,5·1/7 = **0,0714**.

| Langkah | Sesi siap dan muat | Aturan | Dipilih | Sisa |
|---|---|---|---|---|
| 1 | T1·3, T3, T5 | awal hari, tidak ada kategori sebelumnya; skor tertinggi | T1·3 (TUL, 60) | 180 |
| 2 | T3, T5 | batching TUL | T3 (TUL, 80) | 100 |
| 3 | T5 | skor tertinggi | T5 (KOM, 30) | 70 |

Blok: [TUL 60: T1·3] [TUL 80: T3] [KOM 30: T5]. Semua sesi sudah ditempatkan.

### 8.5 Baseline untuk skenario yang sama

Urutan tenggat: T4 (15) → T2 (16) → T1 (17) → T3 (18) → T5 (21).
- **Hari 0:** T4 20 (sisa 220) → T2 60 (sisa 160) → T1 200 tidak muat, tunda → T3 80 muat (sisa 80; prasyarat diabaikan) → T5 30 (sisa 50).
- **Hari 1:** T1 200 sebagai satu blok (sisa 40).

### 8.6 Metrik

| Metrik | Penjadwal | Baseline |
|---|---|---|
| (i) Perpindahan kategori | Hari 0: ADM→BEL, BEL→TUL = 2; Hari 1: TUL→KOM = 1; **total 3** | Hari 0: ADM→BEL→TUL→KOM = 3; Hari 1: 0; **total 3** |
| (ii) Tugas terlambat | 0 (sesi terakhir T1 pada 15 Des ≤ 17 Des) | 0 |
| (iii) Pelanggaran prasyarat | 0 | 0 (kebetulan T2 sebelum T3) |

Skenario sekecil ini sengaja dipakai untuk menguji ketepatan perhitungan, bukan untuk menunjukkan keunggulan penjadwal.
Angka di 8.1–8.4 dijadikan **uji unit** di `scheduler/tests/`. Tabel ini juga memenuhi kriteria rencana Hari 8–10 ("tugas 200 menit menjadi 3 sesi (70+70+60), skor sesuai hitungan tangan").

## 9. Riwayat perubahan

| Versi | Tanggal | Perubahan | Alasan |
|---|---|---|---|
| 0.1 | 14 Des 2026 | Draf pertama dari isian formulir keputusan (40 butir: 39 Ya, 1 Tidak). Persamaan (7)–(9) disalin dari proposal hlm. 7–8. | Mengunci kasus tepi sebelum kode penjadwal ditulis |
| 0.1 | 14 Des 2026 | **A3:** batas bawah kapasitas harian 30 → **90 menit** (maksimal tetap 1.440). Backend sudah diubah: validasi API, ORM, `backend/schema.sql` (commit `a688285`). | Setiap sesi ≤ 90 menit; dengan kapasitas < 90 sebagian sesi tidak pernah muat dan penjadwal tidak berhenti |
| 0.1 | 14 Des 2026 | Catatan pelaksanaan untuk G2 (tugas lebih panjang dari K di baseline), G6 (hari tenggat dihitung tepat waktu; tidak terjadwal = terlambat), dan B6 (tugas pendek lewat batching, tanpa aturan khusus). Urutan seri C5 juga berlaku untuk D3/D4, dan batching dimulai ulang tiap hari. | Kasus yang tidak dijawab formulir, tetapi muncul saat menyusun contoh hitung tangan |
| 1.0 | 14 Des 2026 | Tim menyetujui seluruh butir A1–H2 beserta catatan pelaksanaan versi 0.1. Isi aturan tidak berubah. | Spesifikasi dikunci; kode `scheduler/` dan `simulation/` mengikuti versi ini |

## 10. Lampiran: isian formulir keputusan

Diisi berdasarkan tujuan penelitian. **Disetujui tim: ☑** (14 Des 2026, seluruh butir A1–H2 termasuk catatan B6, G2, G6). Perubahan isian sesudah ini → tambah baris di Riwayat perubahan.

| No | Keputusan (usulan bawaan) | Isian | Alasan |
|---|---|---|---|
| A1 | Kapasitas fokus harian bawaan 240 menit | Ya | 4 jam fokus realistis, sesuai proposal |
| A2 | Kapasitas dapat diubah pengguna, per `session_id` | Ya | Tiap penguji punya data sendiri |
| A3 | Kapasitas minimal 30, maksimal 1.440 menit | **Tidak → minimal 90, maksimal 1.440** | Sesi ≤ 90 menit harus selalu muat (bagian 3) |
| A4 | Penjadwalan mulai hari ini (h = 0) | Ya | |
| A5 | Rentang paling lama 30 hari | Ya | Cukup untuk satu periode tugas; menjamin algoritma berhenti |
| A6 | Semua hari dijadwalkan, termasuk akhir pekan | Ya | Mahasiswa bekerja di akhir pekan; aturan lebih sederhana |
| B1 | d(t) > 90 dipecah; ≤ 90 satu sesi | Ya | Persamaan (7) |
| B2 | n = ⌈d(t)/90⌉ | Ya | Persamaan (7) |
| B3 | Sesi sama panjang, kelipatan 5, sisa di sesi terakhir | Ya | Aturan (a) proposal |
| B4 | Sesi k setelah sesi k−1 | Ya | Aturan (a) proposal |
| B5 | Sesi k boleh di hari yang sama dengan k−1 | Ya | |
| B6 | Tugas < 25 menit digabung sekategori; bila tidak ada, blok pendek + pengecualian | Ya, dengan catatan | Dijalankan lewat D4/D5, tanpa aturan khusus (bagian 3) |
| C1 | r dalam hari kalender, jam diabaikan | Ya | Tenggat praktis berupa tanggal |
| C2 | r < 0 dibatasi 0, U maks 1 | Ya | Tugas lewat tenggat tetap paling mendesak |
| C3 | Bobot 0,5/0,3/0,2 tidak disetel pada skenario uji | Ya | Bobot yang disetel pada data uji membuat hasil bias |
| C4 | Skor dihitung ulang tiap hari | Ya | U bergantung pada h |
| C5 | Seri: tenggat terdekat, lalu ID terkecil | Ya | Hasil deterministik agar simulasi dapat diulang |
| D1 | Sesi dipilih bila semua prasyarat terjadwal lebih awal | Ya | Inti aturan (c) |
| D2 | Mendesak = r ≤ 1, dipilih dahulu | Ya | Inti aturan (c) |
| D3 | Beberapa mendesak → skor tertinggi | Ya | |
| D4 | Tidak mendesak → sekategori dahulu, lalu skor tertinggi | Ya | Kontribusi utama: mengurangi perpindahan kategori |
| D5 | Sesi berurutan sekategori digabung, maks 90 menit | Ya | |
| D6 | Sesi tidak dipecah lagi, ditunda; sesi lain boleh mengisi sisa | Ya | Sesi sudah ≤ 90 menit |
| D7 | Jeda antarblok tidak dimodelkan | Ya | Di luar lingkup; keterbatasan |
| D8 | Tugas selesai tidak dijadwalkan | Ya | |
| E1 | Prasyarat boleh di hari yang sama, asal lebih awal | Ya | |
| E2 | Prasyarat tercicil terpenuhi bila semua sesinya terjadwal | Ya | Menjamin nol pelanggaran prasyarat |
| E3 | Prasyarat selesai dianggap terpenuhi | Ya | |
| E4 | Siklus ditolak saat input | Ya | Sudah ada di backend |
| F1 | Sesi setelah tenggat ditandai berisiko terlambat | Ya | Aturan (d) |
| F2 | Tidak muat dalam 30 hari → berisiko terlambat + tidak terjadwal | Ya | |
| G1 | Baseline: tenggat terdekat, tanpa prasyarat/pencicilan/pengelompokan | Ya | Sesuai proposal |
| G2 | Baseline: tugas > 90 utuh; tidak muat → hari berikutnya | Ya, dengan catatan | Tugas d(t) > K mengalir ke hari berikutnya (bagian 7) |
| G3 | Kapasitas baseline sama | Ya | Perbandingan adil |
| G4 | Perpindahan = pasangan blok berurutan berbeda kategori dalam satu hari | Ya | Sederhana dan bisa dihitung tangan |
| G5 | Metrik pada kategori sebenarnya; prediksi sebagai tambahan | Ya | Kesalahan model tidak menyamarkan kinerja penjadwal |
| G6 | Terlambat bila sesi terakhir setelah tenggat | Ya, dengan catatan | Hari tenggat = tepat waktu; tidak terjadwal = terlambat (bagian 7) |
| G7 | Pelanggaran prasyarat per pasangan | Ya | |
| H1 | JSON hari → blok → sesi + peringatan | Ya | |
| H2 | Jadwal tidak disimpan, dihitung ulang | Ya | |
