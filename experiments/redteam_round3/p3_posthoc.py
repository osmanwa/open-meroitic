"""Task 15, after the fact (not in the sealed plan): the same attacks on the ORIGINAL extraction, because my own extraction missed its 80% control.
Calls the original code read-only; writes nothing to reports/."""
import warnings; warnings.filterwarnings("ignore")
from rtlib import *
import src.validation.round3 as R3, src.inference.names_gender as NG, src.preprocessing.corpus as C0
rng = np.random.default_rng(SEED); NP = 20000; out = {}
old_par, _ = NG.data(); old = {k[0] for k in old_par}
amb = {n for n, _ in old_par if (n, "mother") in old_par and (n, "father") in old_par}
X = [k[0] for k in old_par if k[0] not in amb]; y = np.array([k[1] == "mother" for k in old_par if k[0] not in amb], int)
M = NG.model().fit(X, y)
from src.preprocessing.corpus import people
old_dec = {clean("".join(p["name"])) for r in C0.core() for p in people(r) if p["role"] == "deceased"}; old_dec = {n for n in old_dec if len(n) >= 3}
core0 = NG.core
def perm(z, s, groups=None):
    a = auc(z, s); c = 0
    for _ in range(NP):
        zz = z.copy()
        if groups is None: zz = rng.permutation(z)
        else:
            for g in set(groups):
                ix = [i for i, h in enumerate(groups) if h == g]; zz[ix] = rng.permutation(z[ix])
        c += auc(zz, s) >= a - 1e-12
    return a, (1 + c) / (NP + 1)
for label, strict in (("registered", True), ("repaired", False)):
    N, drop = R3.fresh(strict); T = R3.prepare(N); meta = {r["id"]: r for r in T}
    NG.core = lambda: T; new, _ = NG.data(); NG.core = core0
    items = [(n, l == "mother", ids) for (n, l), ids in new.items()]; lab = {(n, l) for n, l, _ in items}
    items = [x for x in items if (x[0], not x[1]) not in lab and min((lev(x[0], q) for q in old), default=9) > 1]
    fam = NG.family([n for n, _, _ in items]); rep = {}
    for (n, l, ids), f in zip(items, fam): rep.setdefault((f, l), (n, l, ids))
    rows = list(rep.values()); names = [n for n, _, _ in rows]; z = np.array([int(l) for _, l, _ in rows]); s = M.predict_proba(names)[:, 1]
    sites = [site(meta[ids[0]]) if meta[ids[0]]["site"] else "unknown" for _, _, ids in rows]
    o = {"n_mothers": int(z.sum()), "n_fathers": int((1 - z).sum())}
    o["auc"], o["p_all"] = perm(z, s); _, o["p_within_site"] = perm(z, s, sites)
    o["site_table"] = {g: [int(sum(z[i] for i, h in enumerate(sites) if h == g)), int(sum(1 - z[i] for i, h in enumerate(sites) if h == g))] for g in sorted(set(sites))}
    def sub(keep, key):
        zz, ss = z[keep], s[keep]; d = {"n_mothers": int(zz.sum()), "n_fathers": int((1 - zz).sum())}
        if 0 < zz.sum() < len(zz): d["auc"], d["p"] = perm(zz, ss)
        o[key] = d
    s1 = np.array([not any(near(n, q) for q in old | old_dec) for n in names]); sub(s1, "S1_family_rule")
    g5 = lambda a, k: any(a[i:i + k] in q for i in range(len(a) - k + 1) for q in old)
    sub(s1 & np.array([not g5(n, 5) for n in names]), "S2_no_shared_run_of_5")
    sub(np.array([len(n) <= 12 for n in names]), "names_up_to_12_letters")
    sub(np.array([len(n) > 12 for n in names]), "names_over_12_letters")
    # same text pairs
    bt = collections.defaultdict(lambda: {0: [], 1: []})
    for (n, l, ids), v in zip(rows, s): bt[ids[0]][int(l)].append(v)
    d = [np.mean(v[1]) - np.mean(v[0]) for v in bt.values() if v[0] and v[1]]
    from scipy.stats import binomtest
    o["same_text"] = {"texts": len(d), "mother_higher": int(sum(x > 0 for x in d)), "p_sign": float(binomtest(int(sum(x > 0 for x in d)), len(d), .5, alternative="greater").pvalue) if d else None}
    o["names"] = [[n, int(l), round(float(v), 3), g] for (n, l, _), v, g in zip(rows, s, sites)]
    out[label] = o
(HERE / "p3_posthoc.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
print(json.dumps(out, ensure_ascii=False, default=float))
