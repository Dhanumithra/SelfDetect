import { Ruler, Sparkles, BookOpen, MessageSquareWarning, Activity, Repeat } from 'lucide-react'
import { color } from '../api'

const ICONS = {
  burstiness: Ruler,
  compression: Sparkles,
  lexical: BookOpen,
  formulaic: MessageSquareWarning,
  rhythm: Activity,
  predictability: Repeat,
}

function impactText(contribution) {
  if (contribution > 0.08) return { text: 'Pushes toward AI', cls: 'text-ai' }
  if (contribution < -0.08) return { text: 'Pushes toward Human', cls: 'text-human' }
  return { text: 'Neutral effect', cls: 'text-mute' }
}

export default function Signals({ signals }) {
  return (
    <section className="space-y-3">
      <div className="flex items-baseline justify-between">
        <h2 className="text-sm font-semibold tracking-wide text-ink">What shaped this score</h2>
        <span className="text-xs text-mute">Higher percentage = more AI-like</span>
      </div>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {signals.map((s) => {
          const pct = Math.round(s.score * 100)
          const impact = impactText(s.contribution)
          const Icon = ICONS[s.key] || Sparkles
          const c = color(pct)
          return (
            <div key={s.key} className="panel flex flex-col justify-between transition duration-200 hover:-translate-y-0.5 hover:border-white/20">
              <div>
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <span className="flex h-7 w-7 items-center justify-center rounded-lg bg-white/[0.05] text-gold">
                      <Icon size={14} />
                    </span>
                    <b className="text-sm text-ink">{s.name}</b>
                  </div>
                  <span className="rounded-full px-2.5 py-0.5 text-xs font-semibold" style={{ color: c, background: `${c}1a` }}>
                    {pct}%
                  </span>
                </div>
                <div className="my-3 h-1.5 overflow-hidden rounded-full bg-white/10">
                  <div className="h-full rounded-full transition-all duration-500" style={{ width: `${pct}%`, background: c }} />
                </div>
                <p className="text-xs leading-relaxed text-mute">{s.explanation}</p>
              </div>
              <p className={`mt-3 text-[11px] font-medium ${impact.cls}`}>{impact.text}</p>
            </div>
          )
        })}
      </div>
    </section>
  )
}
