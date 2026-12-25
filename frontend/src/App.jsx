import { useState } from 'react'
import { ScanText, Wand2, ShieldCheck } from 'lucide-react'
import Analyzer from './views/Analyzer'
import Studio from './views/Studio'

const TABS = {
  analyzer: { label: 'Analyzer', icon: ScanText },
  studio: { label: 'Humanizer Studio', icon: Wand2 },
}
const fromPath = () => (TABS[location.pathname.slice(1)] ? location.pathname.slice(1) : 'analyzer')

export default function App() {
  const [tab, setTab] = useState(fromPath)
  const [text, setText] = useState('')
  const [domain, setDomain] = useState('general')
  const go = (k) => { history.pushState(null, '', `/${k}`); setTab(k) }
  const shared = { text, setText, domain, setDomain }
  return (
    <div className="mx-auto max-w-6xl px-4 py-6 sm:px-6">
      <header className="mb-7 flex flex-wrap items-center justify-between gap-4 border-b border-white/10 pb-4">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gold/15 text-gold ring-1 ring-gold/30">
            <ShieldCheck size={20} />
          </div>
          <div>
            <h1 className="text-lg font-bold tracking-tight text-ink">SelfDetect</h1>
            <p className="text-xs text-mute">Local AI-text forensics &amp; rewriting</p>
          </div>
        </div>
        <nav className="flex gap-1.5 rounded-xl bg-white/[0.04] p-1 ring-1 ring-white/10">
          {Object.entries(TABS).map(([k, { label, icon: Icon }]) => (
            <button
              key={k}
              onClick={() => go(k)}
              aria-current={tab === k}
              className={`flex cursor-pointer items-center gap-2 rounded-lg px-3.5 py-1.5 text-sm font-medium transition ${
                tab === k ? 'bg-gold text-bg shadow-sm' : 'text-mute hover:text-ink'
              }`}
            >
              <Icon size={15} />
              {label}
            </button>
          ))}
        </nav>
      </header>
      <main>
        {tab === 'analyzer' && <Analyzer {...shared} />}
        {tab === 'studio' && <Studio {...shared} />}
      </main>
      <footer className="mt-10 border-t border-white/10 pt-4 text-center text-xs text-mute">
        Runs 100% locally · Scores are style estimates, never proof of authorship.
      </footer>
    </div>
  )
}
