/**
 * Tabung kaca berisi cairan: motif utama TaskFlow.
 * Panjang cairan = data (menit terpakai, durasi, peluang). Lapisan = kategori.
 * Selalu dekoratif (aria-hidden): angkanya juga ditulis sebagai teks di sebelahnya.
 *
 * isi: [{ kategori, nilai }]  atau  kategori + nilai tunggal
 * maks: nilai yang membuat tabung penuh
 */
export default function Tabung({ isi, kategori, nilai = 0, maks, arah = 'datar', className = '' }) {
  const lapisan = isi ?? [{ kategori, nilai }]
  const total = lapisan.reduce((a, l) => a + l.nilai, 0)
  const ukuran = `${Math.min(100, maks ? (total / maks) * 100 : 0)}%`
  return (
    <span className={`tabung tabung-${arah} ${className}`} aria-hidden="true">
      <span className="cairan-tabung" style={arah === 'tegak' ? { height: ukuran } : { width: ukuran }}>
        {lapisan.map((l, i) => (
          <span
            key={i}
            className={l.kategori ? `kat-${l.kategori.toLowerCase()}` : 'kat-netral'}
            style={{ flexGrow: l.nilai }}
          />
        ))}
      </span>
    </span>
  )
}
