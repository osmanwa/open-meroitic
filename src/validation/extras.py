"""Round 2: (a) classifier by genre, (b) what it does with words that belong to none of its classes (personal names),
(c) sex predicted for the dead whose sex no text states, with accuracy measured on parents. -> reports/extras.json, data/predicted_sex.csv"""
from src.inference.categories import *
from src.inference import names_gender as N
import csv
def main():
    C = core(); out = {}; gen = lambda r: "epitaphs" if "funer" in r["kind"].lower() else "other genres"
    A = table(C); K = known(A); y = {k: KIND[A[k]["e"]["kind"]] for k in K}; out["by_genre"] = {}
    for g in ("epitaphs", "other genres"):
        tr, te = table([r for r in C if gen(r) != g]), table([r for r in C if gen(r) == g]); kt, ke = known(tr), known(te); hit = []
        for f in range(5):
            b = [k for i, k in enumerate(sorted(ke)) if i % 5 == f]; a = [k for k in kt if k not in b]; V = vocab_of(tr, a); m = lr().fit(matrix(tr, a, V), [y[k] for k in a]); hit += list(m.predict(matrix(te, b, V)) == np.array([y[k] for k in b]))
        out["by_genre"][g] = {"tested_on": g, "trained_on": "the rest", "n": len(ke), "accuracy": float(np.mean(hit)), "majority": max(collections.Counter(y[k] for k in ke).values()) / len(ke)}
    V = vocab_of(A, K); m = lr().fit(matrix(A, K, V), [y[k] for k in K]); names = {d["form"].replace("?", "") for r in C for d in r["ds"] if d["status"] == "name"}
    for r in C:
        for p in people(r): names |= {x for x in p["name"]}
    U = [k for k, t in A.items() if not t["e"] and set(t["forms"]) & names and len(k) > 3]; p = m.predict_proba(matrix(A, U, V)).max(1)
    out["names_forced_into_a_class"] = {"n": len(U), "share_scored_over": {str(t): float((p > t).mean()) for t in (.5, .7, .9)}, "called": collections.Counter(m.classes_[i] for i in m.predict_proba(matrix(A, U, V)).argmax(1))}
    U3 = [k for k in U if A[k]["n"] >= 3]; q = m.predict_proba(matrix(A, U3, V)).max(1) if U3 else np.zeros(0); out["names_forced_into_a_class"]["seen_3_times_or_more"] = {"n": len(U3), "over_0.7": float((q > .7).mean()) if len(U3) else None}
    # sex
    par, dec = N.data(); X = [k[0] for k in par]; Y = np.array([k[1] == "mother" for k in par], int); fam = N.family(X)
    cvp = N.cross_val_predict(N.model(), X, Y, groups=fam, cv=N.GroupKFold(10), method="predict_proba")[:, 1]; M = N.model().fit(X, Y); conf = np.abs(cvp - .5); ok = (cvp > .5) == Y
    out["sex_accuracy_by_score"] = {f"{lo}-{hi}": [float(ok[(conf + .5 >= lo) & (conf + .5 < hi)].mean()), int(((conf + .5 >= lo) & (conf + .5 < hi)).sum())] for lo, hi in ((.5, .6), (.6, .7), (.7, 1.01))}
    rows = []
    for r in C:
        if r["kind"] and "funerary" not in r["kind"]: continue
        for q in people(r):
            n = N.nm(q)
            if q["role"] == "deceased" and not q["sex"] and len(n) >= 3:
                s = float(M.predict_proba([n])[0, 1]); c = abs(s - .5) + .5; band = next(v for k, v in out["sex_accuracy_by_score"].items() if float(k.split("-")[0]) <= c < float(k.split("-")[1]))
                rows.append({"id": r["id"], "name": n, "predicted": "female" if s > .5 else "male", "score": round(c, 2), "accuracy_of_this_band_on_parents": round(band[0], 2), "name_already_a_parent": n in X})
    with open(DATA / "predicted_sex.csv", "w", newline="") as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    out["sex_predicted_for"] = [len(rows), sum(r["score"] >= .7 for r in rows)]; save("extras", out); print(json.dumps(out, default=float, indent=0))
if __name__ == "__main__": main()
