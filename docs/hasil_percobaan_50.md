# Hasil pelabelan percobaan (50 kalimat pertama, t0001–t0050)

Dihitung dengan `python scripts/02_hitung_kappa.py data/interim/lembar_pelabel1.csv data/interim/lembar_pelabel2.csv 50`.

| Ukuran | Nilai |
|---|---|
| Kalimat dibandingkan | 50 |
| Kesepakatan mentah | 0,74 (37/50) |
| Cohen's Kappa | **0,67** (ambang Gerbang 1: 0,61) |
| Baris dengan catatan | 0 di kedua lembar |

Kappa sudah di atas ambang, tetapi tipis: selisih 2–3 kalimat saja bisa menurunkannya ke bawah 0,61 pada data penuh.
Pasangan yang paling sering tertukar: BEL–PRA (4), ADM–KOM (3), PRA–TUL (2), ADM–PRA (2).

## 13 kalimat berbeda

Kolom "Menurut pedoman" adalah bacaan atas aturan v0.1.1, untuk bahan diskusi; keputusan tetap milik tim.

| id | Kalimat | P1 | P2 | Menurut pedoman | Dasar |
|---|---|---|---|---|---|
| t0018 | latihan menjawab soal studi kasus manajemen sumber daya manusia | PRA | BEL | BEL | Aturan abu-abu: "latihan soal buat UTS" → BEL |
| t0031 | latihan menulis kueri mongodb | PRA | BEL | BEL | Kalimat ini **tercantum sebagai contoh BEL** di pedoman |
| t0042 | latihan menghitung bunga majemuk | PRA | BEL | BEL | Aturan abu-abu: latihan → BEL |
| t0024 | minta tanda tangan dosen wali pada lembar KRS | KOM | ADM | KOM | Aturan abu-abu: "minta tanda tangan dosen" → KOM |
| t0029 | hitung harga pokok produksi bulan ini | ADM | PRA | PRA | Aturan abu-abu: "hitung proyeksi penjualan" → PRA |
| t0020 | tambah validasi di form pendaftaran peserta | TUL | PRA | PRA | Coding; "form" di sini formulir aplikasi, bukan dokumen |
| t0013 | isi lembar data praktikum dengan cermat | PRA | TUL | PRA? | Mencatat hasil praktikum; belum ada aturan |
| t0014 | perbaiki resleting tas yang rusak | ADM | PRA | ADM | Definisi ADM: "merawat barang" |
| t0037 | bimbing adik asuh dalam kegiatan mentoring | ADM | KOM | KOM | Berinteraksi dengan orang |
| t0022 | kunjungi stand pameran dan tanya penjelasan produk | ADM | KOM | KOM? | "tanya penjelasan" = interaksi; belum ada aturan |
| t0038 | ajukan pertanyaan di sesi q and a webinar | BEL | KOM | perlu aturan | "ikut seminar" → BEL, tetapi kata kerjanya bertanya (interaksi) |
| t0006 | tandai poin penting di slide pertemuan sepuluh | TUL | BEL | BEL? | Memahami materi; tidak menghasilkan dokumen |
| t0035 | bandingkan metode sorting merge dan quick | BEL | PRA | perlu aturan | Bisa memahami (BEL) atau eksperimen kode (PRA) |

## Temuan

1. **Lima dari 13 perbedaan sudah diatur pedoman** (t0018, t0031, t0042, t0024, t0029), dan Pelabel 1 terlibat di semuanya (4 dari 5 berupa latihan/hitung → PRA). Ini masalah pemahaman pedoman, bukan pedoman yang kabur: sebelum pelabelan penuh, kedua pelabel membaca ulang tabel kasus abu-abu.
2. **Tidak ada catatan sama sekali**, padahal pedoman mewajibkan catatan bila ragu. Catatan diperlukan saat diskusi kalimat berbeda nanti.
3. **Aturan baru yang perlu diputuskan** (usulan di `docs/pedoman_label.md`, bagian aturan tambahan): bertanya di acara belajar (t0038), membandingkan/menganalisis konsep (t0035), mencatat/menandai materi (t0006), mengisi lembar data praktikum (t0013).

## Agar Kappa final tetap jujur

Ke-50 kalimat ini sudah dibahas bersama, jadi pelabelnya tidak lagi independen. Jangan ubah label ke-50 baris ini setelah diskusi. Saat Kappa final, laporkan dua angka: semua baris, dan tanpa baris percobaan:

    python scripts/02_hitung_kappa.py data/interim/lembar_pelabel1.csv data/interim/lembar_pelabel2.csv
    python scripts/02_hitung_kappa.py data/interim/lembar_pelabel1.csv data/interim/lembar_pelabel2.csv --lewati 50

Perbedaan pada 50 baris ini tetap diselesaikan lewat `label_final` di `kalimat_berbeda.csv` pada langkah diskusi akhir.
