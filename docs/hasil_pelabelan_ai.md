# Pelabelan t0051–t1913 dengan dua model AI

## Cara pelabelan

| | Lembar pelabel 1 | Lembar pelabel 2 |
|---|---|---|
| t0001–t0050 (percobaan) | Manusia (Pelabel 1) | Manusia (Pelabel 2) |
| t0051–t1913 (1.863 kalimat) | AI 1: Claude Opus 5.5 | AI 2: Claude Sonnet 5.5 |

- Tanggal: 6 Desember 2026.
- Masukan tiap AI hanya `docs/pedoman_label.md` (versi 0.1.1 beserta usulan aturan dari percobaan yang **belum disepakati**) dan daftar `id,kalimat`. Tiap AI tidak melihat label AI lain, label manusia, maupun `kunci_sementara.csv`.
- Tiap AI bekerja dalam 3 bagian berisi 621 kalimat, dan diminta melabeli tiap kalimat dengan penilaiannya sendiri, tanpa aturan kata kunci otomatis. Catatan diisi bila ragu.
- Tidak ada label AI yang diubah sesudahnya. Ke-50 label manusia tidak disentuh.

## Hasil

| Ukuran | Nilai |
|---|---|
| Cohen's Kappa, semua 1.913 baris | 0,963 (kesepakatan mentah 0,970) |
| Cohen's Kappa, AI 1 vs AI 2 saja (t0051–t1913) | 0,970 (kesepakatan mentah 0,976) |
| Cohen's Kappa manusia, percobaan 50 baris | 0,67 |
| Kalimat berbeda (perlu diputuskan) | 57 → `data/interim/kalimat_berbeda.csv` |
| Baris bercatatan (ragu) | AI 1: 205, AI 2: 119 |
| Kesepakatan AI dengan pengelompokan berkas sumber | 0,94 (kedua AI) |

Pasangan yang paling sering tertukar: PRA–TUL (15), ADM–PRA (8), ADM–KOM (8).

## Batasan yang wajib dinyatakan

1. **Ini bukan Kappa antarmanusia.** Proposal (Metode, langkah 2) menulis bahwa "dua anggota tim melabeli setiap kalimat secara independen". Bila label AI dipakai, ubah Metode agar menyebut dua model AI, nama dan versinya, serta perannya, dan laporkan Kappa manusia (0,67 pada 50 kalimat) dan Kappa AI secara terpisah. Jangan menyebut 0,96 sebagai kesepakatan antarpelabel manusia.
2. **Kedua model berasal dari keluarga yang sama** (Claude), sehingga kesalahannya cenderung searah. Kappa tinggi menunjukkan konsistensi, bukan kebenaran label. Kappa 0,97 jauh di atas Kappa manusia (0,67) pada pedoman yang sama.
3. **Validasi manusia disarankan.** `data/interim/lembar_validasi_manusia.csv` berisi 150 kalimat acak dari t0051–t1913 (random_state=42) dengan label kosong. Minta satu atau dua anggota tim melabelinya tanpa melihat label AI, lalu hitung Kappa manusia vs AI:

       python scripts/02_hitung_kappa.py data/interim/lembar_validasi_manusia.csv data/interim/lembar_pelabel1.csv

   (Skrip hanya membandingkan id yang terisi di kedua lembar, tetapi berkas `kalimat_berbeda.csv` dan `kappa_final.txt` akan ditimpa. Simpan dulu salinannya, atau jalankan sesudah langkah penggabungan.)
4. Usulan aturan yang dipakai AI belum disepakati tim. Bila tim menolak salah satunya, kalimat yang terkena perlu dicek ulang.

## Hasil validasi manusia (150 kalimat acak)

Dihitung dengan `python scripts/05_validasi_manusia.py data/interim/lembar_validasi_manusia.csv`. Satu anggota tim melabeli tanpa melihat label AI.

| Perbandingan | Kesepakatan | Kappa |
|---|---|---|
| Manusia vs AI 1 (Opus) | 0,867 | **0,832** |
| Manusia vs AI 2 (Sonnet) | 0,847 | **0,807** |
| AI 1 vs AI 2 (sampel yang sama) | 0,973 | 0,966 |

Kedua Kappa manusia–AI berada di atas ambang 0,61 ("hampir sempurna" menurut Landis & Koch untuk > 0,80) dan di atas Kappa antarmanusia pada percobaan (0,67). Label AI layak dipakai, dengan validasi ini dilaporkan di Metode.

Pola perbedaan (23 kalimat, `data/interim/validasi_berbeda.csv`):
- Dari 23 kalimat itu, 20 berupa kedua AI sepakat tetapi manusia memberi label lain. Paling banyak manusia memilih ADM (10 kalimat), misalnya "jadi pembawa acara pada malam keakraban" dan "baca tulisan blog tentang karier", yang menurut definisi pedoman masing-masing adalah KOM dan BEL. Ini menunjukkan ADM dipakai sebagai kategori sisa.
- Dokumen teknis ("susun readme proyek github", "susun spesifikasi kebutuhan perangkat lunak", "peta perjalanan pelanggan"): manusia memberi PRA, kedua AI memberi TUL. Ini perlu satu aturan tegas di pedoman.
- Persiapan cetak ("cek bleed dan margin", "siapkan file warna cmyk"): manusia memberi BEL, kedua AI memberi PRA.

Keterbatasan: validasi oleh satu orang. Bila waktu ada, pelabel kedua melabeli sampel yang sama agar Kappa antarmanusia pada 150 kalimat juga dapat dilaporkan.

Contoh kalimat untuk Metode: "Sebanyak 1.863 kalimat dilabeli secara independen oleh dua model bahasa (Claude Opus 5.5 dan Claude Sonnet 5.5) berdasarkan pedoman yang sama (κ = 0,970). Validasi terhadap label manusia pada 150 kalimat acak menghasilkan κ = 0,832 dan 0,807. Lima puluh kalimat pertama dilabeli oleh dua anggota tim (κ = 0,67) sebagai uji coba pedoman. Perbedaan label diputuskan melalui diskusi tim."
