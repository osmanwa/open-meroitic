"""Consistency checks. Exits 1 on any failure."""
import csv, subprocess, sys
from common import *
R = read_jsonl(DATA / "inscriptions.jsonl"); G = {g["id"]: g for g in read_jsonl(DATA / "glosses.jsonl")}
L = list(csv.DictReader(open(DATA / "lexicon.tsv", encoding="utf-8"), delimiter="\t"))
LEX = {r["form"]: r for r in L}
bad = []
squash = lambda s: re.sub(r"[^a-z]", "", s.lower())
if len({r["id"] for r in R}) != len(R): bad.append("duplicate ids")
for r in L:
    if r["status"] == "established" and not re.search(r"Rilly (2003 II|2016 \(UEE\)|2020 \(Dotawo 7\)), p\. \d", r["citation"]): bad.append(f"lexicon {r['form']}: established without a citation")
    if r["status"] not in ("established", "proposed"): bad.append(f"lexicon {r['form']}: status")
words = 0
for r in R:
    i = r["id"]; f = ROOT / "translations" / f"{i}.md"; g = G.get(i)
    if not f.exists() or not g: bad.append(f"{i}: no entry"); continue
    md = f.read_text(encoding="utf-8")
    if not g["translation"].strip() or "## Translation" not in md or g["translation"] not in md: bad.append(f"{i}: translation missing")
    for x in r["readings"]:
        if not (x.get("source") and x.get("licence") and x.get("edition")): bad.append(f"{i}: source or licence missing")
    shown = squash(" ".join(re.findall(r"‹([^›]*)›|\[([^\]]*)\]", g["translation"]) and [a or b for a, b in re.findall(r"‹([^›]*)›|\[([^\]]*)\]", g["translation"])]))
    for w in g["words"]:
        words += 1
        if w["status"] in ("established", "proposed") and not w.get("role"):
            e = LEX.get(w["base"])
            plain = lambda s: s.replace("O ", "")
            if w["base"] not in LEX and not re.search(r"te?bqo$", w["base"]): bad.append(f"{i}: {w['form']} glossed but not in lexicon")
            elif e and (plain(e["gloss"]) != plain(w["gloss"]) or e["status"] != w["status"]): bad.append(f"{i}: {w['form']} gloss differs from lexicon")
        if w["status"] == "unknown" and g["translation"] != "Nothing in the available reading can be translated.":
            if squash(w["base"]) not in shown and squash(w["form"]) not in shown: bad.append(f"{i}: unknown word {w['form']} not marked in the translation")
extra = {p.stem for p in (ROOT / "translations").glob("*.md")} - {r["id"] for r in R}
if extra: bad.append(f"entries without an inscription: {sorted(extra)}")
tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-co", "--exclude-standard"], capture_output=True, text=True).stdout.split("\n")
bad += [f"should not be published: {t}" for t in tracked if t.startswith("vendor/") or (t.lower().endswith((".pdf", ".png", ".jpg")) and not t.startswith("site/static/"))]  # the rule keeps scans and page images out; the site's own artwork is ours
print(f"{len(R)} inscriptions, {words} words, {len(L)} lexicon entries, {len([t for t in tracked if t])} files")
print("\n".join(bad[:60]) or "all checks pass"); print(len(bad), "problems")
sys.exit(bool(bad))
