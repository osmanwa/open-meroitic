"""Needs the local scan of Rilly 2003 (vendor/ocr). Does the cited page, or a neighbour, carry the headword?"""
import csv
from common import *
def page(q):
    f = VENDOR / f"ocr/{q+2:03d}.txt"; return strip_marks(f.read_text()).lower() if f.exists() else ""
def alts(f):
    a = {f}
    for x, y in (("x", "h"), ("q", "g"), ("x", "k"), ("w", "v"), ("lh", "/h"), ("l", "/"), ("ne", "n")): a |= {z.replace(x, y) for z in a}
    return a | {z[0] + z[1:] for z in a}
bad, n = [], 0
for r in csv.DictReader(open(DATA / "lexicon.tsv", encoding="utf-8"), delimiter="\t"):
    pp = [int(x) for x in re.findall(r"Rilly 2003 II, p\. (\d+)", r["citation"])]
    if not pp: continue
    n += 1
    txt = " ".join(page(q) for p in pp for q in (p - 1, p, p + 1))
    if not any(re.search(r"(?<![a-z])[-*]?" + re.escape(a), txt) for f in [r["form"]] + r["variants"].split(",") if f for a in alts(f)):
        bad.append((r["form"], r["status"], r["citation"]))
print(n, "entries cite Rilly 2003; headword not found on or beside the page:", len(bad))
for b in bad: print("  ", *b)
