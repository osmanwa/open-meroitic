"""Every conclusion, what it rests on, and what counts against it. -> data/evidence_registry.csv
class: A established, B supported scholarly proposal, C new with several independent lines, D plausible but weak, E speculative, X rejected.
A claim may rest only on data (DATA:..) or on claims of class A, B or C. tests/test_registry.py enforces this."""
import csv
from src.base import DATA
F = ["id", "claim", "type", "class", "novelty", "evidence", "independent_lines", "counterevidence", "depends_on", "script", "status"]
R = []
def add(*a): R.append(dict(zip(F, a)))
from src.validation.claims import CLAIMS
for c in CLAIMS: add(*c)
def check():
    by = {r["id"]: r for r in R}; bad = []
    def up(i, seen):
        if i in seen: bad.append(f"cycle at {i}"); return
        for d in filter(None, by[i]["depends_on"].split(";")):
            if d.startswith("DATA:"): continue
            if d not in by: bad.append(f"{i} depends on missing {d}"); continue
            if by[d]["class"] in "DEX": bad.append(f"{i} rests on {d}, class {by[d]['class']}")
            up(d, seen | {i})
    for i in by: up(i, frozenset())
    return bad
def main():
    with open(DATA / "evidence_registry.csv", "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, F); w.writeheader(); w.writerows(R)
    print(len(R), "claims", check() or "no speculation supports another claim")
if __name__ == "__main__": main()
