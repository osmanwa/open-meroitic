"""After the fact (not sealed): kinds of error in the blind readings, and the inventory counts for task 4.
Run from the repository root: .venv/bin/python experiments/readings/analyze.py"""
import collections, json, pathlib, re, sys
sys.path.insert(0, ".")
from src.base import inscriptions, letters
D = pathlib.Path("experiments/readings")
R = inscriptions(); BY = {r["id"]: r for r in R}
def tiers(r):
    t = {}
    for x in r["readings"]: t.setdefault(x["tier"], x)
    return t
def ops(a, b):                                    # edit script from edition a to reading b
    n, m = len(a), len(b); d = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): d[i][0] = i
    for j in range(m + 1): d[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1): d[i][j] = min(d[i-1][j-1] + (a[i-1] != b[j-1]), d[i-1][j] + 1, d[i][j-1] + 1)
    i, j, out = n, m, []
    while i or j:
        if i and j and d[i][j] == d[i-1][j-1] + (a[i-1] != b[j-1]):
            if a[i-1] != b[j-1]: out.append(("sub", a[i-1], b[j-1]))
            i, j = i - 1, j - 1
        elif i and d[i][j] == d[i-1][j] + 1: out.append(("missed", a[i-1], "")); i -= 1
        else: out.append(("extra", "", b[j-1])); j -= 1
    return out
kinds, subs, missed, extra = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
for l in (D / "blind_readings.jsonl").read_text().splitlines():
    o = json.loads(l); a = letters(tiers(BY[o["id"]])["edition"]["text"]); b = letters(o["text"])
    for k, x, y in ops(a, b):
        kinds[k] += 1
        if k == "sub": subs["".join(sorted((x, y)))] += 1
        elif k == "missed": missed[x] += 1
        else: extra[y] += 1
G = [set("elt"), set("pk"), set("hms"), set("bd"), set("nd")]
ingroup = sum(v for k, v in subs.items() if any(set(k) <= g for g in G))
# inventory
def rem(i):
    m = re.match(r"REM_(\d{4})", i); return int(m.group(1)) if m else None
oc = [r for r in R if r["quality"] == "ocr"]; ids = {r["id"] for r in R}
both = [r for r in R if "ocr" in tiers(r) and ("edition" in tiers(r) or "reviewed" in tiers(r))]
def rng(n): return ("REM 0001-0141" if n <= 141 else "REM 0345-0386" if n <= 387 else "REM 0401-0451" if n <= 451 else
                    "REM 0505-0542 second copy" if n <= 542 else "REM 0551-0707" if n <= 707 else "REM 0801-0850" if n <= 851 else "REM 1007-1278")
inv = collections.Counter(rng(rem(r["id"])) for r in oc)
twin = {"Sh": [r["id"] for r in oc if rem(r["id"]) and 368 <= rem(r["id"]) <= 386 and f"Sh_{rem(r['id']) - 367}" in ids],
        "Meroe": [r["id"] for r in oc if rem(r["id"]) and 401 <= rem(r["id"]) <= 451 and f"Meroe_{rem(r['id']) - 400}" in ids],
        "F2": [r["id"] for r in oc if r["id"].endswith("_F2") and r["id"][:-3] in ids and BY[r["id"][:-3]]["quality"] != "ocr"]}
ed = collections.Counter()
for r in both:
    t = tiers(r); e = (t.get("edition") or t["reviewed"])["edition"]
    ed["Karanog 1911" if "Karan" in e else "Meroitic Inscriptions I-II 1911-12" if e.startswith("Meroitic Inscr") else "Faras 1922" if "Faras" in e else "Meroe 1911" if "Meroe" in e else "other: " + e[:40]] += 1
out = {"error_kinds": dict(kinds), "substitutions": subs.most_common(15), "substitutions_inside_a_look_alike_group": ingroup,
       "missed_signs": missed.most_common(8), "extra_signs": extra.most_common(8),
       "inventory": {"machine_only": len(oc), "machine_only_by_range": dict(inv), "with_two_readings": len(both), "two_readings_by_edition": dict(ed),
                     "machine_only_with_an_edition_under_another_id": {k: len(v) for k, v in twin.items()}}}
(D / "results_analysis.json").write_text(json.dumps(out, indent=1)); print(json.dumps(out, indent=1))
