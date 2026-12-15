// Lima kategori (docs/pedoman_label.md). Warna diambil dari variabel CSS di styles.css.
export const KATEGORI = [
  { kode: 'BEL', nama: 'Belajar', lengkap: 'Membaca dan belajar' },
  { kode: 'TUL', nama: 'Menulis', lengkap: 'Menulis dan menyusun dokumen' },
  { kode: 'PRA', nama: 'Praktik', lengkap: 'Praktik dan pengerjaan teknis' },
  { kode: 'KOM', nama: 'Komunikasi', lengkap: 'Komunikasi dan kolaborasi' },
  { kode: 'ADM', nama: 'Administrasi', lengkap: 'Administrasi dan urusan rutin' },
]

export const PETA_KATEGORI = Object.fromEntries(KATEGORI.map((k) => [k.kode, k]))
