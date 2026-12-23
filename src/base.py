"""Shared loading. The legacy glosser is reused read-only for tokenising and dictionary look-up."""
import sys, pathlib, json, re, collections
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import gloss as G                                   # noqa: E402
DATA, RES, REP = ROOT / "data", ROOT / "research", ROOT / "reports"
SEED = 20261223
LEX = G.LEX

def jl(p): return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
def inscriptions():
    """The published corpus with metadata corrections laid over it; the file itself is never changed."""
    import csv
    R = jl(DATA / "inscriptions.jsonl"); fix = {(r["id"], r["field"]): r["corrected_value"] for r in csv.DictReader(open(DATA / "metadata_corrections.csv", encoding="utf-8"))}
    for r in R:
        for (i, f), v in fix.items():
            if i == r["id"]: r[f] = v
    return R
def letters(t): return re.sub(r"[^a-z]", "", t)

def lev(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j] + 1, q[-1] + 1, p[j-1] + (x != y)))
        p = q
    return p[-1]

def words(text): return [w.replace("?", "") for w in G.resegment(G.tokens(text)) if not re.fullmatch(r"l[0-9]{3}", w)]

def save(name, obj):
    (REP / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
