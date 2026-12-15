import { describe, expect, it } from 'vitest'
import { dariInputWaktu, formatMenit, keInputWaktu, labelSisaHari, sisaHari, tanggalLokal, tenggatBawaan } from './format.js'
import { pesanGalat } from './api.js'

describe('format', () => {
  it('menit', () => {
    expect(formatMenit(45)).toBe('45 mnt')
    expect(formatMenit(60)).toBe('1 jam')
    expect(formatMenit(150)).toBe('2 j 30 mnt')
  })
  it('tanggal jadwal dibaca sebagai waktu lokal, bukan UTC', () => {
    const d = tanggalLokal('2026-12-21')
    expect([d.getFullYear(), d.getMonth(), d.getDate()]).toEqual([2026, 11, 21])
  })
  it('sisa hari memakai tanggal kalender', () => {
    const hariIni = new Date(2026, 11, 15, 23, 50)
    expect(sisaHari('2026-12-15T08:00:00', hariIni)).toBe(0)
    expect(sisaHari('2026-12-16T00:10:00', hariIni)).toBe(1)
    expect(sisaHari('2026-12-13T23:59:00', hariIni)).toBe(-2)
    expect(labelSisaHari(-2)).toBe('lewat 2 hari')
    expect(labelSisaHari(0)).toBe('hari ini')
    expect(labelSisaHari(1)).toBe('besok')
  })
  it('isian datetime-local bolak-balik', () => {
    expect(keInputWaktu('2026-12-21T23:59:00')).toBe('2026-12-21T23:59')
    expect(dariInputWaktu('2026-12-21T23:59')).toBe('2026-12-21T23:59:00')
    expect(tenggatBawaan(new Date(2026, 11, 31))).toBe('2027-01-01T23:59')
  })
})

describe('pesan galat API', () => {
  it('detail string', () => expect(pesanGalat({ detail: 'Prasyarat membentuk siklus: 1 -> 2 -> 1' }, 422)).toMatch(/siklus/))
  it('detail validasi', () => {
    const d = { detail: [{ loc: ['body', 'kapasitas_harian_menit'], msg: 'Input should be greater than or equal to 90' }] }
    expect(pesanGalat(d, 422)).toBe('Kapasitas harian: Input should be greater than or equal to 90')
  })
  it('tanpa isi', () => expect(pesanGalat(null, 500)).toBe('Permintaan gagal (kode 500)'))
})
