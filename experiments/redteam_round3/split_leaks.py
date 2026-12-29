"""Task 17: leaks across the frozen split. Plan: prereg/2026-12-29_redteam_round3_3.md. data/splits.json is read, never written."""
import warnings; warnings.filterwarnings("ignore")
from rtlib import *
import hashlib
from src.preprocessing.corpus import people
from scipy.stats import binomtest
sys.path.insert(0, str(ROOT / "scripts")); import make_split as MS
out = {}; split = json.load(open(ROOT / "data/splits.json")); DEV, HO = set(split["dev"]), set(split["heldout"])
C = core(); by = {r["id"]: r for r in C}
out["links_one_side"] = all((a in DEV) == (b in DEV) for a, b, *_ in split["links"])
# people per text
P_mine = {r["id"]: [n for n, _ in parents(r["words"])] for r in C}
P_repo, D_repo, PL = {}, {}, {}
for r in C:
    pp = people(r); f = lambda role: [n for n in (clean("".join(p["name"])) for p in pp if p["role"] in role) if len(n) >= 3]
    P_repo[r["id"]] = f(("mother", "father")); D_repo[r["id"]] = f(("deceased",))
    PL[r["id"]] = [(clean("".join(p["name"])), p["role"]) for p in pp if p["role"] in ("mother", "father") and len(clean("".join(p["name"]))) >= 3]

def fam_map(names):
    names = sorted(set(names)); f = families(names); return dict(zip(names, f))

def linked(names_by_text, dev, ho, fm=None):
    fm = fm or fam_map([n for v in names_by_text.values() for n in v])
    devfam = collections.defaultdict(set)
    for i in dev:
        for n in names_by_text.get(i, []): devfam[fm[n]].add(i)
    hits = {}
    for i in ho:
        l = sorted({d for n in names_by_text.get(i, []) if fm[n] in devfam for d in devfam[fm[n]]})
        if l: hits[i] = l
    denom = sum(bool(names_by_text.get(i)) for i in ho)
    return hits, denom, fm

# planted control
rnd = random.Random(SEED); dev_names = sorted({n for i in DEV for n in P_repo[i] if len(n) >= 5}); pick = rnd.sample(dev_names, 10)
empty = sorted(i for i in HO if not P_repo[i])[:10]; plant = {k: list(v) for k, v in P_repo.items()}
for i, n in zip(empty, pick):
    j = rnd.randrange(len(n)); plant[i] = [n[:j] + ("z" if n[j] != "z" else "q") + n[j + 1:]]
h, _, _ = linked(plant, DEV, HO); out["planted_control"] = {"planted": 10, "found": sum(i in h for i in empty)}

FM = {}
for key, src in (("M1_mine", P_mine), ("M1_repo", P_repo), ("M2_any_role", {i: P_repo[i] + D_repo[i] for i in by})):
    h, d, fm = linked(src, DEV, HO); FM[key] = fm
    out[key] = {"heldout_texts_linked": len(h), "heldout_texts_with_a_name": d, "share": len(h) / max(1, d), "of_all_heldout": len(h) / len(HO), "pairs": {k: v[:6] for k, v in sorted(h.items())}}
# exact same name
ex = {i: sorted({d for d in DEV if set(P_repo[i] + D_repo[i]) & set(P_repo[d] + D_repo[d])}) for i in HO}; ex = {k: v for k, v in ex.items() if v}
out["M2_exact_same_name"] = {"heldout_texts_linked": len(ex), "pairs": {k: v[:6] for k, v in sorted(ex.items())}}
# M3 both parents shared with one dev text
fm = FM["M1_repo"]; m3 = {}
for i in HO:
    mo = {fm[n] for n, l in PL[i] if l == "mother"}; fa = {fm[n] for n, l in PL[i] if l == "father"}
    for d in DEV:
        if mo & {fm[n] for n, l in PL[d] if l == "mother"} and fa & {fm[n] for n, l in PL[d] if l == "father"}: m3.setdefault(i, []).append(d)
out["M3_same_mother_and_father"] = {"heldout_texts": len(m3), "pairs": m3}
for i, ds in list(m3.items())[:12]: out.setdefault("M3_detail", {})[i] = {"heldout_parents": PL[i], "dev": {d: PL[d] for d in ds}}

# null: fresh splits of the same families in the same strata
R = MS.reliable(); F, _ = MS.families(R); rid = {r["id"]: r for r in R}; n_site = collections.Counter(site(r) for r in R)
place = lambda r: site(r) if n_site[site(r)] >= MS.SMALL_SITE and site(r) != "unknown" else "other"
stratum = lambda fid: f"{MS.genre(rid[fid])} | {place(rid[fid])}"
def resplit(salt, fams=None, pool=None):
    fams = fams if fams is not None else F
    key = lambda fid: hashlib.sha256(f"{MS.SEED}:{salt}:{fid}".encode()).hexdigest()
    order = sorted(fams, key=lambda fid: (stratum(fid), key(fid))); sd, owed = {}, 0.0
    for fid in order:
        n = len(fams[fid]); owed += .25 * n
        if owed >= n / 2: sd[fid] = 1; owed -= n
        else: sd[fid] = 0
    return {i for fid in fams for i in fams[fid] if sd[fid] == 0}, {i for fid in fams for i in fams[fid] if sd[fid] == 1}
null = {"M1_repo": [], "M2_any_role": [], "M3": []}
for s in range(1, 201):
    d, h = resplit(s)
    null["M1_repo"].append(len(linked(P_repo, d, h, FM["M1_repo"])[0])); null["M2_any_role"].append(len(linked({i: P_repo[i] + D_repo[i] for i in by}, d, h, FM["M2_any_role"])[0]))
out["null_fresh_splits"] = {k: {"mean": float(np.mean(v)), "min": int(min(v)), "max": int(max(v)), "share_at_least_frozen": float(np.mean([x >= out[k]["heldout_texts_linked"] for x in v]))} for k, v in null.items() if v}

# M4 near copies
g4 = lambda ws: {s[i:i + 4] for s in ["".join(ws).replace(".", "")] for i in range(len(s) - 3)}
fun = lambda r: bool(r["kind"]) and "funerary" in r["kind"]
common = [w for w, _ in collections.Counter(w for r in C if r["id"] in DEV and fun(r) for w in r["words"]).most_common(40)]
def m4(strip):
    G = {r["id"]: g4([w for w in r["words"] if not (strip and w in common)]) for r in C if (fun(r) or not strip)}
    res = []
    for i in HO:
        if i not in G or len(G[i]) < 8: continue
        best_s = best_l = (0, None)
        for d in DEV:
            if d not in G or len(G[d]) < 8: continue
            k = len(G[i] & G[d]); a, b = k / min(len(G[i]), len(G[d])), k / max(len(G[i]), len(G[d]))
            if a > best_s[0]: best_s = (a, d)
            if b > best_l[0]: best_l = (b, d)
        res.append((i, best_s, best_l))
    return {"heldout_texts_compared": len(res), "over_0.75_of_shorter": sorted([(i, s[1], round(s[0], 2)) for i, s, l in res if s[0] > .75], key=lambda t: -t[2]),
            "over_0.6_of_longer": sorted([(i, l[1], round(l[0], 2)) for i, s, l in res if l[0] > .6], key=lambda t: -t[2]),
            "median_best_share_of_shorter": float(np.median([s[0] for _, s, _ in res])), "median_best_share_of_longer": float(np.median([l[0] for _, s, l in res]))}
out["M4_all_text"] = m4(False); out["M4_funerary_formulas_removed"] = m4(True); out["M4_common_words_removed"] = common

# M5 shared formulas
dev_types = collections.defaultdict(set)
for r in C:
    if r["id"] in DEV:
        dev_types["all"].update(r["words"])
m5 = {}
for g in ("funerary", "document", "royal or temple", "graffito"):
    rs = [r for r in C if r["id"] in HO and r["kind"] and g in r["kind"]]; tok = [w for r in rs for w in r["words"]]
    cov = [np.mean([w in dev_types["all"] for w in r["words"]]) for r in rs if r["words"]]
    m5[g] = {"texts": len(rs), "tokens": len(tok), "token_share_seen_in_dev": float(np.mean([w in dev_types["all"] for w in tok])) if tok else None, "texts_over_80pct": int(sum(c > .8 for c in cov))}
out["M5"] = m5

# M6 same object / consecutive REM at the same site with shared parent family
norm = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())
ob = collections.defaultdict(list)
for r in C:
    if len(norm(r["object"])) >= 12: ob[norm(r["object"]) + "|" + norm(r["site"])].append(r["id"])
same_obj = {i: [d for d in v if d in DEV] for v in ob.values() for i in v if i in HO and any(d in DEV for d in v)}
out["M6_same_object_text_and_site"] = {"heldout_texts": len(same_obj), "examples": dict(list(sorted(same_obj.items()))[:15])}
num = lambda i: int(re.match(r"REM_(\d{4})", i).group(1)) if re.match(r"REM_(\d{4})", i) else None
fm = FM["M1_repo"]; cons = {}
for i in HO:
    if num(i) is None: continue
    for d in DEV:
        if num(d) is not None and abs(num(d) - num(i)) == 1 and site(by[i]) == site(by[d]) and {fm[n] for n in P_repo[i]} & {fm[n] for n in P_repo[d]}: cons.setdefault(i, []).append(d)
out["M6_consecutive_rem_same_site_shared_parent"] = cons

# M7 does the link matter? dev only
devF = {fid: ids for fid, ids in F.items() if ids[0] in DEV}; LR = lr_model
rows7 = []
for s in range(1, 21):
    d, h = resplit(f"dev{s}", devF)
    tr = collections.defaultdict(set); te = collections.defaultdict(set)
    for i in d:
        for n, l in PL[i]: tr[n].add(l)
    for i in h:
        for n, l in PL[i]: te[n].add(l)
    Xtr = [n for n, v in tr.items() if len(v) == 1]; ytr = [int(tr[n] == {"mother"}) for n in Xtr]
    Xte = [n for n, v in te.items() if len(v) == 1 and n not in tr or (len(v) == 1 and n in tr)]; yte = np.array([int(te[n] == {"mother"}) for n in Xte])
    m = LR().fit(Xtr, ytr); sc = m.predict_proba(Xte)[:, 1]
    lk = np.array([any(abs(len(n) - len(q)) <= max(1, .25 * min(len(n), len(q))) and near(n, q) for q in tr) for n in Xte])
    row = {"n_test": len(Xte), "n_linked": int(lk.sum()), "auc_all": auc(yte, sc)}
    for nm_, mask in (("linked", lk), ("unlinked", ~lk)):
        row["auc_" + nm_] = auc(yte[mask], sc[mask]) if 0 < yte[mask].sum() < mask.sum() else None
    rows7.append(row)
ok = [r for r in rows7 if r["auc_linked"] is not None and r["auc_unlinked"] is not None]; diff = [r["auc_linked"] - r["auc_unlinked"] for r in ok]
out["M7"] = {"splits": len(rows7), "usable": len(ok), "mean_n_test": float(np.mean([r["n_test"] for r in rows7])), "mean_share_linked": float(np.mean([r["n_linked"] / r["n_test"] for r in rows7])),
             "mean_auc_all": float(np.mean([r["auc_all"] for r in rows7])), "mean_auc_linked": float(np.mean([r["auc_linked"] for r in ok])), "mean_auc_unlinked": float(np.mean([r["auc_unlinked"] for r in ok])),
             "mean_difference": float(np.mean(diff)), "linked_higher_in": int(sum(x > 0 for x in diff)), "p_sign_two_sided": float(binomtest(int(sum(x > 0 for x in diff)), len(diff), .5).pvalue)}
out["sizes"] = {"dev": len(DEV), "heldout": len(HO), "heldout_funerary": sum(fun(by[i]) for i in HO)}
(HERE / "split_leaks_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
print(json.dumps(out, ensure_ascii=False, default=float)[:15000])
