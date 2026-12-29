"""List `form "gloss"` pairs in a text file whose form is not held by the project.
usage: .venv/bin/python -I experiments/literature/gloss_pairs.py FILE
A reading aid only: it shows where to look in the source; every row in proposed_additions.csv was then read in context."""
import re, sys, csv
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
def held():
    H = set()
    for r in csv.DictReader(open(ROOT / "data/lexicon.tsv"), delimiter="\t"):
        H.add(r["form"]); H.update(v for v in r["variants"].split(",") if v)
    for r in csv.DictReader(open(ROOT / "data/experimental_lexicon.csv")):
        if r["class"] in ("A", "B"):
            H.add(r["word"]); H.update(r["forms"].split())
    return H
H = held()
t = open(sys.argv[1], encoding="utf8", errors="replace").read()
t = t.replace("ḫ", "x").replace("ẖ", "h").replace("ḥ", "h")
seen = {}
for m in re.finditer(r"([A-Za-z][A-Za-z:()\-]{1,22})[,]? [“\"‘«] ?([^”\"’»]{2,60})[”\"’»]", t):
    f = re.sub(r"[^a-z]", "", m.group(1).lower())
    if f in H or len(f) < 2: continue
    line = t.count("\n", 0, m.start()) + 1
    seen.setdefault((m.group(1), m.group(2)), line)
for (f, g), line in sorted(seen.items(), key=lambda x: x[1]):
    print(f"{line}\t{f}\t{g}")
