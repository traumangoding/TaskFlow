import { useEffect, useRef, useState } from 'react'
import { api, isiTugas } from '../api.js'
import { KATEGORI, PETA_KATEGORI } from '../kategori.js'
import { dariInputWaktu, keInputWaktu, tenggatBawaan } from '../format.js'
import { Galat } from './Pesan.jsx'
import Tabung from './Tabung.jsx'

const SKALA = {
  kepentingan: ['Rendah', 'Sedang', 'Tinggi'],
  manfaat: ['Sedikit', 'Sedang', 'Besar'],
}

/** Kumpulan id tugas yang (langsung atau tidak) bergantung pada tugas `id`; tidak boleh jadi prasyaratnya. */
function bergantungPada(id, semua) {
  const hasil = new Set()
  let berubah = true
  while (berubah) {
    berubah = false
    for (const t of semua) {
      if (hasil.has(t.id)) continue
      if (t.prasyarat_ids.some((p) => p === id || hasil.has(p))) {
        hasil.add(t.id)
        berubah = true
      }
    }
  }
  return hasil
}

function Skala({ nama, label, nilai, onUbah }) {
  return (
    <fieldset className="skala">
      <legend>{label}</legend>
      <div className="skala-pilihan">
        {SKALA[nama].map((teks, i) => (
          <label key={teks} className={nilai === i + 1 ? 'terpilih' : ''}>
            <input type="radio" name={nama} value={i + 1} checked={nilai === i + 1} onChange={() => onUbah(i + 1)} />
            {teks}
          </label>
        ))}
      </div>
    </fieldset>
  )
}

/**
 * Form tambah/ubah tugas. Saat nama diketik, kategori ditebak lewat POST /classify;
 * pengguna boleh memilih kategori lain (disimpan lewat PATCH /tasks/{id}/kategori).
 */
export default function FormTugas({ awal, semuaTugas, onBatal, onSimpan }) {
  const ubah = Boolean(awal)
  const [nama, setNama] = useState(awal?.nama ?? '')
  const [tenggat, setTenggat] = useState(awal ? keInputWaktu(awal.tenggat) : tenggatBawaan())
  const [durasi, setDurasi] = useState(String(awal?.durasi_menit ?? 60))
  const [kepentingan, setKepentingan] = useState(awal?.kepentingan ?? 2)
  const [manfaat, setManfaat] = useState(awal?.manfaat ?? 2)
  const [prasyarat, setPrasyarat] = useState(new Set(awal?.prasyarat_ids ?? []))
  const dikoreksiAwal = awal && awal.kategori_final !== awal.kategori_prediksi
  const [pilihan, setPilihan] = useState(dikoreksiAwal ? awal.kategori_final : null)
  const [prediksi, setPrediksi] = useState(awal ? { kategori: awal.kategori_prediksi, probabilitas: null } : null)
  const [menebak, setMenebak] = useState(false)
  const [galat, setGalat] = useState('')
  const [menyimpan, setMenyimpan] = useState(false)
  const urutan = useRef(0)

  useEffect(() => {
    const teks = nama.trim()
    if (teks.length < 3) {
      setPrediksi(null)
      setMenebak(false)
      return
    }
    const ke = ++urutan.current
    setMenebak(true)
    const jeda = setTimeout(() => {
      api
        .klasifikasi(teks)
        .then((r) => ke === urutan.current && setPrediksi(r))
        .catch(() => ke === urutan.current && setPrediksi(null))
        .finally(() => ke === urutan.current && setMenebak(false))
    }, 400)
    return () => clearTimeout(jeda)
  }, [nama])

  useEffect(() => {
    const tutup = (e) => e.key === 'Escape' && !menyimpan && onBatal()
    window.addEventListener('keydown', tutup)
    return () => window.removeEventListener('keydown', tutup)
  }, [menyimpan, onBatal])

  const kategoriTerpakai = pilihan ?? prediksi?.kategori ?? null
  const dikoreksi = pilihan !== null && prediksi && pilihan !== prediksi.kategori
  const terlarang = ubah ? bergantungPada(awal.id, semuaTugas) : new Set()
  const calonPrasyarat = semuaTugas.filter((t) => t.id !== awal?.id)

  function ubahPrasyarat(id) {
    setPrasyarat((lama) => {
      const baru = new Set(lama)
      baru.has(id) ? baru.delete(id) : baru.add(id)
      return baru
    })
  }

  async function kirim(e) {
    e.preventDefault()
    const menit = Number(durasi)
    if (!nama.trim()) return setGalat('Nama tugas wajib diisi.')
    if (!tenggat) return setGalat('Tenggat wajib diisi.')
    if (!Number.isInteger(menit) || menit < 1 || menit > 10000)
      return setGalat('Durasi harus bilangan bulat antara 1 dan 10.000 menit.')
    setGalat('')
    setMenyimpan(true)
    const data = {
      ...(awal ? isiTugas(awal) : { selesai: false }),
      nama: nama.trim(),
      tenggat: dariInputWaktu(tenggat),
      durasi_menit: menit,
      kepentingan,
      manfaat,
      prasyarat_ids: [...prasyarat],
    }
    try {
      let t = ubah ? await api.ubahTugas(awal.id, data) : await api.buatTugas(data)
      if (kategoriTerpakai && kategoriTerpakai !== t.kategori_final) {
        t = await api.koreksiKategori(t.id, kategoriTerpakai)
      }
      onSimpan(t)
    } catch (err) {
      setGalat(err.message)
      setMenyimpan(false)
    }
  }

  return (
    <div className="latar-modal" role="presentation" onMouseDown={(e) => e.target === e.currentTarget && onBatal()}>
      <form className="modal" onSubmit={kirim} aria-labelledby="judul-form" noValidate>
        <h2 id="judul-form">{ubah ? 'Ubah tugas' : 'Tambah tugas'}</h2>

        <label className="kolom">
          <span>Nama tugas</span>
          <input
            autoFocus
            value={nama}
            maxLength={255}
            onChange={(e) => setNama(e.target.value)}
            placeholder="mis. susun bab 2 laporan PKM"
          />
        </label>

        <div className="kolom">
          <span>
            Kategori{' '}
            {menebak ? (
              <small className="redup">AI sedang menebak…</small>
            ) : prediksi ? (
              <small className="redup">
                Tebakan AI: <b>{PETA_KATEGORI[prediksi.kategori]?.nama}</b>
                {prediksi.probabilitas && ` (${Math.round(prediksi.probabilitas[prediksi.kategori] * 100)}% yakin)`}
              </small>
            ) : (
              <small className="redup">ketik nama tugas, AI akan menebak kategorinya</small>
            )}
          </span>
          <div className="pilih-kategori" role="radiogroup" aria-label="Kategori">
            {KATEGORI.map((k) => {
              const p = prediksi?.probabilitas?.[k.kode]
              const aktif = kategoriTerpakai === k.kode
              return (
                <button
                  type="button"
                  key={k.kode}
                  role="radio"
                  aria-checked={aktif}
                  className={`pilihan-kategori kat-${k.kode.toLowerCase()}${aktif ? ' aktif' : ''}`}
                  onClick={() => setPilihan(prediksi && k.kode === prediksi.kategori ? null : k.kode)}
                  title={k.lengkap}
                >
                  <b>{k.kode}</b>
                  <span className="nama-kat">{k.nama}</span>
                  {p !== undefined && (
                    <>
                      <Tabung kategori={k.kode} nilai={p} maks={1} className="tabung-peluang" />
                      <span className="persen">{Math.round(p * 100)}%</span>
                    </>
                  )}
                </button>
              )
            })}
          </div>
          {prediksi?.probabilitas && <small className="redup">Panjang bar = peluang menurut model.</small>}
          {dikoreksi && (
            <small className="info-koreksi">
              Kamu mengganti tebakan AI.{' '}
              <button type="button" className="tautan" onClick={() => setPilihan(null)}>
                Kembalikan ke tebakan AI
              </button>
            </small>
          )}
        </div>

        <div className="baris-kolom">
          <label className="kolom">
            <span>Tenggat</span>
            <input type="datetime-local" value={tenggat} onChange={(e) => setTenggat(e.target.value)} />
          </label>
          <label className="kolom">
            <span>Durasi (menit)</span>
            <input type="number" min={1} max={10000} step={5} value={durasi} onChange={(e) => setDurasi(e.target.value)} />
            {Number(durasi) > 90 && <small className="redup">Lebih dari 90 menit: akan dicicil jadi beberapa sesi.</small>}
          </label>
        </div>

        <div className="baris-kolom">
          <Skala nama="kepentingan" label="Kepentingan" nilai={kepentingan} onUbah={setKepentingan} />
          <Skala nama="manfaat" label="Manfaat belajar" nilai={manfaat} onUbah={setManfaat} />
        </div>

        <fieldset className="kolom">
          <legend>Prasyarat (harus selesai lebih dulu)</legend>
          {calonPrasyarat.length === 0 ? (
            <small className="redup">Belum ada tugas lain.</small>
          ) : (
            <div className="daftar-prasyarat">
              {calonPrasyarat.map((t) => (
                <label key={t.id} className={terlarang.has(t.id) ? 'nonaktif' : ''}>
                  <input
                    type="checkbox"
                    checked={prasyarat.has(t.id)}
                    disabled={terlarang.has(t.id) && !prasyarat.has(t.id)}
                    onChange={() => ubahPrasyarat(t.id)}
                  />
                  {t.nama}
                  {terlarang.has(t.id) && <small className="redup"> (bergantung pada tugas ini)</small>}
                </label>
              ))}
            </div>
          )}
        </fieldset>

        <Galat>{galat}</Galat>

        <div className="aksi-form">
          <button type="button" className="tombol" onClick={onBatal} disabled={menyimpan}>
            Batal
          </button>
          <button type="submit" className="tombol tombol-utama" disabled={menyimpan}>
            {menyimpan ? 'Menyimpan…' : ubah ? 'Simpan perubahan' : 'Tambah tugas'}
          </button>
        </div>
      </form>
    </div>
  )
}
