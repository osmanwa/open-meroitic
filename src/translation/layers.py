"""Twelve-layer record for every inscription. Writes
  data/normalized_corpus.parquet, data/tokens.parquet, reports/layers.json (read by the dashboard and the metrics)
  translations/{established,reconstructed,experimental}/<id>.md
Three states are never mixed: a DAMAGED sign, an UNCERTAIN reading, a word of UNKNOWN MEANING.
The files on main (translations/*.md, data/glosses.jsonl) are only read."""
import copy, csv
from src.preprocessing.corpus import *
from src.translation.additions import install, context, REVISED
from src.linguistics.verbs import parse
import pandas as pd
OUT = ROOT / "translations"; UNK = "unknown"
CLS = {"established": "A", "proposed": "B", "number": "A", "name": "A", "damaged": "-", "unknown": "U"}
def lettering():
    try:
        from src.inference.chronology import lettering as L; return L()
    except FileNotFoundError: return {}
STYLE = ["archaic or transitional lettering (Griffith 1911)", "late transitional lettering (Griffith 1911)", "late lettering (Griffith 1911)"]
def categories():
    """Word classes worth showing: seen in 3+ texts and scored 0.7+. The model calls names 'title', so that label is widened."""
    c = {}
    for r in csv.DictReader(open(REP / "category_predictions.csv")):
        if float(r["score"]) >= .7 and int(r["texts"]) >= 3 and r["predicted"] in ("title", "place", "noun/adjective") and not r["scholarly_proposal"]:
            for w in re.findall(r"([a-z]+)\(", r["forms"]): c[w] = {"title": "title or personal name", "place": "place", "noun/adjective": "common noun or adjective"}[r["predicted"]], float(r["score"])
    return c
def gloss(r):
    ws = [w for w in G.resegment(G.tokens(r["text"])) if not re.fullmatch(r"l[0-9]{3}", w)]
    G.WAR[0] = any(w.replace("?", "").startswith("abrse") for w in ws); ds = [G.analyse(w, r["quality"] == "ocr") for w in ws]; return ds, G.translate(ds)
def segment(d):
    v = parse(d["base"]) if d["kind"] == "blessing verb" else None
    if v: return v["seg"]
    b = d["base"].replace("?", "")
    if d["status"] == "name" and d["chain"] == "-wi" and b.endswith("qo"): return b[:-2] + "-qo-wi"
    return b + (d["chain"] or "")
def meaning(d):
    if d["kind"] == "blessing verb":
        v = parse(d["base"]); return f"may you (gods) let {'them' if v['plural_object'] else 'this person'} {v['meaning']}" if v and v["meaning"] else "blessing verb"
    if d["status"] in ("established", "proposed", "name", "number"): return " ".join(x for x in ({"in": "in", "of": "of"}.get(d["prep"], ""), d["gloss"]) if x)
    return ""
def klass(d):
    if d["kind"] == "blessing verb": return "B" if (parse(d["base"]) or {}).get("meaning") else "U"
    return CLS[d["status"]]
def natural(cl):
    """Plain English for an epitaph whose frame is complete; otherwise nothing."""
    g = lambda c: G.phrase([dict(x) for x in c["words"] if x["role"] not in ("born", "begotten") and x["base"] not in ("qo", "qowi")], True); T = {}
    for c in cl: T.setdefault(c["type"], c)
    if not {"invocation", "this is"} <= set(T) or not {"born", "begotten"} & set(T): return ""
    n = g(T["this is"]); m, f = (g(T[k]) if k in T else "" for k in ("born", "begotten"))
    if "[" in n + m + f or "‹" in n + m + f or not n: return ""
    par = " and ".join(x for x in (f"{m} (mother)" if m else "", f"{f} (father)" if f else "") if x); food = [G.FOOD.get(c["words"][0]["form"].replace("?", ""), "") for c in cl if c["type"] == "blessing"]
    gifts = [x for x in dict.fromkeys(food) if x in ("water", "bread")]
    return f"O Isis, O Osiris! This is {n}, child of {par}." + (f" May you give them plenty of {' and '.join(gifts)}." if gifts else "")
def norm(ds): return " ".join(re.sub(r"\.+", "[…]", d["form"].replace("?", "")) for d in ds)
def main():
    base = {g["id"]: g for g in jl(DATA / "glosses.jsonl")}; L, cat = lettering(), categories(); sex = {r["id"]: r for r in csv.DictReader(open(DATA / "predicted_sex.csv"))} if (DATA / "predicted_sex.csv").exists() else {}
    install(LEX); rows, toks = [], []
    for k in ("established", "reconstructed", "experimental"): (OUT / k).mkdir(exist_ok=True)
    for r in inscriptions():

        with context(LEX, r["id"]): ds, cl = gloss(r)
        b = base[r["id"]]; bad = r["quality"] == "ocr"; rec = G.render(copy.deepcopy(cl), True)
        if b["by_hand"] and b["best_guess"]: rec = REVISED.get(r["id"], b["best_guess"])
        legible = any(re.search("[a-z]{2}", d["form"]) for d in ds); rec = rec if legible else "Nothing can be reconstructed."
        exp, notes, alt = rec, [], []
        for w, (c, s) in cat.items():
            if any(d["form"].replace("?", "") == w and d["status"] == "unknown" for d in ds): exp = re.sub(rf"‹({re.escape(next(d['base'] for d in ds if d['form'].replace('?', '') == w))})›", rf"‹\1: {c}?›", exp); notes.append(f"*{w}*: {c} (class D; model score {s:.2f}, from context only)")
        q = sex.get(r["id"])
        if q and float(q["score"]) >= .7: notes.append(f"*{q['name']}* was probably {q['predicted']}, judged from the shape of the name (class D; names scored this high are right {round(100*float(q['accuracy_of_this_band_on_parents']))}% of the time on parents)")
        vb = [parse(d["base"]) for d in ds if d["kind"] == "blessing verb"]
        if any(v and v["hidden_k"] for v in vb): notes.append("*-hte* is read as *-h-(k)-te*, the same ending as *-kete* (class B; Hintze 1979, disputed; supported by the count in this project)")
        if any(d["kind"] == "blessing verb" for d in ds): alt.append("Water verb *he*: drink (Griffith, Rilly), pour (Zyhlarz), bring (Török)."); 
        if any(d["base"] == "yetmde" for d in ds): alt.append("*yetmde*: nephew or niece (Rilly), maternal-uncle relation (Hintze), broad relative (Millet), client (Hofmann).")
        if any(d["base"] == "pl" for d in ds): alt.append("*pl*: lord or lady (Griffith), a postposition (Zyhlarz).")
        if r["id"] == "REM_0407": alt.append("*yesebohe*: here the name of King Yesebokheamani, before *qore* 'ruler', so the refrain reads 'of Yesebokhe'. The closing word *ytkide* in the clauses on Horus and Amun is unexplained.")
        if bad: exp, notes, alt = "Withheld: the only reading is unchecked machine output, which gets about 1 word in 3 right.", [], []
        unk = sorted({d["base"] for d in ds if d["status"] == "unknown" and d["kind"] != "blessing verb" and "." not in d["form"]}); dam = sum("." in d["form"] for d in ds); unc = sum("?" in d["form"] for d in ds)
        nat = "" if bad else natural(copy.deepcopy(cl)); cites = sorted({d["cite"] for d in ds if d.get("cite")})
        kl = collections.Counter(klass(d) for d in ds); src = r["readings"][0]
        o = {"id": r["id"], "rem": r["rem"] or UNK, "quality": r["quality"], "reliability": {"edition": "good (printed edition)", "reviewed": "good (checked by a person, not a specialist)", "ocr": "poor (unchecked machine reading)"}[r["quality"]], "duplicate_of_other_entry": r["id"] in DROP, "in_core_corpus": not bad and r["id"] not in DROP,
             "location": r["site"] or UNK, "site": site(r) if r["site"] else UNK, "object": r["object"] or UNK, "genre": r["kind"] or UNK, "date": UNK, "relative_date": STYLE[L[r["id"]]] if r["id"] in L else UNK, "source": src["source"], "edition": src["edition"], "licence": src["licence"], "n_readings": len(r["readings"]),
             "source_text": r["text"], "normalized": norm(ds), "segmentation": " ".join(segment(d) for d in ds), "established": b["translation"], "reconstruction": rec, "experimental": exp, "natural_english": nat, "notes": notes, "alternatives": alt, "unknown_words": unk, "names": sorted({d["gloss"] for d in ds if d["status"] == "name"}), "places": sorted({d["gloss"] for d in ds if d["kind"] == "place" and d["status"] != "unknown"}), "gods": sorted({d["gloss"].replace("O ", "") for d in ds if d["kind"] in ("god", "invocation")}),
             "damaged_words": dam, "uncertain_words": unc, "unknown_meaning_words": len(unk), "words": len(ds), "classes": dict(kl), "citations": cites}
        rows.append(o)
        for i, d in enumerate(ds): toks.append({"id": r["id"], "n": i, "form": d["form"], "base": d["base"], "segmentation": segment(d), "meaning": meaning(d), "class": klass(d), "kind": d["kind"], "status": d["status"], "damaged": "." in d["form"], "uncertain_reading": "?" in d["form"], "unknown_meaning": d["status"] == "unknown", "citation": d.get("cite", ""), "quality": r["quality"], "core": o["in_core_corpus"]})
        o["tokens"] = [[t["form"], t["segmentation"], t["meaning"], t["class"], t["damaged"], t["uncertain_reading"]] for t in toks[-len(ds):]] if ds else []
        write(o)
    P = pd.DataFrame(rows); P["classes"] = P["classes"].map(json.dumps); P["tokens"] = P["tokens"].map(lambda t: json.dumps(t, ensure_ascii=False)); P.to_parquet(DATA / "normalized_corpus.parquet"); pd.DataFrame(toks).to_parquet(DATA / "tokens.parquet")
    save("layers", rows); print(len(rows), len(toks), collections.Counter(t["class"] for t in toks if t["core"]), sum(bool(o["natural_english"]) for o in rows), sum(len(o["notes"]) > 0 for o in rows))
WARN = "> **Unreliable source.** The only reading is unchecked machine output. Measured against printed editions, about one machine-read word in three is right.\n"
def write(o):
    t = o["id"].replace("_", " "); bad = o["quality"] == "ocr"; w = (WARN + "\n") if bad else ""; tab = lambda q: "".join(f"| {a} | {s} | {m} | {c} |\n" for a, s, m, c, *_ in o["tokens"] if q(c)); hd = "| Word | Analysis | Meaning | Class |\n|---|---|---|---|\n"
    (OUT / "established" / f"{o['id']}.md").write_text(f"# {t}: established translation\n\n{w}{o['established']}\n\nOnly established meanings, and names identified by the formula around them, are translated. `‹word›` is a word of unknown meaning, `[...]` is damage.\n", encoding="utf-8")
    (OUT / "reconstructed" / f"{o['id']}.md").write_text(f"# {t}: reconstruction from published proposals\n\n{w}{o['reconstruction']}\n\n`(?)` marks a meaning proposed by a scholar but not settled.\n\n{hd}{tab(lambda c: c == 'B') or '| (none) | | | |' + chr(10)}\nSources: {'; '.join(o['citations']) or 'none'}\n", encoding="utf-8")
    li = lambda x, e: "\n".join(f"- {i}" for i in x) or e; kl = o["classes"]
    (OUT / "experimental" / f"{o['id']}.md").write_text(f"""# {t}

{w}**Place:** {o['location']} | **Kind:** {o['genre']} | **Date:** {o['date']} | **Relative date:** {o['relative_date']} | **Reading:** {o['reliability']}

## 1. Source text
```
{o['source_text'].replace(' / ', chr(10))}
```
## 2. Normalized
{o['normalized']}

## 3 and 4. Segmentation and gloss
{hd}{tab(lambda c: True)}
## 5. Established translation
{o['established']}

## 6. Reconstruction from published proposals
{o['reconstruction']}

## 7. Experimental interpretation
{o['experimental']}

{li(o['notes'], 'No new evidence bears on this text.')}

## 8. Natural English
{o['natural_english'] or 'Not justified by the evidence.'}

## 9. Alternatives
{li(o['alternatives'], 'None recorded.')}

## 10. Remaining unknowns
{o['damaged_words']} damaged words, {o['uncertain_words']} uncertain readings, {o['unknown_meaning_words']} words of unknown meaning{': ' + ', '.join(o['unknown_words']) if o['unknown_words'] else ''}.

## 11. Evidence
Text: {o['source']}; {o['edition']} ({o['licence']}).
Meanings: {'; '.join(o['citations']) or 'none used'}.

## 12. Confidence class
{', '.join(f"{c}: {n}" for c, n in sorted(kl.items()) if c != '-') or 'no readable words'} (words per class; A established, B proposed by scholars, U unknown). Items in section 7 are class D at best.
""", encoding="utf-8")
if __name__ == "__main__": main()
