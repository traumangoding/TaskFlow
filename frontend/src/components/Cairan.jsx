/**
 * Cairan: warna data di balik kaca (model awal TaskFlow).
 * Ukuran = data (menit terpakai, durasi, peluang), lapisan = kategori. Kartu kaca di depannya membuatnya buram.
 * Dekoratif bagi pembaca layar (aria-hidden): angkanya selalu juga ditulis sebagai teks.
 *
 * isi: [{ kategori, nilai }]  atau  kategori + nilai tunggal
 * maks: nilai yang membuat cairan penuh
 * arah: 'tegak' (naik dari bawah) atau 'datar' (mengisi dari kiri)
 */
export default function Cairan({ isi, kategori, nilai = 0, maks, arah = 'datar', className = '' }) {
  const lapisan = (isi ?? [{ kategori, nilai }]).filter((l) => l.nilai > 0)
  const total = lapisan.reduce((a, l) => a + l.nilai, 0)
  if (!total || !maks) return null
  const ukuran = `${Math.min(100, (total / maks) * 100)}%`
  return (
    <span
      className={`cairan cairan-${arah} ${className}`}
      style={arah === 'tegak' ? { height: ukuran } : { width: ukuran }}
      aria-hidden="true"
    >
      {lapisan.map((l, i) => (
        <span key={i} className={l.kategori ? `kat-${l.kategori.toLowerCase()}` : 'kat-netral'} style={{ flexGrow: l.nilai }} />
      ))}
    </span>
  )
}
