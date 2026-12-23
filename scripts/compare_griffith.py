"""Side-by-side of our translation and Griffith's published English for 30 random epitaphs."""
import random, sys
from common import *
G = {g["id"]: g for g in read_jsonl(DATA / "glosses.jsonl")}
d = json.load(open(VENDOR / "richardsondx_meroitic-decipherment/data/griffith-corpus-v0.1.json"))
rows = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list) and len(v) > 50)
ref = {}
for x in rows:
    m = re.match(r"Kar\. (\d+)$", x["griffith_id"])
    if m and x["description"]:
        t = re.search(r"['‘\"](.{25,900})", x["description"], re.S)
        if t and re.search(r"born|begotten|kin", t.group(1)): ref[f"REM_{200+int(m.group(1)):04d}"] = t.group(1)
for x in read_jsonl(VENDOR / "MikeKovetsky_meroitic/data/expansion/faras/griffith_faras.jsonl"):
    if re.search("born|begotten", x.get("rendering") or ""): ref["REM_" + x["rem"]] = x["rendering"]
ids = sorted(i for i in ref if i in G)
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
print(len(ids), "comparable")
for i in sorted(random.sample(ids, 30)):
    print(f"\n{i} [{G[i]['quality']}]\n GRIF {' '.join(ref[i].split())[:560]}\n OURS {G[i]['translation'][:640]}")
