# Skenario simulasi

Simpan skenario asli sebagai `scenarios/s01.json`, `s02.json`, dst. (minimal 20, Gerbang 3).
Folder `scenarios/contoh/` hanya berisi contoh untuk menguji skrip; **jangan dilaporkan di artikel**.

Aturan menyusun (rencana Hari 15–18):
- 5–10 tugas per skenario, dari pengalaman semester nyata anggota tim. Bagi rata pembuatannya ke tiga anggota.
- `kategori` adalah kategori **sebenarnya** menurut pedoman v0.2, diisi tim, bukan hasil model.
- Kalimat `nama` jangan disalin dari `data/processed/train.csv` atau `test.csv`, karena itu kebocoran data. Validator memeriksanya.
- Variasikan isi skenario: ada yang berprasyarat, ada tugas > 90 menit, ada tenggat yang berdekatan, dan ada skenario yang padat (total durasi > kapasitas × jumlah hari menuju tenggat).
- Bobot penjadwal **tidak** disetel pada skenario ini (C3).

## Format

```json
{
  "id": "s01",
  "deskripsi": "Minggu UTS mahasiswa informatika semester 3",
  "penyusun": "A1",
  "kapasitas_harian_menit": 240,
  "tugas": [
    {"id": 1, "nama": "kerjakan laporan praktikum jarkom modul 4", "kategori": "TUL",
     "tenggat_hari": 3, "kepentingan": 3, "manfaat": 2, "durasi_menit": 200, "prasyarat": []},
    {"id": 2, "nama": "baca slide routing statis", "kategori": "BEL",
     "tenggat_hari": 2, "kepentingan": 2, "manfaat": 3, "durasi_menit": 45, "prasyarat": []}
  ]
}
```

| Kolom | Isi |
|---|---|
| `kapasitas_harian_menit` | Opsional, bawaan 240; 90–1.440 |
| `tenggat_hari` | Tenggat relatif: 0 = hari pertama jadwal, 3 = tiga hari kemudian |
| `kepentingan`, `manfaat` | 1–3 |
| `prasyarat` | Daftar `id` tugas dalam skenario yang sama; tanpa siklus |

Periksa sebelum menjalankan simulasi:

```bash
python -m simulation.simulate --cek
```

## Skenario penelitian s01–s50 (dari teks penyusun)

Teks asli dari tiap penyusun disimpan apa adanya di `sumber/` (ATW, KH, S, MEDT) sebagai bukti asal-usul.
JSON dibuat ulang dengan:

```bash
python -m simulation.konversi_skenario
```

| Nomor baru | Penyusun | Nomor asli |
|---|---|---|
| s01–s20 | ATW | s01–s20 |
| s21–s41 | KH | s01–s21 |
| s42 | S | s01 |
| s43–s50 | MEDT | s01–s08 |

Kolom tambahan (diabaikan simulasi, untuk pelaporan):

| Kolom | Isi |
|---|---|
| `id_asal`, `sumber` | Nomor skenario asli dan baris di berkas sumber |
| `kapasitas_perkiraan` | Kapasitas ditandai `*` oleh penyusun |
| `kapasitas_bawaan` | Kapasitas dikosongkan penyusun, diisi 240 (A3) |
| `perkiraan` (per tugas) | Kolom yang ditandai `*` (perkiraan, bukan catatan nyata) |

`tinjau_kategori.csv` berisi tugas yang kategorinya berbeda dengan prediksi model atau tidak
konsisten antarpenyusun. Tim mengisi `kategori_final` (sudah diisi 15 Desember 2026); pengonversi
memakai kategori itu dan menyimpan kategori asli penyusun di `kategori_penyusun`.
