// Semua panggilan ke backend FastAPI (lihat backend/routers).
import { ambilSesi } from './sesi.js'

const BASE = (import.meta.env.VITE_API_URL ?? '/api').replace(/\/$/, '')

export class ApiError extends Error {
  constructor(pesan, status) {
    super(pesan)
    this.status = status
  }
}

const NAMA_KOLOM = {
  nama: 'Nama tugas',
  tenggat: 'Tenggat',
  durasi_menit: 'Durasi',
  kepentingan: 'Kepentingan',
  manfaat: 'Manfaat belajar',
  prasyarat_ids: 'Prasyarat',
  kapasitas_harian_menit: 'Kapasitas harian',
  teks: 'Teks',
}

/** Ubah isi galat FastAPI (string atau daftar galat validasi) menjadi satu kalimat. */
export function pesanGalat(data, status) {
  const detail = data?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail) && detail.length) {
    return detail
      .map((g) => {
        const kolom = g.loc?.[g.loc.length - 1]
        return `${NAMA_KOLOM[kolom] ?? kolom ?? 'Isian'}: ${g.msg}`
      })
      .join('; ')
  }
  return `Permintaan gagal (kode ${status})`
}

async function minta(path, { method = 'GET', body } = {}) {
  let r
  try {
    r = await fetch(BASE + path, {
      method,
      headers: { 'Content-Type': 'application/json', 'X-Session-Id': ambilSesi() },
      body: body === undefined ? undefined : JSON.stringify(body),
    })
  } catch {
    throw new ApiError('Server tidak dapat dihubungi. Pastikan backend berjalan, lalu coba lagi.', 0)
  }
  if (r.status === 204) return null
  const data = await r.json().catch(() => null)
  if (!r.ok) throw new ApiError(pesanGalat(data, r.status), r.status)
  return data
}

export const api = {
  kesehatan: () => minta('/health'),
  daftarTugas: () => minta('/tasks'),
  buatTugas: (data) => minta('/tasks', { method: 'POST', body: data }),
  ubahTugas: (id, data) => minta(`/tasks/${id}`, { method: 'PUT', body: data }),
  hapusTugas: (id) => minta(`/tasks/${id}`, { method: 'DELETE' }),
  koreksiKategori: (id, kategori) => minta(`/tasks/${id}/kategori`, { method: 'PATCH', body: { kategori } }),
  klasifikasi: (teks) => minta('/classify', { method: 'POST', body: { teks } }),
  pengaturan: () => minta('/settings'),
  simpanPengaturan: (kapasitas) =>
    minta('/settings', { method: 'PUT', body: { kapasitas_harian_menit: kapasitas } }),
  susunJadwal: (mulai) => minta(`/schedule${mulai ? `?mulai=${mulai}` : ''}`, { method: 'POST' }),
}

/** Isi PUT/POST /tasks dari objek tugas keluaran API. */
export function isiTugas(t) {
  return {
    nama: t.nama,
    tenggat: t.tenggat,
    kepentingan: t.kepentingan,
    manfaat: t.manfaat,
    durasi_menit: t.durasi_menit,
    prasyarat_ids: t.prasyarat_ids,
    selesai: t.selesai,
  }
}
