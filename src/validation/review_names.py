"""Hostile review of names_gender: segmentation, title contamination, spelling families, site transfer."""
from src.inference.names_gender import *
C = {r["id"]: r for r in core()}
def rows():
    out = []
    for r in C.values():
        if r["kind"] and "funerary" not in r["kind"]: continue
        for p in people(r):
            n = nm(p)
            if len(n) >= 3 and p["role"] in ("mother", "father"): out.append((n, p["role"], r["id"], site(r), len(p["name"]), " ".join(p["name"]), " ".join(p["titles"])))
    return out
R = rows()
def context(i, name):
    t = C[i]["text"].replace("?", ""); return t
def main():
    print("rows", len(R), collections.Counter((x[1], x[4]) for x in R), "sites", collections.Counter((x[3], x[1]) for x in R))
    for ro in ("father", "mother"):
        print("\n", ro, "with a word ending in -r anywhere in the name field")
        for x in R:
            if x[1] == ro and any(w.endswith("r") for w in x[5].split()): print("  ", x)
    dv = collections.Counter()
    for r in C.values():
        t = r["text"].replace("?", "").replace("/", "")
        for ro, pat in (("mother", r"([a-z.]+)([ :]*)((?:ye)?t?e?dxeli?|yedxe|tedxe)"), ("father", r"([a-z.]+)([ :]*)((?:ye)?t?erike)")):
            for m in re.finditer(pat, t): dv[ro, "joined" if not m[2] else "separate"] += 1
    print("\nword division before kin formula", dv)
    # single-word names, without titles, one per family
    def tab(rows, test):
        seen = {}; X = sorted({(x[0], x[1]) for x in rows}); fam = family([a for a, _ in X]); out = {}
        for (n, r), f in zip(X, fam): out.setdefault((f, r), []).append(n)
        a = {k: any(test(n) for n in v) for k, v in out.items()}
        F = [v for (f, r), v in a.items() if r == "mother"]; M = [v for (f, r), v in a.items() if r == "father"]
        return sum(F), len(F), sum(M), len(M), float(fisher_exact([[sum(F), len(F)-sum(F)], [sum(M), len(M)-sum(M)]])[1])
    for lab, sub in (("all", R), ("single word", [x for x in R if x[4] == 1]), ("single word no title", [x for x in R if x[4] == 1 and not x[6]]),
                     ("Karanog", [x for x in R if x[3] == "Karanog"]), ("not Karanog", [x for x in R if x[3] != "Karanog"])):
        print(lab, "-r", tab(sub, lambda n: n.endswith("r")), "-e", tab(sub, lambda n: n.endswith("e")), "-ye", tab(sub, lambda n: n.endswith("ye")), "-li", tab(sub, lambda n: n.endswith("li")))
    strip = lambda n: re.sub(r"(?<=..)li?$", "", n)
    print("after removing -l(i): -r", tab([(strip(x[0]), *x[1:]) for x in R], lambda n: n.endswith("r")), "-e", tab([(strip(x[0]), *x[1:]) for x in R], lambda n: n.endswith("e")))
    # site transfer
    def XY(rows): 
        d = sorted({(x[0], x[1]) for x in rows}); b = collections.Counter(n for n, _ in d); d = [k for k in d if b[k[0]] == 1]; return [a for a, _ in d], np.array([r == "mother" for _, r in d], int)
    ka, ot = [x for x in R if x[3] == "Karanog"], [x for x in R if x[3] != "Karanog"]
    def null(X, y, Xt, yt, a, k=500):
        s = model().fit(X, y).predict_proba(Xt)[:, 1]; return (1 + sum(auc(rng.permutation(yt), s) >= a for _ in range(k))) / (k + 1)
    for lab, A, B in (("train Karanog, test rest", ka, ot), ("train rest, test Karanog", ot, ka)):
        X, y = XY(A); Xt, yt = XY(B); keep = [i for i, n in enumerate(Xt) if min(lev(n, m) / max(1, min(len(n), len(m))) for m in X) > .25 and min(lev(n, m) for m in X) > 1]
        Xt, yt = [Xt[i] for i in keep], yt[keep]; m = model().fit(X, y); s = m.predict_proba(Xt)[:, 1]; a = auc(yt, s)
        print(lab, "train", len(X), "test", len(Xt), "auc", round(a, 3), "bal acc", round(float(np.mean([((s > .5) == yt)[yt == k].mean() for k in (0, 1)])), 3), "p", null(X, y, Xt, yt, a))
    # cross validation with fathers' -r names dropped, and single words only
    for lab, sub in (("no -r names", [x for x in R if not x[0].endswith("r")]), ("single word only", [x for x in R if x[4] == 1]), ("stripped -li", [(strip(x[0]), *x[1:]) for x in R])):
        X, y = XY(sub); q = cross_val_predict(model(), X, y, groups=family(X), cv=GroupKFold(10), method="predict_proba")[:, 1]; print(lab, len(X), "auc", round(auc(y, q), 3))
    # trivial rule: -r male, -e female
    X, y = XY(R); s = np.array([-1 if n.endswith("r") else 1 if n.endswith("e") else 0 for n in X]); print("two letter rule auc", round(auc(y, s), 3))
    par, dec = data(); seen = {}
    for d in dec: seen.setdefault(d[0], d)
    D = list(seen.values()); D2 = [d for i, d in enumerate(D) if all(lev(d[0], e[0]) > 1 for e in D[:i])]; yd = np.array([d[1] == "f" for d in D2], int)
    print("blind: rule auc", round(auc(yd, np.array([-1 if d[0].endswith("r") else 1 if d[0].endswith("e") else 0 for d in D2])), 3), "n", len(D2), "f", yd.sum())
    print("deceased of known sex ending -r:", [d for d in dec if d[0].endswith("r")])
    both = {n for n, _ in par if (n, "mother") in par and (n, "father") in par}; print("names borne by both a mother and a father:", {n: (par[n, "mother"], par[n, "father"]) for n in both})
if __name__ == "__main__": main()
