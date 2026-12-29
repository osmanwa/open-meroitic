"""Score the blind readings against the printed-edition tier, with the measures of src/preprocessing/audit.py.
Run from the repository root AFTER the readings file is sealed: .venv/bin/python experiments/readings/score.py"""
import collections, json, pathlib, sys
sys.path.insert(0, ".")
import numpy as np
from src.base import inscriptions, letters, lev, words, SEED
D = pathlib.Path("experiments/readings")
S = [x["id"] for x in json.loads((D / "sample.json").read_text())["sample"]]
MINE = {}
for l in (D / "blind_readings.jsonl").read_text().splitlines():
    if l.strip(): o = json.loads(l); MINE[o["id"]] = o["text"]
assert set(MINE) == set(S), "readings and sample differ"
R = {r["id"]: r for r in inscriptions()}

def local(a, b):                                   # error of b inside its best-matching stretch of a (free start and end in a)
    n, m = len(a), len(b); prev = [0] * (n + 1)
    for j in range(1, m + 1):
        cur = [j]
        for i in range(1, n + 1): cur.append(min(prev[i-1] + (a[i-1] != b[j-1]), prev[i] + 1, cur[-1] + 1))
        prev = cur
    return min(prev) / m

def rows(read, ref_of=lambda i: i):
    out = []
    for i in S:
        t = {}
        for x in R[ref_of(i)]["readings"]: t.setdefault(x["tier"], x)
        a, b = letters(t["edition"]["text"]), letters(read(i))
        e = collections.Counter(words(t["edition"]["text"])); w = [x for x in words(read(i)) if len(letters(x)) >= 3]
        out.append({"id": i, "signs": len(a), "read_signs": len(b), "cer_full": lev(a, b) / len(a), "cer_local": local(a, b),
                    "words": len(w), "words_hit": sum(e[x] > 0 for x in w)})
    return out

def pooled(rs, k, w):
    rng = np.random.default_rng(SEED)
    v = np.array([x[k] for x in rs]); s = np.array([x[w] for x in rs], float)
    bs = [np.average(v[i], weights=s[i]) for i in rng.integers(0, len(v), (2000, len(v)))]
    return [float(np.average(v, weights=s)), *map(float, np.percentile(bs, [2.5, 97.5]))]

def summary(rs):
    return {"error_all_signs": pooled(rs, "cer_full", "signs"), "error_local": pooled(rs, "cer_local", "read_signs"),
            "words_hit": sum(x["words_hit"] for x in rs), "words": sum(x["words"] for x in rs),
            "word_match": sum(x["words_hit"] for x in rs) / max(1, sum(x["words"] for x in rs)), "texts": rs}

def ocr(i):
    return next(x["text"] for x in R[i]["readings"] if x["tier"] == "ocr")
nxt = {S[k]: S[(k + 1) % len(S)] for k in range(len(S))}
out = {"n_texts": len(S), "reader": summary(rows(MINE.get)), "machine": summary(rows(ocr)),
       "reader_vs_wrong_text": summary(rows(MINE.get, lambda i: nxt[i])), "machine_vs_wrong_text": summary(rows(ocr, lambda i: nxt[i]))}
r, m = out["reader"], out["machine"]
out["marks"] = {"local_le_0.12": r["error_local"][0] <= 0.12, "full_le_0.15": r["error_all_signs"][0] <= 0.15, "word_ge_0.60": r["word_match"] >= 0.60,
                "below_machine_local": r["error_local"][0] < m["error_local"][0], "below_machine_full": r["error_all_signs"][0] < m["error_all_signs"][0]}
out["pass"] = all(out["marks"].values())
(D / "results_scores.json").write_text(json.dumps(out, indent=1))
for k in ("reader", "machine", "reader_vs_wrong_text", "machine_vs_wrong_text"):
    print(k, {a: out[k][a] for a in ("error_all_signs", "error_local", "words_hit", "words", "word_match")})
print(out["marks"], "PASS" if out["pass"] else "FAIL")
