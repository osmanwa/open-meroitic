"""Task 16: second red team of C13 and C14. Plan: prereg/2026-12-29_redteam_round3_2.md."""
import warnings; warnings.filterwarnings("ignore")
from rtlib import *
import csv
from scipy.stats import fisher_exact
import src.translation.additions as AD
rng = np.random.default_rng(SEED); out = {}
split = json.load(open(ROOT / "data/splits.json")); C = core()
side = {"dev": [r for r in C if r["id"] in set(split["dev"])], "heldout": [r for r in C if r["id"] in set(split["heldout"])]}
lexrows = list(csv.DictReader(open(ROOT / "data/lexicon.tsv", encoding="utf-8"), delimiter="\t"))
forms = lambda f, v: [x for x in [f] + (v.split(",") if v else []) if x]
INV, V = set(), set()
for r in lexrows:
    for x in forms(r["form"], r["variants"]):
        x = re.sub(r"[^a-z]", "", x); INV.add(x)
        if r["kind"] == "verb": V.add(x)
for L in (AD.ADD, AD.LATER, AD.HARVEST):
    for t in L:
        for x in forms(t[0], t[1]):
            INV.add(x)
            if t[2] == "verb": V.add(x)
INV = {x for x in INV if len(x) >= 2}; V = {x for x in V if len(x) >= 2}; V2 = {x for x in V if len(x) == 2}
out["verb_stems"] = sorted(V); out["inventory_size"] = len(INV)
UNK = {r["word"] for r in csv.DictReader(open(ROOT / "data/experimental_lexicon.csv", encoding="utf-8")) if r["class"] == "U"}
types = {k: sorted({re.sub(r"[^a-z]", "", w) for r in v for w in r["words"]} - {""}) for k, v in side.items()}
T = typed(); R1333 = next(r for r in T if r["id"] == "REM 1333"); new_types = sorted({re.sub(r"[^a-z]", "", w) for r in T for w in words(r["text"])} - {""})
all_types = sorted(set(types["dev"]) | set(types["heldout"]))

# T1 ked table, from the typed text
toks = re.findall(r"[a-z.?]+|\d+", R1333["text"].replace("/", " ").replace("  ", " "))
# rejoin words broken at line ends: the typed text marks line breaks with ' / ', words run across them; join 'a'+'nese' style breaks by hand-free rule: none. Keep tokens as typed.
counts = []
for i, t in enumerate(toks):
    if t.isdigit() and i > 0:
        noun = toks[i - 1]; after = [x for x in toks[i + 1:i + 3] if not x.isdigit()]
        counts.append({"noun": noun, "n": int(t), "after": after, "ked": any(x.startswith("ked") or x.endswith("ked") for x in after)})
def kind(n):
    if n == "brlh" or n.startswith("kdi"): return "men"
    if n in ("anese", "henese", "nese", "mreke", "aqese"): return "animal"
    return "other"
for c in counts: c["kind"] = kind(c["noun"])
out["T1_counts"] = counts
def tab(drop=()):
    m = [c for c in counts if c["kind"] == "men"]; a = [c for c in counts if c["kind"] == "animal" and c["noun"] not in drop]
    t = [[sum(c["ked"] for c in m), sum(not c["ked"] for c in m)], [sum(c["ked"] for c in a), sum(not c["ked"] for c in a)]]
    return {"table_men_animals_ked_notked": t, "p_two_sided": float(fisher_exact(t)[1]), "p_one_sided": float(fisher_exact(t, alternative="greater")[1])}
out["T1a"] = tab(); out["T1b_without_henese"] = tab(("henese",))

# T2 known verb inside the word
def rates(ws):
    ws = [w for w in ws if 4 <= len(w) <= 7]
    f = lambda S: sum(any(s in w for s in S) for w in ws) / max(1, len(ws))
    return {"n": len(ws), "contains_dm": f({"dm"}), "contains_any_2_letter_verb": f(V2), "contains_any_verb_stem": f(V)}
out["T2"] = {k: {"unknown_types_4_to_7": rates([w for w in types[k] if w in UNK]), "of_which_end_in_lo": rates([w for w in types[k] if w in UNK and w.endswith("lo")])} for k in types}
out["T2"]["two_letter_verbs"] = sorted(V2)

# T3 prefix t- on verbs
CONS = list("bdklmnpqrstwyxh")
def ratio(ws, c, stems, ye=False):
    st = [w for w in ws if w.startswith(c)]
    pre = [c] + ([c + "e"] if ye else [])
    hit = [w for w in st if any(w.startswith(p + s) and len(w) > len(p + s) - 1 for p in pre for s in stems)]
    return len(hit) / max(1, len(st)), hit, len(st)
letters_all = "".join(types["dev"]); alpha = sorted(set(letters_all)); freq = np.array([letters_all.count(a) for a in alpha], float); freq /= freq.sum()
def t3(ws):
    o = {}
    for c in CONS:
        r, hit, n = ratio(ws, c, V, ye=(c == "y")); o[c] = {"ratio": r, "hits": len(hit), "types": n, "examples": hit[:12]}
    order = sorted(CONS, key=lambda c: -o[c]["ratio"]); res = {"by_consonant": o, "rank_t": order.index("t") + 1, "rank_y": order.index("y") + 1, "order": order}
    obs = o["t"]["ratio"]; ge = 0
    for _ in range(1000):
        S = {"".join(rng.choice(alpha, size=len(s), p=freq)) for s in V}; ge += ratio(ws, "t", S)[0] >= obs
    res["p_t_against_random_stems"] = (1 + ge) / 1001
    return res
out["T3"] = {k: t3(types[k]) for k in types}

# T4 other divisions
def inside(w): return sorted(x for x in INV if x in w)
def pct(w, lo, hi, ws):
    k = len(inside(w)); pool = [len(inside(x)) for x in ws if lo <= len(x) <= hi and x in UNK]
    return {"items_inside": inside(w), "count": k, "pool": len(pool), "pool_median": float(np.median(pool)) if pool else None, "share_of_pool_with_at_least_as_many": float(np.mean([p >= k for p in pool])) if pool else None}
out["T4"] = {k: {"ttmdebxelo": pct("ttmdebxelo", 9, 11, types[k]), "tthdebxne": pct("tthdebxne", 8, 10, types[k]), "tdmlo": pct("tdmlo", 4, 6, types[k])} for k in types}
where = lambda f: sorted({r["id"] for r in C for w in r["words"] if f(re.sub(r"[^a-z]", "", w))})
lst = lambda f: {"reliable": sorted(w for w in all_types if f(w)), "new_typed": sorted(w for w in new_types if f(w))}
out["T4"]["lists"] = {"starts_tt": lst(lambda w: w.startswith("tt")), "contains_debx": lst(lambda w: "debx" in w), "contains_mde": lst(lambda w: "mde" in w), "contains_tmde": lst(lambda w: "tmde" in w),
                      "starts_tdm_or_contains_tdm": lst(lambda w: "tdm" in w), "starts_dm": lst(lambda w: w.startswith("dm")), "ends_dmlo_or_mlo": lst(lambda w: w.endswith("mlo"))}

# T5 h- against a-
est = [forms(r["form"], r["variants"]) for r in lexrows if r["status"] == "established"]
pairs = [(a, b) for F in est for a in F for b in F if a.startswith("a") and (b == "h" + a[1:] or b == "he" + a[1:])]
out["T5a_established_variant_pairs_a_vs_h"] = pairs
def t5(ws):
    S = set(ws); o = {}
    for c in CONS:
        o[c] = {"a_vs_c": sorted((w, c + w[1:]) for w in S if w.startswith("a") and len(w) >= 4 and c + w[1:] in S),
                "a_vs_ce": sorted((w, c + "e" + w[1:]) for w in S if w.startswith("a") and len(w) >= 4 and c + "e" + w[1:] in S),
                "c_vs_zero": len([w for w in S if w.startswith(c) and len(w) >= 4 and w[1:] in S])}
    a0 = sorted((w, w[1:]) for w in S if w.startswith("a") and len(w) >= 4 and w[1:] in S)
    med = float(np.median([o[c]["c_vs_zero"] for c in CONS]))
    return {"a_vs_zero_pairs": len(a0), "median_consonant_vs_zero_pairs": med, "control_passed": len(a0) > med,
            "h": {"a_vs_h": o["h"]["a_vs_c"], "a_vs_he": o["h"]["a_vs_ce"]}, "x": {"a_vs_x": o["x"]["a_vs_c"], "a_vs_xe": o["x"]["a_vs_ce"]},
            "counts_a_vs_c": {c: len(o[c]["a_vs_c"]) for c in CONS}, "counts_a_vs_ce": {c: len(o[c]["a_vs_ce"]) for c in CONS}}
out["T5b"] = {k: t5(types[k]) for k in types}

# T6 rivals
occ = lambda w: {"reliable_texts": sorted({r["id"] for r in C if w in [re.sub(r"[^a-z]", "", x) for x in r["words"]]}), "new_typed_texts": sorted({r["id"] for r in T if w in [re.sub(r"[^a-z]", "", x) for x in words(r["text"])]})}
out["T6"] = {w: occ(w) for w in ("henese", "menese", "senese", "nese", "enese", "anese", "kedhe", "kede", "xenese")}
out["T6"]["types_ending_nese"] = lst(lambda w: w.endswith("nese"))
out["T6"]["raw_context_1333"] = [m.group(0) for m in re.finditer(r".{25}nese.{22}", R1333["text"])]

# T7 number order
def order(rs):
    after = before = 0
    for r in rs:
        tk = re.findall(r"[a-z.?]+|\d+", r["text"])
        for i, t in enumerate(tk):
            if t.isdigit():
                if i > 0 and not tk[i - 1].isdigit(): after += 1          # numeral follows a word
                if i == 0: before += 1
    return {"numerals_after_a_word": after, "numerals_text_initial": before}
doc = [r for r in side["dev"] if r["kind"] and "document" in r["kind"]]
out["T7"] = {"dev_documents": len(doc), **order(doc), "dev_documents_with_digits": sum(bool(re.search(r"\d", r["text"])) for r in doc),
             "rem1333_counts": len(counts), "rem1333_noun_before_number": sum(1 for c in counts if re.fullmatch(r"[a-z.?]+", c["noun"]))}
out["tests_run"] = 8
(HERE / "c13c14_results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float))
show = {k: v for k, v in out.items() if k not in ("T1_counts",)}
print(json.dumps(show, ensure_ascii=False, default=float)[:14000]); print(json.dumps(out["T1_counts"], ensure_ascii=False))
