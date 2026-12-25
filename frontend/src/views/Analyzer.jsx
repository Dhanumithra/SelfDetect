import { useEffect, useState } from 'react'
import { Play, Download, Copy, FlaskConical, AlertTriangle, Check, Trash2 } from 'lucide-react'
import { api, load, save } from '../api'
import Gauge from '../components/Gauge'
import Signals from '../components/Signals'
import Heatmap from '../components/Heatmap'

const DOMAINS = ['general', 'academic', 'blog', 'technical']
const markdown = (r) => `# SelfDetect report\n\nScore: ${r.score}/100 (${r.label}), range ${r.band.join('-')}\nDomain: ${r.domain}, words: ${r.word_count}\n\n${r.warnings.map((w) => `> ${w}`).join('\n')}\n\n${r.signals.map((s) => `- ${s.name}: ${Math.round(s.score * 100)}%. ${s.explanation}`).join('\n')}\n`

function download(name, body) {
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob([body]))
  a.download = name
  a.click()
  URL.revokeObjectURL(a.href)
}

export default function Analyzer({ text, setText, domain, setDomain }) {
  const [done, setDone] = useState(null)
  const [busy, setBusy] = useState(false)
  const [copied, setCopied] = useState(false)
  const [error, setError] = useState('')
  const [samples, setSamples] = useState([])
  const [next, setNext] = useState(0)
  const [history, setHistory] = useState(() => load('scans', []))

  const words = text.trim() ? text.trim().split(/\s+/).length : 0
  const readiness = Math.min(100, Math.round((words / 60) * 100))

  const run = async () => {
    if (!text.trim() || busy) return
    setBusy(true); setError('')
    try {
      const result = await api.analyze({ text, domain })
      setDone({ text, result })
      const h = [{ text, domain, score: result.score, at: Date.now() }, ...history].slice(0, 10)
      setHistory(h); save('scans', h)
    } catch (e) { setError(e.message) }
    setBusy(false)
  }

  useEffect(() => { api.samples().then(setSamples).catch((e) => setError(e.message)) }, [])
  const sample = () => { const s = samples[next % samples.length]; setText(s.text); setDomain(s.domain); setNext(next + 1) }
  const copyMd = () => {
    navigator.clipboard.writeText(markdown(done.result))
      .then(() => { setCopied(true); setTimeout(() => setCopied(false), 1800) })
      .catch(() => setError('Copy was blocked by the browser.'))
  }
  const r = done?.result

  return (
    <div className="space-y-6">
      <section className="panel space-y-3.5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-1.5" role="group" aria-label="Writing style">
            {DOMAINS.map((d) => (
              <button
                key={d}
                type="button"
                onClick={() => setDomain(d)}
                className={`cursor-pointer rounded-lg px-2.5 py-1 text-xs font-medium capitalize transition ${
                  domain === d ? 'bg-gold/20 text-gold ring-1 ring-gold/40' : 'text-mute hover:bg-white/5 hover:text-ink'
                }`}
              >
                {d}
              </button>
            ))}
          </div>
          <div className="flex items-center gap-3 text-xs text-mute">
            <span>{words} / 60+ words</span>
            <div className="h-1.5 w-20 overflow-hidden rounded-full bg-white/10">
              <div className="h-full rounded-full transition-all duration-300" style={{ width: `${readiness}%`, background: words >= 60 ? '#34d399' : '#e2b86b' }} />
            </div>
          </div>
        </div>

        <textarea
          aria-label="Text to analyze"
          className="field prose-text h-48 w-full resize-y"
          placeholder="Paste at least 60 words for best accuracy, then press Ctrl+Enter…"
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => (e.ctrlKey || e.metaKey) && e.key === 'Enter' && run()}
        />

        <div className="flex flex-wrap items-center gap-2">
          <button className="btn primary" onClick={run} disabled={busy || !text.trim()}>
            <Play size={15} />{busy ? 'Analyzing…' : 'Analyze Text'}
          </button>
          <button className="btn" onClick={sample} disabled={!samples.length}>
            <FlaskConical size={15} />Load sample
          </button>
          {text && (
            <button className="btn" onClick={() => { setText(''); setDone(null) }} title="Clear text">
              <Trash2 size={14} />Clear
            </button>
          )}
          {history.length > 0 && (
            <select
              aria-label="Saved scans"
              className="field py-1.5 text-xs text-mute"
              value=""
              onChange={(e) => { const h = history[e.target.value]; setText(h.text); setDomain(h.domain) }}
            >
              <option value="" disabled>Recent scans ({history.length})</option>
              {history.map((h, i) => <option key={h.at} value={i}>{h.score}/100 · {h.text.slice(0, 32)}…</option>)}
            </select>
          )}
          {r && (
            <div className="ml-auto flex flex-wrap gap-2">
              <button className="btn" onClick={copyMd}>
                {copied ? <Check size={15} className="text-human" /> : <Copy size={15} />}
                {copied ? 'Copied' : 'Copy report'}
              </button>
              <button className="btn" onClick={() => download('report.md', markdown(r))}><Download size={15} />MD</button>
              <button className="btn" onClick={() => download('report.json', JSON.stringify(r, null, 2))}><Download size={15} />JSON</button>
            </div>
          )}
        </div>
      </section>

      {error && <p role="alert" className="rounded-xl border border-ai/30 bg-ai/10 px-4 py-2.5 text-sm text-ai">{error}</p>}

      {!r ? (
        <div className="panel py-14 text-center">
          <p className="text-sm font-medium text-ink/85">Ready to scan</p>
          <p className="mt-1 text-xs text-mute">Paste your text above or click “Load sample” to inspect sentence triggers and style signals.</p>
        </div>
      ) : (
        <div className="space-y-6">
          {r.warnings.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {r.warnings.map((w) => (
                <p key={w} className="inline-flex items-center gap-2 rounded-xl border border-mixed/30 bg-mixed/10 px-3.5 py-2 text-xs text-mixed">
                  <AlertTriangle size={14} />{w}
                </p>
              ))}
            </div>
          )}
          <Gauge result={r} />
          <Heatmap key={done.text} text={done.text} sentences={r.sentences} />
          <Signals signals={r.signals} />
        </div>
      )}
    </div>
  )
}
