# Status hasil simulasi (analisis.*, simulasi.csv, skenario_ringkasan.csv, grafik_selisih.png)

Dijalankan 15 Desember 2026 pada 50 skenario (s01–s50) dengan:
- kategori skenario hasil tinjauan tim dan pedoman v0.3 (`scenarios/tinjau_kategori.csv`, 71 tugas ditinjau, 23 berubah);
- model SVM linear yang dilatih ulang dengan label v0.3 (`docs/hasil_model.md` bagian 5).

Jalankan ulang bila kategori skenario atau model berubah:

    python -m simulation.simulate && python -m simulation.analisis
