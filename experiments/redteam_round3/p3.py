"""Task 15: red team of P3. Plan: prereg/2026-12-29_redteam_round3_1.md. Run: .venv/bin/python experiments/redteam_round3/p3.py"""
from rtlib import *
from itertools import product
rng = np.random.default_rng(SEED); NP = 20000
out = {}
OLD = core()
old_items = collections.defaultdict(set)
for r in OLD:
    if r["kind"] and "funerary" not in r["kind"]: continue
    for n, l in parents(r["words"]): old_items[n].add(l)
amb = {n for n, s in old_items.items() if len(s) == 2}
X = sorted(n for n in old_items if n not in amb); y = np.array([old_items[n] == {"mother"} for n in X], int)
old_all = set(old_items)
out["old"] = {"names": len(X), "mothers": int(y.sum()), "fathers": int((1 - y).sum()), "both_labels": len(amb)}

# control 1: agreement with the original extraction (count only)
import src.inference.names_gender as NG
opar, odec = NG.data(); onames = {k[0] for k in opar}
out["control_extraction"] = {"original_names": len(onames), "found_by_my_rule": len(onames & old_all), "share": len(onames & old_all) / len(onames), "mine_not_in_original": len(old_all - onames)}
# control 2: CV on old corpus by name family
from sklearn.model_selection import GroupKFold, cross_val_predict
fam = families(X)
cvp = cross_val_predict(lr_model(), X, y, groups=fam, cv=GroupKFold(10), method="predict_proba")[:, 1]
out["control_cv_auc_old"] = auc(y, cvp)

# old deceased names (repository's people(), used only to make the exclusion stricter)
from src.preprocessing.corpus import people
old_dec = set()
for r in OLD:
    for p in people(r):
        if p["role"] == "deceased":
            n = clean("".join(p["name"]))
            if len(n) >= 3: old_dec.add(n)
out["old_deceased_names"] = len(old_dec)

T = typed(); rep = json.load(open(ROOT / "reports/round3.json"))
def kept(dropped):
    d = collections.Counter(i for i, _ in dropped); K = []
    for r in T:
        if d[r["id"]] > 0: d[r["id"]] -= 1; continue
        K.append(r)
    return K
SETS = {"registered": kept(rep["dropped"]), "repaired": kept(rep["after_the_fact_less_strict_duplicate_rule"]["dropped"])}
out["set_sizes"] = {k: len(v) for k, v in SETS.items()}
LR = lr_model().fit(X, y); nb = NB().fit(X, y)

def shared_run(a, olds, k):
    g = {a[i:i + k] for i in range(len(a) - k + 1)}
    return any(x in o for x in g for o in olds)

def new_items(S, rule):
    it = collections.defaultdict(list)
    for r in S:
        for n, l in parents(words(r["text"])): it[n].append((l, r))
    both = {n for n, v in it.items() if len({l for l, _ in v}) == 2}
    rows = []
    for n, v in it.items():
        if n in both: continue
        if rule == "reg" and min((lev(n, q) for q in old_all), default=9) <= 1: continue
        if rule in ("S1", "S2", "S3") and any(abs(len(n) - len(q)) <= max(1, .25 * min(len(n), len(q))) and near(n, q) for q in old_all | old_dec): continue
        if rule == "S2" and shared_run(n, old_all, 5): continue
        if rule == "S3" and shared_run(n, old_all, 4): continue
        rows.append({"name": n, "y": int(v[0][0] == "mother"), "site": site(v[0][1]) if v[0][1]["site"] else "unknown", "reader": v[0][1]["reader"], "text": v[0][1]["id"], "source": v[0][1]["source"]})
    rows.sort(key=lambda d: d["name"])
    f = families([d["name"] for d in rows]); seen = set(); one = []
    for d, g in zip(rows, f):
        if (g, d["y"]) in seen: continue
        seen.add((g, d["y"])); one.append(d)
    return one, len(both)

def perm_p(z, s, groups=None):
    z = np.asarray(z); a = auc(z, s); c = 0
    for _ in range(NP):
        if groups is None: zz = rng.permutation(z)
        else:
            zz = z.copy()
            for g in set(groups):
                ix = [i for i, h in enumerate(groups) if h == g]; zz[ix] = rng.permutation(z[ix])
        if zz.sum() in (0, len(zz)): continue
        c += auc(zz, s) >= a - 1e-12
    return (1 + c) / (NP + 1)

def test(rows, scorer="lr", groups=None):
    if not rows: return {"n_mothers": 0, "n_fathers": 0}
    z = np.array([d["y"] for d in rows]); names = [d["name"] for d in rows]
    o = {"n_mothers": int(z.sum()), "n_fathers": int((1 - z).sum())}
    if z.sum() == 0 or z.sum() == len(z): return o
    s = LR.predict_proba(names)[:, 1] if scorer == "lr" else nb.score(names)
    o["auc"] = auc(z, s); o["p"] = perm_p(z, s, None if groups is None else [d[groups] for d in rows])
    o["testable"] = bool(min(o["n_mothers"], o["n_fathers"]) >= 10)
    return o

reg, nboth = new_items(SETS["registered"], "reg")
out["new_names_registered"] = [[d["name"], "mother" if d["y"] else "father", d["site"], d["reader"], d["text"]] for d in reg]
out["new_both_labels"] = nboth
om, of = set(rep["mothers"]), set(rep["fathers"])
out["overlap_with_original_lists"] = {"my_mothers": sum(d["y"] for d in reg), "my_fathers": sum(1 - d["y"] for d in reg), "orig_mothers": len(om), "orig_fathers": len(of),
    "same_mothers": len(om & {d["name"] for d in reg if d["y"]}), "same_fathers": len(of & {d["name"] for d in reg if not d["y"]}),
    "orig_only": sorted((om | of) - {d["name"] for d in reg}), "mine_only": sorted({d["name"] for d in reg} - (om | of))}
out["A1_R1"] = test(reg); out["A1_R2"] = test(reg, "nb")
# original lists scored with my rebuilt model (the registered names, my fit)
zo = np.array([1] * len(rep["mothers"]) + [0] * len(rep["fathers"])); so = LR.predict_proba(rep["mothers"] + rep["fathers"])[:, 1]
out["A1_original_lists_my_model"] = {"auc": auc(zo, so), "p": perm_p(zo, so)}
for k in ("S1", "S2", "S3"):
    rows, _ = new_items(SETS["registered"], k); out["A%d_%s" % ({"S1": 2, "S2": 3, "S3": 4}[k], k)] = {**test(rows), "names": [[d["name"], d["y"]] for d in rows]}
out["A5_site"] = test(reg, groups="site"); out["A6_reader"] = test(reg, groups="reader")
out["site_table"] = {s: [sum(d["y"] for d in reg if d["site"] == s), sum(1 - d["y"] for d in reg if d["site"] == s)] for s in sorted({d["site"] for d in reg})}
out["reader_table"] = {s: [sum(d["y"] for d in reg if d["reader"] == s), sum(1 - d["y"] for d in reg if d["reader"] == s)] for s in sorted({d["reader"] for d in reg})}
# A7 same text
sc = {d["name"]: float(v) for d, v in zip(reg, LR.predict_proba([d["name"] for d in reg])[:, 1])}
bt = collections.defaultdict(lambda: {0: [], 1: []})
for d in reg: bt[d["text"]][d["y"]].append(sc[d["name"]])
pairs = [(np.mean(v[1]), np.mean(v[0])) for v in bt.values() if v[0] and v[1]]
diffs = np.array([a - b for a, b in pairs]); obs = diffs.sum(); k = len(diffs)
if k:
    if k <= 16: null = [sum(s * d for s, d in zip(sg, diffs)) for sg in product((1, -1), repeat=k)]
    else: null = [(rng.choice((1, -1), k) * diffs).sum() for _ in range(NP)]
    out["A7_same_text"] = {"texts_with_both": k, "mother_higher": int((diffs > 0).sum()), "mean_difference": float(diffs.mean()), "p": float(np.mean([v >= obs - 1e-12 for v in null]))}
else: out["A7_same_text"] = {"texts_with_both": 0}
out["A8_short_names"] = test([d for d in reg if len(d["name"]) <= 12])
rp1, _ = new_items(SETS["repaired"], "S1"); out["A9_repaired_S1"] = test(rp1)
rpr, _ = new_items(SETS["repaired"], "reg"); out["A9_repaired_site"] = test(rpr, groups="site"); out["repaired_reg_rule"] = test(rpr)
# descriptive
z = np.array([d["y"] for d in reg]); nm = [d["name"] for d in reg]
out["descriptive"] = {"auc_length_alone_longer_is_mother": auc(z, [len(n) for n in nm]), "auc_ends_in_ye_alone": auc(z, [n.endswith("ye") for n in nm]),
                      "mean_length_mothers": float(np.mean([len(n) for n, l in zip(nm, z) if l])), "mean_length_fathers": float(np.mean([len(n) for n, l in zip(nm, z) if not l]))}
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
cv = CountVectorizer(analyzer="char", ngram_range=(1, 3), preprocessor=lambda s: "^" + s + "$", binary=True, lowercase=False).fit(X)
keep = [i for g, i in cv.vocabulary_.items() if g not in ("ye$", "e$", "$", "y", "e", "ye")]
m2 = LogisticRegression(C=.3, class_weight="balanced", max_iter=2000).fit(cv.transform(X)[:, keep], y)
out["descriptive"]["auc_without_ye_end_features"] = auc(z, m2.predict_proba(cv.transform(nm)[:, keep])[:, 1])
out["descriptive"]["auc_names_not_ending_ye"] = auc(z[[not n.endswith("ye") for n in nm]], np.array([sc[n] for n in nm])[[not n.endswith("ye") for n in nm]])
out["scores"] = sorted([[d["name"], d["y"], round(sc[d["name"]], 3)] for d in reg], key=lambda t: -t[2])
rs = random.Random(SEED).sample(sorted(d["name"] for d in reg), min(8, len(reg)))
out["spot_check_sample"] = [[n, next(d["text"] for d in reg if d["name"] == n), next(d["source"] for d in reg if d["name"] == n)] for n in rs]
out["tests_run"] = 11
(HERE / "p3_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
print(json.dumps({k: v for k, v in out.items()}, ensure_ascii=False, default=float))
