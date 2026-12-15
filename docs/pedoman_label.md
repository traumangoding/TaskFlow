# Pedoman Pelabelan TaskFlow AI

Versi 0.3 (15 Desember 2026). Versi 0.2 (7 Desember 2026) disepakati setelah percobaan 50 kalimat dan diskusi 57 kalimat berbeda dan dipakai untuk dataset final; v0.3 mengubah aturan diagram (lihat Riwayat perubahan).

## Prinsip

1. Label satu kalimat dengan **satu** kategori saja.
2. Tentukan berdasarkan **kata kerja utama**: apa yang sebenarnya dilakukan mahasiswa, bukan topiknya. "Baca modul praktikum" itu membaca, bukan praktik.
3. Kalau ragu, pilih yang paling mungkin dan tulis alasannya di kolom `catatan`. Jangan dikosongkan.
4. Pelabel bekerja **sendiri**, tidak berdiskusi sebelum pelabelan selesai.

## Kategori

### BEL: Membaca dan belajar

Memahami materi atau menyiapkan diri (membaca, menonton, menghafal, latihan untuk persiapan, ikut seminar). Tidak menghasilkan produk yang dikumpulkan.

Contoh: tonton pembahasan latihan soal olimpiade | baca bab tentang teori produksi mikroekonomi | pelajari konsep normalisasi basis data | pelajari teori warna untuk poster | ulang materi hukum Newton sebelum kuis | pelajari model OSI layer per layer | latihan menulis kueri mongodb | baca panduan APA untuk sitasi

### TUL: Menulis dan menyusun dokumen

Menghasilkan tulisan atau dokumen: laporan, makalah, proposal, esai, slide presentasi, notulen, surat. Diagram **tidak** termasuk di sini walaupun nanti dimasukkan ke laporan (lihat PRA).

Contoh: susun ringkasan dokumen hukum untuk tugas kewarganegaraan | tulis user story untuk fitur login | susun timeline proyek | tulis surat lamaran magang untuk perusahaan teknologi | susun proposal penelitian dosen pembimbing | bikin laporan kegiatan magang mingguan | buat laporan pertanggungjawaban kegiatan

### PRA: Praktik dan pengerjaan teknis

Mengerjakan sesuatu yang hasilnya berupa karya, hitungan, atau kerja praktik, bukan tulisan: soal hitungan yang dikumpulkan, olah data, coding, desain, praktikum, eksperimen, membuat diagram dan rancangan (UML, ERD, flowchart, diagram alir, wireframe, mockup).

Contoh: gambar diagram use case sistem perpustakaan | jalankan eksperimen pendulum di laboratorium | atur kabel LAN di laboratorium | bangun anggaran kas untuk simulasi bisnis | coba tiga variasi palet warna untuk poster | beri anotasi pada gambar dataset | retouch foto potret di lightroom | merge cabang fitur ke main | rancang topologi jaringan kantor kecil

### KOM: Komunikasi dan kolaborasi

Berinteraksi dengan orang lain: menghubungi, membalas pesan atau email, rapat, diskusi, konsultasi, presentasi lisan.

Contoh: bagi tugas dan tenggat di papan kanban | cek kesiapan pembicara tiga hari sebelum acara | buat janji temu dengan dosen penguji | simulasi wawancara bersama teman dekat | latihan menjawab pertanyaan tentang kelemahan diri | ikut kumpul perdana divisi acara | buat grup chat baru untuk proyek akhir | berlatih bicara di depan cermin sebelum presentasi

### ADM: Administrasi dan urusan rutin

Urusan prosedural akademik atau pribadi: KRS, pembayaran, pendaftaran, berkas, perpanjangan, belanja, membersihkan, merawat barang.

Contoh: isi saldo kartu transportasi | daftar sidang skripsi lewat sistem | klaim diskon mahasiswa pada platform belajar | cek nilai semester di portal kampus | verifikasi data nilai di portal akademik | cairkan uang beasiswa di bank | mengisi survei evaluasi dosen di portal | perpanjang stnk sepeda motor

## Aturan kasus abu-abu

| Situasi | Label | Alasan |
|---|---|---|
| "latihan soal buat UTS", "latihan ngoding" | BEL | Tujuannya persiapan atau memahami |
| "kerjakan soal PR kalkulus", "hitung proyeksi penjualan" | PRA | Hasilnya jawaban atau hitungan yang dikumpulkan |
| "baca jurnal untuk makalah", "riset target pasar" | BEL | Aktivitas utamanya membaca atau mencari informasi |
| "tulis latar belakang makalah", "analisis SWOT kompetitor" (dalam bentuk dokumen) | TUL | Hasilnya tulisan |
| "bikin storyboard animasi", "cetak dummy kemasan", "rapikan tabel arus kas" | PRA | Hasilnya karya atau hitungan, bukan tulisan |
| "baca email dosen", "balas chat kelompok" | KOM | Ada interaksi dengan orang |
| "tulis email lamaran magang" | TUL | Kata kerja utamanya menulis dokumen |
| "kirim proposal", "download template laporan keuangan" | ADM | Pengumpulan atau pengurusan berkas |
| "kirim proposal ke dosen", "minta tanda tangan dosen" | KOM | Ada tujuan interaksi dengan orang tertentu |
| "zoom kelas online", "ikut seminar" | BEL | Menghadiri kuliah atau acara belajar |
| "ikut rapat panitia" | KOM | Berinteraksi dengan orang |
| "gambar diagram use case untuk laporan", "susun diagram erd", "buat flowchart proses bisnis", "gambar wireframe" | PRA | Membuat diagram adalah pekerjaan rancangan teknis, walaupun hasilnya ditempel di laporan atau slide (v0.3) |
| "pelajari diagram uml use case", "kuasai pemetaan ER diagram ke tabel" | BEL | Mempelajari diagram, bukan membuatnya |
| Tugas pribadi tanpa kategori jelas ("beli bensin", "minum vitamin") | ADM | Urusan rutin |

Sepuluh kalimat yang pernah ditaruh di kategori berbeda oleh anggota tim dipakai sebagai dasar aturan di atas. (Berkas `catatan_pembersihan.md` yang dirujuk versi sebelumnya belum ada di repositori; tambahkan bila masih disimpan.)

## Pertanyaan terbuka (diputuskan di v0.2: ketiga usulan diterima)

Ditemukan saat memeriksa data terhadap pedoman ini. Kategori di bawah adalah pengelompokan berkas sumber (`kategori_asal`), bukan label resmi.

1. **Latihan bicara sendirian.** 16 kalimat di kelompok Komunikasi berbentuk latihan, misalnya "berlatih bicara di depan cermin sebelum presentasi", "latihan menjawab pertanyaan tentang kelemahan diri", "rekam video perkenalan diri untuk seleksi". Contoh KOM di atas memuat dua kalimat seperti ini, padahal aturan abu-abu menyebut "latihan ... → BEL" dan definisi KOM mensyaratkan interaksi dengan orang. Usulan: latihan sendirian → BEL; latihan bersama orang lain ("latihan debat dengan tim", "simulasi wawancara bersama teman") → KOM.
2. **Diagram, flowchart, wireframe.** 11 kalimat di kelompok Menulis ("susun diagram erd untuk tugas basis data", "buat flowchart proses bisnis di draw io", "bikin rancangan wireframe low fidelity di kertas"), sedangkan aturan abu-abu menaruh "bikin storyboard animasi" di PRA. Usulan: diagram/rancangan yang menjadi bagian dokumen atau laporan → TUL; rancangan yang langsung dipakai untuk membangun karya (desain antarmuka, skema yang lalu dikodekan) → PRA. Apa pun keputusannya, tulis contohnya di tabel abu-abu. **Diganti di v0.3: semua pembuatan diagram → PRA**, tanpa melihat apakah diagram itu masuk ke dokumen.
3. **Kirim/kumpulkan.** Aturan sekarang sudah membedakan "kumpulkan tugas / unggah berkas" (ADM) dan "kirim ... ke orang tertentu" (KOM). Pastikan kedua pelabel memahaminya: ada 12 kalimat ADM dan 11 kalimat KOM yang diawali kirim/kumpul/unggah.

Aturan tambahan dicatat di bawah ini setelah pelabelan percobaan:

**Aturan dari percobaan 50 kalimat (κ = 0,67; lihat `docs/hasil_percobaan_50.md`). Disepakati di v0.2, kecuali bagian mencatat yang diperjelas di bawah.**

- Semua kalimat berawalan **latihan** (soal, menghitung, menulis kueri, ngoding) → BEL, kecuali latihan bersama orang lain (lihat pertanyaan terbuka 1). Hitungan yang dikerjakan untuk dikumpulkan atau dipakai ("hitung harga pokok produksi bulan ini") → PRA.
- **Mencatat atau menandai materi** untuk dipahami sendiri ("tandai poin penting di slide", "catat poin penting dari webinar") → BEL. Menulis catatan untuk orang lain (notulen) → TUL.
- **Bertanya atau berdiskusi langsung** ("ajukan pertanyaan di sesi q and a", "tanya penjelasan produk di stand", "bimbing adik asuh") → KOM, walaupun berlangsung di acara belajar. Hanya hadir dan menyimak → BEL.
- **Membandingkan atau menganalisis konsep** ("bandingkan metode sorting") → BEL bila tidak disebut hasil kerja; PRA bila ada uji/eksperimen ("uji kecepatan merge sort dan quick sort di kode"); TUL bila hasilnya dokumen ("tulis perbandingan ...").
- **Mengisi lembar data/hasil praktikum** → PRA (bagian dari kerja praktik). Mengisi formulir administratif → ADM.
- **Memperbaiki barang pribadi** (resleting, sepatu, charger) → ADM (merawat barang). Memperbaiki kode atau karya → PRA.
- **"Form" dalam kalimat coding** ("tambah validasi di form pendaftaran") adalah formulir aplikasi → PRA, bukan dokumen.

**Aturan dari diskusi 57 kalimat berbeda (v0.2; alasan per kalimat di `data/interim/kalimat_berbeda.csv`):**

- **Mencatat**: menandai materi untuk dipahami → BEL; menghasilkan catatan/ringkasan sebagai berkas ("ketik ulang catatan kuliah", "siapkan ringkasan bab", "bikin catatan perbaikan setelah bimbingan") → TUL.
- **Latihan dan simulasi tanpa keterangan bersama orang lain** ("latihan debat untuk lomba", "simulasikan sesi tanya jawab sidang", "selesaikan soal coding di leetcode", "kerjakan soal latihan integral") → BEL.
- **Kerja teknis berpasangan atau meninjau kode** ("pair programming", "tinjau kode teman", "uji coba produk dengan teman") → PRA; kata kerja utamanya pengerjaan teknis. Tetapi bila kalimat menonjolkan kerja kelompok atau menguji ke responden ("kerja kelompok proyek branding", "uji coba produk kepada lima responden") → KOM.
- **Hadir di acara bersama orang** (sesi live organisasi, acara pelepasan) → KOM; **menyimak informasi** (briefing) → BEL.
- **Keuangan pribadi** (hitung/evaluasi anggaran, spreadsheet budget pribadi) → ADM. **Laporan dan tabel keuangan untuk tugas** (laporan laba rugi, laporan perubahan modal, tabel rasio dalam laporan) → TUL. **Hitungan akuntansi untuk tugas** ("hitung harga pokok produksi") → PRA.
- **Jadwal, timeline, dan tabel perencanaan** ("susun timeline proyek", "tabel jadwal produksi") → TUL.
- **Poster ilmiah, journey map, flowchart algoritma** → PRA (karya desain atau rancangan teknis).
- **Urusan tugas divisi** (cek jobdesc, tukar jadwal piket, perbarui status di trello) dan **pelaporan ke lembaga** (lapor rekening ke bagian keuangan, lapor nilai ke pemberi beasiswa) → ADM.
- **Kalimat tidak jelas** ("tanggal 1 volun mobilisasi") → ADM.

## Riwayat perubahan

| Versi | Tanggal | Perubahan |
|---|---|---|
| 0.2 | 7 Desember 2026 | Aturan dari percobaan 50 kalimat dan diskusi 57 kalimat; ketiga pertanyaan terbuka diputuskan. Dipakai untuk melabeli `tasks_labeled.csv`. |
| 0.3 | 15 Desember 2026 | Keputusan tim saat meninjau kategori skenario simulasi: **membuat diagram (UML, ERD, flowchart, diagram alir, wireframe) → PRA**, juga bila diagram itu bagian dari laporan (sebelumnya TUL). Contoh "bikin diagram alir proses bisnis" dipindah dari TUL ke PRA. Mempelajari diagram tetap BEL. |
