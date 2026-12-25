from dharmamitra_sanskrit_grammar import DharmamitraSanskritProcessor
p = DharmamitraSanskritProcessor()
lines = [l.strip() for l in open("v_halves.txt", encoding="utf-8") if l.strip()]
res = p.process_batch(lines, mode="unsandhied", output_format="string")
for l, r in zip(lines, res):
    print(l, "->", r)