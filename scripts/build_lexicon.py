"""lexicon_established.txt + lexicon_other.txt -> data/lexicon.tsv"""
from common import *
KEY = {"R": "Rilly 2003 II, p. ", "U": "Rilly 2016 (UEE), p. ", "D": "Rilly 2020 (Dotawo 7), p. "}
def cite(s): return "; ".join(KEY[c[0]] + c[1:] if c[0] in KEY and c[1:2].isdigit() else c for c in s.split(","))
seen, rows = {}, []
for fn, st in (("lexicon_established.txt", "established"), ("lexicon_other.txt", "proposed")):
    for l in open(ROOT / "scripts" / fn, encoding="utf-8"):
        l = l.strip()
        if not l or l.startswith("#"): continue
        f, v, k, g, c = [x.strip() for x in l.split("|")]
        vs = [x for x in v.split(",") if x and x not in seen]
        if f in seen: print("duplicate", f, fn, "already", seen[f]); continue
        for x in [f] + vs: seen[x] = f
        rows.append([f, ",".join(vs), k, g, st, cite(c)])
with open(DATA / "lexicon.tsv", "w", encoding="utf-8") as o:
    o.write("form\tvariants\tkind\tgloss\tstatus\tcitation\n")
    for r in rows: o.write("\t".join(r) + "\n")
print(len(rows), "entries,", sum(r[4] == "established" for r in rows), "established")
