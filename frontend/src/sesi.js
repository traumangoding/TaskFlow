// Sesi anonim: UUID disimpan di peramban dan dikirim sebagai header X-Session-Id.
// Tiap peramban (tiap penguji) punya data sendiri tanpa login.
const KUNCI = 'taskflow_session_id'
const POLA_UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i

export function buatUuid() {
  if (globalThis.crypto?.randomUUID) return crypto.randomUUID()
  // crypto.randomUUID hanya ada di konteks aman (https/localhost); cadangan UUID v4
  const b = crypto.getRandomValues(new Uint8Array(16))
  b[6] = (b[6] & 0x0f) | 0x40
  b[8] = (b[8] & 0x3f) | 0x80
  const h = [...b].map((x) => x.toString(16).padStart(2, '0')).join('')
  return `${h.slice(0, 8)}-${h.slice(8, 12)}-${h.slice(12, 16)}-${h.slice(16, 20)}-${h.slice(20)}`
}

export function ambilSesi() {
  let s = localStorage.getItem(KUNCI)
  if (!s || !POLA_UUID.test(s)) {
    s = buatUuid()
    localStorage.setItem(KUNCI, s)
  }
  return s
}

export function sesiBaru() {
  const s = buatUuid()
  localStorage.setItem(KUNCI, s)
  return s
}
