"""Draw the sealed sample for the blind re-reading. Prints ids only, never a reading.
Run from the repository root: .venv/bin/python experiments/readings/sample.py"""
import json, pathlib, random, sys
sys.path.insert(0, ".")
from src.base import inscriptions, letters, SEED
SEEN = {"REM_0217", "REM_0270", "REM_0289"}   # owner names seen in a vendor notice file before sealing
frame = []
for r in inscriptions():
    t = {}
    for x in r["readings"]: t.setdefault(x["tier"], x)
    if "reviewed" in t or "ocr" not in t or "edition" not in t: continue
    ed = t["edition"]["edition"]
    if "Karan" not in ed or "Kar. " not in ed or r["id"] in SEEN: continue
    a, b = letters(t["edition"]["text"]), letters(t["ocr"]["text"])
    if len(a) < 8 or not b: continue          # the audit's own filter
    frame.append({"id": r["id"], "where": ed.split("1911), ")[1], "edition_signs": len(a)})
frame.sort(key=lambda x: x["id"])
s = sorted(random.Random(SEED).sample(frame, 10), key=lambda x: x["id"])
pathlib.Path("experiments/readings/sample.json").write_text(json.dumps({"seed": SEED, "frame_size": len(frame), "sample": s}, indent=1))
print(len(frame)); [print(x) for x in s]; print(sum(x["edition_signs"] for x in s))
