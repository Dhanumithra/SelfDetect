import difflib, re
TOKEN = re.compile(r"\s+|\w+(?:['’]\w+)*|[^\w\s]")

def word_diff(a: str, b: str) -> list:
    x, y = TOKEN.findall(a), TOKEN.findall(b)
    out = []
    for tag, i, j, k, l in difflib.SequenceMatcher(a=x, b=y, autojunk=False).get_opcodes():
        if tag == "equal":
            out.append({"op": "same", "text": "".join(x[i:j])})
            continue
        if j > i: out.append({"op": "removed", "text": "".join(x[i:j])})
        if l > k: out.append({"op": "added", "text": "".join(y[k:l])})
    return out
