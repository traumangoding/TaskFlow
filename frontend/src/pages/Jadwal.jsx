import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../api.js'
import { KATEGORI } from '../kategori.js'
import { formatHari, formatMenit, formatTenggat, isoTanggal } from '../format.js'
import KategoriChip from '../components/KategoriChip.jsx'
import { Galat, Kosong, Memuat } from '../components/Pesan.jsx'

/** Tanggal hari terakhir tiap tugas muncul di jadwal. */
function hariTerakhir(jadwal) {
  const hasil = {}
  for (const h of jadwal.hari) for (const b of h.blok) for (const s of b.sesi) hasil[s.tugas_id] = h.tanggal
  return hasil
}

export default function HalamanJadwal() {
  const hariIni = isoTanggal(new Date())
  const [mulai, setMulai] = useState(hariIni)
  const [jadwal, setJadwal] = useState(null)
  const [tugas, setTugas] = useState([])
  const [memuat, setMemuat] = useState(true)
  const [galat, setGalat] = useState('')

  const susun = useCallback(() => {
    setMemuat(true)
    setGalat('')
    Promise.all([api.susunJadwal(mulai), api.daftarTugas()])
      .then(([j, t]) => {
        setJadwal(j)
        setTugas(t)
      })
      .catch((e) => setGalat(e.message))
      .finally(() => setMemuat(false))
  }, [mulai])

  useEffect(susun, [susun])

  const petaTugas = useMemo(() => Object.fromEntries(tugas.map((t) => [t.id, t])), [tugas])
  const terakhir = useMemo(() => (jadwal ? hariTerakhir(jadwal) : {}), [jadwal])
  const aktif = tugas.filter((t) => !t.selesai)

  return (
    <section>
      <div className="judul-halaman">
        <div>
          <h1>Jadwal</h1>
          <p className="redup">
            Tugas sekategori dikumpulkan dalam blok fokus (maks. 90 menit) supaya kamu jarang berpindah jenis pekerjaan.
          </p>
        </div>
        <div className="kendali-jadwal">
          <label>
            Mulai{' '}
            <input type="date" value={mulai} onChange={(e) => e.target.value && setMulai(e.target.value)} />
          </label>
          <button className="tombol tombol-utama" onClick={susun} disabled={memuat}>
            {memuat ? 'Menyusun…' : 'Susun ulang jadwal'}
          </button>
        </div>
      </div>

      <div className="legenda" aria-label="Keterangan warna kategori">
        {KATEGORI.map((k) => (
          <KategoriChip key={k.kode} kode={k.kode} />
        ))}
      </div>

      {memuat && !jadwal ? (
        <Memuat>Menyusun jadwal…</Memuat>
      ) : galat ? (
        <Galat onUlang={susun}>{galat}</Galat>
      ) : !jadwal ? null : tugas.length === 0 ? (
        <Kosong judul="Belum ada tugas">
          <p>
            Tambahkan tugas di halaman <a href="#/tugas">Tugas</a>, lalu kembali ke sini.
          </p>
        </Kosong>
      ) : aktif.length === 0 ? (
        <Kosong judul="Semua tugas sudah selesai 🎉" />
      ) : (
        <>
          <p className="ringkasan">
            {aktif.length} tugas aktif · {jadwal.hari.length} hari · kapasitas {formatMenit(jadwal.kapasitas_harian_menit)} per
            hari (ubah di <a href="#/pengaturan">Pengaturan</a>)
          </p>

          {jadwal.peringatan.length > 0 && (
            <div className="pesan pesan-peringatan" role="alert">
              <strong>
                {jadwal.peringatan.length} tugas berisiko terlambat
              </strong>
              <ul>
                {jadwal.peringatan.map((p) => {
                  const t = petaTugas[p.tugas_id]
                  const tak = jadwal.tidak_terjadwal.some((x) => x.tugas_id === p.tugas_id)
                  return (
                    <li key={p.tugas_id}>
                      <b>{t?.nama ?? `Tugas #${p.tugas_id}`}</b>:{' '}
                      {tak
                        ? 'tidak muat dalam 30 hari ke depan.'
                        : `baru selesai ${formatHari(terakhir[p.tugas_id])}, padahal tenggatnya ${t ? formatTenggat(t.tenggat) : '-'}.`}
                    </li>
                  )
                })}
              </ul>
              <small>Coba tambah kapasitas harian, kurangi durasi, atau mulai lebih awal.</small>
            </div>
          )}

          <ol className="daftar-hari">
            {jadwal.hari.map((h) => (
              <li key={h.tanggal} className="kartu-hari">
                <div className="kepala-hari">
                  <h2>
                    {formatHari(h.tanggal)}
                    {h.tanggal === hariIni && <span className="lencana">hari ini</span>}
                  </h2>
                  <span className="pemakaian" title="Terpakai dari kapasitas harian">
                    {formatMenit(h.terpakai_menit)} / {formatMenit(jadwal.kapasitas_harian_menit)}
                    <span className="batang">
                      <span style={{ width: `${Math.min(100, (h.terpakai_menit / jadwal.kapasitas_harian_menit) * 100)}%` }} />
                    </span>
                  </span>
                </div>
                <ol className="daftar-blok">
                  {h.blok.map((b, i) => (
                    <li key={i} className={`blok kat-${b.kategori.toLowerCase()}`}>
                      <div className="kepala-blok">
                        <KategoriChip kode={b.kategori} />
                        <span className="redup">Blok fokus {formatMenit(b.durasi_menit)}</span>
                      </div>
                      <ul className="daftar-sesi">
                        {b.sesi.map((s) => (
                          <li key={`${s.tugas_id}-${s.sesi_ke}`} className={s.berisiko_terlambat ? 'berisiko' : ''}>
                            <span className="nama-sesi">{s.nama}</span>
                            {s.dari > 1 && (
                              <span className="lencana lencana-redup">
                                sesi {s.sesi_ke} dari {s.dari}
                              </span>
                            )}
                            {s.berisiko_terlambat && <span className="lencana lencana-bahaya">⚠ lewat tenggat</span>}
                            <span className="durasi">{formatMenit(s.durasi_menit)}</span>
                          </li>
                        ))}
                      </ul>
                    </li>
                  ))}
                </ol>
              </li>
            ))}
          </ol>

          {jadwal.tidak_terjadwal.length > 0 && (
            <div className="kartu-hari">
              <h2>Tidak terjadwal (lebih dari 30 hari)</h2>
              <ul className="daftar-sesi">
                {jadwal.tidak_terjadwal.map((s) => (
                  <li key={`${s.tugas_id}-${s.sesi_ke}`} className="berisiko">
                    <span className="nama-sesi">{petaTugas[s.tugas_id]?.nama ?? `Tugas #${s.tugas_id}`}</span>
                    <span className="lencana lencana-redup">sesi {s.sesi_ke}</span>
                    <span className="durasi">{formatMenit(s.durasi_menit)}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </>
      )}
    </section>
  )
}
