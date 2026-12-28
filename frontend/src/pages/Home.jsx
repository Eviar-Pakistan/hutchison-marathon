import { Link } from 'react-router-dom'

const topLayers = [
  { src: '/1x/Top Banner.png', alt: '' },
  { src: '/1x/Ribbon.png', alt: '' },
  { src: '/1x/Main Logo.png', alt: 'Hutchison Ports Walkathon 2027 Pakistan' },
]

const midLayers = [
  { src: '/1x/Text 1.png', alt: 'Walk together, grow together' },
  { src: '/1x/Lines.png', alt: '' },
  { src: '/1x/Register now.png', alt: '' },
  { src: '/1x/Logo.png', alt: 'Karachi Port Trust' },
]

const bottomLayers = [
  { src: '/1x/Bottom Banner.png', alt: '' },
  { src: '/1x/Building 1.png', alt: '' },
]

function Sheet({ className, layers, children }) {
  return (
    <div className={`kv1-sheet ${className}`}>
      {layers.map((layer) => (
        <img key={layer.src} src={layer.src} alt={layer.alt} />
      ))}
      {children}
    </div>
  )
}

export default function Home() {
  return (
    <main className="kv1-page" aria-label="Hutchison Ports Walkathon 2027">
      <img className="kv1-bg" src="/1x/Main Gradient.png" alt="" />
      <Sheet className="kv1-sheet-top" layers={topLayers} />
      <Sheet className="kv1-sheet-mid" layers={midLayers}>
        <Link className="kv1-register" to="/register">
          Register now
        </Link>
      </Sheet>
      <Sheet className="kv1-sheet-bottom" layers={bottomLayers} />
    </main>
  )
}
