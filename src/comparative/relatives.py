"""Phase 3: is the resemblance between Meroitic and any language more than chance?
Every ASJP language is scored the same way; the null shuffles which meaning goes with which word (Kessler-style)."""
from src.base import *
import csv, numpy as np
rng = np.random.default_rng(SEED)
M = {"water": ["ato"], "man": ["abr"], "woman": ["kdi"], "dog": ["wle"], "foot": ["st"], "big": ["lh"], "good": ["mlo"], "kill": ["ked"], "give": ["l"],
     "flesh": ["asr"], "earth": ["adb"], "this": ["qo"], "eat": ["xr"], "drink": ["h"]}
SURE = [k for k in M if k not in ("eat", "drink")]          # eat / drink rest on proposals
CM = {**dict.fromkeys("pb", "P"), "m": "M", "n": "N", **dict.fromkeys("td", "T"), "s": "S", **dict.fromkeys("kqxh", "K"), **dict.fromkeys("lr", "R"), "w": "W", "y": "J"}
CA = {**dict.fromkeys("pbfv", "P"), "m": "M", **dict.fromkeys("n5N", "N"), **dict.fromkeys("td8", "T"), **dict.fromkeys("szSZcCTj", "S"), **dict.fromkeys("kgxqXGh7", "K"), **dict.fromkeys("lLr", "R"), "w": "W", "y": "J"}
skel = lambda w, C: "".join(C.get(c, "") for c in w)
def sim(a, b):
    if not a or not b: return 0.0
    return 1 - lev(a, b) / max(len(a), len(b)) + (.5 if a[0] == b[0] else 0)
def load():
    P = {r["ID"]: r["Name"].strip("*") for r in csv.DictReader(open(ROOT / "vendor/asjp/parameters.csv"))}
    L = {r["ID"]: r for r in csv.DictReader(open(ROOT / "vendor/asjp/languages.csv"))}
    W = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in csv.DictReader(open(ROOT / "vendor/asjp/forms.csv")):
        if r["Loan"] != "true": W[r["Language_ID"]][P[r["Parameter_ID"]]].add(skel(r["Form"].replace('"', ""), CA))
    return L, W
def score(W, concepts):
    out = {}; S = {c: skel(M[c][0], CM) for c in concepts}; memo = {}
    def s(a, b):
        if (a, b) not in memo: memo[a, b] = sim(a, b)
        return memo[a, b]
    for l, w in W.items():
        cs = [c for c in concepts if w.get(c)]
        if len(cs) < 9: continue
        A = np.array([[max(s(S[a], f) for f in w[b]) for b in cs] for a in cs]); n = len(cs); obs = np.trace(A) / n
        idx = np.array([rng.permutation(n) for _ in range(400)]); nul = A[np.arange(n), idx].mean(1); out[l] = (float((obs - nul.mean()) / (nul.std() + 1e-9)), n, float((1 + (nul >= obs).sum()) / 401))
    return out
def main():
    L, W = load(); fam = lambda l: L[l]["classification_wals"]
    grp = {"Nubian": "ESu.NUBIAN", "Nara": "ESu.NARA", "Taman": "ESu.TAMAN", "Nyimang": "ESu.NYIMANG", "Egyptian-Coptic": "AA.EGYPTIAN", "Beja": "AA.BEJA"}; out = {"languages": len(W)}
    for tag, con in (("secure words only", SURE), ("with eat and drink", list(M))):
        Z = score(W, con); g = collections.defaultdict(list)
        for l, (z, n, p) in Z.items(): g[fam(l)].append(z)
        gm = {k: float(np.mean(v)) for k, v in g.items()}; order = sorted(gm, key=lambda k: -gm[k])
        nes = [k for k in gm if k in ("ESu.NUBIAN", "ESu.NARA", "ESu.TAMAN", "ESu.NYIMANG")]; nm = float(np.mean([gm[k] for k in nes])); ctl = [k for k in gm if k not in nes]
        dr = [np.mean([gm[k] for k in rng.choice(ctl, len(nes), replace=False)]) for _ in range(5000)]
        out[tag] = {"concepts": con, "families_scored": len(gm), "groups": {k: {"mean_z": gm[v2], "rank_of_genera": order.index(v2) + 1, "n_languages": len(g[v2])} for k, v in grp.items() for v2 in gm if v2.startswith(v)},
           "NES_mean_z": nm, "NES_vs_random_genera_p": float(np.mean([d >= nm for d in dr])), "all_genera_mean_z": float(np.mean(list(gm.values()))), "top_genera": [(k, round(gm[k], 2), len(g[k])) for k in order[:12]]}
    # blind recovery: hide a word's meaning and rank all 100 concepts by resemblance to the NES languages
    nesl = [l for l in W if fam(l).startswith("ESu.N") or fam(l) == "ESu.TAMAN"]; allc = sorted({c for l in nesl for c in W[l]}); rk = {}
    def ranks(langs):
        R = {}
        for c in M:
            a = skel(M[c][0], CM); v = {d: np.mean([max(sim(a, f) for f in W[l][d]) for l in langs if W[l].get(d)] or [0]) for d in allc}
            if c in v: R[c] = float(1 + sum(v[d] > v[c] for d in v) + .5 * (sum(v[d] == v[c] for d in v) - 1))
        return R
    r = ranks(nesl); ctrl = []
    pool = sorted(l for l in W if not fam(l).startswith("ESu") and len(W[l]) >= 60)
    for _ in range(25): ctrl.append(ranks(list(rng.choice(pool, len(nesl), replace=False))))
    out["meaning_recovery"] = {"candidates": len(allc), "nes_languages": len(nesl), "rank_of_true_meaning": r, "top1": sum(v <= 1 for v in r.values()), "top5": sum(v <= 5 for v in r.values()), "n": len(r),
        "control_top1_mean": float(np.mean([sum(v <= 1 for v in c.values()) for c in ctrl])), "control_top5_mean": float(np.mean([sum(v <= 5 for v in c.values()) for c in ctrl])),
        "p_top5": float(np.mean([sum(v <= 5 for v in c.values()) >= sum(v <= 5 for v in r.values()) for c in ctrl])), "chance_top5": 5 * len(r) / len(allc)}
    save("comparative", out); print(json.dumps(out, ensure_ascii=False))
if __name__ == "__main__": main()
