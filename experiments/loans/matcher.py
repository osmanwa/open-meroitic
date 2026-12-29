"""Loan matcher: Meroitic spellings against the Demotic (TLA) and Coptic (Comprehensive Coptic Lexicon) lists.

Everything here is fixed by prereg/2026-12-29_loans.md, which is sealed together with this file and known_loans.csv.

    .venv/bin/python -I experiments/loans/matcher.py selftest          # synthetic strings only
    .venv/bin/python -I experiments/loans/matcher.py count             # size of the candidate sets; no matching
    .venv/bin/python -I experiments/loans/matcher.py control           # known loans hidden in turn, shuffled-list null
    .venv/bin/python -I experiments/loans/matcher.py unknown dev|heldout   # only if the control passed (the script checks)

The donor lists are read from experiments/loans/raw/derived/ (built by build_lists.py). They are downloaded data: parsed, never executed.
"""
import collections, csv, json, math, pathlib, re, sys, unicodedata
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DER = HERE / "raw" / "derived"
SEED = 20261223            # the project seed (src.base.SEED)
B_CONTROL = 10000 if "selftest" not in sys.argv else 500   # shuffles of the list in the control (fewer in the self test)
B_UNKNOWN = 200            # scrambled lists in the run on unknown words (laptop limit)
TOPK = 10

# ---------------------------------------------------------------- symbols
# One shared set of sound symbols. Meroitic letters follow the project's plain spelling (h = ẖ, x = ḫ).
VOWELS = set("aeio")
CLASS = {"p": "LAB", "b": "LAB", "f": "LAB", "m": "M", "n": "N", "l": "LIQ", "r": "LIQ",
         "s": "SIB", "S": "SIB", "t": "DEN", "d": "DEN", "T": "DEN", "D": "DEN",
         "k": "VEL", "q": "VEL", "g": "VEL", "h": "GUT", "x": "GUT", "H": "GUT", "E": "GUT",
         "w": "W", "U": "W", "y": "Y", "I": "Y", "A": "WEAK", "O": "WEAK"}
WEAK = set("AOIy")         # donor sounds that may be dropped at no cost (ꜣ, ꜥ, ꞽ, y)
MER = set("abdehiklmnopqrstwxy")


def mer_seq(word, vowels):
    s = [c for c in word.lower() if c in MER]
    return s if vowels else [c for c in s if c not in VOWELS]


DEM = {"ꜣ": "A", "ꜥ": "O", "ꞽ": "I", "i": "I", "j": "I", "y": "y", "w": "w", "b": "b", "p": "p", "f": "f", "m": "m", "n": "n", "r": "r", "l": "l",
       "h": "E", "ḥ": "H", "ḫ": "x", "ẖ": "h", "s": "s", "z": "s", "š": "S", "q": "q", "k": "k", "g": "g", "t": "t", "ṱ": "t", "ṯ": "T", "d": "d", "ḏ": "D"}
ENDINGS = {"t", "w", "wy", "ṱ", "tt", "y", "ww", "wt", "ty", "wꞽ", "tꞽ"}


def dem_seq(form):
    """Demotic lemma transliteration -> symbols. Bracketed parts are optional and dropped. Endings written after a dot (.t, .w, .wy, .ṱ ...) are dropped,
    except a feminine .t inside a compound (before a hyphen), which was still pronounced there. The vowel sign e is not a consonant and is dropped."""
    s = unicodedata.normalize("NFC", form).replace("Ꞽ", "ꞽ").replace("Ꜣ", "ꜣ").replace("Ꜥ", "ꜥ").lower()
    s = unicodedata.normalize("NFC", s)
    s = re.sub(r"\([^)]*\)", "", s)
    out = []
    parts = s.split("-")
    for k, part in enumerate(parts):
        bits = part.split(".")
        keep = bits[0]
        for b in bits[1:]:
            if b in ENDINGS:
                if b == "t" and k < len(parts) - 1: keep += "t"
            else: keep += b
        out += [DEM[c] for c in keep if c in DEM]
    return out


COP = {"ⲁ": "a", "ⲃ": "b", "ⲅ": "g", "ⲇ": "d", "ⲉ": "e", "ⲍ": "s", "ⲏ": "e", "ⲑ": "t", "ⲓ": "i", "ⲕ": "k", "ⲗ": "l", "ⲙ": "m", "ⲛ": "n", "ⲝ": "ks", "ⲟ": "o", "ⲡ": "p",
       "ⲣ": "r", "ⲥ": "s", "ⲧ": "t", "ⲫ": "p", "ⲭ": "k", "ⲯ": "ps", "ⲱ": "o", "ϣ": "S", "ϥ": "f", "ϧ": "x", "ϩ": "H", "ϫ": "D", "ϭ": "g", "ϯ": "ti", "ⳉ": "x"}


def cop_seq(form):
    """Coptic spelling -> symbols with vowels. ⲟⲩ is one sound (U). ⲩ after ⲁ, ⲉ, ⲏ is w, elsewhere i."""
    s = "".join(c for c in unicodedata.normalize("NFD", form.lower()) if unicodedata.category(c) != "Mn")
    s = re.sub(r"\([^)]*\)", "", s)
    out = []; i = 0
    while i < len(s):
        c = s[i]
        if c == "ⲟ" and i + 1 < len(s) and s[i + 1] == "ⲩ": out.append("U"); i += 2; continue
        if c == "ⲩ": out.append("w" if i and s[i - 1] in "ⲁⲉⲏ" else "i")
        elif c in COP: out += list(COP[c])
        i += 1
    return out


def weight(seq): return sum(1 for c in seq if c not in WEAK)

# ---------------------------------------------------------------- costs
def vowelish(c): return c in VOWELS or c == "U"


def base_sub(a, b):
    """a Meroitic, b donor."""
    if a == b: return 0.0
    if vowelish(a) and vowelish(b): return 0.0 if (a == "o" and b == "U") else 0.25
    if a == "w" and b == "U": return 0.0
    if vowelish(a) or vowelish(b): return 1.0
    return 0.5 if CLASS[a] == CLASS[b] else 1.0


def base_del(b):   # the donor has it, Meroitic does not
    return 0.0 if b in WEAK else 0.25 if vowelish(b) else 1.0


def base_ins(a):   # Meroitic has it, the donor does not
    return 0.25 if (a in VOWELS or a == "y") else 1.0


class Costs:
    """Base costs, lowered for the correspondences seen in the training loans. `seen` counts loans, not occurrences."""
    def __init__(self, seen=None): self.seen = seen or {}

    def _low(self, key, base):
        n = self.seen.get(key, 0)
        if base >= 1.0: return 1.0 if n == 0 else 0.5 if n == 1 else 0.25
        if base == 0.5: return 0.5 if n == 0 else 0.25 if n == 1 else 0.0
        return base

    def sub(self, a, b):
        c = base_sub(a, b)
        return c if (vowelish(a) or vowelish(b)) else self._low((a, b), c)

    def dele(self, b):
        c = base_del(b)
        return self._low(("-", b), c) if c == 1.0 else c

    def ins(self, a):
        c = base_ins(a)
        return self._low((a, "-"), c) if c == 1.0 else c


def align(m, d, C, trace=False):
    """Global alignment cost of Meroitic symbols m with donor symbols d. With trace, also the list of (a, b) steps ('-' for a gap)."""
    n, k = len(m), len(d)
    D = [[0.0] * (k + 1) for _ in range(n + 1)]
    for i in range(1, n + 1): D[i][0] = D[i - 1][0] + C.ins(m[i - 1])
    for j in range(1, k + 1): D[0][j] = D[0][j - 1] + C.dele(d[j - 1])
    for i in range(1, n + 1):
        a = m[i - 1]; ia = C.ins(a); Di = D[i]; Dp = D[i - 1]
        for j in range(1, k + 1):
            b = d[j - 1]
            Di[j] = min(Dp[j - 1] + C.sub(a, b), Di[j - 1] + C.dele(b), Dp[j] + ia)
    if not trace: return D[n][k]
    i, j, steps = n, k, []
    while i or j:
        if i and j and abs(D[i][j] - (D[i - 1][j - 1] + C.sub(m[i - 1], d[j - 1]))) < 1e-9: steps.append((m[i - 1], d[j - 1])); i -= 1; j -= 1
        elif j and abs(D[i][j] - (D[i][j - 1] + C.dele(d[j - 1]))) < 1e-9: steps.append(("-", d[j - 1])); j -= 1
        else: steps.append((m[i - 1], "-")); i -= 1
    return D[n][k], steps[::-1]


def score(m, d, C): return align(m, d, C) / max(len(m), weight(d), 1)


def learn(pairs):
    """pairs: list of (Meroitic symbols, donor symbols), one per training loan. Returns the count of loans that show each costly correspondence."""
    seen = collections.Counter(); C0 = Costs()
    for m, d in pairs:
        _, steps = align(m, d, C0, trace=True); here = set()
        for a, b in steps:
            if a == "-":
                if base_del(b) == 1.0: here.add(("-", b))
            elif b == "-":
                if base_ins(a) == 1.0: here.add((a, "-"))
            elif not (vowelish(a) or vowelish(b)) and base_sub(a, b) > 0: here.add((a, b))
        seen.update(here)
    return dict(seen)

# ---------------------------------------------------------------- lists
DEM_TAGS = {"N", "N.m", "N.f", "TITL", "DIVN", "TOPN", "PROPN", "ADJ", "V"}
DEM_TARGET = {"N", "N.m", "N.f", "TITL"}         # titles and nouns, for the run on unknown words


def read_tsv(name):
    with open(DER / name, encoding="utf-8", newline="") as f: return list(csv.DictReader(f, delimiter="\t"))


def load_list(which):
    """Returns entries: dicts with id, form, seq (tuple), target (bool), gloss."""
    out = []
    if which == "demotic":
        for r in read_tsv("demotic.tsv"):
            if r["tag"] not in DEM_TAGS: continue
            s = tuple(dem_seq(r["form"]))
            if weight(s) >= 1: out.append({"id": r["id"], "form": r["form"], "seq": s, "target": r["tag"] in DEM_TARGET, "gloss": r["tag"]})
    else:
        for r in read_tsv("coptic.tsv"):
            if r["type"] == "compound" or " " in r["form"].strip(): continue
            s = tuple(cop_seq(r["form"]))
            if weight(s) >= 1: out.append({"id": r["id"], "form": r["form"], "seq": s, "target": r["pos"].startswith("Subst"), "gloss": r["en"]})
    return out


def lbin(seq): return min(weight(seq), 7)


def scores_against(m, entries, C):
    """Score of one Meroitic sequence against every entry; equal sequences are scored once."""
    memo = {}; out = np.empty(len(entries))
    for i, e in enumerate(entries):
        s = e["seq"]
        if s not in memo: memo[s] = score(m, s, C)
        out[i] = memo[s]
    return out


def ranks(sc):
    """For every entry: (entries strictly better, entries tied with it including itself)."""
    order = np.sort(sc)
    better = np.searchsorted(order, sc - 1e-9, side="left")
    upto = np.searchsorted(order, sc + 1e-9, side="right")
    return better, upto - better

# ---------------------------------------------------------------- control
def loans():
    with open(HERE / "known_loans.csv", encoding="utf-8", newline="") as f: return list(csv.DictReader(f))


def control_one(which, entries, rows, loo=True, rng=None):
    vow = which == "coptic"; col = which + "_ids"; byid = {e["id"]: i for i, e in enumerate(entries)}
    use = [r for r in rows if r["control"] == "yes" and any(x in byid for x in r[col].split(";") if x)]
    seqs = {r["meroitic"]: mer_seq(r["meroitic"], vow) for r in use}
    first = {r["meroitic"]: next(x for x in r[col].split(";") if x in byid) for r in use}
    per = []; midrank = []
    for r in use:
        w = r["meroitic"]
        train = [q for q in use if q["meroitic"] != w and not (r["group"] and q["group"] == r["group"])] if loo else use
        C = Costs(learn([(seqs[q["meroitic"]], list(entries[byid[first[q["meroitic"]]]]["seq"])) for q in train]))
        sc = scores_against(seqs[w], entries, C); better, tied = ranks(sc)
        ids = [x for x in r[col].split(";") if x in byid]
        best = min(ids, key=lambda x: (better[byid[x]] + tied[byid[x]], x)); j = byid[best]
        mid = better + (tied + 1) / 2.0
        top = np.argsort(sc, kind="stable")[:5]
        per.append({"meroitic": w, "kind": r["kind"], "status": r["status"], "donor_id": best, "donor_form": entries[j]["form"],
                    "meroitic_symbols": "".join(seqs[w]), "donor_symbols": "".join(entries[j]["seq"]), "score": round(float(sc[j]), 4),
                    "better": int(better[j]), "tied": int(tied[j]), "rank_pessimistic": int(better[j] + tied[j]), "rank_mid": float(mid[j]),
                    "n_train": len(train), "top5": [(entries[t]["id"], entries[t]["form"], round(float(sc[t]), 3)) for t in top]})
        midrank.append((j, mid))
    def stat(sel): return float(np.mean([math.log10(per[i]["rank_mid"]) for i in sel]))
    subsets = {"all": list(range(len(use))), "words": [i for i, r in enumerate(use) if r["kind"] in ("title", "noun")]}
    out = {"list": which, "entries": len(entries), "distinct_forms": len({e["seq"] for e in entries}), "loans": per,
           "n": {k: len(v) for k, v in subsets.items()},
           "T": {k: stat(v) for k, v in subsets.items()},
           "top10": {k: sum(per[i]["rank_pessimistic"] <= TOPK for i in v) for k, v in subsets.items()},
           "median_rank_pessimistic": {k: float(np.median([per[i]["rank_pessimistic"] for i in v])) for k, v in subsets.items()},
           "median_true_score": float(np.median([p["score"] for p in per]))}
    if rng is not None:
        bins = collections.defaultdict(list)
        for i, e in enumerate(entries): bins[lbin(e["seq"])].append(i)
        bins = {k: np.array(v) for k, v in bins.items()}
        logmid = [np.log10(m) for _, m in midrank]; js = [j for j, _ in midrank]
        null = {k: np.empty(B_CONTROL) for k in subsets}; null10 = {k: np.empty(B_CONTROL) for k in subsets}
        # pessimistic rank of every entry for every loan, to count the null top-10 as well
        pr = []
        for r in use:
            w = r["meroitic"]
            train = [q for q in use if q["meroitic"] != w and not (r["group"] and q["group"] == r["group"])] if loo else use
            C = Costs(learn([(seqs[q["meroitic"]], list(entries[byid[first[q["meroitic"]]]]["seq"])) for q in train]))
            better, tied = ranks(scores_against(seqs[w], entries, C)); pr.append(better + tied)
        pos = {k: {int(i): n for n, i in enumerate(v)} for k, v in bins.items()}
        for b in range(B_CONTROL):
            perm = {k: rng.permutation(v) for k, v in bins.items()}     # the forms are shuffled among entries of the same length
            got = []
            for j in js:
                k = lbin(entries[j]["seq"]); got.append(int(perm[k][pos[k][j]]))
            for name, sel in subsets.items():
                null[name][b] = np.mean([logmid[i][got[i]] for i in sel])
                null10[name][b] = sum(pr[i][got[i]] <= TOPK for i in sel)
        out["p"] = {k: float((1 + np.sum(null[k] <= out["T"][k] + 1e-12)) / (B_CONTROL + 1)) for k in subsets}
        out["null_T_mean"] = {k: float(null[k].mean()) for k in subsets}
        out["null_top10_mean"] = {k: float(null10[k].mean()) for k in subsets}
        out["p_top10"] = {k: float((1 + np.sum(null10[k] >= out["top10"][k])) / (B_CONTROL + 1)) for k in subsets}
    return out


def disputed(which, entries, rows):
    """Descriptive only: where the proposed donor of a disputed loan ranks, with the rules learned from all control loans."""
    vow = which == "coptic"; col = which + "_ids"; byid = {e["id"]: i for i, e in enumerate(entries)}
    use = [r for r in rows if r["control"] == "yes" and any(x in byid for x in r[col].split(";") if x)]
    C = Costs(learn([(mer_seq(q["meroitic"], vow), list(entries[byid[next(x for x in q[col].split(";") if x in byid)]]["seq"])) for q in use]))
    out = []
    for r in rows:
        ids = [x for x in r[col].split(";") if x in byid]
        if r["control"] == "yes" or not ids: continue
        sc = scores_against(mer_seq(r["meroitic"], vow), entries, C); better, tied = ranks(sc)
        j = byid[min(ids, key=lambda x: (better[byid[x]] + tied[byid[x]], x))]
        out.append({"meroitic": r["meroitic"], "donor_id": entries[j]["id"], "donor_form": entries[j]["form"], "score": round(float(sc[j]), 4),
                    "rank_pessimistic": int(better[j] + tied[j]), "entries": len(entries)})
    return out


def run_control():
    rows = loans(); res = {"seed": SEED, "shuffles": B_CONTROL, "lists": {}}
    for n, which in enumerate(("demotic", "coptic")):
        entries = load_list(which); rng = np.random.default_rng(SEED + n)
        r = control_one(which, entries, rows, loo=True, rng=rng)
        r["all_rules_known"] = {k: v for k, v in control_one(which, entries, rows, loo=False).items() if k in ("T", "top10", "median_rank_pessimistic")}
        r["disputed"] = disputed(which, entries, rows)
        a = r["p"]["all"] <= 0.025; b = r["top10"]["all"] * 2 >= r["n"]["all"]
        r["pass_signal"] = bool(a); r["pass_top10"] = bool(b); r["pass"] = bool(a and b)
        res["lists"][which] = r
    res["control_passed"] = [k for k, v in res["lists"].items() if v["pass"]]
    (HERE / "control.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for k, v in res["lists"].items():
        print(k, "entries", v["entries"], "loans", v["n"], "T", v["T"], "null T", v["null_T_mean"], "p", v["p"], "top10", v["top10"], "null top10", v["null_top10_mean"],
              "pass", v["pass_signal"], v["pass_top10"])
        for p in v["loans"]: print("  ", p["meroitic"], p["meroitic_symbols"], "<", p["donor_form"], p["donor_symbols"], "score", p["score"], "rank", p["rank_pessimistic"], "top", p["top5"][:3])

# ---------------------------------------------------------------- unknown words
def candidates():
    """Unknown words of the reliable corpus: class U in data/experimental_lexicon.csv, not a blessing verb, letters only, 4 to 7 consonants other than y,
    every occurrence undamaged and certain. dev = found in at least 2 reliable texts, at least one of them a dev text; heldout = found only in held-out texts."""
    import pandas as pd
    lex = pd.read_csv(ROOT / "data/experimental_lexicon.csv").fillna("")
    tok = pd.read_parquet(ROOT / "data/tokens.parquet"); tok = tok[tok.core]
    split = json.load(open(ROOT / "data/splits.json")); dev = set(split["dev"]); held = set(split["heldout"])
    bad = set(tok[tok.damaged | tok.uncertain_reading].base)
    texts = tok.groupby("base")["id"].agg(set).to_dict()
    out = {"dev": [], "heldout": []}
    for w, cl, kind in zip(lex.word, lex["class"], lex.kind):
        if cl != "U" or kind == "blessing verb" or not re.fullmatch("[a-z]+", w) or w in bad or w not in texts: continue
        if not 4 <= sum(1 for c in w if c in MER and c not in VOWELS and c != "y") <= 7: continue
        t = texts[w]
        if t & dev:
            if len(t) >= 2: out["dev"].append(w)
        elif t and t <= held: out["heldout"].append(w)
    return out


def run_unknown(side):
    ctl = json.loads((HERE / "control.json").read_text())
    if not ctl["control_passed"]: sys.exit("the control did not pass on any list: the plan forbids this run")
    if side == "heldout" and not (HERE / "unknown_dev.json").exists(): sys.exit("run dev first")
    if side == "heldout" and not json.loads((HERE / "unknown_dev.json").read_text())["any_pass"]: sys.exit("dev did not pass: the plan forbids the held-out run")
    words = candidates()[side]; rows = loans(); res = {"side": side, "n_words": len(words), "lists": {}}
    for n, which in enumerate(ctl["control_passed"]):
        vow = which == "coptic"; col = which + "_ids"; entries = load_list(which); byid = {e["id"]: i for i, e in enumerate(entries)}
        use = [r for r in rows if r["control"] == "yes" and any(x in byid for x in r[col].split(";") if x)]
        C = Costs(learn([(mer_seq(q["meroitic"], vow), list(entries[byid[next(x for x in q[col].split(";") if x in byid)]]["seq"])) for q in use]))
        tau = ctl["lists"][which]["median_true_score"]; target = [e for e in entries if e["target"]]
        rng = np.random.default_rng(SEED + 100 + n + (10 if side == "heldout" else 0))
        seqs = [mer_seq(w, vow) for w in words]
        def K(forms):
            uniq = list(set(forms)); k = 0; best = []
            for m in seqs:
                s = min(score(m, d, C) for d in uniq); best.append(s); k += s <= tau + 1e-9
            return k, best
        k_obs, best = K([e["seq"] for e in target])
        null = []
        for b in range(B_UNKNOWN):
            null.append(K([tuple(rng.permutation(list(e["seq"]))) for e in target])[0])   # every donor form keeps its sounds and loses their order
        p = (1 + sum(x >= k_obs for x in null)) / (B_UNKNOWN + 1)
        hits = []
        for w, m, s in zip(words, seqs, best):
            if s <= tau + 1e-9:
                d = [e for e in target if abs(score(m, e["seq"], C) - s) < 1e-9]
                if len({e["seq"] for e in d}) == 1: hits.append({"meroitic": w, "score": round(s, 4), "donors": [(e["id"], e["form"], e["gloss"]) for e in d]})
        res["lists"][which] = {"tau": tau, "target_entries": len(target), "K": int(k_obs), "null_mean": float(np.mean(null)), "p": p, "pass": p <= 0.05 / len(ctl["control_passed"]), "candidates": hits}
    res["any_pass"] = any(v["pass"] for v in res["lists"].values())
    (HERE / f"unknown_{side}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps({k: {x: y for x, y in v.items() if x != "candidates"} for k, v in res["lists"].items()}, indent=1))

# ---------------------------------------------------------------- self test on made-up strings
def selftest():
    assert dem_seq("ḥm-nṯr-(n-)Ꞽmn") == list("HmnTrImn"), dem_seq("ḥm-nṯr-(n-)Ꞽmn")
    assert dem_seq("wšd(e.t)") == list("wSd") and dem_seq("Ḥ.t-ḥr") == list("HtHr") and dem_seq("rd.wy.ṱ") == list("rd") and dem_seq("H̱nm") == list("hnm"), (dem_seq("Ḥ.t-ḥr"), dem_seq("H̱nm"))
    assert cop_seq("ⲛⲟⲩⲃ") == list("nUb") and cop_seq("ⲗⲁϣⲁⲛⲉ") == list("laSane") and cop_seq("ⲛⲁⲩ") == list("naw"), cop_seq("ⲛⲁⲩ")
    C = Costs()
    assert align(list("kmt"), list("kmt"), C) == 0 and align(list("kmt"), list("kAmt"), C) == 0 and align(list("kmt"), list("qmt"), C) == 0.5 and align(list("kmt"), list("kt"), C) == 1.0
    c, st = align(list("pkl"), list("kr"), C, trace=True); assert c == 1.5 and st == [("p", "-"), ("k", "k"), ("l", "r")], (c, st)
    seen = learn([(list("pkl"), list("kr")), (list("pml"), list("mr")), (list("tn"), list("Hn"))])
    assert seen == {("p", "-"): 2, ("l", "r"): 2, ("t", "H"): 1}, seen
    C2 = Costs(seen); assert C2.ins("p") == 0.25 and C2.sub("l", "r") == 0.0 and C2.sub("t", "H") == 0.5 and C2.sub("t", "x") == 1.0 and C2.dele("m") == 1.0
    assert abs(score(list("pkl"), ("k", "A", "r"), C2) - 0.25 / 3) < 1e-9
    # planted control: 200 made-up donor forms; 12 made-up 'loans' are noisy copies of 12 of them. The control must find them, and must not find unrelated pairs.
    rng = np.random.default_rng(1); cons = list("pbmnlrsStdkqghxHw")
    forms = {tuple(rng.choice(cons, size=int(rng.integers(2, 6)))) for _ in range(400)}; forms = sorted(forms)[:200]
    entries = [{"id": f"e{i}", "form": "".join(f), "seq": tuple(f), "target": True, "gloss": ""} for i, f in enumerate(forms)]
    def fake(true):
        rows = []
        for i in range(12):
            src = list(forms[i * 7 if true else i * 7 + 3]); m = ["p"] + [("l" if c == "r" else "s" if c == "S" else c) for c in src if c in MER or c in "S"]
            rows.append({"meroitic": "".join(m) or "k", "kind": "title", "status": "settled", "control": "yes", "group": "", "demotic_ids": f"e{i * 7}", "coptic_ids": ""})
        return rows
    good = control_one("demotic", entries, fake(True), rng=np.random.default_rng(2)); bad = control_one("demotic", entries, fake(False), rng=np.random.default_rng(3))
    assert good["p"]["all"] < 0.01 and good["top10"]["all"] >= 9, (good["p"], good["top10"])
    assert bad["p"]["all"] > 0.01 and bad["top10"]["all"] <= 4, (bad["p"], bad["top10"])
    print("selftest ok: planted loans p", good["p"]["all"], "top10", good["top10"]["all"], "of 12; unrelated pairs p", round(bad["p"]["all"], 3), "top10", bad["top10"]["all"])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["selftest"]: selftest()
    elif a[:1] == ["count"]:
        c = candidates(); print(json.dumps({k: len(v) for k, v in c.items()}))
        for which in ("demotic", "coptic"):
            e = load_list(which); print(which, "entries", len(e), "distinct forms", len({x["seq"] for x in e}), "target", sum(x["target"] for x in e))
    elif a[:1] == ["control"]: run_control()
    elif a[:1] == ["unknown"] and a[1:] and a[1] in ("dev", "heldout"): run_unknown(a[1])
    else: sys.exit(__doc__)
