"""Explainable stylometric signals. Each score is 0 (human-like) to 1 (AI-like)."""
import re, zlib
from collections import Counter
from dataclasses import dataclass
from typing import Protocol
import numpy as np

CODE = re.compile(r"```.*?(```|$)|`[^`\n]*`", re.S)
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*")
BOUND = re.compile(r"(?<=[.!?])[\"'”’)]*\s+|\n\s*\n")
ABBR = re.compile(r"\b(?:Mr|Mrs|Ms|Dr|Prof|vs|etc|e\.g|i\.e|St|Fig)\.$")
PHRASES = {
    # Stock transitions
    r"\bfurthermore\b": 1.0, r"\bmoreover\b": 1.0, r"\badditionally\b": .85,
    r"\bconsequently\b": .8, r"\bnevertheless\b": .7, r"\bnonetheless\b": .7,
    r"\bin conclusion\b": 1.1, r"\bto summarize\b": 1.0, r"\bto sum up\b": 1.0,
    r"\bthat being said\b": .8, r"\bwith that in mind\b": .8, r"\bon the other hand\b": .6,
    # Meta-commentary & hedges
    r"\bit is (?:important|worth|crucial|essential|vital) (?:to note|noting|to remember|to highlight)\b": 1.5,
    r"\bit goes without saying\b": 1.1, r"\bneedless to say\b": 1.0,
    r"\b(?:may|might|could) (?:potentially|possibly)\b": 1.0,
    r"\b(?:ultimately|overall|broadly speaking|generally speaking),": .65,
    # High-frequency LLM verbs & adjectives
    r"\bdelv(?:e|es|ed|ing)\b": 1.5, r"\btapestry\b": 1.5, r"\btestament to\b": 1.3,
    r"\bunderscor(?:e|es|ed|ing)\b": 1.1, r"\bembark(?:s|ed|ing)? on\b": 1.2,
    r"\bshed(?:s|ding)? light on\b": 1.1, r"\bpav(?:e|es|ed|ing) the way\b": 1.1,
    r"\bbridge the gap\b": 1.0, r"\bunlock(?:s|ed|ing)? the (?:full )?potential\b": 1.2,
    r"\bnavigate the complexities\b": 1.4, r"\bharness(?:es|ed|ing)?\b": .9,
    r"\bstreamlin(?:e|es|ed|ing)\b": .9, r"\bempower(?:s|ed|ing)?\b": .85,
    r"\belevat(?:e|es|ed|ing)\b": .8, r"\bbolster(?:s|ed|ing)?\b": .85,
    r"\b(?:leverage|leveraging|seamless(?:ly)?|multifaceted|holistic|foster(?:s|ing)?)\b": .8,
    r"\b(?:pivotal|paramount|indispensable|ever-evolving|groundbreaking|intricate|robust)\b": .75,
    # Stock framing & triads
    r"\bin today['’]s [\w-]+(?: [\w-]+)? (?:world|landscape|age|era|society)\b": 1.5,
    r"\bin an era of\b": 1.1,
    r"\bplays? a (?:crucial|pivotal|vital|key) role\b": 1.25,
    r"\bnot only\b[^.!?]*\bbut also\b": 1.2,
    r"\ba (?:wide|broad|diverse) (?:range|array|variety) of\b": .9,
    r"\b\w+, \w+, and \w+\b": .25,
}
COMMON = set("the a an and or but of to in on for with is are was were be been it this that these those as at by from we you i they he she not can will would have has had do does their its our your more one all if so what when which who how there than then also just about into out up some other new time people".split())

@dataclass
class Sentence:
    text: str
    start: int
    end: int
    words: list

@dataclass
class Signal:
    key: str
    name: str
    score: float
    raw: dict
    explanation: str

class SignalProvider(Protocol):
    def compute(self, text: str, sentences: list) -> Signal: ...

def mask_code(text: str) -> str:
    """Blank out code while preserving character offsets."""
    return CODE.sub(lambda m: re.sub(r"[^\n]", " ", m.group()), text)

def split_sentences(text: str) -> list:
    masked, out, start = mask_code(text), [], 0
    cuts = [(m.start(), m.end()) for m in BOUND.finditer(masked) if not ABBR.search(masked[:m.start()][-8:])]
    for stop, nxt in cuts + [(len(masked), len(masked))]:
        chunk = masked[start:stop]
        words = WORD.findall(chunk)
        if words:
            a = start + len(chunk) - len(chunk.lstrip())
            b = start + len(chunk.rstrip())
            out.append(Sentence(text[a:b], a, b, words))
        start = nxt
    return out

def ramp(x, human, ai) -> float:
    return float(np.clip((x - human) / (ai - human), 0, 1))

def cv(values) -> float:
    a = np.array(values, float)
    return float(a.std() / a.mean()) if len(a) > 1 and a.mean() else 0.0

def burstiness(text, sents) -> Signal:
    lengths = [len(s.words) for s in sents]
    v = cv(lengths)
    if len(sents) >= 3:
        mean_len = float(np.mean(lengths)) or 1.0
        adj = float(np.mean([abs(lengths[i] - lengths[i - 1]) for i in range(1, len(lengths))])) / mean_len
        score = 0.65 * ramp(v, .65, .20) + 0.35 * ramp(adj, .60, .20)
        msg = f"Sentences range from {min(lengths)} to {max(lengths)} words (avg {mean_len:.0f}). Human writing usually mixes short and long sentences."
    else:
        adj, score = 0.0, 0.5
        msg = "Add at least 3 sentences to check how much sentence lengths vary."
    return Signal("burstiness", "Sentence Length Variety", score,
        {"cv": round(v, 3), "adj_diff": round(adj, 3), "lengths": lengths}, msg)

def compression(text, sents) -> Signal:
    data = " ".join(mask_code(text).lower().split()).encode()
    size, step = 600, 300
    windows = [data[i:i + size] for i in range(0, max(len(data) - size, 0) + 1, step)]
    ratios = [len(zlib.compress(w, 9)) / len(w) for w in windows if w]
    r = float(np.mean(ratios)) if ratios else 1.0
    if len(data) >= 250:
        score = ramp(r, .66, .50)
    elif len(data) >= 120:
        conf = (len(data) - 120) / 130
        score = 0.5 + (ramp(r, .68, .50) - 0.5) * conf
    else:
        score = 0.5
    msg = ("Add a bit more text to check how predictable the phrasing is." if len(data) < 120
           else f"Measures how repetitive and easy to guess the phrasing is ({round(score * 100)}% predictable).")
    return Signal("compression", "Predictable Patterns", score, {"ratio": round(r, 3), "windows": len(ratios)}, msg)

def lexical(text, sents) -> Signal:
    words = [w.lower() for s in sents for w in s.words]
    n = len(words) or 1
    freq = Counter(words)
    ttr = len(freq) / n
    hapax = sum(c == 1 for c in freq.values()) / n
    yule = 1e4 * (sum(c * c for c in freq.values()) - n) / (n * n)
    rare = sum(w not in COMMON for w in words) / n
    window = [len(set(words[i:i + 50])) / 50 for i in range(0, len(words) - 49, 25)]
    mattr = float(np.mean(window)) if window else ttr
    score = .4 * ramp(mattr, .82, .68) + .35 * ramp(hapax, .60, .35) + .25 * ramp(yule, 60, 160) if n >= 30 else .5
    msg = ("Add at least 30 words to measure how varied your vocabulary is." if n < 30
           else f"{len(freq)} unique words out of {n} total ({ttr:.0%} unique). Repeating the same words raises the AI score.")
    return Signal("lexical", "Word Variety", score,
        {"ttr": round(ttr, 3), "moving_ttr": round(mattr, 3), "hapax": round(hapax, 3), "yule_k": round(yule, 1), "rare": round(rare, 3)}, msg)

def phrase_hits(s: str) -> list:
    return [(m.group(), w) for p, w in PHRASES.items() for m in re.finditer(p, s, re.I)]

def formulaic(text, sents) -> Signal:
    hits = [h for s in sents for h in phrase_hits(s.text)]
    density = sum(w for _, w in hits) / max(len(sents), 1)
    sample = ", ".join(f"'{h}'" for h, _ in hits[:3])
    msg = (f"Found {len(hits)} common AI-style phrase{'s' if len(hits) != 1 else ''}: {sample}."
           if hits else "No common AI-style transitions or buzzwords found.")
    return Signal("formulaic", "AI-Style Phrases", ramp(density, 0, .7),
        {"density": round(density, 3), "matches": [h for h, _ in hits]}, msg)

def rhythm(text, sents) -> Signal:
    commas = [s.text.count(",") + s.text.count(";") + s.text.count("—") + s.text.count(":") for s in sents]
    starters1 = Counter(s.words[0].lower() for s in sents)
    starters2 = Counter(" ".join(w.lower() for w in s.words[:2]) for s in sents if len(s.words) >= 2)
    repeat1 = 1 - len(starters1) / max(len(sents), 1)
    repeat2 = 1 - len(starters2) / max(len(sents) - 1, 1) if len(sents) >= 3 else 0.0
    repeat = 0.7 * repeat1 + 0.3 * repeat2
    v = cv(commas)
    if len(sents) >= 3:
        score = .45 * ramp(v, 1.1, .4) + .55 * ramp(repeat, .05, .42)
        flow = "steady" if v < 0.6 else "varied"
        msg = f"{repeat1:.0%} of sentences start with a repeated word, and punctuation pacing is {flow}."
    else:
        score = .5
        msg = "Add at least 3 sentences to check sentence openings and punctuation flow."
    return Signal("rhythm", "Sentence Flow & Openers", score,
        {"punctuation_cv": round(v, 3), "starter_repetition": round(repeat1, 3), "bigram_opener_repetition": round(repeat2, 3)}, msg)

def predictability(text, sents) -> Signal:
    words = [w.lower() for s in sents for w in s.words]
    n = len(words)
    if n < 30:
        return Signal("predictability", "Repeated Word Pairs", 0.5,
            {"bigram_repeat": 0.0, "trigram_repeat": 0.0},
            "Add at least 30 words to check for repeated word pairs and phrases.")
    bigrams = list(zip(words, words[1:]))
    trigrams = list(zip(words, words[1:], words[2:]))
    bi_rep = 1 - len(set(bigrams)) / max(len(bigrams), 1)
    tri_rep = 1 - len(set(trigrams)) / max(len(trigrams), 1)
    score = 0.60 * ramp(bi_rep, .02, .22) + 0.40 * ramp(tri_rep, .00, .08)
    return Signal("predictability", "Repeated Word Pairs", score,
        {"bigram_repeat": round(bi_rep, 3), "trigram_repeat": round(tri_rep, 3)},
        f"{bi_rep:.0%} of 2-word phrases and {tri_rep:.0%} of 3-word phrases repeat in the text.")

PROVIDERS = [burstiness, compression, lexical, formulaic, rhythm, predictability]