# Draf artikel: bagian klasifikasi kategori tugas

Draf siap tempel untuk artikel PKM-AI. Angka diambil dari `docs/hasil_model.md` bagian 5 dan `docs/hasil_pelabelan_ai.md` (15 Desember 2026). Bila model dilatih ulang, perbarui angkanya.

---

## Metode

### Pelabelan data

Dataset terdiri atas 1.913 kalimat tugas mahasiswa berbahasa Indonesia. Sepuluh kalimat yang nyaris identik dihapus, sehingga tersisa 1.903 kalimat. Setiap kalimat diberi satu dari lima kategori, yaitu Membaca dan Belajar (BEL), Menulis dan Menyusun Dokumen (TUL), Praktik dan Pengerjaan Teknis (PRA), Komunikasi dan Kolaborasi (KOM), serta Administrasi dan Urusan Rutin (ADM), berdasarkan pedoman pelabelan yang disusun tim.

Lima puluh kalimat pertama dilabeli secara independen oleh dua anggota tim sebagai uji coba pedoman (κ = 0,67), lalu pedoman diperbaiki berdasarkan perbedaan label. Sisanya, 1.863 kalimat, dilabeli secara independen oleh dua model bahasa, Claude Opus 5.5 dan Claude Sonnet 5.5, dengan pedoman yang sama (κ = 0,970). Untuk memeriksa kesesuaian label model dengan penilaian manusia, seorang anggota tim melabeli 150 kalimat acak tanpa melihat label model. Kesepakatan manusia dengan kedua model adalah κ = 0,832 dan κ = 0,807. Sebanyak 57 kalimat yang labelnya berbeda di antara kedua model diputuskan melalui diskusi tim.

Saat menyusun skenario simulasi, tim menemukan beberapa aturan pedoman yang belum konsisten. Pedoman direvisi (versi 0.3) dengan lima keputusan: membuat diagram termasuk PRA, latihan bersama orang lain termasuk BEL, mengecek pengumuman termasuk ADM, menjalankan tugas pada kegiatan lapangan atau kepanitiaan termasuk ADM, dan mengikuti briefing termasuk KOM. Sebanyak 18 kalimat yang terdampak dilabel ulang (15 pada data latih dan 3 pada data uji) tanpa mengubah pembagian data. Revisi ini didasarkan pada keputusan aturan, bukan pada kesalahan prediksi model. Distribusi akhir: BEL 438, ADM 393, PRA 384, TUL 357, dan KOM 331 kalimat.

### Pelatihan dan pemilihan model

Data dibagi 80:20 secara berstrata menjadi 1.522 kalimat latih dan 381 kalimat uji (random_state = 42). Tiga model dibandingkan: Multinomial Naive Bayes, SVM linear, dan regresi logistik. Fitur yang digunakan adalah TF-IDF n-gram kata, dengan tambahan n-gram karakter (2–5) sebagai pilihan. Pra-pemrosesan diuji dalam dua varian. Varian ringan terdiri atas *case folding*, penghapusan angka dan tanda baca, serta normalisasi kata tidak baku. Varian penuh menambahkan penghapusan *stopword* dan *stemming* Sastrawi. Hiperparameter dan varian pra-pemrosesan dipilih dengan GridSearchCV menggunakan validasi silang berstrata 5-lipatan pada data latih.

Aturan pemilihan ditetapkan sebelum data uji dibuka: model dengan akurasi validasi silang tertinggi dipilih, dan bila seri, model dengan F1 makro tertinggi. Data uji hanya digunakan untuk evaluasi akhir dan tidak dipakai untuk menyetel model.

## Hasil

Tabel 1. Akurasi validasi silang 5-lipatan pada data latih.

| Model | Akurasi CV | F1 makro CV |
|---|---|---|
| Multinomial Naive Bayes | 0,849 ± 0,012 | 0,848 |
| SVM linear | 0,865 ± 0,016 | 0,864 |
| **Regresi logistik** | **0,870 ± 0,014** | **0,868** |

Regresi logistik (C = 10, pra-pemrosesan penuh, TF-IDF kata dengan *sublinear tf*) memperoleh akurasi validasi silang tertinggi sehingga dipilih sebagai model akhir. Selisih akurasinya dengan SVM linear (0,005) lebih kecil dari simpangan baku antarlipatan, sehingga kedua model dapat dianggap setara.

Tabel 2. Kinerja pada data uji (n = 381).

| Model | Akurasi | Presisi makro | Recall makro | F1 makro |
|---|---|---|---|---|
| Multinomial Naive Bayes | 0,864 | 0,863 | 0,864 | 0,862 |
| SVM linear | 0,900 | 0,898 | 0,901 | 0,899 |
| **Regresi logistik (terpilih)** | **0,879** | **0,878** | **0,880** | **0,878** |

Model terpilih mencapai akurasi 87,9% dan F1 makro 0,878 pada data uji, melampaui target akurasi 85%. Nilai F1 tertinggi diperoleh kategori BEL (0,931), diikuti KOM (0,886), ADM (0,867), PRA (0,855), dan TUL (0,849). SVM linear memperoleh akurasi uji lebih tinggi (90,0%). Namun, model tidak diganti berdasarkan hasil uji agar estimasi kinerja tetap tidak bias.

Kesalahan terbanyak terjadi antara TUL dan PRA. Kedua kategori ini berbagi kata kerja seperti "buat", "susun", dan "rapikan", sehingga kalimat yang menyunting dokumen sering terbaca sebagai pekerjaan teknis, dan sebaliknya.

Regresi logistik juga digunakan sebagai model aplikasi karena menghasilkan probabilitas per kategori. Probabilitas ini ditampilkan kepada pengguna sebagai tingkat keyakinan klasifikasi. Pada kalimat tugas dalam 50 skenario simulasi, yang umumnya lebih panjang dan spesifik daripada kalimat dataset, model ini mengklasifikasikan 254 dari 299 tugas dengan benar (84,9%).

## Pembahasan dan keterbatasan (klasifikasi)

1. **Pemilihan model peka terhadap perubahan kecil.** Ketiga model berselisih kurang dari satu simpangan baku antarlipatan. Pada evaluasi sebelum revisi pedoman, regresi logistik terpilih dengan akurasi uji 0,895 (SVM 0,906). Pada putaran antara, ketika baru 16 dari 18 label yang direvisi, SVM terpilih dengan akurasi uji 0,908. Data uji dengan demikian telah digunakan tiga kali, dan seluruh putaran dilaporkan. Pada setiap putaran, SVM linear memperoleh akurasi uji tertinggi (0,900–0,908), sedangkan model terpilih berada pada rentang 0,879–0,908.
2. **Revisi label uji tidak menaikkan skor.** Pada label uji sebelum revisi, model akhir memperoleh akurasi 0,877, hampir sama dengan 0,879 pada label setelah revisi.
3. **Label sebagian besar dihasilkan model bahasa.** Kesepakatan antarmodel yang tinggi (κ = 0,970) menunjukkan konsistensi, bukan kebenaran label. Kedua model juga berasal dari keluarga yang sama. Validasi manusia dilakukan oleh satu orang pada 150 kalimat.
4. **Efek *stemming* tidak konsisten.** Pada Naive Bayes, *stemming* menurunkan akurasi validasi silang (0,836 vs 0,849), sedangkan pada SVM dan regresi logistik kedua varian setara. Kalimat tugas yang sangat pendek (median sekitar lima kata) membuat *stemming* berisiko menghapus pembeda penting, misalnya "pelajari" dan "belajar" yang sama-sama menjadi "ajar".
