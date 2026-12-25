"""Rule-based rewrites. Every edit is logged so it can be reviewed and reversed."""
import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from .signals import CODE, split_sentences

MODES = ("academic", "conversational", "concise")
BASE = [(r"\bit is (?:important|worth|crucial) (?:to note|noting) that\s+", ""),
    (r"\bin today['’]s [\w-]+(?: [\w-]+)? (?:world|landscape|age),\s*", ""),
    (r"\bin order to\b", "to"), (r"\bdue to the fact that\b", "because"),
    (r"\b(may|might|could) (?:potentially|possibly)\b", r"\1"),
    (r"\bdelve into\b", "examine"), (r"\bplays a (?:crucial|pivotal|vital) role in\b", "matters for"),
    (r"\bleverage\b", "use"), (r"\bleveraging\b", "using"), (r"\butilize\b", "use")]
EXTRA = {
    "academic": [(r"\bcan't\b", "cannot"), (r"\bwon't\b", "will not"), (r"\b(\w+)n't\b", r"\1 not"),
        (r"\bfurthermore,", "Also,"), (r"\bmoreover,", "In addition,")],
    "conversational": [(r"\b(?:furthermore|moreover|additionally),", "Also,"), (r"\bconsequently,", "So,"),
        (r"\bin conclusion,\s*", ""), (r"\bit is\b", "it's"), (r"\bdo not\b", "don't"), (r"\bcannot\b", "can't")],
    "concise": [(r"\b(?:furthermore|moreover|additionally|ultimately|overall|in conclusion),\s*", ""),
        (r"\b(?:very|really|basically|actually)\s+", "")]}
SPLIT_AT = {"academic": 30, "conversational": 24, "concise": 18}

def _cap(s): return s[:1].upper() + s[1:]

def _match_case(old, new): return _cap(new) if old[:1].isupper() else new

def _rewrite(para: str, mode: str, log: list) -> str:
    for pattern, repl in BASE + EXTRA[mode]:
        def sub(m, repl=repl):
            new = _match_case(m.group(), m.expand(repl))
            log.append({"rule": "phrase", "before": m.group(), "after": new})
            return new
        para = re.sub(pattern, sub, para, flags=re.I)
    out = []
    for s in split_sentences(para):
        t = _cap(s.text)
        m = re.search(r";\s+|,\s+(?:and|but)\s+(?=(?:it|they|we|this|these|the|he|she)\b)", t)
        if len(s.words) > SPLIT_AT[mode] and m and len(t[:m.start()].split()) >= 7:
            lead = "But " if "but" in m.group() else ""
            rest = t[m.end():]
            new = t[:m.start()] + ". " + (lead + rest if lead else _cap(rest))
            log.append({"rule": "split long sentence", "before": t, "after": new})
            t = new
        prev = out[-1] if out else ""
        if (mode == "conversational" and prev.endswith(".") and len(prev.split()) <= 7 and len(s.words) <= 7
                and re.match(r"(It|They|We|This|The)\b", t)):
            new = f"{prev[:-1]}, and {t[0].lower()}{t[1:]}"
            log.append({"rule": "merge short pair", "before": f"{prev} {t}", "after": new})
            out[-1] = new
        else:
            out.append(t)
    return " ".join(out) if out else para

def preservation(a: str, b: str) -> dict:
    nums = lambda t: Counter(re.findall(r"\d+(?:[.,:/]\d+)*%?", t))
    proper = lambda t: {w for w in re.findall(r"(?<=[a-z0-9,;] )[A-Z][\w-]+|\b[A-Z]{2,}\b", t)}
    neg = lambda t: len(re.findall(r"\b(?:not|no|never|cannot)\b|n['’]t\b", t, re.I))
    alerts = []
    na, nb = nums(a), nums(b)
    if na != nb: alerts.append(f"Numbers or dates changed: removed {list((na - nb).elements())}, added {list((nb - na).elements())}")
    lost = sorted(w for w in proper(a) if w.lower() not in b.lower())
    new = sorted(w for w in proper(b) if w.lower() not in a.lower())
    if lost or new: alerts.append(f"Proper nouns changed: removed {lost}, added {new}")
    if neg(a) != neg(b): alerts.append("Negation count changed; check the meaning.")
    try:
        m = TfidfVectorizer(ngram_range=(1, 1), stop_words="english").fit_transform([a, b])
        sim = float((m[0] @ m[1].T).toarray()[0, 0])
    except ValueError:
        sim = 1.0 if a == b else 0.0
    return {"similarity": round(min(sim, 1) * 100, 1), "alerts": alerts}

def humanize(text: str, mode: str = "conversational") -> dict:
    log, saved = [], []
    def hold(m):
        saved.append(m.group())
        return f"\x00{len(saved) - 1}\x00"
    safe = CODE.sub(hold, text)
    parts = re.split(r"(\n+|\x00\d+\x00(?=\n|$))", safe)
    out = "".join(p if i % 2 or not p.strip() or re.match(r"\s*([-*#>|]|\d+\.)\s", p) else _rewrite(p, mode, log)
                  for i, p in enumerate(parts))
    for i, code in enumerate(saved):
        out = out.replace(f"\x00{i}\x00", code)
    return {"text": out, "changes": log, "preservation": preservation(text, out)}
