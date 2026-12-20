# Skill pihak ketiga

| Skill | Sumber | Versi |
|---|---|---|
| antislop, antislop-ui, antislop-human, antislop-layoutmobile, antislop-copywriting | github.com/miqdadbadjuber/anti-slop (MIT, lihat LICENSE-antislop di tiap folder) | commit 803d900 (v4.1.2) |

Tidak dipasang: antislop-pixel (menjiplak tampilan situs lain dari screenshot, butuh paket Python tambahan) dan antislop-code (merapikan komentar kode, tidak terkait frontend).

Cara pakai: saat mengerjakan frontend dengan Claude Code di repo ini, skill aktif otomatis untuk tugas UI/teks antarmuka. Pertama kali, agen akan bertanya mode **DURING** (diterapkan saat membuat) atau **AFTER** (audit tampilan yang sudah ada).

Untuk AI lain (ChatGPT, Figma Make, dll.): tempelkan isi `antislop/SKILL.md` ke chat sebagai aturan.

Perbarui: unduh ulang folder `skills/` dari repo sumber, lalu ganti folder di sini.
