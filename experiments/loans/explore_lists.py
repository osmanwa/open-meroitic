"""Exploration of the downloaded lists (no Meroitic data involved). Run: .venv/bin/python -I experiments/loans/explore_lists.py"""
import json, collections, pathlib, sys
RAW = pathlib.Path(__file__).resolve().parent / "raw"
for fn in ("tla_demotic_v18.jsonl", "tla_late_egyptian_v19.jsonl"):
    lem = collections.Counter(); tag = collections.defaultdict(collections.Counter); n = 0; bad = 0
    dates = []
    for line in open(RAW / fn, encoding="utf-8"):
        r = json.loads(line); n += 1
        L = r["lemmatization"].split(); G = r["glossing"].split()
        if len(L) != len(G): bad += 1; continue
        for l, g in zip(L, G):
            lem[l] += 1; tag[l][g] += 1
        if r["dateNotBefore"]: dates.append(int(r["dateNotBefore"]))
    print(fn, "sentences", n, "misaligned", bad, "lemmas", len(lem))
    tg = collections.Counter(t.most_common(1)[0][0] for t in tag.values())
    print(tg.most_common(40))
    dates.sort(); print("dateNotBefore quantiles", [dates[int(len(dates)*q)] for q in (0, .05, .25, .5, .75, .95)], dates[-1])
    for q in sys.argv[1:]:
        print(q, [(l, c, tag[l].most_common(1)[0][0]) for l, c in lem.items() if q in l.split("|", 1)[1]][:25])
