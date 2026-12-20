# Skill pihak ketiga

| Skill | Sumber | Versi |
|---|---|---|
| antislop, antislop-ui, antislop-human, antislop-layoutmobile, antislop-copywriting | github.com/miqdadbadjuber/anti-slop (MIT, lihat LICENSE-antislop di tiap folder) | commit 803d900 (v4.1.2) |
| impeccable | github.com/pbakaus/impeccable (Apache 2.0, lihat LICENSE-impeccable dan NOTICE-impeccable.md) | commit ba1ff6f (skill 4.13.16, mesin 0.1.51) |
| emil-design-eng | github.com/emilkowalski/skills (MIT, lihat LICENSE-emil) | commit 82d613b |

Alat uji (bukan skill): `@axe-core/playwright` (MPL 2.0) di `frontend/package.json`, dipakai `e2e/alur.mjs` untuk memeriksa WCAG 2.2 AA.

Dinilai tetapi tidak dipasang (Desember 2026):
- **UI UX Pro Max**: basis data gaya dan palet generik; tumpang tindih dengan antislop dan impeccable, dan cenderung menyarankan gaya umum.
- **taste-skill**: fokus halaman pemasaran dan portofolio; memasang hook `Stop` yang menjalankan skrip di setiap akhir giliran.
- **Figma**: tim belum punya berkas Figma; konektor Figma sudah tersedia bila nanti diperlukan.
- **HyperFrames, Remotion, FFmpeg, Higgsfield**: pembuatan video, tidak terkait aplikasi. Bisa dipakai nanti untuk video demo lomba.

Impeccable: mesin `scripts/impeccable` diunduh otomatis saat pertama dipakai. Hook otomatisnya sengaja tidak dipasang;
jalankan manual, mis. `.claude/skills/impeccable/scripts/impeccable detect --json http://localhost:5173/#/jadwal`.

Tidak dipasang: antislop-pixel (menjiplak tampilan situs lain dari screenshot, butuh paket Python tambahan) dan antislop-code (merapikan komentar kode, tidak terkait frontend).

Cara pakai: saat mengerjakan frontend dengan Claude Code di repo ini, skill aktif otomatis untuk tugas UI/teks antarmuka. Pertama kali, agen akan bertanya mode **DURING** (diterapkan saat membuat) atau **AFTER** (audit tampilan yang sudah ada).

Untuk AI lain (ChatGPT, Figma Make, dll.): tempelkan isi `antislop/SKILL.md` ke chat sebagai aturan.

Perbarui: unduh ulang folder `skills/` dari repo sumber, lalu ganti folder di sini.
