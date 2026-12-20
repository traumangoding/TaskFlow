import { useCallback, useEffect, useMemo, useState } from 'react'
import { api } from '../api.js'
import { KATEGORI, PETA_KATEGORI } from '../kategori.js'
import { formatHari, formatMenit, formatTenggat, isoTanggal, tanggalLokal } from '../format.js'
import KategoriChip from '../components/KategoriChip.jsx'
import Ikon from '../components/Ikon.jsx'
import Cairan from '../components/Cairan.jsx'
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

function StripMinggu({ mulai, petaHari, kapasitas, hariIni }) {
  const hari = tujuhHari(mulai)
  return (
    <div className="strip-wadah">
      <div className="strip-cairan" aria-hidden="true">
        {hari.map((tgl) => (
          <span key={tgl}>
            <Cairan arah="tegak" isi={lapisanHari(petaHari[tgl])} maks={kapasitas} />
          </span>
        ))}
      </div>
      <ol className="strip-minggu kaca" aria-label="Tujuh hari pertama jadwal">
        {hari.map((tgl) => {
          const h = petaHari[tgl]
          const d = tanggalLokal(tgl)
          const terpakai = h?.terpakai_menit ?? 0
          return (
            <li
              key={tgl}
              aria-current={tgl === hariIni ? 'date' : undefined}
              aria-label={`${formatHari(tgl)}: ${terpakai ? `${terpakai} dari ${kapasitas} menit terisi` : 'kosong'}`}
            >
              <span className="strip-nama">{d.toLocaleDateString('id-ID', { weekday: 'short' })}</span>
              <span className="strip-tanggal">{d.getDate()}</span>
            </li>
          )
        })}
      </ol>
    </div>
  )
}

/** Lapisan cairan satu hari: satu lapisan per blok, sesuai urutan jadwal. */
function lapisanHari(h) {
  return (h?.blok ?? []).map((b) => ({ kategori: b.kategori, nilai: b.durasi_menit }))
}

function KartuHari({ h, kapasitas, hariIni, fokus = false }) {
  return (
    <div className={`hari${fokus ? ' hari-fokus' : ''}`}>
      <Cairan arah="tegak" isi={lapisanHari(h)} maks={kapasitas} />
      <article className="kartu-hari kaca">
        <header className="kepala-hari">
          <h2>
            {formatHari(h.tanggal)}
            {h.tanggal === hariIni && <span className="lencana">hari ini</span>}
          </h2>
          <span className="pemakaian">
            {h.terpakai_menit} / {kapasitas} mnt
          </span>
        </header>
        {fokus && h.terpakai_menit < kapasitas && (
          <p className="sisa-kapasitas">Sisa {formatMenit(kapasitas - h.terpakai_menit)} belum terisi</p>
        )}
        <ol className="daftar-blok">
          {h.blok.map((b, i) => {
            const k = PETA_KATEGORI[b.kategori]
            const satuSesi = b.sesi.length === 1
            return (
              <li key={i} className={`blok kat-${b.kategori.toLowerCase()}`}>
                <span className="ikon-blok" aria-hidden="true">
                  <Ikon nama={b.kategori} ukuran={fokus ? 20 : 16} />
                </span>
                <div className="isi-blok">
                  <p className="kepala-blok">
                    <b>{b.kategori}</b> {k?.nama} · {formatMenit(b.durasi_menit)}
                  </p>
                  <ul className="daftar-sesi">
                    {b.sesi.map((s) => (
                      <li key={`${s.tugas_id}-${s.sesi_ke}`} className={s.berisiko_terlambat ? 'berisiko' : ''}>
                        <span className="nama-sesi">{s.nama}</span>
                        {!satuSesi && <span className="durasi">{formatMenit(s.durasi_menit)}</span>}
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
      </article>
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
          <label className="pil-tanggal">
            <span>Mulai</span>
            <input type="date" aria-label="Mulai" value={mulai} onChange={(e) => e.target.value && setMulai(e.target.value)} />
          </label>
          <button className="tombol tombol-utama" onClick={susun} disabled={memuat}>
            {memuat ? 'Menyusun…' : 'Susun ulang'}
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
            <a href="#/pengaturan">Pengaturan</a>). Warna di balik kaca = menit terpakai, per kategori:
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

          {jadwal.hari.length > 0 && (
            <div className="papan-jadwal">
              <section aria-labelledby="judul-fokus" className="kolom-fokus">
                <h2 id="judul-fokus" className="judul-bagian">
                  {jadwal.hari[0].tanggal === hariIni ? 'Kerjakan hari ini' : 'Jadwal terdekat'}
                </h2>
                <KartuHari h={jadwal.hari[0]} kapasitas={kapasitas} hariIni={hariIni} fokus />
              </section>
              {jadwal.hari.length > 1 && (
                <section aria-labelledby="judul-berikut" className="kolom-berikut">
                  <h2 id="judul-berikut" className="judul-bagian">
                    Hari berikutnya
                  </h2>
                  <ol className="daftar-hari">
                    {jadwal.hari.slice(1).map((h) => (
                      <li key={h.tanggal}>
                        <KartuHari h={h} kapasitas={kapasitas} hariIni={hariIni} />
                      </li>
                    ))}
                  </ol>
                </section>
              )}
            </div>
          )}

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
