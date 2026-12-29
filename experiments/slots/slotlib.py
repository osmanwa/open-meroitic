"""Shared code for the slot experiments. Run from the repository root.

A slot is a position defined by surface context only: a fixed neighbour word, a pair of
fixed neighbours, or a fixed predicate ending. The kind of the word that fills the slot is
never used to define the slot, so hiding a filler's meaning does not move it.
"""
import collections, csv, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
import pandas as pd                                           # noqa: E402
from src.preprocessing.corpus import core, site, LEX, G, SEED  # noqa: E402
from src.translation.additions import install                 # noqa: E402
install(LEX)                                                  # published proposals (class B), as in src/translation/layers.py
HERE = pathlib.Path(__file__).resolve().parent
LEXKINDS = {"noun", "title", "place", "god", "verb", "function", "person", "adjective", "epithet", "invocation", "number"}
PRED = [c for c in G.ORDER if G.CHAINS[c][3] in ("P", "PP", "Q") and len(c) >= 2]   # predicate endings, longest first
MINKEY = 10        # a neighbour is "fixed" if its base stands in at least this many dev texts
GENRE = lambda r: (r["kind"].split(" ")[0] or "unknown")


def load(side):
    """Texts of one side of the frozen split, with the glosser's token kinds attached. side: 'dev' or 'heldout'."""
    sp = json.load(open(ROOT / "data/splits.json")); ids = set(sp[side])
    tk = pd.read_parquet(ROOT / "data/tokens.parquet"); tk = tk[tk.core]
    tkind = {(a, b): c for a, b, c in zip(tk.id, tk.n, tk.kind)}
    out = []
    for r in core():
        if r["id"] not in ids: continue
        r["tk"] = [tkind.get((r["id"], i), "") for i in range(len(r["ds"]))]
        out.append(r)
    return out


def ending(form):
    """(stem, ending analysis) by the longest predicate ending; ('', '') if none."""
    c = form.replace("?", "")
    for ch in PRED:
        if c.endswith(ch) and len(c) - len(ch) >= 2: return c[:-len(ch)], G.CHAINS[ch][0]
    return "", ""


def ident(form, stem=None, te=False):
    """Identity of a filler: (base, status, kind, gloss). Known only if the lexicon holds it."""
    d = G.analyse(stem if stem is not None else form, False)
    if stem is not None and d["status"] not in ("established", "proposed") and te and stem + "te" in LEX:
        d = G.analyse(stem + "te", False)
    if d["status"] in ("established", "proposed") and d["kind"] in LEXKINDS: return d["base"], d["status"], d["kind"], d["gloss"]
    if d["status"] in ("number", "damaged") or "." in d["form"]: return d["base"], d["status"] if d["status"] != "unknown" else "damaged", "", ""
    if d["kind"] == "formula": return d["role"].upper(), "formula", "", ""
    return (stem if stem is not None else d["base"]), "unknown", "", ""


def key(r, i):
    """The label of a neighbour when it serves as fixed context."""
    if i < 0: return "START"
    if i >= len(r["ds"]): return "END"
    d = r["ds"][i]
    if d["status"] == "number": return "NUM"
    if d["kind"] == "formula": return d["role"].upper()
    if r["tk"][i] == "blessing verb": return "BLESSVERB"
    if d["status"] == "damaged" or "." in d["form"]: return None
    return d["base"]


def fixed_keys(texts):
    n = collections.Counter()
    for r in texts:
        for k in {key(r, i) for i in range(len(r["ds"]))}: n[k] += 1
    return {k for k, v in n.items() if k and v >= MINKEY} | {"START", "END", "NUM", "BORN", "BEGOTTEN", "RELATIVE", "BLESSVERB"}


def occurrences(texts, keys):
    """Yield (slot, text id, genre, base, status, kind, gloss, form, glosser kind) for every filler of every candidate slot."""
    for r in texts:
        n = len(r["ds"])
        for i, d in enumerate(r["ds"]):
            if d["status"] in ("number", "damaged") or "." in d["form"]: continue
            L, R = key(r, i - 1), key(r, i + 1)
            b = ident(d["form"]); row = (r["id"], GENRE(r)) + b + (d["form"], r["tk"][i])
            if L in keys: yield ("AFTER:" + L,) + row
            if R in keys: yield ("BEFORE:" + R,) + row
            if L in keys and R in keys: yield (f"BETWEEN:{L}|{R}",) + row
            st, en = ending(d["form"])
            if en:
                b2 = b if b[1] == "formula" else ident(d["form"], st, en.startswith("-te")); yield ("END:" + en,) + (r["id"], GENRE(r)) + b2 + (d["form"], r["tk"][i])


def fields():
    return {r["form"]: r["field"] for r in csv.DictReader(open(HERE / "fields.csv", encoding="utf-8"))}
