import { PETA_KATEGORI } from '../kategori.js'

/** Label kategori: warna + kode + nama, supaya tidak bergantung pada warna saja. */
export default function KategoriChip({ kode, dikoreksi = false, kecil = false }) {
  const k = PETA_KATEGORI[kode]
  return (
    <span
      className={`chip chip-${kode.toLowerCase()}${kecil ? ' chip-kecil' : ''}`}
      title={k ? `${k.lengkap}${dikoreksi ? ' (dikoreksi pengguna)' : ''}` : kode}
    >
      <b>{kode}</b> {!kecil && k?.nama}
      {dikoreksi && <span className="chip-koreksi" aria-label="dikoreksi pengguna">✎</span>}
    </span>
  )
}
