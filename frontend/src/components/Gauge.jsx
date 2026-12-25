import { color } from '../api'

function summaryFor(score) {
  if (score >= 65) return 'Strong AI-style patterns detected, such as uniform phrasing or stock transitions.'
  if (score >= 35) return 'Mixed signals: some parts read like AI while others show natural human variation.'
  return 'Reads like natural human writing with varied rhythm and vocabulary.'
}

export default function Gauge({ result }) {
  const { score, band, label, word_count, sentences, signals } = result
  const C = 2 * Math.PI * 52
  const c = color(score)
  const avgLen = sentences.length ? Math.round(word_count / sentences.length) : 0
  const flaggedCount = sentences.filter((s) => s.reasons.length > 0).length
  const topSignal = [...signals].sort((a, b) => b.contribution - a.contribution)[0]

  return (
    <div className="panel relative overflow-hidden">
      <div
        className="pointer-events-none absolute -top-24 -left-24 h-56 w-56 rounded-full opacity-20 blur-3xl"
        style={{ background: c }}
      />
      <div className="relative flex flex-col items-center gap-6 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-col items-center gap-5 text-center sm:flex-row sm:text-left">
          <svg viewBox="0 0 140 140" className="w-32 shrink-0 sm:w-36" role="img" aria-label={`AI likelihood ${score} of 100`}>
            <g transform="rotate(-90 70 70)" fill="none">
              <circle cx="70" cy="70" r="52" stroke="#ffffff12" strokeWidth="10" />
              <circle className="arc" cx="70" cy="70" r="52" stroke={c} strokeWidth="10" strokeLinecap="round" strokeDasharray={C} strokeDashoffset={C * (1 - score / 100)} />
              <circle cx="70" cy="70" r="63" stroke="#e2b86b77" strokeWidth="2" strokeDasharray={`${(band[1] - band[0]) / 100 * 2 * Math.PI * 63} 999`} transform={`rotate(${band[0] * 3.6} 70 70)`} />
            </g>
            <text x="70" y="75" textAnchor="middle" fontSize="34" fontWeight="700" fill="#F5F2EB">{score}</text>
            <text x="70" y="92" textAnchor="middle" fontSize="10" fill="#8F94A8">out of 100</text>
          </svg>
          <div className="space-y-2.5">
            <div className="flex flex-wrap items-center justify-center gap-2.5 sm:justify-start">
              <span className="rounded-full px-3 py-1 text-sm font-semibold ring-1 ring-inset" style={{ color: c, background: `${c}1a`, borderColor: `${c}44` }}>
                {label}
              </span>
              <span className="text-xs text-mute">Range {band[0]}–{band[1]}</span>
            </div>
            <p className="max-w-md text-sm leading-relaxed text-ink/90">{summaryFor(score)}</p>
            {topSignal && topSignal.contribution > 0.05 && (
              <p className="text-xs text-mute">
                Main driver: <span className="font-medium text-gold">{topSignal.name}</span> ({Math.round(topSignal.score * 100)}%)
              </p>
            )}
          </div>
        </div>

        <div className="grid w-full grid-cols-3 gap-2.5 sm:w-auto sm:min-w-[270px]">
          <div className="rounded-xl bg-white/[0.04] px-3 py-2.5 text-center ring-1 ring-white/5">
            <p className="text-lg font-semibold text-ink">{word_count}</p>
            <p className="text-[11px] text-mute">Words</p>
          </div>
          <div className="rounded-xl bg-white/[0.04] px-3 py-2.5 text-center ring-1 ring-white/5">
            <p className="text-lg font-semibold text-ink">{sentences.length}</p>
            <p className="text-[11px] text-mute">Sentences</p>
          </div>
          <div className="rounded-xl bg-white/[0.04] px-3 py-2.5 text-center ring-1 ring-white/5">
            <p className="text-lg font-semibold text-ink">{flaggedCount}/{sentences.length}</p>
            <p className="text-[11px] text-mute">Flagged · ~{avgLen}w</p>
          </div>
        </div>
      </div>
    </div>
  )
}
