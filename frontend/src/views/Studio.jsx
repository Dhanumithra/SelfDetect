import { useState } from 'react'
import { Wand2, ArrowRight, Copy, Check, RotateCcw } from 'lucide-react'
import { api, load, save, color } from '../api'

const MODES = {
  conversational: 'Natural Conversational',
  academic: 'Academic Polished',
  concise: 'Concise & Punchy',
}

export default function Studio({ text, setText, domain }) {
  const [mode, setMode] = useState('conversational')
  const [done, setDone] = useState(null)
  const [busy, setBusy] = useState(false)
  const [copied, setCopied] = useState(false)
  const [error, setError] = useState('')
  const [name, setName] = useState('')
  const [profiles, setProfiles] = useState(() => load('profiles', []))

  const run = async () => {
    if (!text.trim() || busy) return
    setBusy(true); setError('')
    try { setDone(await api.humanize({ text, mode, domain })) } catch (e) { setError(e.message) }
    setBusy(false)
  }
  const add = () => {
    const p = [...profiles.filter((x) => x.name !== name), { name, mode }]
    setProfiles(p); save('profiles', p); setName('')
  }
  const copyOut = () => {
    navigator.clipboard.writeText(done.text)
      .then(() => { setCopied(true); setTimeout(() => setCopied(false), 1800) })
      .catch(() => setError('Copy was blocked by the browser.'))
  }

  return (
    <div className="space-y-6">
      <section className="panel space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap gap-1.5" role="group" aria-label="Rewrite style">
            {Object.entries(MODES).map(([k, v]) => (
              <button
                key={k}
                type="button"
                onClick={() => setMode(k)}
                className={`cursor-pointer rounded-lg px-3 py-1 text-xs font-medium transition ${
                  mode === k ? 'bg-gold/20 text-gold ring-1 ring-gold/40' : 'text-mute hover:bg-white/5 hover:text-ink'
                }`}
              >
                {v}
              </button>
            ))}
          </div>
          {profiles.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5">
              {profiles.map((p) => (
                <button key={p.name} className="rounded-lg bg-white/5 px-2.5 py-1 text-xs text-mute hover:text-ink" onClick={() => setMode(p.mode)}>
                  {p.name}
                </button>
              ))}
            </div>
          )}
        </div>

        <textarea
          aria-label="Text to rewrite"
          className="field prose-text h-40 w-full resize-y"
          placeholder="Paste text to rewrite in a more natural style…"
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => (e.ctrlKey || e.metaKey) && e.key === 'Enter' && run()}
        />

        <div className="flex flex-wrap items-center gap-2">
          <button className="btn primary" onClick={run} disabled={busy || !text.trim()}>
            <Wand2 size={15} />{busy ? 'Rewriting…' : 'Rewrite Text'}
          </button>
          <div className="ml-auto flex items-center gap-2">
            <input aria-label="Profile name" className="field py-1.5 text-xs" placeholder="Save preset name…" value={name} onChange={(e) => setName(e.target.value)} />
            <button className="btn" onClick={add} disabled={!name.trim()}>Save preset</button>
          </div>
        </div>
      </section>

      {error && <p role="alert" className="rounded-xl border border-ai/30 bg-ai/10 px-4 py-2.5 text-sm text-ai">{error}</p>}

      {!done ? (
        <div className="panel py-12 text-center">
          <p className="text-sm font-medium text-ink/80">Ready to rewrite</p>
          <p className="mt-1 text-xs text-mute">Choose a style above and click “Rewrite Text” to see the word-by-word diff and updated score.</p>
        </div>
      ) : (
        <div className="space-y-5">
          <div className="panel flex flex-wrap items-center justify-between gap-4">
            <div className="flex flex-wrap items-center gap-4">
              <div className="flex items-center gap-2.5 text-lg font-semibold">
                <span className="text-xs font-normal text-mute">AI Score</span>
                <b style={{ color: color(done.before.score) }}>{done.before.score}</b>
                <ArrowRight size={16} className="text-mute" />
                <b style={{ color: color(done.after.score) }}>{done.after.score}</b>
                <span className="rounded-full bg-white/5 px-2 py-0.5 text-xs text-mute">
                  {done.after.score - done.before.score > 0 ? '+' : ''}{done.after.score - done.before.score}
                </span>
              </div>
              <span className="rounded-full bg-gold/15 px-3 py-1 text-xs font-semibold text-gold">
                Meaning preserved: {Math.round(done.preservation.similarity)}%
              </span>
            </div>
            <div className="flex gap-2">
              <button className="btn" onClick={copyOut}>
                {copied ? <Check size={15} className="text-human" /> : <Copy size={15} />}
                {copied ? 'Copied' : 'Copy rewrite'}
              </button>
              <button className="btn" onClick={() => setText(done.text)}>
                <RotateCcw size={15} />Use as input
              </button>
            </div>
          </div>

          {done.preservation.alerts.map((a) => (
            <p key={a} role="alert" className="rounded-xl border border-ai/30 bg-ai/10 px-4 py-2 text-xs text-ai">{a}</p>
          ))}

          <div className="grid gap-4 md:grid-cols-2">
            <div className="panel space-y-2">
              <p className="text-xs font-semibold uppercase tracking-wider text-mute">Original</p>
              <div className="prose-text text-[15px]">
                {done.diff.filter((d) => d.op !== 'added').map((d, i) => d.op === 'same' ? d.text : <del key={i} className="rounded bg-ai/20 px-0.5">{d.text}</del>)}
              </div>
            </div>
            <div className="panel space-y-2">
              <p className="text-xs font-semibold uppercase tracking-wider text-human">Rewritten</p>
              <div className="prose-text text-[15px]">
                {done.diff.filter((d) => d.op !== 'removed').map((d, i) => d.op === 'same' ? d.text : <ins key={i} className="rounded bg-human/20 px-0.5 no-underline">{d.text}</ins>)}
              </div>
            </div>
          </div>

          <div className="panel space-y-2 text-sm">
            <b className="text-ink">{done.changes.length} edits made</b>
            {done.changes.length === 0 ? (
              <p className="text-xs text-mute">No rule-based edits were needed for this text.</p>
            ) : (
              <div className="space-y-1.5">
                {done.changes.map((c, i) => (
                  <p key={i} className="rounded-lg bg-white/[0.03] px-3 py-1.5 text-xs">
                    <span className="mr-2 font-medium text-gold">{c.rule}:</span>
                    <del className="text-ai/80">{c.before}</del> → <span className="text-human">{c.after || '(removed)'}</span>
                  </p>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
