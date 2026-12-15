// Format tanggal dan durasi untuk tampilan (bahasa Indonesia).
// Backend mengirim tenggat sebagai datetime tanpa zona ("2026-12-21T23:59:00") = waktu lokal,
// dan tanggal jadwal sebagai "YYYY-MM-DD".

export function tanggalLokal(iso) {
  const [y, m, d] = iso.slice(0, 10).split('-').map(Number)
  return new Date(y, m - 1, d)
}

export function isoTanggal(d) {
  const p = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`
}

export function formatHari(iso) {
  return tanggalLokal(iso).toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'long' })
}

export function formatTenggat(iso) {
  const d = new Date(iso)
  const tgl = d.toLocaleDateString('id-ID', { weekday: 'short', day: 'numeric', month: 'short' })
  const jam = d.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' })
  return `${tgl}, ${jam}`
}

export function formatMenit(menit) {
  const j = Math.floor(menit / 60)
  const m = menit % 60
  if (!j) return `${m} mnt`
  return m ? `${j} j ${m} mnt` : `${j} jam`
}

/** Selisih hari kalender antara tenggat dan hari ini (negatif = sudah lewat). */
export function sisaHari(tenggatIso, hariIni = new Date()) {
  const a = tanggalLokal(isoTanggal(hariIni))
  const b = tanggalLokal(tenggatIso)
  return Math.round((b - a) / 86400000)
}

export function labelSisaHari(n) {
  if (n < 0) return `lewat ${-n} hari`
  if (n === 0) return 'hari ini'
  if (n === 1) return 'besok'
  return `${n} hari lagi`
}

/** "2026-12-21T23:59:00" -> "2026-12-21T23:59" untuk <input type="datetime-local"> */
export function keInputWaktu(iso) {
  return iso ? iso.slice(0, 16) : ''
}

export function dariInputWaktu(nilai) {
  return nilai.length === 16 ? `${nilai}:00` : nilai
}

export function tenggatBawaan(hariIni = new Date()) {
  const besok = new Date(hariIni.getFullYear(), hariIni.getMonth(), hariIni.getDate() + 1)
  return `${isoTanggal(besok)}T23:59`
}
