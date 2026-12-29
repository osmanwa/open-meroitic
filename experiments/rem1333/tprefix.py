"""Board task 12: is any verb attested both with and without initial t-?

    .venv/bin/python experiments/rem1333/tprefix.py dev       # development: pairs, controls, power (dev texts only)
    .venv/bin/python experiments/rem1333/tprefix.py heldout   # the single sealed test (prereg/2026-12-29_rem1333.md)

A pair is (X, sX): two clean word types on the same side of the split, where sX is X with one more sign s in front,
X has at least two signs, and X is verb-like. Verb-like is decided from the form of X alone:
  the lexicon calls it a verb, or it is a filiation predicate (born, begotten) or the bare stem of one,
  or src/linguistics/verbs.py parses it as a blessing verb.
Null: the first signs are shuffled among types with the same number of signs. The rest of each type stays where it is.
"""
import sys, json, re, collections, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent.parent))
import numpy as np
from src.base import G, SEED
from src.preprocessing.corpus import core
from src.linguistics import verbs

OUT = pathlib.Path(__file__).resolve().parent
END = ("lebkwi", "lowi", "liwi", "low", "lwi", "leb", "lo", "li", "l")
SIGN = re.compile(r"ne|se|te|to|[a-z]")
NSHUF = 10000

def signs(w): return SIGN.findall(w)
_v = {}
def verblike(x):
    if x not in _v:
        d = G.analyse(x, False)
        _v[x] = bool(d["kind"] == "verb" or (d["kind"] == "formula" and d["role"] in ("born", "begotten") and "read_as" not in d)
                     or verbs.parse(x) or any(G.FORMULA.get(x + e) in ("born", "begotten") for e in END))
    return _v[x]
def stem(x):
    for e in END:
        if x.endswith(e) and len(x) - len(e) >= 2: return x[:-len(e)]
    return x
def types(texts):
    return sorted({w for r in texts for w in r["words"] if re.fullmatch(r"[a-z]+", w)})

def table(T):
    """For each type with >= 3 signs: its first sign, and the stem of the rest if the rest is an attested verb-like type, else None."""
    S = set(T); rows = []
    for w in T:
        g = signs(w)
        if len(g) < 3: continue
        x = "".join(g[1:]); rows.append((w, g[0], len(g), stem(x) if x in S and verblike(x) else None))
    return rows
def tests(T, ss, rng, n=NSHUF):
    """One set of shuffles serves every sign in ss."""
    rows = table(T); first = np.array([r[1] for r in rows]); L = np.array([r[2] for r in rows])
    hr = np.array([i for i, r in enumerate(rows) if r[3] is not None], int); ids = {h: k for k, h in enumerate(sorted({rows[i][3] for i in hr}))}
    sid = np.array([ids[rows[i][3]] for i in hr], int); base = np.argsort(L, kind="stable")
    cnt = lambda f, s: int(np.unique(sid[f[hr] == s]).size) if len(hr) else 0
    obs = {s: cnt(first, s) for s in ss}; ge = dict.fromkeys(ss, 0); tot = dict.fromkeys(ss, 0); f2 = first.copy()
    for _ in range(n):
        f2[base] = first[np.lexsort((rng.random(len(L)), L))]
        for s in ss: c = cnt(f2, s); ge[s] += c >= obs[s]; tot[s] += c
    return {s: {"sign": s, "pairs": sorted((w[len(s):], w) for w, f, _, h in rows if f == s and h is not None), "stems": obs[s], "null_mean": tot[s] / n, "p": (1 + ge[s]) / (n + 1),
                "types_with_sign": int((first == s).sum()), "types_tested": len(rows), "verblike_rests": int(len(hr))} for s in ss}
def test(T, s, rng, n=NSHUF): return tests(T, [s], rng, n)[s]

def holm(ps):
    o = sorted(range(len(ps)), key=lambda i: ps[i]); out = [0] * len(ps); m = 0
    for k, i in enumerate(o): m = max(m, min(1, ps[i] * (len(ps) - k))); out[i] = m
    return out

def main(side):
    split = json.load(open("data/splits.json")); C = core(); rng = np.random.default_rng(SEED)
    X = [r for r in C if r["id"] in set(split[side])]; T = types(X); o = {"side": side, "texts": len(X), "types": len(T)}
    if side == "heldout":
        r = tests(T, ["t", "te", "p", "y", "e"], rng); o["t"], o["te"] = r["t"], r["te"]; o["controls"] = {s: r[s] for s in ("p", "y", "e")}
        h = holm([o["t"]["p"], o["te"]["p"]]); o["t"]["p_holm"], o["te"]["p_holm"] = h
        dev = json.load(open(OUT / "dev.json")); seen = {stem(a) for k in ("t", "te") for a, b in dev[k]["pairs"]}
        for k in ("t", "te"): o[k]["stems_not_paired_in_dev"] = sorted({stem(a) for a, b in o[k]["pairs"]} - seen)
        (OUT / "heldout.json").write_text(json.dumps(o, indent=1)); print(json.dumps(o, indent=1)); return
    # development
    r = tests(T, ["t", "te", "p", "y"], rng); o["t"], o["te"] = r["t"], r["te"]; o["controls"] = {s: r[s] for s in ("p", "y")}
    allsigns = sorted({signs(w)[0] for w in T}); o["every_first_sign"] = {s: {k: v[k] for k in ("stems", "null_mean", "p", "pairs")} for s, v in tests(T, allsigns, rng, 2000).items()}
    # power at held-out size: random sets of dev texts as large as the held-out side
    nh = len(split["heldout"]); pw = {s: [] for s in ("t", "te", "p", "y")}; cn = {s: [] for s in pw}
    for _ in range(200):
        sub = [X[i] for i in rng.choice(len(X), nh, replace=False)]; Ts = types(sub)
        R = tests(Ts, list(pw), rng, 500)
        for s in pw: pw[s].append(R[s]["p"] < .05); cn[s].append(R[s]["stems"])
    o["power_at_heldout_size"] = {s: {"detected_share": float(np.mean(pw[s])), "stems_mean": float(np.mean(cn[s])), "stems_quantiles_5_50_95": [float(q) for q in np.quantile(cn[s], [.05, .5, .95])], "share_zero": float(np.mean(np.array(cn[s]) == 0))} for s in pw}
    # planted control: shuffle the first signs (no prefix left), then plant K pairs t+X on verb-like X, at held-out size
    pl = {}
    for K in (1, 2, 3, 4):
        det = []
        for _ in range(100):
            sub = [X[i] for i in rng.choice(len(X), nh, replace=False)]; Ts = types(sub); sh = []
            byl = collections.defaultdict(list)
            for w in Ts: byl[len(signs(w))].append(w)
            for l, ws in byl.items():
                f = [signs(w)[0] for w in ws]; rr = ["".join(signs(w)[1:]) for w in ws]
                for a, b in zip(rng.permutation(f), rr): sh.append(a + b)
            vl = [w for w in Ts if len(signs(w)) >= 2 and verblike(w)]
            if len(vl) < K: continue
            add = ["t" + vl[i] for i in rng.choice(len(vl), K, replace=False)]
            det.append(test(sorted(set(sh) | set(vl) | set(add)), "t", rng, 500)["p"] < .05)
        pl[K] = float(np.mean(det))
    o["planted_detected_share_by_pairs"] = pl
    (OUT / "dev.json").write_text(json.dumps(o, indent=1)); print(json.dumps({k: v for k, v in o.items() if k != "every_first_sign"}, indent=1))
    for s, v in o["every_first_sign"].items(): print(s, v["stems"], round(v["null_mean"], 2), round(v["p"], 4), v["pairs"][:8])

if __name__ == "__main__": main(sys.argv[1])
