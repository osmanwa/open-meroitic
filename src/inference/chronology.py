"""H-CHR: do formula spellings change with time?
Dating: Griffith's 1911 verdict on LETTER SHAPES for each Karanog text (0 archaic/transitional, 1 late transitional, 2 late).
He judged sign shapes, so this is independent of how words are spelled. Holm correction over all features.
Second check: families. A parent named in one epitaph who has an epitaph of their own should be earlier or equal."""
from src.preprocessing.corpus import *
from src.inference.benediction import instances
import numpy as np
from scipy.stats import spearmanr
rng = np.random.default_rng(SEED)
def lettering():
    p = ROOT / "vendor/richardsondx_meroitic-decipherment/data/griffith-corpus-v0.1.json"
    d = json.load(open(p)); rows = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list) and len(v) > 50); L = {}
    for x in rows:
        m = re.match(r"Kar\. (\d+)$", x["griffith_id"]); t = " ".join((x["description"] or "").split())
        if not m: continue
        h = re.search(r"(late transition(?:al)?|transition(?:al)?|archaic|late(?:r)?)\b", " ".join(re.findall(r"[^.]*(?:[Ll]ettering|[Ww]riting|engraved|inscription \(late)[^.]*\.", t)[:1]))
        if h: L[f"REM_{200+int(m[1]):04d}"] = 1 if h[1].startswith("late trans") else 0 if h[1].startswith(("trans", "arch")) else 2
    return L
def features():
    I = collections.defaultdict(dict)
    for x in instances(): I[x["id"]].setdefault(x["food"], x["verb"])
    F = {}
    for r in core():
        if "funerary" not in r["kind"]: continue
        w, d, f = r["words"], I.get(r["id"], {}), {}; wa, br, xm = d.get("water", ""), d.get("bread", ""), d.get("xmlol", "")
        S = " ".join(w)
        if wa and re.search("h", wa): f["water: long ending (-hekete, not -hte)"] = bool(re.search(r"h(ebx?)?e?kete|hekese", wa))
        if re.match(r"p", wa): f["water: prefix vowel o (pso-, not psi-)"] = bool(re.match(r"pi?so", wa)); f["water: pis- (not ps-)"] = wa.startswith("pi")
        if re.match(r"p", br): f["bread: psi- (not ps-)"] = bool(re.match(r"pi?si", br)); f["bread: pis- (not ps-)"] = br.startswith("pi")
        if re.search(r"k", br): f["bread: long ending (-kete, not -kte)"] = bool(re.search(r"ket?e", br))
        if re.search(r"k", xm): f["good meal: long ending (-kete, not -kte)"] = bool(re.search(r"ket?e", xm))
        if "hol" in xm: f["good meal: prefixed hol (phol-, pshol-)"] = xm.startswith("p")
        if re.search(r"w[oi]se?i", S): f["Isis: wosi (not wisi)"] = bool(re.search(r"\bwosi", S))
        if re.search(r"sor", S): f["Osiris: asoreyi (not soreyi)"] = "asor" in S
        t = [x for x in w if re.fullmatch(r"(yetedxe|tedxe|tdxe|tedhe|yedxe)l.*", x)]
        if t: f["born: tedxeli tedxelowi doubled"] = len(t) > 1 and any(x in ("tedxeli", "tedxel", "tdxeli") for x in t)
        t = [x for x in w if re.fullmatch(r"(ye)?t?erikel.*", x)]
        if t: f["begotten: ye- prefix"] = any(x.startswith("ye") for x in t); f["begotten: doubled"] = any(x == "terikeli" for x in t)
        q = [x for x in w if x in ("qo", "qowi", "qoli")]
        if q: f["this is: qowi (not bare qo)"] = "qowi" in q
        if re.search(r"\bm[hx]e\b", S): f["abundant: mxe (not mhe)"] = bool(re.search(r"\bmxe\b", S))
        F[r["id"]] = f
    return F
def holm(ps):
    o = np.argsort(ps); a = np.empty(len(ps)); m = 0
    for k, i in enumerate(o): m = max(m, min(1, ps[i] * (len(ps) - k))); a[i] = m
    return a
def main():
    L, F = lettering(), features(); names = sorted({k for f in F.values() for k in f}); T = []
    for k in names:
        ids = [i for i in F if i in L and k in F[i]]; x = np.array([F[i][k] for i in ids], float); y = np.array([L[i] for i in ids], float)
        if len(ids) < 25 or x.sum() < 4 or (1 - x).sum() < 4: continue
        rho = spearmanr(x, y)[0]; null = np.array([spearmanr(x, rng.permutation(y))[0] for _ in range(2000)])
        T.append([k, len(ids), rho, (1 + int((abs(null) >= abs(rho) - 1e-12).sum())) / 2001, *[f"{int(x[y==g].sum())}/{int((y==g).sum())}" for g in (0, 1, 2)]])
    h = holm(np.array([t[3] for t in T])); T = [t + [float(a)] for t, a in zip(T, h)]; T.sort(key=lambda t: t[3])
    # do the benediction spellings hang together inside a text?
    pair = lambda a, b: [(F[i][a], F[i][b]) for i in F if a in F[i] and b in F[i]]
    co = {}
    for i, a in enumerate(names):
        for b in names[i+1:]:
            p = pair(a, b)
            if len(p) >= 25:
                u, v = map(np.array, zip(*p)); 
                if 0 < u.sum() < len(u) and 0 < v.sum() < len(v): co[f"{a} ~ {b}"] = (len(p), float(np.corrcoef(u, v)[0, 1]))
    # leave-one-out lettering prediction from spelling
    out = {"dated_texts": len([i for i in F if i in L]), "styles": collections.Counter(L[i] for i in F if i in L), "tests": T, "co": sorted(co.items(), key=lambda t: -abs(t[1][1]))[:14]}
    # genealogy
    own = collections.defaultdict(list); par = []
    for r in core():
        for p in people(r):
            n = "".join(p["name"])
            if p["role"] == "deceased": own[n].append(r["id"])
            elif len(n) >= 4: par.append((n, r["id"]))
    G2 = sorted({(o, c, n) for n, c in par for m in own if (lev(m, n) <= (1 if len(n) > 5 else 0)) for o in own[m] if o != c})
    out["families"] = [[n, o, L.get(o), c, L.get(c)] for o, c, n in G2]
    save("chronology", out); print(json.dumps(out, ensure_ascii=False, indent=0, default=float))
if __name__ == "__main__": main()

def composite():
    """One pre-specified test: first axis of the benediction spellings (computed without dates) against lettering."""
    L, F = lettering(), features(); K = sorted({k for f in F.values() for k in f if k.split(":")[0] in ("water", "bread", "good meal")})
    ids = [i for i in F if sum(k in F[i] for k in K) >= 3]; X = np.array([[float(F[i][k]) if k in F[i] else np.nan for k in K] for i in ids])
    X = (X - np.nanmean(X, 0)) / np.nanstd(X, 0); X[np.isnan(X)] = 0
    U, S, V = np.linalg.svd(X, full_matrices=False); s = U[:, 0] * S[0]; nul = []
    for _ in range(500):
        Y = np.array([rng.permutation(c) for c in X.T]).T; nul.append(np.linalg.svd(Y, compute_uv=False)[0] ** 2 / (Y ** 2).sum())
    d = [(s[j], L[i]) for j, i in enumerate(ids) if i in L]; a, b = map(np.array, zip(*d)); rho = spearmanr(a, b)[0]
    p = np.mean([abs(spearmanr(a, rng.permutation(b))[0]) >= abs(rho) for _ in range(5000)])
    o = {"texts": len(ids), "axis1_variance": float(S[0] ** 2 / (S ** 2).sum()), "null_variance_max": float(max(nul)), "loadings": dict(zip(K, map(float, V[0]))), "n_dated": len(d), "rho_with_lettering": float(rho), "p": float(p),
         "mean_by_style": {g: float(a[b == g].mean()) for g in (0, 1, 2)}, "scores": {i: float(x) for i, x in zip(ids, s)}}
    save("chronology_composite", o); return o
