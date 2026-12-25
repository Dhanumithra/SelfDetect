"""Transparent logistic blend. Weights are hand-set priors, not fitted on a corpus."""
from collections import Counter
import numpy as np
from .signals import PROVIDERS, split_sentences, phrase_hits

WEIGHTS = {
    "burstiness": 1.5,
    "compression": 0.8,
    "lexical": 0.9,
    "formulaic": 2.3,
    "rhythm": 1.0,
    "predictability": 1.2,
}
BIAS = {"general": 0.0, "academic": -0.45, "blog": 0.15, "technical": -0.35}
SLOPE = 1.15

def analyze(text: str, domain: str = "general", providers=None) -> dict:
    sents = split_sentences(text)
    n = sum(len(s.words) for s in sents)
    signals = [p(text, sents) for p in (providers or PROVIDERS)]
    total = sum(WEIGHTS.get(s.key, 1.0) for s in signals) or 1.0
    contrib = {s.key: WEIGHTS.get(s.key, 1.0) * (s.score - 0.5) for s in signals}
    z = SLOPE * (sum(contrib.values()) * 6 / total + BIAS[domain])
    prob = float(1 / (1 + np.exp(-z))) if n else 0.0
    if n < 60:
        prob = 0.5 + (prob - 0.5) * n / 60 if n else 0.0
    score = round(prob * 100)
    half = round(min(35, 8 + 250 / max(n, 10) + 12 * float(np.std([s.score for s in signals]))))
    warnings = []
    if not n:
        warnings.append("No analysable prose found.")
    elif n < 60:
        warnings.append("Short text (under 60 words): the score is unreliable.")
    mean = n / max(len(sents), 1)
    if domain == "academic" or (mean > 20 and "'" not in text and "’" not in text):
        warnings.append("Formal or ESL writing carries a higher false-positive risk.")
    lengths = [len(s.words) for s in sents]
    openers2 = Counter(" ".join(w.lower() for w in s.words[:2]) for s in sents if len(s.words) >= 2)
    out = []
    for i, s in enumerate(sents):
        reasons, risk = [], 0.15
        hits = phrase_hits(s.text)
        if hits:
            risk += min(0.55, 0.3 * sum(w for _, w in hits))
            reasons += [f"Formulaic phrase: '{h}'" for h, _ in hits]
        for j in range(max(0, i - 2), min(i + 1, len(sents) - 2)):
            run = lengths[j:j + 3]
            if max(run) - min(run) <= 3:
                risk += 0.3
                reasons.append(f"Low burstiness: 3 consecutive {min(run)}-{max(run)} word sentences")
                break
        if i and s.words[0].lower() == sents[i - 1].words[0].lower():
            risk += 0.15
            reasons.append(f"Repeated opener: '{s.words[0]}'")
        elif len(s.words) >= 2:
            op2 = " ".join(w.lower() for w in s.words[:2])
            if openers2[op2] >= 2:
                risk += 0.15
                reasons.append(f"Repeated 2-word opener: '{' '.join(s.words[:2])}'")
        out.append({"text": s.text, "start": s.start, "end": s.end, "words": len(s.words),
                    "risk": round(min(risk, 1.0), 2), "reasons": reasons})
    label = "Insufficient text" if not n else "AI-likely" if score >= 65 else "Mixed or uncertain" if score >= 35 else "Human-like"
    return {
        "score": score, "band": [max(0, score - half), min(100, score + half)], "label": label,
        "word_count": n, "domain": domain, "warnings": warnings, "sentences": out,
        "signals": [{"key": s.key, "name": s.name, "score": round(s.score, 3), "weight": WEIGHTS.get(s.key, 1.0),
                     "contribution": round(contrib[s.key], 3), "raw": s.raw, "explanation": s.explanation} for s in signals],
    }