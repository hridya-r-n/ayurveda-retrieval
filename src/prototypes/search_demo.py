import csv, re, sys, unicodedata
from indic_transliteration import sanscript
from rapidfuzz import fuzz

CSV_FILE = "siddhayoga_verses.csv"

def fold(s: str) -> str:
    """Reduce IAST or loose Roman text to a spelling-insensitive skeleton."""
    s = unicodedata.normalize("NFC", s.lower())
    s = s.replace("ṛ", "ri").replace("ṝ", "ri").replace("ḷ", "li")
    s = re.sub(r"[ṃṁḥ]", "", s)
    s = re.sub(r"[ṅñṇ]", "n", s)
    s = re.sub(r"[ṭ]", "t", s).replace("ḍ", "d")
    s = re.sub(r"[śṣ]", "s", s)
    for a, b in (("ā", "a"), ("ī", "i"), ("ū", "u")):
        s = s.replace(a, b)
    s = s.replace("w", "v")
    s = re.sub(r"sh", "s", s)
    s = re.sub(r"(k|g|c|j|t|d|p|b)h", r"\1", s)
    s = re.sub(r"ai", "e", s); s = re.sub(r"au", "o", s)
    s = re.sub(r"[^a-z]", "", s)
    s = re.sub(r"(.)\1+", r"\1", s)
    return s

def to_iast(text: str) -> str:
    if re.search(r"[\u0900-\u097F]", text):
        return sanscript.transliterate(text, sanscript.DEVANAGARI, sanscript.IAST)
    return text

rows = list(csv.DictReader(open(CSV_FILE, encoding="utf-8-sig")))
for r in rows:
    r["words"] = [fold(w) for w in to_iast(r["text"]).split()]
    r["words"] = [w for w in r["words"] if w]

def query_tokens(query: str):
    toks = [fold(t) for t in to_iast(query).split()]
    toks = [t for t in toks if t]
    return toks, "".join(toks)

def search(query: str, top: int = 8):
    toks, joined = query_tokens(query)
    if not toks or len(joined) < 3:
        return joined, []
    exact, fuzzy = [], []
    for i, r in enumerate(rows):
        words = r["words"]
        if len(toks) > 1 and any(joined in w for w in words):
            exact.append((120, i, "exact"))
        elif all(any(t in w for w in words) for t in toks):
            score = 100 + sum(5 for t in toks if t in words)
            exact.append((score, i, "exact"))
    if exact:
        exact.sort(key=lambda x: (-x[0], x[1]))
        return joined, exact[:top]
    if len(joined) >= 5:
        for i, r in enumerate(rows):
            best = max((fuzz.partial_ratio(joined, w) for w in r["words"]), default=0)
            if best >= 85:
                fuzzy.append((best, i, "fuzzy"))
        fuzzy.sort(key=lambda x: (-x[0], x[1]))
    return joined, fuzzy[:top]

def show(query: str):
    q, hits = search(query)
    print(f"\nQUERY: {query}   (folded: {q})   hits shown: {len(hits)}")
    for score, i, kind in hits:
        r = rows[i]
        print(f"  [{r['adhikara']}.{r['verse_no']}] {kind} {score:.0f}")
        print("     ", r["text"])

if __name__ == "__main__":
    if len(sys.argv) > 1:
        for q in sys.argv[1:]:
            show(q)
    else:
        while True:
            q = input("\nsearch (blank to quit): ").strip()
            if not q:
                break
            show(q)