"""Two slot rules, scored on words whose meaning is known.
 PLACE: [title] X-te-l-o-wi  -> X is a place.   SEX: which titles go with men / women (sex from kin statements and parent formula only)."""
from src.preprocessing.corpus import *
import numpy as np
from scipy.stats import fisher_exact
def main():
    C = core(); S = collections.defaultdict(list); base = collections.Counter()
    for r in C:
        ds = r["ds"]
        for i, d in enumerate(ds):
            if d["kind"] and d["status"] == "established" and d["kind"] not in ("function", "formula", "invocation"): base[d["base"], d["kind"]] += 1
            m = re.fullmatch(r"(.{2,}?)te(l|li|lo|lowi|leb|lebkwi)", d["form"].replace("?", ""))
            if m and i and ds[i-1]["kind"] == "title": S["npte" if m[1] == "np" else m[1]].append((r["id"], ds[i-1]["base"]))
    kn, un = [], []
    for k, v in S.items():
        e = next((LEX[x] for x in (k, k + "te", {"bedewe": "bedewi"}.get(k, "")) if x in LEX), None)
        (kn if e else un).append([k, e["gloss"] if e else "", e["kind"] if e else "", len(v), sorted({a for a, _ in v}), sorted({b for _, b in v})])
    pl = [k for k in kn if k[2] == "place"]; bt = {b for b, _ in base}; out = {"place_rule_known": [len(pl), len(kn)], "known": kn, "base_rate_place_among_known_words": len({b for b, k in base if k == "place"}) / len(bt), "unknown": un}
    H = collections.defaultdict(collections.Counter)
    for r in C:
        for p in people(r):
            if len(p["sex"]) != 1: continue
            s = next(iter(p["sex"])); ti = set(p["titles"])
            for t, f in p["after"]:
                if t == "was":
                    for x in f:
                        d = G.analyse(x.replace("?", ""), False)
                        if d["kind"] == "title" or d["base"] in ("mlomrse",): ti.add(d["base"])
            H["(anyone)"][s] += 1
            for t in ti: H[t][s] += 1
    a = H["(anyone)"]; T = [[t, c["f"], c["m"], fisher_exact([[c["f"], a["f"] - c["f"]], [c["m"], a["m"] - c["m"]]])[1]] for t, c in H.items() if sum(c.values()) >= 3 and t != "(anyone)"]; T.sort(key=lambda t: t[3]); out["people_of_known_sex"] = dict(a); out["titles_by_sex"] = T
    save("slots", out); print(json.dumps(out, ensure_ascii=False))
if __name__ == "__main__": main()
