"""Build the donor lists from the downloads in experiments/loans/raw/ (untrusted data, parsed only).

    .venv/bin/python -I experiments/loans/build_lists.py            # writes raw/derived/*.tsv and prints counts
    .venv/bin/python -I experiments/loans/build_lists.py --find wp rd     # Demotic lemmas containing a string, with German sentence translations
    .venv/bin/python -I experiments/loans/build_lists.py --coptic ⲛⲟⲩⲃ     # Coptic entries with this spelling

The derived lists stay in raw/derived/ (not committed): they are CC BY-SA 4.0 data of the TLA and the Coptic lexicon.
No Meroitic data is read here.
"""
import collections, csv, hashlib, json, pathlib, sys
import xml.etree.ElementTree as ET
HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE / "raw"; OUT = RAW / "derived"
SHA = {"tla_demotic_v18.jsonl": "787e9ce8b5005a056f4579723ccffeaa5db1ed0bd7f42b7e5d5ec34d6867a63f",
       "coptic_lexicon_v1.2.xml": "ace84fce11b76386a6adb9888b2cb947056954fc9fe9c04aa0676b1f595fd43d",
       "dodson.csv": "46951bf82c40ed35caa8557db190a828b744e305e9619d9451ea5690a90d7101"}
NS = {"t": "http://www.tei-c.org/ns/1.0"}; XML = "{http://www.w3.org/XML/1998/namespace}"


def check():
    for f, h in SHA.items():
        got = hashlib.sha256((RAW / f).read_bytes()).hexdigest()
        if got != h: sys.exit(f"{f}: sha256 {got} is not the file this plan was written for")


def demotic():
    """One row per TLA lemma id: transliteration, commonest gloss tag, tokens, sentences, earliest and latest date."""
    L = {}
    for line in open(RAW / "tla_demotic_v18.jsonl", encoding="utf-8"):
        r = json.loads(line); lem = r["lemmatization"].split(); gl = r["glossing"].split()
        if len(lem) != len(gl): continue
        for l, g in zip(lem, gl):
            i, _, t = l.partition("|")
            d = L.setdefault(i, {"id": i, "form": t, "tags": collections.Counter(), "tokens": 0, "first": None, "last": None, "ex": []})
            d["tags"][g] += 1; d["tokens"] += 1
            for k, f, v in (("first", min, r["dateNotBefore"]), ("last", max, r["dateNotAfter"])):
                if v not in ("", None): d[k] = int(v) if d[k] is None else f(d[k], int(v))
            if len(d["ex"]) < 3: d["ex"].append(r["translation"])
    return L


def coptic():
    """One row per entry: id, type, lemma spelling, part of speech, first English meaning, Greek etymon if it is a Greek loan."""
    rows = []
    for e in ET.parse(RAW / "coptic_lexicon_v1.2.xml").getroot().findall(".//t:entry", NS):
        f = e.find("t:form[@type='lemma']", NS)
        if f is None: f = e.find("t:form", NS)
        o = f.find("t:orth", NS) if f is not None else None
        if o is None or not (o.text or "").strip(): continue
        p = f.find("t:gramGrp/t:pos", NS)
        if p is None: p = e.find(".//t:gramGrp/t:pos", NS)
        en = e.find(".//t:sense//t:quote[@" + XML + "lang='en']", NS)
        gr = e.find("t:etym/t:ref[@" + XML + "lang='grc']", NS)
        rows.append({"id": e.get(XML + "id"), "type": e.get("type") or "", "form": o.text.strip(), "pos": (p.text or "").strip() if p is not None else "",
                     "en": " ".join((en.text or "").split()) if en is not None else "", "greek": (gr.text or "").strip() if gr is not None else ""})
    return rows


def greek():
    rows = []
    with open(RAW / "dodson.csv", encoding="utf-8", newline="") as f:
        for r in csv.reader(f, delimiter="\t"):
            if r and r[0] != "Strong's": rows.append({"id": "G" + r[0], "form": r[2], "en": r[3]})
    return rows


def write(name, rows, cols):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t"); w.writerow(cols)
        for r in rows: w.writerow([r[c] for c in cols])


if __name__ == "__main__":
    check(); a = sys.argv[1:]
    if a and a[0] == "--find":
        L = demotic()
        for q in a[1:]:
            for d in L.values():
                if q in d["form"]: print(d["id"], d["form"], d["tags"].most_common(2), d["tokens"], "|", " / ".join(x[:110] for x in d["ex"][:2]))
    elif a and a[0] == "--coptic":
        for r in coptic():
            if r["form"] in a[1:]: print(r)
    else:
        L = demotic(); rows = []
        for d in L.values():
            d["tag"] = d["tags"].most_common(1)[0][0]; rows.append(d)
        write("demotic.tsv", rows, ["id", "form", "tag", "tokens", "first", "last"])
        c = coptic(); write("coptic.tsv", c, ["id", "type", "form", "pos", "en", "greek"])
        g = greek(); write("greek.tsv", g, ["id", "form", "en"])
        tags = collections.Counter(d["tag"] for d in rows)
        print(json.dumps({"demotic_lemmas": len(rows), "demotic_tags": tags.most_common(12),
                          "demotic_first": min(d["first"] for d in rows if d["first"] is not None), "demotic_last": max(d["last"] for d in rows if d["last"] is not None),
                          "coptic_entries": len(c), "coptic_nouns": sum(r["pos"].startswith("Subst") for r in c), "coptic_greek_loans": sum(bool(r["greek"]) for r in c),
                          "greek_entries": len(g)}, ensure_ascii=False, indent=1))
