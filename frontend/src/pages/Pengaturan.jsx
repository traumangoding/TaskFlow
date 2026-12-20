import { useEffect, useState } from 'react'
import { api } from '../api.js'
import { formatMenit } from '../format.js'
import { ambilSesi, sesiBaru } from '../sesi.js'
import { Galat, Memuat } from '../components/Pesan.jsx'
import Tabung from '../components/Tabung.jsx'

const MIN = 90
const MAKS = 1440
const LANGKAH = 15
const PILIHAN_CEPAT = [90, 120, 180, 240]

export default function HalamanPengaturan({ onSesiBaru }) {
  const [kapasitas, setKapasitas] = useState('')
  const [tersimpan, setTersimpan] = useState(null)
  const [memuat, setMemuat] = useState(true)
  const [menyimpan, setMenyimpan] = useState(false)
  const [galat, setGalat] = useState('')
  const [berhasil, setBerhasil] = useState(false)

  function muat() {
    setMemuat(true)
    setGalat('')
    api
      .pengaturan()
      .then((p) => {
        setKapasitas(String(p.kapasitas_harian_menit))
        setTersimpan(p.kapasitas_harian_menit)
      })
      .catch((e) => setGalat(e.message))
      .finally(() => setMemuat(false))
  }

  useEffect(muat, [])

  const angka = Number(kapasitas)
  const valid = Number.isInteger(angka) && angka >= MIN && angka <= MAKS

  function setel(nilai) {
    setKapasitas(String(Math.max(MIN, Math.min(MAKS, nilai))))
    setBerhasil(false)
  }

  async function simpan(e) {
    e.preventDefault()
    if (!valid) return
    setMenyimpan(true)
    setGalat('')
    setBerhasil(false)
    try {
      const p = await api.simpanPengaturan(angka)
      setTersimpan(p.kapasitas_harian_menit)
      setBerhasil(true)
    } catch (err) {
      setGalat(err.message)
    } finally {
      setMenyimpan(false)
    }
  }

  function mulaiSesiBaru() {
    if (
      !window.confirm(
        'Mulai sesi baru? Daftar tugas akan kosong di peramban ini. Data sesi lama tetap tersimpan di server, tetapi tidak bisa dibuka lagi dari sini.',
      )
    )
      return
    sesiBaru()
    onSesiBaru()
  }

  return (
    <section className="sempit">
      <h1>Pengaturan</h1>

      <form className="kartu" onSubmit={simpan} noValidate>
          <h2>Kapasitas belajar harian</h2>
          <p className="redup">
            Total waktu fokus per hari yang boleh diisi penjadwal. Minimal {MIN} menit, maksimal {MAKS} menit (24 jam).
          </p>
          {memuat ? (
            <Memuat />
          ) : (
            <>
              <div className="langkah-kapasitas">
                <button
                  type="button"
                  className="tombol tombol-langkah"
                  onClick={() => setel((valid ? angka : MIN) - LANGKAH)}
                  disabled={valid && angka <= MIN}
                  aria-label={`Kurangi ${LANGKAH} menit`}
                >
                  −
                </button>
                <label className="kolom kolom-kapasitas">
                  <span>Menit per hari</span>
                  <input
                    className="isian-besar"
                    type="number"
                    min={MIN}
                    max={MAKS}
                    step={15}
                    value={kapasitas}
                    aria-invalid={!valid}
                    onChange={(e) => {
                      setKapasitas(e.target.value)
                      setBerhasil(false)
                    }}
                  />
                  {valid ? (
                    <small className="redup">
                      = {formatMenit(angka)} per hari, {Math.round((angka / MAKS) * 1000) / 10}% dari 24 jam
                    </small>
                  ) : (
                    <small className="teks-galat">
                      Isi bilangan bulat antara {MIN} dan {MAKS}.
                    </small>
                  )}
                </label>
                <button
                  type="button"
                  className="tombol tombol-langkah"
                  onClick={() => setel((valid ? angka : MIN) + LANGKAH)}
                  disabled={valid && angka >= MAKS}
                  aria-label={`Tambah ${LANGKAH} menit`}
                >
                  +
                </button>
              </div>
              <div className="sehari" aria-hidden="true">
                <Tabung nilai={valid ? angka : 0} maks={MAKS} className="tabung-sehari" />
                <span className="skala-jam">
                  <span>0</span>
                  <span>6</span>
                  <span>12</span>
                  <span>18</span>
                  <span>24 jam</span>
                </span>
              </div>
              <div className="pilihan-cepat" role="group" aria-label="Pilihan cepat">
                {PILIHAN_CEPAT.map((v) => (
                  <button key={v} type="button" className="pil-saring" aria-pressed={angka === v} onClick={() => setel(v)}>
                    {v} mnt
                  </button>
                ))}
              </div>
              <Galat onUlang={tersimpan === null ? muat : undefined}>{galat}</Galat>
              {berhasil && (
                <p className="pesan pesan-berhasil" role="status">
                  Tersimpan. Jadwal akan memakai {formatMenit(tersimpan)} per hari.
                </p>
              )}
              <button className="tombol tombol-utama" disabled={!valid || menyimpan || angka === tersimpan}>
                {menyimpan ? 'Menyimpan…' : 'Simpan'}
              </button>
            </>
          )}
      </form>

      <div className="kartu">
        <h2>Sesi</h2>
        <p className="redup">
          TaskFlow tidak memakai akun. Data terikat pada kode sesi yang disimpan di peramban ini:{' '}
          <code>{ambilSesi().slice(0, 8)}…</code>
        </p>
        <button className="tombol" onClick={mulaiSesiBaru}>
          Mulai sesi baru
        </button>
      </div>
    </section>
  )
}
