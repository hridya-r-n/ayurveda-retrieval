# make_variants.py  (run in sarit-corpus folder)
import csv
from indic_transliteration import sanscript

ids = [("58","78"), ("2","23"), ("27","12"), ("53","6"), ("34","4")]
rows = list(csv.DictReader(open("siddhayoga_verses.csv", encoding="utf-8-sig")))
def iast(s): return sanscript.transliterate(s, sanscript.DEVANAGARI, sanscript.IAST)

danda, halves, words = [], [], []
for a, v in ids:
    r = next(x for x in rows if x["adhikara"] == a and x["verse_no"] == v)
    lines = [l.strip() for l in r["text"].split(" / ")]
    danda.append(iast(" ".join(lines)))
    for l in lines:
        halves.append(iast(l))
        clean = l.replace("॥", " ").replace("।", " ")
        longest = max(clean.split(), key=len)
        words.append(iast(longest))

open("v_danda.txt", "w", encoding="utf-8").write("\n".join(danda) + "\n")
open("v_halves.txt", "w", encoding="utf-8").write("\n".join(halves) + "\n")
open("v_words.txt", "w", encoding="utf-8").write("\n".join(words) + "\n")
print("done")