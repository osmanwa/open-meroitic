"""Which sign pairs are missing? A pair that ought to occur but does not may hide a contraction.
Validation: the accepted contraction s(e)+l -> t ("Griffith's law") must surface. Counts are per word TYPE and per text, to stop formulas dominating."""
from src.preprocessing.corpus import *
from src.inference.benediction import instances
import numpy as np
rng = np.random.default_rng(SEED)
def signs(w):
    """letters to signs: ne, se, te, to are single signs"""
    return re.findall(r"ne|se|te|to|[a-z]", w)
def main():
    types = sorted({w for r in core() for w in r["words"] if re.fullmatch("[a-z]{2,}", w)}); S = [signs(w) for w in types]
    big = collections.Counter((a, b) for s in S for a, b in zip(s, s[1:])); left = collections.Counter(a for s in S for a in s[:-1]); right = collections.Counter(b for s in S for b in s[1:]); N = sum(big.values())
    # null: shuffle signs inside each word position class, keeping word lengths and sign totals
    flatA = [a for s in S for a in s[:-1]]; flatB = np.array([b for s in S for b in s[1:]]); vow = set("eio"); pairs = [(a, b) for a in left for b in right if left[a] * right[b] / N >= 5 and a not in vow and b not in vow]
    # consonant-to-consonant pairs only, conditioned on both being consonants, since vowels are not freely distributed
    cc = [(a, b) for a, b in zip(flatA, flatB) if a not in vow and b not in vow]; A = [a for a, _ in cc]; B = np.array([b for _, b in cc]); obs = collections.Counter(cc); la, lb = collections.Counter(A), collections.Counter(B.tolist()); n = len(cc); T = []
    null = collections.defaultdict(list)
    for _ in range(1000):
        c = collections.Counter(zip(A, rng.permutation(B).tolist()))
        for p in pairs: null[p].append(c[p])
    for a, b in pairs:
        e = la[a] * lb[b] / n
        if e < 5: continue
        v = np.array(null[a, b]); T.append([a + "+" + b, obs[a, b], round(e, 1), float((1 + (v <= obs[a, b]).sum()) / 1001), float((v.mean() - obs[a, b]) / (v.std() + 1e-9))])
    T.sort(key=lambda t: -t[4]); from statistics import NormalDist
    thr = NormalDist().inv_cdf(1 - .05 / len(T)); out = {"word_types": len(types), "consonant_pairs_tested": len(T), "z_needed_bonferroni": thr, "missing": [t for t in T if t[4] > thr]}
    # the h+k case inside the benedictions: water verb against bread verb of the same text
    by = collections.defaultdict(dict)
    for x in instances(): by[x["id"]].setdefault(x["food"], x["verb"])
    tab = collections.Counter(); ids = collections.defaultdict(list)
    for i, d in by.items():
        if "water" in d and "bread" in d:
            w = re.search(r"h(e?)(bx?e?)?(k?e?)(te|to)?(se)?$", d["water"]); b = re.search(r"xr(bx?e?)?(k?e?)(te|to)?(se)?$", d["bread"])
            if w and b and not w[2] and not b[1]:
                x = "water -h" + w[1] + w[3] + (w[4] or "0"); y = "bread -xr" + b[2] + (b[3] or "0"); tab[x, y] += 1; ids[x + " | " + y].append(i)
    out["water_vs_bread"] = {f"{a} | {b}": c for (a, b), c in tab.most_common()}; out["water_vs_bread_ids"] = ids
    hk = [w for w in types if "hk" in w]; out["words_with_hk"] = hk; out["words_with_hek"] = [w for w in types if "hek" in w][:20]; out["words_with_xk"] = [w for w in types if "xk" in w][:20]
    save("sandhi", out); o = dict(out); o.pop("water_vs_bread_ids"); print(json.dumps(o, ensure_ascii=False))
if __name__ == "__main__": main()
