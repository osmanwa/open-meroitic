"""Phase 1 audit: counts, duplicates, untranslatable texts, independent error rate of the machine readings."""
from src.base import *
import numpy as np
R = inscriptions(); GL = {g["id"]: g for g in jl(DATA / "glosses.jsonl")}
out = {"inscriptions": len(R), "unique_ids": len({r["id"].lower() for r in R}),
       "quality": collections.Counter(r["quality"] for r in R)}
# 1. machine readings against printed editions of the same inscription
rows = []
for r in R:
    t = {}
    for x in r["readings"]: t.setdefault(x["tier"], x)
    ref = t.get("reviewed") or t.get("edition")
    if ref and "ocr" in t and "edition" in t:
        a, b = letters(t["edition"]["text"]), letters(t["ocr"]["text"])
        if len(a) < 8 or not b: continue
        # error inside the best-matching stretch, so that lines the machine never saw are not counted as misreadings
        n, m = len(a), len(b)
        prev = [0] * (n + 1)                              # free start and end in a
        for j in range(1, m + 1):
            cur = [j]
            for i in range(1, n + 1): cur.append(min(prev[i-1] + (a[i-1] != b[j-1]), prev[i] + 1, cur[-1] + 1))
            prev = cur
        rows.append({"id": r["id"], "signs": n, "ocr_signs": m, "cer_full": lev(a, b) / n, "cer_local": min(prev) / m,
                     "doubt": float((t["ocr"].get("doubt_rate") or "0%").rstrip("%")) / 100})
rng = np.random.default_rng(SEED)
def pooled(k, w):
    v = np.array([x[k] for x in rows]); s = np.array([x[w] for x in rows], float)
    bs = [np.average(v[i], weights=s[i]) for i in rng.integers(0, len(v), (2000, len(v)))]
    return [float(np.average(v, weights=s)), *map(float, np.percentile(bs, [2.5, 97.5]))]
out["ocr_vs_edition"] = {"n": len(rows), "error_all_signs": pooled("cer_full", "signs"), "error_local": pooled("cer_local", "ocr_signs"),
   "median_full": float(np.median([x["cer_full"] for x in rows])), "share_over_20pct_local": float(np.mean([x["cer_local"] > .2 for x in rows])),
   "corr_doubt_error": float(np.corrcoef([x["doubt"] for x in rows], [x["cer_local"] for x in rows])[0, 1])}
# word-level: share of machine words that are exactly a word of the edition; and random dictionary hits
hit = tot = 0
for r in R:
    t = {x["tier"]: x for x in reversed(r["readings"])}
    if "edition" in t and "ocr" in t:
        e = collections.Counter(words(t["edition"]["text"]))
        for w in words(t["ocr"]["text"]):
            if len(letters(w)) >= 3: tot += 1; hit += e[w] > 0
out["ocr_words_correct"] = [hit, tot, hit / tot]
# 2. duplicates and near-duplicates (same letters, or >=85% alike and long)
L = [(r["id"], letters(r["text"])) for r in R if len(letters(r["text"])) >= 12]
dup = []
for i, (a, x) in enumerate(L):
    for b, y in L[i+1:]:
        if abs(len(x) - len(y)) > .15 * max(len(x), len(y)): continue
        if len(set(x) ^ set(y)) > 6: continue
        d = lev(x, y) / max(len(x), len(y))
        if d <= .15: dup.append([a, b, round(d, 3)])
out["near_duplicates"] = dup
# 3. the texts with nothing recognisable
none = [r for r in R if not any(w["status"] in ("established", "name") for w in GL[r["id"]]["words"])]
out["nothing_recognisable"] = {"n": len(none), "quality": collections.Counter(r["quality"] for r in none),
   "under_8_signs": sum(len(letters(r["text"])) < 8 for r in none), "under_8_signs_by_quality": collections.Counter(r["quality"] for r in none if len(letters(r["text"])) < 8),
   "edition_ids": [(r["id"], r["text"][:90]) for r in none if r["quality"] != "ocr"]}
save("audit", out); print(json.dumps({k: v for k, v in out.items()}, ensure_ascii=False, default=float)[:6000])
