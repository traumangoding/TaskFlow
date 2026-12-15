export function Galat({ children, onUlang }) {
  if (!children) return null
  return (
    <div className="pesan pesan-galat" role="alert">
      <span>{children}</span>
      {onUlang && (
        <button type="button" className="tombol tombol-kecil" onClick={onUlang}>
          Coba lagi
        </button>
      )}
    </div>
  )
}

export function Memuat({ children = 'Memuat…' }) {
  return (
    <div className="memuat" role="status">
      <span className="pemutar" aria-hidden="true" /> {children}
    </div>
  )
}

export function Kosong({ judul, children }) {
  return (
    <div className="kosong">
      <p className="kosong-judul">{judul}</p>
      {children}
    </div>
  )
}
