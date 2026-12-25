import { useState } from 'react'
import { ChevronLeft, ChevronRight, MousePointerClick } from 'lucide-react'
import { color } from '../api'

export default function Heatmap({ text, sentences }) {
  const best = sentences.reduce((top, s, i) => (s.risk > (sentences[top]?.risk ?? -1) ? i : top), 0)
  const [pick, setPick] = useState(sentences[best]?.reasons.length ? best : null)

  let at = 0
  const parts = []
  // Python offsets count code points, so slice an array of code points (emoji safe).
  const chars = Array.from(text)
  const cut = (a, b) => chars.slice(a, b).join('')
  sentences.forEach((s, i) => {
    parts.push(cut(at, s.start))
    const flagged = s.reasons.length > 0
    parts.push(
      <button
        key={i}
        onClick={() => setPick(i)}
        title={s.reasons.join('; ') || 'No specific trigger'}
        className="inline cursor-pointer rounded-md px-1 py-0.5 text-left transition hover:brightness-125"
        style={{
          background: flagged ? `${color(s.risk * 100)}28` : 'transparent',
          boxShadow: pick === i ? 'inset 0 -2px 0 #e2b86b' : 'none',
        }}
      >
        {cut(s.start, s.end)}
      </button>
    )
    at = s.end
  })
  parts.push(cut(at))
  const s = sentences[pick]
  const riskPct = s ? Math.round(s.risk * 100) : 0
  const step = (dir) => {
    if (!sentences.length) return
    const cur = pick ?? 0
    setPick((cur + dir + sentences.length) % sentences.length)
  }

  return (
    <section className="space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-sm font-semibold tracking-wide text-ink">Sentence Breakdown</h2>
        <div className="flex items-center gap-3 text-xs text-mute">
          <span className="flex items-center gap-1.5"><i className="h-2 w-2 rounded-full bg-human" />Low risk</span>
          <span className="flex items-center gap-1.5"><i className="h-2 w-2 rounded-full bg-mixed" />Medium</span>
          <span className="flex items-center gap-1.5"><i className="h-2 w-2 rounded-full bg-ai" />High risk</span>
        </div>
      </div>
      <div className="grid gap-4 lg:grid-cols-[2fr_1fr]">
        <div className="panel prose-text text-[16px]">{parts}</div>
        <aside className="panel flex flex-col justify-between text-sm">
          {s ? (
            <div className="space-y-3">
              <div className="flex items-center justify-between gap-2 border-b border-white/10 pb-2.5">
                <b className="text-ink">Sentence {pick + 1} of {sentences.length}</b>
                <span className="rounded-full px-2.5 py-0.5 text-xs font-semibold" style={{ color: color(riskPct), background: `${color(riskPct)}1f` }}>
                  {riskPct}% risk · {s.words}w
                </span>
              </div>
              {s.reasons.length ? (
                <ul className="space-y-2">
                  {s.reasons.map((r) => (
                    <li key={r} className="rounded-xl bg-white/[0.04] px-3 py-2 text-xs leading-relaxed text-ink ring-1 ring-white/5">
                      {r}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-xs text-mute">No specific AI-style triggers found in this sentence.</p>
              )}
            </div>
          ) : (
            <div className="flex h-full flex-col items-center justify-center py-6 text-center text-mute">
              <MousePointerClick size={22} className="mb-2 text-gold/70" />
              <p className="text-sm font-medium text-ink/80">Inspect a sentence</p>
              <p className="mt-1 text-xs text-mute">Click any highlighted sentence on the left to see why it was flagged.</p>
            </div>
          )}
          {sentences.length > 1 && (
            <div className="mt-4 flex items-center justify-between border-t border-white/10 pt-3">
              <button type="button" onClick={() => step(-1)} className="btn py-1 text-xs"><ChevronLeft size={14} />Prev</button>
              <button type="button" onClick={() => step(1)} className="btn py-1 text-xs">Next<ChevronRight size={14} /></button>
            </div>
          )}
        </aside>
      </div>
    </section>
  )
}
