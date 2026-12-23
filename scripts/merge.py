"""Merge the open sources into data/inscriptions.jsonl, one record per inscription.

Reading order of preference: reviewed (checked by a person against the facsimile),
edition (Griffith's printed editions, transcribed), ocr (machine reading). Every reading is kept."""
import collections
from common import *

KOV = VENDOR / "MikeKovetsky_meroitic/data/inscriptions.jsonl"
WRA = VENDOR / "wraitii_meroitic/corpus/ocr/rem_ocr.jsonl"
NOTICE = VENDOR / "wraitii_meroitic/corpus/reviewed/rem_notices.tsv"
RANK = {"reviewed": 0, "edition": 1, "ocr": 2}

recs, closed = {}, []
def rec(i):
    return recs.setdefault(i, {"id": i, "rem": None, "site": "", "object": "", "kind": "", "readings": []})

for x in read_jsonl(WRA):
    if x["tier"] == "ocr_raw":
        continue
    r = rec(x["id"]); r["rem"] = x["id"][4:]
    marked = " / ".join(l.get("text_marked", l.get("text", "")).strip() for l in x["lines"])
    plain = strip_marks(" / ".join(l.get("text_plain", l.get("text", "")).strip() for l in x["lines"]))
    # one reviewed file has unfinished lines left as TODO: treat them as unread
    plain = re.sub(r"( / )?TODO", "", plain); marked = re.sub(r"( / )?TODO", "", marked)
    plain = plain.replace("...", ".").replace("…", ".")
    r["readings"].append({
        "tier": "reviewed" if x["tier"] == "reviewed" else "ocr",
        "source": "wraitii/meroitic", "edition": "REM (Leclant et al. 2000), facsimile",
        "licence": "CC BY 4.0", "doubt_rate": x.get("doubt_rate"), "text": plain, "text_marked": marked})
    if x.get("genre"): r["kind"] = x["genre"]

for x in read_jsonl(KOV):
    opens = [d for d in x["readings"] if d.get("open") and d.get("text")]
    if not opens:
        closed.append({"id": x["id"], "site": x["site"], "words": x["words"],
                       "works": sorted({d["work"] for d in x["readings"]})})
        continue
    # Griffith-based rows write "0091a", the REM files "0091A"
    x["rem"] = [n[:4] + n[4:].upper() for n in x["rem"]]
    i = "REM_" + x["rem"][0] if x["rem"] else slug(x["id"])
    r = rec(i)
    r["rem"] = x["rem"][0] if x["rem"] else None
    if len(x["rem"]) > 1: r["also_rem"] = x["rem"][1:]
    r["site"] = r["site"] or x["site"]
    if x["kind"] != "not known": r["kind"] = x["kind"]
    for d in opens:
        r["object"] = r["object"] or d.get("object", "")
        r["readings"].append({
            "tier": "edition", "source": "MikeKovetsky/meroitic",
            "edition": f'{d["work"]}, {d.get("number","")}, {d.get("ref","")}',
            "licence": d["licence"], "text": from_corpus(d["text"])})

for l in open(NOTICE, encoding="utf-8").read().splitlines()[1:]:
    c = l.split("\t")
    for i, r in recs.items():
        if i.split("_")[1:2] == [c[0]]:
            r["object"] = r["object"] or c[4]

out = []
for i in sorted(recs, key=lambda k: (not k.startswith("REM"), k)):
    r = recs[i]
    r["readings"].sort(key=lambda d: RANK[d["tier"]])
    # a person-checked or edition reading much shorter than another is still preferred, but flagged
    n = [len(re.sub("[^a-z]", "", d["text"])) for d in r["readings"]]
    r["quality"], r["text"], r["letters"] = r["readings"][0]["tier"], r["readings"][0]["text"], n[0]
    if len(n) > 1 and max(n) > 1.5 * n[0] + 10: r["longer_variant"] = True
    out.append(r)
write_jsonl(DATA / "inscriptions.jsonl", out)
write_jsonl(DATA / "not_open.jsonl", closed)
print(len(out), collections.Counter(r["quality"] for r in out), "not open:", len(closed))
print("two or more readings:", sum(len(r["readings"]) > 1 for r in out),
      "flagged longer:", [r["id"] for r in out if r.get("longer_variant")])
