"""Task 7. List the fixed slots on the dev split and what stands in them.
Writes experiments/slots/slots.csv, predictions.csv (the commonest kind and field of the established fillers
of each testable slot) and slots_dev.json. Reads dev texts only.
    .venv/bin/python experiments/slots/slots.py
"""
import collections, csv, json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from slotlib import load, fixed_keys, occurrences, fields, HERE
MIN_TEXTS, MIN_TYPES, MIN_EST = 5, 3, 5


def describe(s):
    t, a = s.split(":", 1)
    if t == "AFTER": return f"the word directly after {a}"
    if t == "BEFORE": return f"the word directly before {a}"
    if t == "BETWEEN": return "the word between {} and {}".format(*a.split("|"))
    return f"the stem of a word that ends in {a}"


def modal(pairs):
    """Commonest label over word types; ties go to the label with more filler tokens, then alphabetical. pairs: [(label, tokens)]"""
    n, tk = collections.Counter(), collections.Counter()
    for l, k in pairs: n[l] += 1; tk[l] += k
    return sorted(n, key=lambda l: (-n[l], -tk[l], l))[0] if n else ""


def collect(texts, keys):
    S = collections.defaultdict(list)
    for o in occurrences(texts, keys): S[o[0]].append(o[1:])
    return S


def main():
    T = load("dev"); K = fixed_keys(T); S = collect(T, K); F = fields(); rows, pred, dump = [], [], {}
    for s, v in sorted(S.items()):
        texts = {x[0] for x in v}; fill = [x for x in v if x[3] in ("established", "proposed", "unknown")]
        if len(texts) < MIN_TEXTS or len({x[2] for x in fill}) < MIN_TYPES: continue
        tok = collections.Counter(x[2] for x in fill); ntx = collections.defaultdict(set)
        for x in fill: ntx[x[2]].add(x[0])
        est = {x[2]: x[4] for x in fill if x[3] == "established"}; pro = {x[2]: x[4] for x in fill if x[3] == "proposed"}
        named = {x[2] for x in fill if x[3] == "unknown" and x[7] == "name"}; unk = sorted({x[2] for x in fill if x[3] == "unknown"} - named, key=lambda w: (-len(ntx[w]), w))
        gen = collections.Counter(g for _, g in {(x[0], x[1]) for x in v})
        ok = len(est) >= MIN_EST
        pk = modal([(k, tok[w]) for w, k in est.items()]); pf = modal([(F[w], tok[w]) for w in est])
        rows.append({"slot": s, "definition": describe(s), "dev_texts": len(texts), "genres": "; ".join(f"{g} {n}" for g, n in gen.most_common()),
                     "established_types": len(est), "established_words": "; ".join(f"{w} ({k}, {F[w]}) x{len(ntx[w])}" for w, k in sorted(est.items(), key=lambda a: -len(ntx[a[0]]))),
                     "proposed_types": len(pro), "proposed_words": "; ".join(f"{w} ({k}) x{len(ntx[w])}" for w, k in sorted(pro.items(), key=lambda a: -len(ntx[a[0]]))),
                     "unknown_types": len(unk), "unknown_words": "; ".join(f"{w} x{len(ntx[w])}" for w in unk),
                     "name_types_per_glosser": len(named), "share_of_filler_tokens_read_as_names": round(sum(x[7] == "name" for x in fill) / len(fill), 3),
                     "testable": "yes" if ok else "no"})
        if ok:
            pred.append({"slot": s, "predicted_kind": pk, "kind_share_dev": round(sum(k == pk for k in est.values()) / len(est), 3), "predicted_field": pf,
                         "field_share_dev": round(sum(F[w] == pf for w in est) / len(est), 3), "established_types_dev": len(est)})
            dump[s] = {"established": {w: [k, F[w], tok[w], len(ntx[w])] for w, k in est.items()}, "proposed": {w: [k, F.get(w, ""), tok[w], len(ntx[w])] for w, k in pro.items()},
                       "unknown": {w: len(ntx[w]) for w in unk}, "names": sorted(named)}
    for name, R in (("slots.csv", rows), ("predictions.csv", pred)):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, fieldnames=list(R[0])); w.writeheader(); w.writerows(R)
    json.dump({"fixed_neighbours": sorted(K), "testable": dump}, open(HERE / "slots_dev.json", "w"), ensure_ascii=False, indent=1)
    print(len(rows), "slots;", len(pred), "testable;", "candidate frames", len(S))
    for p in pred: print(p)


if __name__ == "__main__": main()
