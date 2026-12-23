"""H-NAME: does the form of a personal name predict the bearer's sex?
Labels come from the parent formula (tedxe = mother, terike = father), never from a meaning of the name.
Blind test: deceased persons whose sex is given independently by a kin statement (wife / mother / sister / brother)."""
from src.preprocessing.corpus import *
import numpy as np
from scipy.stats import fisher_exact
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import GroupKFold, cross_val_predict
rng = np.random.default_rng(SEED)
def nm(p): return re.sub(r"(lowi|owi|eqwi)$", "", "".join(p["name"]).replace(".", ""))
def data():
    par, dec = {}, []
    for r in core():
        if r["kind"] and "funerary" not in r["kind"]: continue
        for p in people(r):
            n = nm(p)
            if len(n) < 3: continue
            if p["role"] in ("mother", "father"): par.setdefault((n, p["role"]), []).append(r["id"])
            elif len(p["sex"]) == 1: dec.append((n, *p["sex"], r["id"]))
    return par, dec
def family(names):
    """group spellings of one name (edit distance <= 1, or <= 25%) so variants never straddle a fold"""
    g = list(range(len(names)))
    def f(i):
        while g[i] != i: i = g[i]
        return i
    for i, a in enumerate(names):
        for j in range(i):
            if lev(a, names[j]) <= max(1, .25 * min(len(a), len(names[j]))): g[f(i)] = f(j)
    return [f(i) for i in range(len(names))]
model = lambda: make_pipeline(CountVectorizer(analyzer="char", ngram_range=(1, 3), preprocessor=lambda s: "^" + s + "$", binary=True), LogisticRegression(C=.3, class_weight="balanced", max_iter=2000))
def auc(y, s):
    p, n = s[y == 1], s[y == 0]; return float(((p[:, None] > n).mean() + .5 * (p[:, None] == n).mean()))
def main():
    par, dec = data(); both = {n for n, _ in par if (n, "mother") in par and (n, "father") in par}
    X = [k[0] for k in par if k[0] not in both]; y = np.array([k[1] == "mother" for k in par if k[0] not in both], int); fam = family(X)
    prob = cross_val_predict(model(), X, y, groups=fam, cv=GroupKFold(10), method="predict_proba")[:, 1]
    acc = float(((prob > .5) == y).mean()); A = auc(y, prob)
    # permutation: labels shuffled between name families
    fams = sorted(set(fam)); null = []
    for _ in range(200):
        lab = {f: v for f, v in zip(fams, rng.permutation([y[fam.index(f)] for f in fams]))}; yy = np.array([lab[f] for f in fam])
        q = cross_val_predict(model(), X, yy, groups=fam, cv=GroupKFold(5), method="predict_proba")[:, 1]; null.append(auc(yy, q))
    # blind set
    keep = [i for i, n in enumerate(X) if min(lev(n, d[0]) for d in dec) > 1]
    m = model().fit([X[i] for i in keep], y[keep]); seen = {}; 
    for d in dec: seen.setdefault(d[0], d)
    D = list(seen.values()); ps = m.predict_proba([d[0] for d in D])[:, 1]; yd = np.array([d[1] == "f" for d in D], int); hit = int(((ps > .5) == yd).sum())
    bal = float(np.mean([((ps > .5) == yd)[yd == k].mean() for k in (0, 1)]))
    nd = np.mean([np.mean([((ps > .5) == z)[z == k].mean() for k in (0, 1)]) >= bal for z in (rng.permutation(yd) for _ in range(20000))])
    # which beginnings and endings carry it: one vote per name family, Fisher, Holm over everything tried
    rep = {}; 
    for n, l, f in zip(X, y, fam): rep.setdefault((f, l), n)
    names = [(n, l) for (f, l), n in rep.items()]; F, M = [n for n, l in names if l], [n for n, l in names if not l]; T = []
    for side in ("start", "end"):
        for k in (1, 2, 3, 4):
            for a in {(n[:k] if side == "start" else n[-k:]) for n, _ in names}:
                h = (lambda n: n.startswith(a)) if side == "start" else (lambda n: n.endswith(a)); x, z = sum(map(h, F)), sum(map(h, M))
                if x + z >= 6: T.append([side, a, x, len(F), z, len(M), fisher_exact([[x, len(F) - x], [z, len(M) - z]])[1]])
    T.sort(key=lambda t: t[-1]); mx = 0
    for i, t in enumerate(T): mx = max(mx, min(1, t[-1] * (len(T) - i))); t.append(mx)
    out = {"mothers": int(y.sum()), "fathers": int((1 - y).sum()), "name_families": len(fams), "cv_accuracy": acc, "cv_auc": A, "majority_baseline": float(max(y.mean(), 1 - y.mean())),
           "perm_p": (1 + sum(v >= A for v in null)) / 201, "perm_null_mean": float(np.mean(null)), "blind_n": len(D), "blind_f": int(yd.sum()), "blind_hits": hit, "blind_always_female": int(yd.sum()), "short_names_left_out": ["xr (REM 0234), a possible woman's name in -r; Rilly 2003 II, p. 197 doubts it"], "blind_balanced": bal, "blind_auc": auc(yd, ps), "blind_p": float(nd),
           "blind": [[d[0], d[1], round(float(p), 2), d[2]] for d, p in zip(D, ps)], "affixes_tested": len(T), "affixes": T[:14]}
    save("names_gender", out); print(json.dumps(out, ensure_ascii=False))
if __name__ == "__main__": main()
