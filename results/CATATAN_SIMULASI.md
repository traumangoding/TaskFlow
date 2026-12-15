# Status hasil simulasi (analisis.*, simulasi.csv, skenario_ringkasan.csv, grafik_selisih.png)

Dijalankan pada 50 skenario (s01–s50) dengan kategori yang sudah ditinjau tim
(`scenarios/tinjau_kategori.csv`, 70 tugas ditinjau, 23 kategori diubah; 15 Desember 2026).

Belum final: model klasifikasi masih dilatih dengan label pedoman v0.2. Pedoman v0.3 memindahkan
pembuatan diagram dari TUL ke PRA; 6 kalimat dataset (5 latih, 1 uji) belum dilabel ulang.
Jalankan ulang bila model diperbarui:

    python -m simulation.simulate && python -m simulation.analisis
