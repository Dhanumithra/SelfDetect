# SelfDetect
Local-first, explainable AI-text detector and rule-based stylometric rewriter. No API keys.

## Setup
Needs Python 3.11+ and Node 20+. The first run downloads packages; after that it runs offline.

- macOS/Linux: `./run_dev.sh`
- Windows: `powershell -ExecutionPolicy Bypass -File .\run_dev.ps1`
- Tests (inside the venv): `python -m pytest tests`

Open http://localhost:5173 (API docs: http://localhost:8000/docs).

## Architecture
- React UI (scans and profiles in localStorage)
  - FastAPI + Pydantic
    - `signals.py`: five feature signals behind `SignalProvider`
      - `detector.py`: logistic meta-blend (the sixth signal), band, warnings, sentence reasons
    - `humanizer.py`: logged rewrite rules and preservation checks
      - `diff.py`: word diff, then re-score

## Why This Stack
- FastAPI + Pydantic: typed contracts and generated OpenAPI docs.
- NumPy, zlib, scikit-learn (TF-IDF): deterministic CPU inference, no GPU or API cost.
- React 19, Vite, Tailwind, Recharts, Lucide: small components, fast reload, SVG charts.
- Plugin adapter: a neural scorer can be added without changing the default install.

## Math Behind Each Signal
Each maps to 0..1 with `ramp(x, human, ai)`, clipped. Too little text gives a neutral 0.5.

| Signal | Formula | Human → AI |
|---|---|---|
| Burstiness | σ/μ of sentence lengths | 0.65 → 0.20 |
| Compression | mean zlib size ratio, 600-byte windows | 0.66 → 0.50 |
| Lexical | 0.40 moving TTR + 0.35 hapax + 0.25 Yule's K, with K = 10⁴(Σf²−N)/N² | see code |
| Formulaic | weighted phrase hits / sentences | 0 → 0.7 |
| Rhythm | 0.5 punctuation CV + 0.5 opener repetition | see code |
| Meta | sigmoid(6·Σw(s−0.5)/Σw + domain bias) | 0..100 |

The band half-width is min(35, 8 + 250/max(N,10) + 12·std(signals)). It is a heuristic, not a statistical confidence interval.

## Optional Model Plugin
`pip install torch transformers`, then set `SELFDETECT_LM=1`. See `backend/engine/optional_lm.py`. It is untested and uncalibrated.

## Honest Limitations & False-Positive Ethics
- Weights and thresholds are hand-set, not fitted or validated on a corpus.
- The benchmark has six illustrative samples written for this project. Do not quote its precision or recall as accuracy.
- Formal, ESL, technical and templated human writing can be flagged. Editing or paraphrasing can evade detection.
- English only. Never use a score as sole evidence of misconduct.
- "Meaning Preserved" measures word overlap; review every rewrite. Do not use rewriting to get around disclosure or academic-integrity rules.

## Resume Bullets
- Built an explainable text-forensics app (FastAPI, React 19) combining five stylometric signals in a transparent logistic blend with sentence-level attribution.
- Designed a deterministic rewriter with an edit log, word-level diff, and checks for changed numbers, names and negations.
- Added typed API contracts, a pluggable signal interface, and pytest coverage of feature math, edge cases and endpoints.
