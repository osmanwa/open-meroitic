"""After the fact, NOT in the sealed plan: would the known title loans be found if the donor list held titles only?
Demotic list, the 7 control loans of kind 'title', rules learned with the loan hidden as in the control.
Pool = the entries tagged TITL plus the true donor entry.   .venv/bin/python -I experiments/loans/posthoc.py"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, matcher as M
entries = M.load_list("demotic"); byid = {e["id"]: i for i, e in enumerate(entries)}; rows = M.loans()
use = [r for r in rows if r["control"] == "yes" and any(x in byid for x in r["demotic_ids"].split(";") if x)]
first = {r["meroitic"]: next(x for x in r["demotic_ids"].split(";") if x in byid) for r in use}
titl = [i for i, e in enumerate(entries) if e["gloss"] == "TITL"]; out = []
for r in use:
    if r["kind"] != "title": continue
    w = r["meroitic"]; train = [q for q in use if q["meroitic"] != w and not (r["group"] and q["group"] == r["group"])]
    C = M.Costs(M.learn([(M.mer_seq(q["meroitic"], False), list(entries[byid[first[q["meroitic"]]]]["seq"])) for q in train]))
    ids = [byid[x] for x in r["demotic_ids"].split(";") if x in byid]
    pool = sorted(set(titl) | set(ids)); sc = M.scores_against(M.mer_seq(w, False), [entries[i] for i in pool], C)
    best = min(sc[pool.index(i)] for i in ids)
    out.append({"meroitic": w, "pool": len(pool), "rank_pessimistic": int(np.sum(sc <= best + 1e-9)), "better": int(np.sum(sc < best - 1e-9))})
res = {"title_entries": len(titl), "loans": out, "top10": sum(o["rank_pessimistic"] <= 10 for o in out), "n": len(out),
       "median_rank_pessimistic": float(np.median([o["rank_pessimistic"] for o in out]))}
(pathlib.Path(__file__).resolve().parent / "posthoc.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res))
