# Status hasil simulasi (analisis.*, simulasi.csv, skenario_ringkasan.csv, grafik_selisih.png)

SEMENTARA, belum untuk artikel. Dijalankan pada 50 skenario (s01–s50) sebelum tim meninjau
`scenarios/tinjau_kategori.csv`. Metrik utama `perpindahan_kategori` memakai kategori penyusun,
jadi hasil akan berubah bila ada kategori yang dikoreksi. Jalankan ulang setelah peninjauan:

    python -m simulation.simulate && python -m simulation.analisis
