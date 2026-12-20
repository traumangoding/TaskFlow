import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../api.js'
import { KATEGORI, PETA_KATEGORI } from '../kategori.js'
import { formatHari, formatMenit, formatTenggat, isoTanggal, tanggalLokal } from '../format.js'
import KategoriChip from '../components/KategoriChip.jsx'
import Ikon from '../components/Ikon.jsx'
import { Galat, Kosong, Memuat } from '../components/Pesan.jsx'

/** Tanggal hari terakhir tiap tugas muncul di jadwal. */
function hariTerakhir(jadwal) {
  const hasil = {}
  for (const h of jadwal.hari) for (const b of h.blok) for (const s of b.sesi) hasil[s.tugas_id] = h.tanggal
  return hasil
}

/** Tujuh tanggal berturut-turut mulai dari `mulai` (YYYY-MM-DD). */
function tujuhHari(mulai) {
  const d0 = tanggalLokal(mulai)
  return Array.from({ length: 7 }, (_, i) => isoTanggal(new Date(d0.getFullYear(), d0.getMonth(), d0.getDate() + i)))
}

/**
 * Isi warna di balik kaca: tinggi = menit terpakai dibanding kapasitas, lapisan = kategori tiap blok.
 * Murni hiasan data; angkanya selalu juga ditulis sebagai teks.
 */
function Cairan({ blok, kapasitas, arah = 'tegak' }) {
  const total = blok.reduce((a, b) => a + b.durasi_menit, 0)
  if (!total) return null
  const ukuran = `${Math.min(100, (total / kapasitas) * 100)}%`
  return (
    <span
      className={`cairan cairan-${arah}`}
      style={arah === 'tegak' ? { height: ukuran } : { width: ukuran }}
      aria-hidden="true"
    >
      {blok.map((b, i) => (
        <span key={i} className={`kat-${b.kategori.toLowerCase()}`} style={{ flexGrow: b.durasi_menit }} />
      ))}
    </span>
  )
}

function StripMinggu({ mulai, petaHari, kapasitas, hariIni }) {
  return (
    <div className="strip-wadah">
      <ol className="strip-minggu kaca" aria-label="Tujuh hari pertama jadwal">
        {tujuhHari(mulai).map((tgl) => {
          const h = petaHari[tgl]
          const d = tanggalLokal(tgl)
          const namaHari = d.toLocaleDateString('id-ID', { weekday: 'short' })
          const terpakai = h?.terpakai_menit ?? 0
          return (
            <li
              key={tgl}
              aria-current={tgl === hariIni ? 'date' : undefined}
              aria-label={`${formatHari(tgl)}: ${terpakai ? `${terpakai} dari ${kapasitas} menit terisi` : 'kosong'}`}
            >
              <span className="strip-nama">{namaHari}</span>
              <span className="strip-tanggal">{d.getDate()}</span>
            </li>
          )
        })}
      </ol>
      <div className="strip-cairan" aria-hidden="true">
        {tujuhHari(mulai).map((tgl) => (
          <span key={tgl}>{petaHari[tgl] && <Cairan blok={petaHari[tgl].blok} kapasitas={kapasitas} />}</span>
        ))}
      </div>
    </div>
  )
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
  const petaHari = useMemo(() => Object.fromEntries((jadwal?.hari ?? []).map((h) => [h.tanggal, h])), [jadwal])
  const terakhir = useMemo(() => (jadwal ? hariTerakhir(jadwal) : {}), [jadwal])
  const aktif = tugas.filter((t) => !t.selesai)
  const kapasitas = jadwal?.kapasitas_harian_menit ?? 1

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
            Mulai <input type="date" value={mulai} onChange={(e) => e.target.value && setMulai(e.target.value)} />
          </label>
          <button className="tombol tombol-utama" onClick={susun} disabled={memuat}>
            {memuat ? 'Menyusun…' : 'Susun ulang jadwal'}
          </button>
        </div>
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
        <Kosong judul="Semua tugas sudah selesai">
          <p>Tidak ada yang perlu dijadwalkan. Tambah tugas baru kapan saja.</p>
        </Kosong>
      ) : (
        <>
          <StripMinggu mulai={mulai} petaHari={petaHari} kapasitas={kapasitas} hariIni={hariIni} />

          <p className="ringkasan">
            {aktif.length} tugas aktif · {jadwal.hari.length} hari · kapasitas {formatMenit(kapasitas)} per hari (ubah di{' '}
            <a href="#/pengaturan">Pengaturan</a>). Warna di balik kaca = menit terpakai, per kategori.
          </p>

          <div className="legenda" aria-label="Keterangan warna kategori">
            {KATEGORI.map((k) => (
              <KategoriChip key={k.kode} kode={k.kode} />
            ))}
          </div>

          {jadwal.peringatan.length > 0 && (
            <div className="pesan pesan-peringatan" role="alert">
              <strong>{jadwal.peringatan.length} tugas berisiko terlambat</strong>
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
              <li key={h.tanggal} className="hari">
                <Cairan blok={h.blok} kapasitas={kapasitas} />
                <div className="kartu-hari kaca">
                  <div className="kepala-hari">
                    <h2>
                      {formatHari(h.tanggal)}
                      {h.tanggal === hariIni && <span className="lencana">hari ini</span>}
                    </h2>
                    <span className="pemakaian">
                      {h.terpakai_menit} / {kapasitas} mnt
                    </span>
                  </div>
                  <ol className="daftar-blok">
                    {h.blok.map((b, i) => {
                      const k = PETA_KATEGORI[b.kategori]
                      return (
                        <li key={i} className={`blok kat-${b.kategori.toLowerCase()}`}>
                          <span
                            className="kapsul"
                            style={{ minHeight: `${Math.max(44, b.durasi_menit * 0.9)}px` }}
                            aria-hidden="true"
                          >
                            <Ikon nama={b.kategori} />
                          </span>
                          <div className="isi-blok">
                            <p className="kepala-blok">
                              {b.kategori} · {k?.nama} · {formatMenit(b.durasi_menit)}
                            </p>
                            <ul className="daftar-sesi">
                              {b.sesi.map((s) => (
                                <li key={`${s.tugas_id}-${s.sesi_ke}`} className={s.berisiko_terlambat ? 'berisiko' : ''}>
                                  <span className="nama-sesi">{s.nama}</span>
                                  <span className="durasi">{formatMenit(s.durasi_menit)}</span>
                                  {s.dari > 1 && (
                                    <span className="lencana lencana-redup">
                                      sesi {s.sesi_ke} dari {s.dari}
                                    </span>
                                  )}
                                  {s.berisiko_terlambat && <span className="lencana lencana-bahaya">lewat tenggat</span>}
                                </li>
                              ))}
                            </ul>
                          </div>
                        </li>
                      )
                    })}
                  </ol>
                </div>
              </li>
            ))}
          </ol>

          {jadwal.tidak_terjadwal.length > 0 && (
            <div className="kartu">
              <h2>Tidak terjadwal (lebih dari 30 hari)</h2>
              <ul className="daftar-sesi">
                {jadwal.tidak_terjadwal.map((s) => (
                  <li key={`${s.tugas_id}-${s.sesi_ke}`} className="berisiko">
                    <span className="nama-sesi">{petaTugas[s.tugas_id]?.nama ?? `Tugas #${s.tugas_id}`}</span>
                    <span className="durasi">{formatMenit(s.durasi_menit)}</span>
                    <span className="lencana lencana-redup">sesi {s.sesi_ke}</span>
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
