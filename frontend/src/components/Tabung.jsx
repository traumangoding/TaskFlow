/**
 * Bar bersegmen: satu keseluruhan (kapasitas, durasi terpanjang, peluang 100%) dibagi per bagian.
 * Panjang bagian = data, warna = kategori, dipisah celah 2px. Sisa yang belum terisi tampil sebagai lintasan pucat.
 * Bar dekoratif bagi pembaca layar (aria-hidden): angkanya selalu juga ditulis sebagai teks di sebelahnya.
 * Varian "tebal" mencetak jumlah menit di dalam bagian yang cukup lebar; tiap bagian punya title untuk keterangan saat disentuh.
 *
 * isi: [{ kategori, nilai, label?, judul? }]  atau  kategori + nilai tunggal
 * maks: nilai yang membuat bar penuh
 */
export default function Tabung({ isi, kategori, nilai = 0, maks, arah = 'datar', tebal = false, className = '' }) {
  const lapisan = (isi ?? [{ kategori, nilai }]).filter((l) => l.nilai > 0)
  const skala = maks > 0 ? 100 / maks : 0
  return (
    <span className={`tabung tabung-${arah}${tebal ? ' tabung-tebal' : ''} ${className}`} aria-hidden="true">
      {lapisan.map((l, i) => {
        const persen = Math.min(100, l.nilai * skala)
        return (
          <span
            key={i}
            className={`segmen ${l.kategori ? `kat-${l.kategori.toLowerCase()}` : 'kat-netral'}`}
            style={arah === 'tegak' ? { height: `${persen}%` } : { width: `${persen}%` }}
            title={l.judul}
          >
            {tebal && l.label && persen >= 14 && <span className="label-segmen">{l.label}</span>}
          </span>
        )
      })}
    </span>
  )
}
