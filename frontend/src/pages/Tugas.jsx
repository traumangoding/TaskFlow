import { useCallback, useEffect, useMemo, useState } from 'react'
import { api, isiTugas } from '../api.js'
import { KATEGORI } from '../kategori.js'
import { formatMenit, formatTenggat, labelSisaHari, sisaHari } from '../format.js'
import KategoriChip from '../components/KategoriChip.jsx'
import FormTugas from '../components/FormTugas.jsx'
import Tabung from '../components/Tabung.jsx'
import { Galat, Kosong, Memuat } from '../components/Pesan.jsx'

const SKALA = ['', 'rendah', 'sedang', 'tinggi']

export default function HalamanTugas() {
  const [tugas, setTugas] = useState([])
  const [memuat, setMemuat] = useState(true)
  const [galat, setGalat] = useState('')
  const [galatAksi, setGalatAksi] = useState('')
  const [form, setForm] = useState(null) // null | { awal: tugas | null }
  const [filterKategori, setFilterKategori] = useState('semua')
  const [filterStatus, setFilterStatus] = useState('belum')

  const muat = useCallback(() => {
    setMemuat(true)
    setGalat('')
    api
      .daftarTugas()
      .then(setTugas)
      .catch((e) => setGalat(e.message))
      .finally(() => setMemuat(false))
  }, [])

  useEffect(muat, [muat])

  const namaTugas = useMemo(() => Object.fromEntries(tugas.map((t) => [t.id, t.nama])), [tugas])

  const tampil = useMemo(
    () =>
      tugas
        .filter((t) => filterKategori === 'semua' || t.kategori_final === filterKategori)
        .filter((t) => filterStatus === 'semua' || (filterStatus === 'selesai') === t.selesai)
        .sort((a, b) => a.selesai - b.selesai || a.tenggat.localeCompare(b.tenggat) || a.id - b.id),
    [tugas, filterKategori, filterStatus],
  )

  async function tandaiSelesai(t) {
    setGalatAksi('')
    const ganti = (nilai) => setTugas((l) => l.map((x) => (x.id === t.id ? nilai : x)))
    ganti({ ...t, selesai: !t.selesai }) // langsung terlihat; dikembalikan bila gagal
    try {
      ganti(await api.ubahTugas(t.id, { ...isiTugas(t), selesai: !t.selesai }))
    } catch (e) {
      ganti(t)
      setGalatAksi(`Gagal mengubah status "${t.nama}": ${e.message}`)
    }
  }

  async function hapus(t) {
    const tergantung = tugas.filter((x) => x.prasyarat_ids.includes(t.id))
    const catatan = tergantung.length
      ? `\n\nTugas ini menjadi prasyarat untuk: ${tergantung.map((x) => x.nama).join(', ')}. Prasyarat itu ikut dihapus.`
      : ''
    if (!window.confirm(`Hapus tugas "${t.nama}"?${catatan}`)) return
    setGalatAksi('')
    try {
      await api.hapusTugas(t.id)
      muat()
    } catch (e) {
      setGalatAksi(e.message)
    }
  }

  function setelahSimpan() {
    setForm(null)
    muat()
  }

  const jumlahBelum = tugas.filter((t) => !t.selesai).length
  const durasiTerpanjang = Math.max(90, ...tampil.filter((t) => !t.selesai).map((t) => t.durasi_menit))

  return (
    <section>
      <div className="judul-halaman">
        <div>
          <h1>Tugas</h1>
          <p className="redup">
            {tugas.length
              ? `${jumlahBelum} belum selesai dari ${tugas.length} tugas`
              : 'Tulis tugasmu, AI akan mengelompokkannya.'}
          </p>
        </div>
        <button className="tombol tombol-utama" onClick={() => setForm({ awal: null })}>
          + Tambah tugas
        </button>
      </div>

      {tugas.length > 0 && (
        <div className="saring">
          <div className="saring-kategori" role="group" aria-label="Saring kategori">
            {[{ kode: 'semua', nama: 'Semua kategori' }, ...KATEGORI].map((k) => (
              <button
                key={k.kode}
                type="button"
                className={`pil-saring${k.kode === 'semua' ? '' : ` kat-${k.kode.toLowerCase()}`}`}
                aria-pressed={filterKategori === k.kode}
                title={k.nama}
                onClick={() => setFilterKategori(k.kode)}
              >
                {k.kode === 'semua' ? 'Semua' : k.kode}
              </button>
            ))}
          </div>
          <label>
            Status{' '}
            <select value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}>
              <option value="belum">Belum selesai</option>
              <option value="selesai">Selesai</option>
              <option value="semua">Semua</option>
            </select>
          </label>
        </div>
      )}

      <Galat>{galatAksi}</Galat>

      {memuat && tugas.length === 0 ? (
        <Memuat>Memuat tugas…</Memuat>
      ) : galat ? (
        <Galat onUlang={muat}>{galat}</Galat>
      ) : tugas.length === 0 ? (
        <Kosong judul="Belum ada tugas">
          <p>Tambahkan tugas pertamamu, misalnya "latihan soal kalkulus untuk kuis" atau "unggah tugas ke LMS".</p>
          <button className="tombol tombol-utama" onClick={() => setForm({ awal: null })}>
            + Tambah tugas
          </button>
        </Kosong>
      ) : tampil.length === 0 ? (
        <Kosong judul="Tidak ada tugas yang cocok dengan saringan" />
      ) : (
        <>
          <p className="redup catatan-cairan">Panjang bar = perkiraan durasi, dibanding tugas terpanjang yang tampil.</p>
          <ul className="daftar-tugas">
            {tampil.map((t) => {
              const sisa = sisaHari(t.tenggat)
              return (
                <li key={t.id} className={`tugas kat-${t.kategori_final.toLowerCase()}`}>
                  <div className={`kartu-tugas${t.selesai ? ' selesai' : ''}`}>
                    <label className="ketuk-centang">
                      <input
                        type="checkbox"
                        className="centang"
                        checked={t.selesai}
                        onChange={() => tandaiSelesai(t)}
                        aria-label={`Tandai "${t.nama}" ${t.selesai ? 'belum selesai' : 'selesai'}`}
                      />
                    </label>
                    <div className="isi-tugas">
                      <div className="baris-atas">
                        <span className="nama-tugas">{t.nama}</span>
                        <KategoriChip kode={t.kategori_final} dikoreksi={t.kategori_final !== t.kategori_prediksi} />
                      </div>
                      <div className="meta">
                        <span className={!t.selesai && sisa < 0 ? 'lewat' : !t.selesai && sisa <= 1 ? 'dekat' : ''}>
                          Tenggat {formatTenggat(t.tenggat)}
                          {!t.selesai && ` · ${labelSisaHari(sisa)}`}
                        </span>
                        <span className="durasi-tugas">
                          <Tabung
                            kategori={t.kategori_final}
                            nilai={t.selesai ? 0 : t.durasi_menit}
                            maks={durasiTerpanjang}
                            className="tabung-tugas"
                          />
                          {formatMenit(t.durasi_menit)}
                        </span>
                        <span>Kepentingan {SKALA[t.kepentingan]}</span>
                        <span>Manfaat {SKALA[t.manfaat]}</span>
                      </div>
                      {t.prasyarat_ids.length > 0 && (
                        <div className="meta">
                          <span>Setelah: {t.prasyarat_ids.map((p) => namaTugas[p] ?? `#${p}`).join(', ')}</span>
                        </div>
                      )}
                    </div>
                    <div className="aksi-tugas">
                      <button
                        className="tombol tombol-kecil tombol-hantu"
                        onClick={() => setForm({ awal: t })}
                        aria-label={`Ubah "${t.nama}"`}
                      >
                        Ubah
                      </button>
                      <button
                        className="tombol tombol-kecil tombol-hantu tombol-bahaya"
                        onClick={() => hapus(t)}
                        aria-label={`Hapus "${t.nama}"`}
                      >
                        Hapus
                      </button>
                    </div>
                  </div>
                </li>
              )
            })}
          </ul>
        </>
      )}

      {form && <FormTugas awal={form.awal} semuaTugas={tugas} onBatal={() => setForm(null)} onSimpan={setelahSimpan} />}
    </section>
  )
}
