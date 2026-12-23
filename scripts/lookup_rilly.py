"""Research aid: print what Rilly 2003 (local OCR, not in the repo) says at a headword.
usage: lookup_rilly.py page:headword ...   (h stands for both h signs, as the OCR drops their marks)"""
import sys, re
from common import *
KIND = r"(substantif|verbe|titre|adjectif|suffixe|nom de|toponyme|épithète|pr[ée]fixe|pronom|particule|segment|anthroponyme|postposition|syntagme|\(var|\[|mot|élément|composé|séquence|radical|groupe)"
for a in sys.argv[1:]:
    p, h = a.split(":"); p = int(p); hit = None
    for q in (p, p + 1, p - 1):
        f = VENDOR / f"ocr/{q+2:03d}.txt"
        if not f.exists(): continue
        L = [x.strip().lstrip("|_ ").strip() for x in f.read_text().splitlines()]
        for i, l in enumerate(L):
            w = strip_marks(l).replace("*", "")
            if re.match(re.escape(h) + r"(?![a-zA-Z0-9])", w, re.I) and re.search(KIND, " ".join(L[i:i+4])[:110]) and not re.match(r".{0,25}(p\. \d|;)", w):
                hit = " ".join(x for x in L[i:i+11] if x)[:480]; break
        if hit: break
    print(f"[{p}] {h}: {hit or '-- not found'}")
