"""Unsupervised endings, tested against the endings scholars recognise."""
from src.preprocessing.corpus import *
import numpy as np, morfessor, math
rng = np.random.default_rng(SEED)
GOLD = {"lowi", "lo", "li", "l", "qowi", "qo", "te", "telowi", "telo", "teli", "tel", "leb", "lebkwi", "kwi", "wi", "se", "selowi", "selo", "to", "towi", "i", "lw", "o", "owi", "b", "k", "ke", "kete", "kte", "bx", "bxe", "x", "xe", "ye", "e", "w"}
def gold():
    g = {}
    for r in core():
        for d in r["ds"]:
            f = d["form"].replace("?", "")
            if d["chain"] and d["base"] and f.startswith(d["base"]) and "." not in f and d["status"] in ("established", "proposed"): g[f] = len(d["base"])
    return g
def main():
    types = collections.Counter(w for r in core() for w in r["words"] if re.fullmatch("[a-z]{2,}", w)); g = gold()
    # A. minimum description length (Morfessor)
    m = morfessor.BaselineModel(corpusweight=1.0); m.load_data([(math.ceil(math.log2(c + 1)), w) for w, c in types.items()]); m.train_batch()
    mdl = {w: {sum(map(len, s[:i])) for i in range(1, len(s))} for w in types for s in [m.viterbi_segment(w)[0]]}
    # B. right-to-left branching entropy: where does the set of preceding letters open up?
    suf = collections.defaultdict(collections.Counter)
    for w in types:
        for i in range(1, len(w)): suf[w[i:]][w[i-1]] += 1
    H = lambda c: -sum(v / sum(c.values()) * math.log2(v / sum(c.values())) for v in c.values())
    be = {}
    for w in types:
        h = {i: H(suf[w[i:]]) for i in range(1, len(w)) if sum(suf[w[i:]].values()) >= 5}; b = {i for i in h if h[i] >= 2.0 and h[i] >= h.get(i + 1, 0) - 1e-9 and h[i] >= h.get(i - 1, 0)}; be[w] = b
    def ev(pred):
        tp = sum(g[w] in pred(w) for w in g); n = sum(len(pred(w)) for w in g); any_ = tp / len(g); return {"recall_stem_boundary": any_, "precision": tp / n if n else 0, "words": len(g)}
    rnd = [ev(lambda w: {int(rng.integers(1, len(w)))}) for _ in range(200)]
    res = {"types": len(types), "MDL (Morfessor)": ev(lambda w: mdl[w]), "branching entropy": ev(lambda w: be[w]), "baseline: cut last sign": ev(lambda w: {len(w) - 1}), "baseline: random cut": {k: float(np.mean([r[k] for r in rnd])) for k in rnd[0]}}
    # C. productive endings: number of different stems (seen elsewhere as free words or with another ending)
    E = collections.Counter(); 
    for w in types:
        for k in range(1, 7):
            if len(w) - k >= 3 and w[:-k] in types: E[w[-k:]] += 1
    nul = []
    for _ in range(100):
        fake = {("".join(rng.permutation(list(w)))) for w in types}; e = collections.Counter()
        for w in fake:
            for k in range(1, 7):
                if len(w) - k >= 3 and w[:-k] in fake: e[w[-k:]] += 1
        nul.append(max(e.values(), default=0))
    res["productive_endings"] = [(e, n, "recognised" if e in GOLD else "not in list") for e, n in E.most_common(45) if n > np.percentile(nul, 99)]; res["null_max_99pct"] = float(np.percentile(nul, 99))
    pd = __import__("pandas"); rows = [{"word": w, "count": types[w], "mdl": "+".join(m.viterbi_segment(w)[0]), "branching": "+".join(w[a:b] for a, b in zip([0, *sorted(be[w])], [*sorted(be[w]), len(w)])), "known_stem_boundary": g.get(w)} for w in types]
    pd.DataFrame(rows).to_csv(DATA / "morphological_analysis.csv", index=False); save("morphology", res); print(json.dumps(res, ensure_ascii=False))
if __name__ == "__main__": main()
