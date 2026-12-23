"""Collect the reports into dashboard/data.js. Then open dashboard/index.html in a browser; no server needed."""
import csv, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT))
import pandas as pd
j = lambda n: json.load(open(ROOT / f"reports/{n}.json")); c = lambda n: list(csv.DictReader(open(ROOT / f"data/{n}.csv", encoding="utf-8")))
B = {g["id"]: g for g in map(json.loads, open(ROOT / "data/glosses.jsonl", encoding="utf-8"))}; TK = pd.read_parquet(ROOT / "data/tokens.parquet"); base = {k: list(v) for k, v in TK.groupby("id")["base"]}
T = j("layers")
for t in T:
    t["tokens"] = [[a[0], a[1], a[2], a[3], b] for a, b in zip(t["tokens"], base.get(t["id"], []))]; t["first"] = B[t["id"]]["best_guess"]
    for k in ("experimental",): t[k] = re.sub(r"\*", "", t[k])
for t in T: t["griffith"] = ""
p = ROOT / "vendor/richardsondx_meroitic-decipherment/data/griffith-corpus-v0.1.json"
if p.exists():
    by = {t["id"]: t for t in T}
    for x in json.load(open(p))["records"]:
        m = re.match(r"Kar\. (\d+)$", x["griffith_id"]); q = re.search(r"['‘\"](.{25,900})", x["description"] or "", re.S)
        if m and q and re.search(r"born|begotten|kin", q[1]) and f"REM_{200+int(m[1]):04d}" in by: by[f"REM_{200+int(m[1]):04d}"]["griffith"] = " ".join(q[1].split())
    for x in map(json.loads, open(ROOT / "vendor/MikeKovetsky_meroitic/data/expansion/faras/griffith_faras.jsonl")):
        if re.search("born|begotten", x.get("rendering") or "") and "REM_" + x["rem"] in by: by["REM_" + x["rem"]]["griffith"] = x["rendering"]
from src.validation.claims import LEAD, RELLEAD, TESTS
k = j("k_loss")["after_sound"]; ex = j("k_loss")["examples"]; KL = []
for lab, ss in (("h", "h"), ("x", "x"), ("r", "r"), ("l", "l"), ("a vowel", "eoi")):
    kept = sum(n for s in ss for e, n in k.get(s, {}).items() if e.startswith("k")); lost = sum(n for s in ss for e, n in k.get(s, {}).items() if e in ("te",)); KL.append([lab, kept, lost, " ".join(w for s in ss for q, v in ex.items() if q[0] == s for w, _ in v[:1])])
M = [[r["word"], r["count"], "", r["mdl"], r["branching"]] for r in c("morphological_analysis")]; seg = dict(zip(TK.form, TK.segmentation))
for r in M: r[2] = seg.get(r[0], "") if "-" in seg.get(r[0], "") else ""
D = {"texts": T, "words": c("experimental_lexicon"), "claims": c("evidence_registry"), "hyp": c("semantic_hypotheses"), "cog": c("proposed_cognates"), "metrics": j("metrics"), "graph": j("graph"), "kloss": KL, "affix": j("names_gender")["affixes"][:8], "morph": M, "lead": LEAD, "rellead": RELLEAD, "tests": TESTS}
(ROOT / "dashboard/data.js").write_text("window.DATA=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"), encoding="utf-8"); print(round((ROOT / "dashboard/data.js").stat().st_size / 1e6, 1), "MB")
