import { useEffect, useState } from 'react'
import { api } from './api.js'
import HalamanTugas from './pages/Tugas.jsx'
import HalamanJadwal from './pages/Jadwal.jsx'
import HalamanPengaturan from './pages/Pengaturan.jsx'
import Ikon from './components/Ikon.jsx'

const HALAMAN = [
  { kunci: 'jadwal', label: 'Jadwal', Komponen: HalamanJadwal },
  { kunci: 'tugas', label: 'Tugas', Komponen: HalamanTugas },
  { kunci: 'pengaturan', label: 'Pengaturan', Komponen: HalamanPengaturan },
]

function halamanDariHash() {
  const k = window.location.hash.replace(/^#\/?/, '')
  return HALAMAN.some((h) => h.kunci === k) ? k : 'tugas'
}

export default function App() {
  const [aktif, setAktif] = useState(halamanDariHash)
  const [serverMati, setServerMati] = useState(false)
  const [versiSesi, setVersiSesi] = useState(0) // naik saat pengguna memulai sesi baru

  useEffect(() => {
    const ganti = () => setAktif(halamanDariHash())
    window.addEventListener('hashchange', ganti)
    return () => window.removeEventListener('hashchange', ganti)
  }, [])

  useEffect(() => {
    api.kesehatan().then(
      () => setServerMati(false),
      () => setServerMati(true),
    )
  }, [aktif])

  const { Komponen } = HALAMAN.find((h) => h.kunci === aktif)
  const hariIni = new Date().toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'long' })

  return (
    <div className="aplikasi">
      <div className="bingkai">
        <header className="kepala">
          <a className="merek pil-kepala" href="#/jadwal" aria-label="TaskFlow AI, ke halaman Jadwal">
            <img src="/favicon.svg" alt="" width="30" height="30" />
            <span className="merek-teks" aria-hidden="true">
              TaskFlow <span className="merek-ai">AI</span>
            </span>
          </a>
          {/* Satu navigasi: di layar lebar menempel di atas, di HP menjadi bilah kaca di bawah. */}
          <nav className="navigasi kaca" aria-label="Halaman">
            {HALAMAN.map((h) => (
              <a key={h.kunci} href={`#/${h.kunci}`} aria-current={aktif === h.kunci ? 'page' : undefined}>
                <Ikon nama={h.kunci} />
                <span>{h.label}</span>
              </a>
            ))}
          </nav>
          <p className="tanggal-kini pil-kepala">{hariIni}</p>
        </header>
        {serverMati && (
          <div className="pita-galat" role="alert">
            Server tidak dapat dihubungi. Data tidak bisa dimuat atau disimpan sampai server tersambung lagi.
          </div>
        )}
        <main className="isi">
          <Komponen key={`${aktif}-${versiSesi}`} onSesiBaru={() => setVersiSesi((v) => v + 1)} />
        </main>
      </div>
    </div>
  )
}
