import { useEffect, useState } from 'react'
import { api } from './api.js'
import HalamanTugas from './pages/Tugas.jsx'
import HalamanJadwal from './pages/Jadwal.jsx'
import HalamanPengaturan from './pages/Pengaturan.jsx'

const HALAMAN = [
  { kunci: 'tugas', label: 'Tugas', Komponen: HalamanTugas },
  { kunci: 'jadwal', label: 'Jadwal', Komponen: HalamanJadwal },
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
    api.kesehatan().then(() => setServerMati(false), () => setServerMati(true))
  }, [aktif])

  const { Komponen } = HALAMAN.find((h) => h.kunci === aktif)

  return (
    <div className="aplikasi">
      <header className="kepala">
        <a className="merek" href="#/tugas">
          TaskFlow <span>AI</span>
        </a>
        <nav className="navigasi" aria-label="Halaman">
          {HALAMAN.map((h) => (
            <a key={h.kunci} href={`#/${h.kunci}`} aria-current={aktif === h.kunci ? 'page' : undefined}>
              {h.label}
            </a>
          ))}
        </nav>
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
  )
}
