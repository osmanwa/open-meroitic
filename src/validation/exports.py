"""Remaining data files, knowledge graph and before/after metrics."""
import csv, itertools
import networkx as nx, pandas as pd
from src.preprocessing.corpus import *
from src.translation.additions import ADD, LATER, HARVEST
from src.validation.registry import R as REG
def dump(name, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
    return len(rows)
def cognates():
    from src.comparative import power as P
    d = json.load(open(ROOT / "vendor/richardsondx_meroitic-decipherment/data/asjp-nes-comparative.json"))["concepts"]
    cls = {**P.CA, "ɲ": "N", "ŋ": "N", "ɟ": "S", "ʃ": "S", "ɖ": "T", "ɗ": "T", "ɽ": "R", "c": "S", "h": "K", "ʈ": "T"}; out = []
    src = open(ROOT / "src/comparative/power.py").read(); MER = eval(re.search(r"MER = (\{.*?\})", src)[1]); key = lambda r: re.split(r"[ ,;/(]", r["english_gloss"].replace("to ", "").strip())[0].lower()
    for br in ("proto_nubian", "proto_taman", "proto_nyima"):
        L = [(r["english_gloss"], [f for f in re.findall(r"\*([^\s;,/()~]+)", r.get(br) or "") if P.skel(f, cls)], key(r)) for r in d]; L = [x for x in L if x[1]]
        for g, fs, k in L:
            if k not in MER: continue
            a = P.skel(MER[k], P.CM); s = max(P.sim(a, P.skel(f, cls)) for f in fs); o = [max(P.sim(a, P.skel(f, cls)) for f in f2) for g2, f2, _ in L if g2 != g]; rank = 1 + sum(x > s for x in o) + .5 * sum(x == s for x in o)
            out.append({"meroitic": MER[k], "meaning": g, "branch": br, "reconstructed_forms": " ".join("*" + f for f in fs), "similarity_0_to_1.5": round(s, 2), "rank_of_this_meaning": rank, "out_of_meanings": len(L), "verdict": "best match for its meaning" if rank <= 1.5 else "among the closest 5%" if rank <= .05 * len(L) else "no better than other meanings", "status": "published comparison; not independently confirmed here", "source": "reconstructions: Rilly 2010 as listed on Wiktionary (CC BY-SA), via richardsondx/meroitic-decipherment"})
    return out
def main():
    T = pd.read_parquet(DATA / "tokens.parquet"); C = pd.read_parquet(DATA / "normalized_corpus.parquet"); core_t = T[T.core]; cat = {w: r for r in csv.DictReader(open(REP / "category_predictions.csv")) for w in re.findall(r"([a-z]+)\(", r["forms"])}; addf = {x: a for a in ADD + LATER + HARVEST for x in [a[0]] + (a[1].split(",") if a[1] else [])}
    lex = []
    for b, g in core_t[~core_t.damaged & ~core_t.status.isin(["name", "number", "damaged"])].groupby("base"):
        t = g.iloc[0]; k = g["class"].mode()[0]; c = next((cat[w] for w in [b, *[x.replace("?", "") for x in g.form]] if w in cat), None); m = next((x for x in g["meaning"] if x), ""); m = re.sub(r"^(in|of) (?=\w)", "", m)
        ev = t.citation if k in "AB" else ""; h = ""
        if k == "U" and c and float(c["score"]) >= .7 and int(c["texts"]) >= 3 and c["predicted"] in ("title", "place", "noun/adjective"): k, h, ev = "D", {"title": "title or personal name"}.get(c["predicted"], c["predicted"]), f"context only; model score {c['score']}; second choice {c['second']}"
        lex.append({"word": b, "forms": " ".join(sorted(set(g.form))[:8]), "tokens": len(g), "texts": g.id.nunique(), "class": k, "meaning": m if k in "AB" else "", "word_class_guess": h, "kind": t.kind, "evidence": ev, "added_in_this_study": b in addf, "example_texts": " ".join(sorted(set(g.id))[:8])})
    lex.sort(key=lambda r: ("ABCDEU".index(r["class"]), -r["tokens"])); n = {"experimental_lexicon.csv": dump("experimental_lexicon.csv", lex), "proposed_cognates.csv": dump("proposed_cognates.csv", cognates())}
    from src.validation.claims import HYPOTHESES, PUBLISHED
    H = [dict(zip(("subject", "hypothesis", "evidence_for", "evidence_against", "class", "status", "source"), h)) for h in HYPOTHESES]
    for r in lex:
        if r["class"] == "D":
            c = next(cat[w] for w in [r["word"], *[x.replace("?", "") for x in r["forms"].split()]] if w in cat); H.append(dict(subject=r["word"], hypothesis=r["word_class_guess"], evidence_for=r["evidence"], evidence_against=PUBLISHED.get(r["word"], "") + "personal names often score as titles; the model does not carry over between genres", **{"class": "D"}, status="open", source="this study")); H.append(dict(subject=r["word"], hypothesis=c["second"], evidence_for=f"model score {c['score2']}", evidence_against="scored below the first choice", **{"class": "E"}, status="open", source="this study"))
    n["semantic_hypotheses.csv"] = dump("semantic_hypotheses.csv", H)
    # graph
    K = nx.MultiDiGraph(); N = lambda i, **a: K.add_node(i, **{k: str(v) for k, v in a.items()}); E = lambda a, b, rel, cls, prov: K.add_edge(a, b, relation=rel, evidence_class=cls, provenance=prov)
    for r in C[C.in_core_corpus].itertuples():
        N("text:" + r.id, type="inscription", label=r.id.replace("_", " "), genre=r.genre, reliability=r.reliability); N("site:" + r.site, type="site", label=r.site); E("text:" + r.id, "site:" + r.site, "found at", "A", r.edition); N("src:" + r.edition.split(",")[0][:80], type="source", label=r.edition.split(",")[0][:80]); E("text:" + r.id, "src:" + r.edition.split(",")[0][:80], "published in", "A", r.edition)
    LB = {r["word"]: r for r in lex}
    for (b, i), g in core_t[core_t.base.isin(LB)].groupby(["base", "id"]):
        r = LB[b]
        if r["class"] == "U" and r["texts"] < 2: continue
        N("word:" + b, type=r["kind"] or "word", label=b, meaning=r["meaning"] or r["word_class_guess"], evidence_class=r["class"]); E("word:" + b, "text:" + i, "occurs in", "A", f"{len(g)}x")
    for r in core():
        P = people(r); last = None
        for q in P:
            nm = " ".join(x.strip(".") for x in q["name"]); pid = f"person:{r['id']}:{nm}"
            if q["role"] == "deceased": last = pid
            N(pid, type="person", label=nm[:1].upper() + nm[1:], role=q["role"], sex="/".join(q["sex"]) or "unknown"); E(pid, "text:" + r["id"], "named in", "A", "formula position")
            if q["role"] != "deceased" and last: E(pid, last, q["role"] + " of", "A", "tedxe / terike formula, " + r["id"])
            for t in q["titles"]:
                if "word:" + t in K: E(pid, "word:" + t, "holds title", LB[t]["class"], r["id"])
        ds = r["ds"]
        for a, b in zip(ds, ds[1:]):
            if a["kind"] == "title" and b["kind"] in ("place", "god") and "word:" + a["base"] in K and "word:" + b["base"] in K: E("word:" + a["base"], "word:" + b["base"], "title attached to", "A" if a["status"] == b["status"] == "established" else "B", r["id"])
    for c in REG:
        N("claim:" + c["id"], type="claim", label=c["claim"], evidence_class=c["class"])
    for c in REG:
        for x in filter(None, c["depends_on"].split(";")):
            if x.startswith("DATA:"): N(x, type="data", label=x[5:])
            E("claim:" + c["id"], x if x.startswith("DATA:") else "claim:" + x, "depends on", c["class"], c["script"])
    nx.write_graphml(K, DATA / "knowledge_graph.graphml"); save("graph", {"nodes": [[i, d] for i, d in K.nodes(data=True)], "edges": [[a, b, d["relation"], d["evidence_class"], d["provenance"]] for a, b, d in K.edges(data=True)]}); n["graph"] = [K.number_of_nodes(), K.number_of_edges()]
    # metrics: same texts, same tokeniser, before and after
    B = {g["id"]: g for g in jl(DATA / "glosses.jsonl")}; M = {}
    for tag, ids in (("all 773", set(C.id)), ("393 reliable texts", set(C[C.in_core_corpus].id))):
        old = [w for i in ids for w in B[i]["words"]]; new = T[T.id.isin(ids)]; ex = ("name", "number"); st = collections.Counter(w["status"] for w in old); ns = collections.Counter(new.status); voc = lambda it: {b for b in it}
        words = {w["base"] for w in old if w["status"] not in ex + ("damaged",) and "." not in w["form"]}; est = {w["base"] for w in old if w["status"] == "established"}; prop0 = {w["base"] for w in old if w["status"] == "proposed"}; prop1 = set(new[new.status == "proposed"].base)
        M[tag] = {"tokens": len(old), "established_tokens_pct": [round(100 * st["established"] / len(old), 1), round(100 * ns["established"] / len(new), 1)], "names_tokens_pct": [round(100 * st["name"] / len(old), 1), round(100 * ns["name"] / len(new), 1)], "established_plus_published_proposals_pct": [round(100 * (st["established"] + st["proposed"]) / len(old), 1), round(100 * (ns["established"] + ns["proposed"]) / len(new), 1)],
                  "vocabulary": len(words), "established_vocabulary": [len(est), len(set(new[new.status == "established"].base))], "proposed_vocabulary": [len(prop0), len(prop1)], "unknown_vocabulary": [len(words - est - prop0), len(set(new[(new.status == "unknown") & ~new.damaged].base))]}
    lay = {r["id"]: r for r in json.load(open(REP / "layers.json"))}; dead = [i for i, g in B.items() if not any(w["status"] in ("established", "name") for w in g["words"])]; new = [i for i in dead if lay[i]["quality"] != "ocr" and (any(t[3] in "AB" and t[2] for t in lay[i]["tokens"]))]
    M["other"] = {"inscriptions_analysed": len(B), "used_for_inference": int(C.in_core_corpus.sum()), "nothing_recognised_before": len(dead), "of_those_now_with_a_published_reading": new, "new_word_meanings_established": 0, "words_given_a_class_guess_only": sum(r["class"] == "D" for r in lex), "published_meanings_added": len(ADD) + len(LATER) + len(HARVEST), "claims": collections.Counter(c["class"] for c in REG), "hypotheses_rejected": sum(c["class"] == "X" for c in REG)}
    save("metrics", M); print(n); print(json.dumps(M, indent=0, default=str))
if __name__ == "__main__": main()
