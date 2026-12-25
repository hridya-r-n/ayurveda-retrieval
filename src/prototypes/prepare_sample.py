import csv, random, re
from indic_transliteration import sanscript

rows = list(csv.DictReader(open("siddhayoga_verses.csv", encoding="utf-8-sig")))
random.seed(7)
sample = random.sample(rows, 20)

with open("sample_iast.txt", "w", encoding="utf-8") as fi, \
     open("sample_deva.txt", "w", encoding="utf-8") as fd:
    for r in sample:
        deva = r["text"]
        deva = re.sub(r"॥\s*[०-९0-9]*\s*॥?", " ", deva)
        deva = deva.replace("/", " ").replace("।", " ")
        deva = " ".join(deva.split())
        iast = sanscript.transliterate(deva, sanscript.DEVANAGARI, sanscript.IAST)
        fi.write(iast + "\n")
        fd.write(f"[{r['adhikara']}.{r['verse_no']}] {deva}\n")
print("wrote sample_iast.txt and sample_deva.txt")