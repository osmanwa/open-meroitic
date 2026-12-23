"""usage: python -m src.validation.novelty word ...   Mentions in the Rilly 2003 scan (local only)."""
import sys, re, unicodedata
from src.base import ROOT
T = {}
for f in sorted((ROOT / "vendor/ocr").glob("*.txt")): T[int(f.stem) - (2 if int(f.stem) <= 57 else 1)] = "".join(c for c in unicodedata.normalize("NFD", f.read_text()) if not unicodedata.combining(c)).splitlines()
for w in sys.argv[1:]:
    p = re.compile(r"(?<![a-z])[-*]?" + "".join({"x": "[xhb]", "h": "[hb]", "q": "[qg]", "w": "[wv]"}.get(c, c) for c in w), re.I)
    hits = [(q, i, l.strip()) for q, ls in T.items() for i, l in enumerate(ls) if p.search(l)]; head = [h for h in hits if p.match(h[2]) and len(h[2]) < 60]
    print(f"## {w}: {len(hits)} mentions")
    for q, i, l in head[:2]: print(f"  HEAD p.{q}: " + " / ".join(x.strip() for x in T[q][i:i+9])[:560])
    if not head:
        for q, i, l in hits[:3]: print(f"  p.{q}: {l[:200]}")
