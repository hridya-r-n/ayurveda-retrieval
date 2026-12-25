import csv, random, re, sys
from lxml import etree

T = "{http://www.tei-c.org/ns/1.0}"
path = sys.argv[1] if len(sys.argv) > 1 else "siddhayoga.xml"

root = etree.parse(path).getroot()
body = root.find(".//" + T + "body")

DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
num_re = re.compile(r"॥\s*([०-९0-9]+)\s*॥\s*$")

rows = []
for lg in body.iter(T + "lg"):
    div = next((a for a in lg.iterancestors(T + "div") if a.get("n")), None)
    adh = div.get("n") if div is not None else None
    lines = [" ".join("".join(l.itertext()).split()) for l in lg.findall(T + "l")]
    text = " / ".join(lines)
    m = num_re.search(text)
    verse_no = int(m.group(1).translate(DEV_DIGITS)) if m else None
    rows.append({"adhikara": adh, "verse_no": verse_no, "text": text})

with open("siddhayoga_verses.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["adhikara", "verse_no", "text"])
    w.writeheader()
    w.writerows(rows)

print("adhikaras:", len({r["adhikara"] for r in rows}))
print("verse groups:", len(rows))
print("without verse number:", sum(r["verse_no"] is None for r in rows))

random.seed(1)
print("\n--- 10 random verse groups ---")
for r in random.sample(rows, 10):
    print(f"[Adhikara {r['adhikara']}, verse {r['verse_no']}]")
    print(r["text"], "\n")
print("Saved siddhayoga_verses.csv")