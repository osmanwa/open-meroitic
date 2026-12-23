"""The predictions of research/PREREGISTRATION_ROUND3.md, tested on texts typed from the Meroitic Newsletter. -> reports/round3.json
Written before any typed text was opened. `--check` runs the same code on the old corpus, where the answers are known.
The typed texts are copyrighted and stay in vendor/ (local only)."""
import sys
import src.preprocessing.corpus as C0
import src.inference.names_gender as NG, src.inference.benediction as BN
from src.preprocessing.corpus import *
import numpy as np
from scipy.stats import fisher_exact
rng = np.random.default_rng(SEED); LATIN = re.compile(r"[^a-z?./ \[\]0-9]")
def typed():
    R = []
    for f in sorted((ROOT / "vendor/mnl_typed").glob("reader*.jsonl")):
        for r in jl(f):
            t = re.sub(r"\s+", " ", LATIN.sub(" ", r["text"].lower().replace(":", " "))).strip()
            R.append({"id": r["id"].strip(), "rem": r["id"].strip(), "site": r.get("site", "") or "", "object": r.get("object", ""), "kind": r.get("kind", "unknown") or "unknown", "quality": "edition", "text": t, "readings": [{"source": r.get("source", "")}], "reader": f.stem, "notes": r.get("notes", "")})
    return R
def grams(ws): s = "".join(ws).replace(".", ""); return {s[i:i+4] for i in range(len(s) - 3)}
def fresh(strict=True):
    """Typed texts that are not copies of a text already used, nor of each other.
    strict=True is the rule as committed before the data. It divides by the shorter text, so a fragment that is only formula matches every epitaph;
    strict=False (written afterwards) divides by the longer one."""
    key = lambda s: "".join(re.findall(r"\d+[a-z]?", s.lower().replace("_", " "))[:1]).lstrip("0") if "rem" in s.lower() else ""
    old = C0.core(); nums = {key(r["id"]) for r in old} - {""}; G4 = [(r["id"], grams(r["words"])) for r in old]; out, drop = [], []
    for r in sorted(typed(), key=lambda r: -len(r["text"])):
        g = grams(words(r["text"])); why = "same REM number" if key(r["id"]) in nums else ""
        if not why and len(g) >= 8:
            for i, h in G4:
                if len(g & h) / max(1, (min if strict else max)(len(g), len(h))) > (.75 if strict else .6) and len(h) >= 8: why = f"copy of {i}"; break
        if why: drop.append([r["id"], why]); continue
        G4.append((r["id"], g)); nums.add(key(r["id"])) if key(r["id"]) else 0; out.append(r)
    return out, drop
def prepare(R):
    out = []
    for r in R: ws = words(r["text"]); out.append({**r, "words": ws, "ds": [G.analyse(w, False) for w in ws]})
    return out
def one(t): return float(fisher_exact(t, alternative="greater")[1])
def run(T, exclude_old=True):
    old_par, _ = NG.data(); old = {k[0] for k in old_par}; NG.core = BN.core = lambda: T; new, _ = NG.data(); o = {"texts": len(T)}
    items = [(n, l == "mother") for n, l in new]; both = {n for n, l in items if (n, not l) in items}; items = [x for x in items if x[0] not in both and not (exclude_old and min((lev(x[0], q) for q in old), default=9) <= 1)]
    fam = NG.family([n for n, _ in items]) if items else []; rep = {}
    for (n, l), f in zip(items, fam): rep.setdefault((f, l), n)
    F, M = [n for (f, l), n in rep.items() if l], [n for (f, l), n in rep.items() if not l]; o["mothers"], o["fathers"] = F, M; o["enough_names"] = len(F) >= 15 and len(M) >= 15
    c = lambda L, e: sum(n.endswith(e) for n in L)
    o["P1"] = {"table": [[c(F, "ye"), len(F) - c(F, "ye")], [c(M, "ye"), len(M) - c(M, "ye")]]}; o["P2"] = {"table": [[c(M, "r"), len(M) - c(M, "r")], [c(F, "r"), len(F) - c(F, "r")]]}
    if F and M:
        amb = {n for n, _ in old_par if (n, "mother") in old_par and (n, "father") in old_par}; X = [k[0] for k in old_par if k[0] not in amb]; y = np.array([k[1] == "mother" for k in old_par if k[0] not in amb], int)
        s = NG.model().fit(X, y).predict_proba(F + M)[:, 1]; z = np.array([1] * len(F) + [0] * len(M)); a = NG.auc(z, s); nul = [NG.auc(rng.permutation(z), s) for _ in range(5000)]; o["P3"] = {"auc": a, "p": float((1 + sum(v >= a for v in nul)) / 5001)}
    I = BN.instances(); K = set()
    for x in I:
        m = re.fullmatch(r"(.*?)(kete|kte|ke|k|te|to)(se)?", x["verb"])
        if m and m[1] and m[1][-1] in "hxrl" and m[2] in ("kte", "kete", "te"): K.add((x["id"], m[1][-1] in "hx", m[2].startswith("k")))
    n = collections.Counter((a, b) for _, a, b in K); o["P4"] = {"table": [[n[True, False], n[True, True]], [n[False, False], n[False, True]]]}
    bx = lambda x: bool(re.search(r"b[xkh]|heb|(?<=[rhkxto])b$", x["verb"])); a = {x["id"]: x["n"] >= 2 for x in I}; b = {i: any(bx(x) for x in I if x["id"] == i) for i in a}
    t = collections.Counter((a[i], b[i]) for i in a); o["P5"] = {"table": [[t[1, 1], t[1, 0]], [t[0, 1], t[0, 0]]], "exceptions": [i for i in a if a[i] != b[i]]}
    for k in ("P1", "P2", "P4", "P5"): o[k]["p"] = one(o[k]["table"])
    for k in ("P1", "P2", "P3", "P4", "P5"):
        if k in o: o[k]["result"] = "untested" if k in ("P1", "P2", "P3") and not o["enough_names"] else "confirmed" if o[k]["p"] < .05 else "not confirmed"
    return o
if __name__ == "__main__":
    if "--check" in sys.argv: o = run(C0.core(), exclude_old=False)
    else:
        N, drop = fresh(); core0 = NG.core; o = run(prepare(N))
        def OLD(T): NG.core = core0; return run(T)
        o["dropped"] = drop
        N2, d2 = fresh(False); o["after_the_fact_less_strict_duplicate_rule"] = {**OLD(prepare(N2)), "dropped": d2}; save("round3", o)
    print(json.dumps({k: v for k, v in o.items() if k not in ("dropped",)}, ensure_ascii=False))
