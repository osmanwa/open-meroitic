"""Look a form up in what the project already holds. No test, only a lookup.
usage: .venv/bin/python experiments/literature/check_held.py form [form ...]
Prints, per form: lexicon.tsv entry, experimental_lexicon.csv row (class and meaning),
semantic_hypotheses.csv rows, and how many of the 393 reliable texts contain the form."""
import csv, sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

def held():
    lex = {}
    for r in csv.DictReader(open(ROOT / "data/lexicon.tsv"), delimiter="\t"):
        for f in [r["form"]] + [v for v in r["variants"].split(",") if v]:
            lex[f] = (r["form"], r["gloss"], r["status"], r["citation"])
    exp = {}
    for r in csv.DictReader(open(ROOT / "data/experimental_lexicon.csv")):
        for f in [r["word"]] + r["forms"].split():
            exp.setdefault(f, (r["word"], r["class"], r["meaning"], r["evidence"][:60], r["tokens"], r["texts"]))
    hyp = {}
    for r in csv.DictReader(open(ROOT / "data/semantic_hypotheses.csv")):
        k = list(r.values())[0]
        hyp.setdefault(k, []).append(r)
    return lex, exp, hyp

def corpus_counts(forms):
    from src.preprocessing.corpus import core
    out = {f: [0, 0, 0] for f in forms}  # exact-word texts, word-contains texts, tokens exact
    for r in core():
        ws = r["words"]
        for f in forms:
            ex = sum(1 for w in ws if w == f)
            if ex: out[f][0] += 1; out[f][2] += ex
            if any(f in w for w in ws): out[f][1] += 1
    return out

if __name__ == "__main__":
    forms = sys.argv[1:]
    lex, exp, hyp = held()
    cc = corpus_counts(forms)
    for f in forms:
        print(f"{f}\n  lexicon.tsv: {lex.get(f)}\n  experimental: {exp.get(f)}\n  hypotheses: {len(hyp.get(f, []))}\n  reliable texts with the exact word: {cc[f][0]} (tokens {cc[f][2]}); texts with a word containing it: {cc[f][1]}")
