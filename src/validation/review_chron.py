"""Hostile review of the spelling chronology composite."""
from src.inference.chronology import *
import itertools
L, F = lettering(), features(); C = {r["id"]: r for r in core()}
ALLK = sorted({k for f in F.values() for k in f if k.split(":")[0] in ("water", "bread", "good meal")})
def run(K, m=3, impute="mean", ids=None, count=False, perm=2000, bin=None):
    J = [i for i in (ids or F) if sum(k in F[i] for k in K) >= m]
    if impute == "complete": J = [i for i in J if all(k in F[i] for k in K)]
    X = np.array([[float(F[i][k]) if k in F[i] else np.nan for k in K] for i in J])
    keep = np.nanstd(X, 0) > 0; X = X[:, keep]; KK = [k for k, q in zip(K, keep) if q]
    X = (X - np.nanmean(X, 0)) / np.nanstd(X, 0); X[np.isnan(X)] = 0
    s = np.linalg.svd(X, full_matrices=False); s = s[0][:, 0] * s[1][0] * np.sign(s[2][0][np.argmax(abs(s[2][0]))])
    if count: s = np.array([np.mean([v if "long" in k or "vowel o" in k else None for k, v in F[i].items() if ("long" in k or "vowel o" in k)] or [np.nan]) for i in J])
    d = [(s[j], L[i]) for j, i in enumerate(J) if i in L and not np.isnan(s[j])]; a, b = map(np.array, zip(*d)); r = spearmanr(a, b)[0]
    p = np.mean([abs(spearmanr(a, rng.permutation(b))[0]) >= abs(r) - 1e-12 for _ in range(perm)]); return len(J), len(d), round(float(r), 3), round(float(p), 4)
def main():
    print("features", ALLK); print("base", run(ALLK, perm=5000))
    for m in (1, 2, 4, 5, 6): print("  min features", m, run(ALLK, m))
    for k in ALLK: print("  drop", k, run([x for x in ALLK if x != k]))
    print("  long endings only", run([k for k in ALLK if "long" in k], 1)); print("  prefixes only", run([k for k in ALLK if "long" not in k], 1)); print("  only bread+meal", run([k for k in ALLK if not k.startswith("water")], 2)); print("  only water", run([k for k in ALLK if k.startswith("water")], 2))
    print("  simple count of long endings and o", run(ALLK, count=True))
    kar = [i for i in F if site(C[i]) == "Karanog"]; print("  axis from Karanog only", run(ALLK, ids=kar))
    # offering tables: object field
    ob = {i: (C[i]["object"] or "").lower() for i in F}; print(collections.Counter(re.search("table|stela|stele|slab|lintel", o)[0] if re.search("table|stela|stele|slab|lintel", o) else "other" for i, o in ob.items() if i in L))
    print("  no tables", run(ALLK, ids=[i for i in F if "table" not in ob[i]])); print("  texts tagged table and dated:", sum("table" in ob[i] for i in F if i in L))
    print("  stelae only", run(ALLK, ids=[i for i in F if "stel" in ob[i]])); print("  not marked stela", run(ALLK, ids=[i for i in F if "stel" not in ob[i]]))
    for g, n in ((0, "without archaic"), (1, "without middle"), (2, "without late")): print("  ", n, run(ALLK, ids=[i for i in F if L.get(i) != g]) if g != 9 else "")
    subs = [run([k for k in S], 3, perm=1)[2] for n in (4, 5) for S in itertools.combinations(ALLK, n)]; print("  all 4 and 5 feature subsets: share |rho|>=.24", np.mean([abs(s) >= .24 for s in subs]), "median |rho|", np.median(np.abs(subs)))
    # lettering labels: raw text
    d = json.load(open(ROOT / "vendor/richardsondx_meroitic-decipherment/data/griffith-corpus-v0.1.json")); rows = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list) and len(v) > 50); n = 0
    for x in rows:
        m = re.match(r"Kar\. (\d+)$", x["griffith_id"]); t = " ".join((x["description"] or "").split())
        if not m: continue
        i = f"REM_{200+int(m[1]):04d}"; s = re.findall(r"[^.]*(?:[Ll]ettering|[Ww]riting|engraved|inscription \(late)[^.]*\.", t)
        o = re.findall(r"[^.]*(?:spelling|spelt|orthograph|formula|invocation|later? (?:form|date)|early)[^.]*\.", t)
        if i in L: n += 1; print("  ", i, L[i], "|", (s[0].strip()[:150] if s else ""), "|| OTHER:", " ".join(o)[:160]) if n <= 101 else None
if __name__ == "__main__": main()
