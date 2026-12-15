# Hasil model klasifikasi (Minggu 2)

> **Pembaruan 15 Desember 2026:** label direvisi ke pedoman v0.3 dan model dilatih ulang. Hasil yang berlaku ada di **bagian 5**. Bagian 1–4 adalah hasil versi v0.2; berkasnya diarsipkan di `results/arsip_v02/`.

Data: `train.csv` 1.522 kalimat untuk pelatihan dan pemilihan model; `test.csv` 381 kalimat, dipakai **satu kali** setelah model dipilih (7 Desember 2026).
Validasi silang: 5-lipatan berstrata, `random_state=42`. Versi pustaka di `requirements.txt`.

Jalankan ulang:

    python -m pytest ml/tests -q
    python -m ml.train       # ±6 menit
    python -m ml.evaluate    # hanya bila results/.test_sudah_dipakai dihapus atau dengan --paksa

## 1. Pengaturan bawaan (pra-pemrosesan penuh, TF-IDF kata 1–2 gram)

| Model | Akurasi CV | F1 makro CV |
|---|---|---|
| Multinomial NB | 0,822 ± 0,008 | 0,818 ± 0,010 |
| SVM linear | 0,846 ± 0,015 | 0,843 ± 0,017 |

## 2. Setelah GridSearchCV (`results/cv_gridsearch.csv`, rincian `results/grid_*.csv`)

| Model | Akurasi CV | F1 makro CV | Parameter terbaik |
|---|---|---|---|
| Multinomial NB | 0,842 ± 0,016 | 0,839 | alpha=1,0; pra-pemrosesan ringan; TF-IDF kata |
| SVM linear | 0,861 ± 0,014 | 0,858 | C=1,0; ringan; kata + karakter, sublinear_tf |
| **Regresi logistik** | **0,865 ± 0,018** | **0,864** | C=3,0; ringan; kata + karakter, sublinear_tf |

**Model terpilih: regresi logistik**, karena akurasi CV-nya tertinggi. Selisihnya dengan SVM (0,005) lebih kecil dari simpangan baku antarlipatan, jadi keduanya praktis setara. Aturan pemilihan ditetapkan sebelum data uji dibuka.

### Penyimpangan dari proposal yang harus ditulis di Metode

1. **Stemming dan stopword Sastrawi menurunkan akurasi**, sehingga model akhir memakai pra-pemrosesan ringan: case folding, hapus angka dan tanda baca, normalisasi kata tidak baku. Akurasi CV terbaik per pilihan pra-pemrosesan:

   | Model | Penuh (stopword + stemming) | Ringan |
   |---|---|---|
   | NB | 0,823 | 0,842 |
   | SVM | 0,846 | 0,861 |
   | Regresi logistik | 0,844 | 0,865 |

   Dugaan penyebabnya: kalimat tugas sangat pendek (median ±5 kata), dan stemming menghapus pembeda penting. Contohnya "pelajari" dan "belajar" sama-sama menjadi "ajar", "perbaiki" menjadi "baik", sedangkan "latihan" (penanda BEL) menjadi "latih". Pilihan ini ditentukan lewat CV, bukan data uji.
2. **Ada tambahan fitur TF-IDF n-gram karakter (2–5)**, digabung dengan n-gram kata. Ini mengikuti rencana bila CV di bawah 85%.
3. **Regresi logistik ikut dibandingkan.** Rencana menyebutnya opsional. Keuntungannya, model ini punya `predict_proba` sehingga API dapat menampilkan tingkat keyakinan.
4. Pembobotan TF-IDF mengikuti implementasi scikit-learn (IDF dihaluskan, normalisasi L2), sedikit berbeda dari persamaan (2) di proposal.

## 3. Evaluasi pada data uji (`results/evaluasi_test.csv`)

| Model | Akurasi | Presisi makro | Recall makro | F1 makro |
|---|---|---|---|---|
| Multinomial NB | 0,890 | 0,888 | 0,889 | 0,888 |
| SVM linear | 0,906 | 0,904 | 0,905 | 0,904 |
| **Regresi logistik (terpilih)** | **0,895** | **0,893** | **0,894** | **0,893** |

**Target akurasi ≥ 85% tercapai.** Di data uji SVM sedikit lebih tinggi (0,906) dari model terpilih. Laporkan apa adanya: model tidak diganti berdasarkan skor uji, karena itu akan membuat skor uji bias. Selisih 4 kalimat dari 381 juga berada dalam rentang variasi CV.

Skor uji lebih tinggi dari skor CV (0,895 vs 0,865) karena model akhir dilatih pada seluruh 1.522 kalimat, sedangkan setiap lipatan CV hanya memakai sekitar 1.218 kalimat. Variasi pembagian juga berpengaruh.

Per kategori, model terpilih (`results/laporan_per_kategori.csv`):

| Kategori | Presisi | Recall | F1 | n |
|---|---|---|---|---|
| BEL | 0,953 | 0,943 | 0,948 | 87 |
| TUL | 0,849 | 0,861 | 0,855 | 72 |
| PRA | 0,868 | 0,868 | 0,868 | 76 |
| KOM | 0,875 | 0,926 | 0,900 | 68 |
| ADM | 0,919 | 0,872 | 0,895 | 78 |

Gambar matriks kebingungan: `results/matriks_kebingungan_regresi_logistik.png` (serta `_svm_linear` dan `_naive_bayes`).

## 4. Analisis kesalahan (`results/salah_prediksi.csv`, 40 dari 381)

- **TUL ↔ PRA adalah kebingungan terbesar** (5 + 5). Kalimat yang menyunting dokumen tanpa menulis isinya terbaca sebagai pekerjaan teknis, misalnya "rapikan footnote makalah sejarah" (TUL → PRA), "format ulang tabel hasil di lampiran" (TUL → PRA), dan "rapikan slide dengan satu gaya visual konsisten" (TUL → PRA). Sebaliknya, kalimat teknis yang memakai kata "tulis" atau "susun" diprediksi TUL: "tulis skrip migrasi tabel" (PRA → TUL), "susun jurnal penyesuaian di software akuntansi" (PRA → TUL). Kategori TUL dan PRA memang berbagi kata kerja seperti buat, susun, dan rapikan.
- **Pengumpulan dan berkas (ADM) tertukar dengan KOM**: "kumpulin karya ke google drive kelas" (ADM → KOM), "setor tugas fisik ke loker dosen" (ADM → KOM). Kata "kelas" dan "dosen" berbobot kuat untuk KOM.
- **Kata tidak baku yang belum dinormalisasi**: "ngumpulin jawaban fisika" (ADM → BEL). "ngumpulin" belum ada di kamus normalisasi, sedangkan "kumpulin" sudah ada.
- **Label yang tidak konsisten di data**: "tulis unit test untuk modul kalkulator" berlabel TUL, padahal "tulis skrip migrasi tabel" berlabel PRA. Begitu juga "backup file kuliah ke cloud" berlabel PRA, sedangkan "cadangkan data proyek ke hard disk eksternal" berlabel ADM. Sebagian kesalahan berasal dari label, bukan dari model. Label data uji **tidak diubah** setelah evaluasi; tulis ini sebagai keterbatasan.
- **Kalimat ambigu atau sangat singkat**: "volunteer usher mobilisasi" (KOM → ADM), "selesaikan bagian metodologi penelitian" (TUL → KOM).

Kata berbobot tertinggi per kategori (`results/kata_berbobot.csv`): BEL baca, pelajari, tonton, latihan · TUL tulis, susun, laporan · PRA hitung, data, uji, rancang · KOM tim, teman, kepada, hubungi, rapat, grup, dosen · ADM beli, ambil, cek, bayar, isi, belanja, kos.
Bobot fitur ini menunjukkan model memang bertumpu pada kata kerja utama, sejalan dengan prinsip pedoman. Satu pengecualian: kata "dosen" dan "teman" menarik prediksi ke KOM walaupun kata kerjanya administratif.

## 5. Revisi label pedoman v0.3 dan pelatihan ulang (15 Desember 2026)

**Alasan.** Saat meninjau kategori skenario simulasi, tim mengubah empat aturan pedoman (lihat Riwayat perubahan di `docs/pedoman_label.md`): membuat diagram → PRA, latihan bersama orang lain → BEL, cek pengumuman → ADM, menjalankan tugas di kegiatan lapangan atau kepanitiaan → ADM. Agar dataset konsisten dengan pedoman, 16 kalimat dilabel ulang (`data/interim/revisi_label_v03.csv`; 13 di data latih, 3 di data uji). Revisi ini berasal dari keputusan aturan, **bukan** dari melihat kesalahan model. Pembagian latih/uji tidak berubah.

**Prosedur.** `python scripts/06_revisi_label.py`, lalu `python -m ml.train` (aturan pemilihan sama: akurasi CV tertinggi), lalu `python -m ml.evaluate --paksa`. Data uji kini dipakai **dua kali** (v0.2 dan v0.3); keduanya dilaporkan.

### CV 5-lipatan setelah GridSearchCV (`results/cv_gridsearch.csv`)

| Model | Akurasi CV | F1 makro CV | Parameter terbaik |
|---|---|---|---|
| Multinomial NB | 0,847 ± 0,015 | 0,846 | alpha=0,3; ringan; kata + karakter |
| **SVM linear (terpilih)** | **0,868 ± 0,022** | **0,866** | C=1,0; ringan; kata + karakter, sublinear_tf |
| Regresi logistik | 0,867 ± 0,022 | 0,866 | C=3,0; ringan; kata + karakter |

Model terpilih berganti dari regresi logistik ke SVM linear karena aturan pemilihan (akurasi CV tertinggi). Selisihnya 0,0007, jauh di bawah simpangan baku antarlipatan, jadi keduanya praktis setara.

### Data uji (`results/evaluasi_test.csv`)

| Model | Akurasi | Presisi makro | Recall makro | F1 makro | Akurasi v0.2 (pembanding) |
|---|---|---|---|---|---|
| Multinomial NB | 0,861 | 0,861 | 0,862 | 0,859 | 0,890 |
| **SVM linear (terpilih)** | **0,908** | **0,906** | **0,909** | **0,907** | 0,906 |
| Regresi logistik | 0,898 | 0,896 | 0,898 | 0,896 | 0,895 |

Per kategori, model terpilih (`results/laporan_per_kategori.csv`): BEL F1 0,960 · TUL 0,883 · PRA 0,874 · KOM 0,913 · ADM 0,903. Salah prediksi 35 dari 381 (`results/salah_prediksi.csv`).

**Pemeriksaan kepekaan (apakah revisi label uji menaikkan skor?).** Model SVM v0.3 pada label uji lama (v0.2) mendapat 0,911, pada label baru 0,908. Model SVM v0.2 mendapat 0,906 pada label lama dan 0,903 pada label baru. Revisi tiga label uji hanya menggeser skor sekitar satu kalimat dan tidak menguntungkan model baru. Dari tiga kalimat uji yang dilabel ulang, model baru salah pada dua ("buat flowchart proses bisnis di draw io" → TUL, "latih kompak dengan tim paduan suara kampus" → KOM) dan benar pada satu ("volunteer usher mobilisasi" → ADM).

**Naive Bayes turun** (0,890 → 0,861) karena GridSearch memilih pengaturan lain (alpha 0,3 dengan fitur karakter). NB tidak dipilih di kedua versi, jadi ini tidak memengaruhi aplikasi.

**Akibat untuk aplikasi.** SVM linear tidak menghasilkan probabilitas. `POST /classify` tetap mengembalikan kategori, tetapi `probabilitas` bernilai `null`, sehingga antarmuka tidak bisa menampilkan tingkat keyakinan kecuali model dikalibrasi atau regresi logistik dipakai untuk aplikasi.

**Yang ditulis di Metode:** label direvisi satu kali setelah evaluasi pertama karena perubahan pedoman (bukan karena kesalahan model), data uji dipakai dua kali, dan hasil kedua versi dilaporkan beserta pemeriksaan kepekaan di atas.

