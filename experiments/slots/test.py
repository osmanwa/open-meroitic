"""Tasks 8 and 9. The sealed slot test. Plan: prereg/2026-12-29_slots.md.
    board/run.sh .venv/bin/python experiments/slots/test.py control    # dev only: hide each established word, predict it from the rest of its slot
    board/run.sh .venv/bin/python experiments/slots/test.py heldout    # once: the predictions in predictions.csv against the held-out texts
"""
import collections, csv, json, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from slotlib import load, occurrences, fields, ident, HERE, SEED
from slots import modal, collect
NPERM = 5000
stratum = lambda n: 0 if n == 1 else 1 if n < 5 else 2


def holm(ps):
    """Holm-adjusted p values, in the order given."""
    o = sorted(range(len(ps)), key=lambda i: ps[i]); out = [0.0] * len(ps); run = 0.0
    for r, i in enumerate(o): run = max(run, min(1.0, ps[i] * (len(ps) - r))); out[i] = run
    return out


def side(name, slots, keys):
    """Per slot: {type: tokens} for established fillers, and the population of established types with their text counts."""
    T = load(name); S = collect(T, keys); pop = collections.defaultdict(set); fill = {}
    for r in T:
        for d in r["ds"]:
            b = ident(d["form"])
            if b[1] == "established": pop[b[0]].add(r["id"])
    for s in slots:
        c = collections.Counter(); 
        for x in S.get(s, []):
            if x[3] == "established": c[x[2]] += 1; pop[x[2]].add(x[0])
        fill[s] = dict(c)
    return T, S, fill, {w: len(v) for w, v in pop.items()}


def shuffles(pop, lab, rng):
    """Yield label tables with labels permuted among types inside each frequency stratum."""
    groups = collections.defaultdict(list)
    for w in sorted(pop): groups[stratum(pop[w])].append(w)
    for _ in range(NPERM):
        out = {}
        for g in groups.values():
            p = rng.permutation(len(g))
            for i, w in enumerate(g): out[w] = lab[g[p[i]]]
        yield out


def loo(fill, lab, j):
    """Hide each type in turn; predict the commonest label of the others. Returns hits and trials per slot."""
    res = {}
    for s, c in fill.items():
        h = 0
        for w in c: h += modal([(lab[v][j], c[v]) for v in c if v != w]) == lab[w][j]
        res[s] = (h, len(c))
    return res


def labels(pop, F):
    from slotlib import LEX
    return {w: (LEX[w]["kind"], F[w]) for w in pop}


def control():
    dev = json.load(open(HERE / "slots_dev.json")); keys = set(dev["fixed_neighbours"]); slots = sorted(dev["testable"]); F = fields()
    T, S, fill, pop = side("dev", slots, keys); lab = labels(pop, F); rng = np.random.default_rng(SEED); out = {"slots": len(slots), "established_types_dev": len(pop), "permutations": NPERM}
    obs = [loo(fill, lab, j) for j in (0, 1)]; nul = [[], []]; per = [collections.Counter(), collections.Counter()]
    for sh in shuffles(pop, lab, rng):
        for j in (0, 1):
            r = loo(fill, sh, j); nul[j].append(sum(h for h, _ in r.values()))
            for s in slots: per[j][s] += r[s][0] >= obs[j][s][0]
    for j, name in ((0, "kind"), (1, "field")):
        n = sum(t for _, t in obs[j].values()); h = sum(x for x, _ in obs[j].values()); base = collections.Counter(l[j] for l in lab.values()).most_common(1)[0]
        bh = sum(lab[w][j] == base[0] for c in fill.values() for w in c)
        ps = [(1 + per[j][s]) / (1 + NPERM) for s in slots]; hp = holm(ps)
        out[name] = {"pairs": n, "hits": h, "accuracy": h / n, "null_mean_accuracy": float(np.mean(nul[j])) / n, "p": (1 + sum(x >= h for x in nul[j])) / (1 + NPERM),
                     "baseline_label": base[0], "baseline_accuracy": bh / n,
                     "per_slot": {s: {"hits": obs[j][s][0], "n": obs[j][s][1], "p": ps[i], "p_holm": hp[i]} for i, s in enumerate(slots)}}
    json.dump(out, open(HERE / "control.json", "w"), indent=1)
    for name in ("kind", "field"):
        o = out[name]; print(name, {k: v for k, v in o.items() if k != "per_slot"}); print("  slots passing Holm 0.05:", [s for s, v in o["per_slot"].items() if v["p_holm"] < .05])


def heldout():
    if (HERE / "heldout.json").exists(): sys.exit("the held-out test has been run; it runs once")
    dev = json.load(open(HERE / "slots_dev.json")); keys = set(dev["fixed_neighbours"]); slots = sorted(dev["testable"]); F = fields(); ctl = json.load(open(HERE / "control.json"))
    P = {r["slot"]: (r["predicted_kind"], r["predicted_field"]) for r in csv.DictReader(open(HERE / "predictions.csv"))}
    T, S, fill, pop = side("heldout", slots, keys); lab = labels(pop, F); rng = np.random.default_rng(SEED + 1)
    new = {s: [w for w in fill[s] if w not in dev["testable"][s]["established"]] for s in slots}
    def score(L, j):
        strict = sum(L[w][j] == P[s][j] for s in slots for w in new[s]); per = {s: sum(L[w][j] == P[s][j] for w in fill[s]) for s in slots}
        return strict, per
    obs = [score(lab, j) for j in (0, 1)]; nul = [[], []]; per = [collections.Counter(), collections.Counter()]
    for sh in shuffles(pop, lab, rng):
        for j in (0, 1):
            a, b = score(sh, j); nul[j].append(a)
            for s in slots: per[j][s] += b[s] >= obs[j][1][s]
    out = {"heldout_texts": len(T), "established_types_heldout": len(pop), "permutations": NPERM, "strict_pairs": sum(len(v) for v in new.values())}
    big = [s for s in slots if len(fill[s]) >= 3]
    for j, name in ((0, "kind"), (1, "field")):
        ps = [(1 + per[j][s]) / (1 + NPERM) for s in big]; hp = holm(ps); n = out["strict_pairs"]
        out[name] = {"strict_hits": obs[j][0], "strict_pairs": n, "strict_accuracy": obs[j][0] / n if n else None, "strict_null_mean": float(np.mean(nul[j])), "strict_p": (1 + sum(x >= obs[j][0] for x in nul[j])) / (1 + NPERM),
                     "per_slot": {s: {"predicted": P[s][j], "hits": obs[j][1][s], "n": len(fill[s]), "new_types": {w: lab[w][j] for w in new[s]}, "all_types": {w: lab[w][j] for w in fill[s]},
                                      "p": ps[big.index(s)] if s in big else None, "p_holm": hp[big.index(s)] if s in big else None,
                                      "control_p_holm": ctl[name]["per_slot"][s]["p_holm"]} for s in slots}}
    hp = holm([out["kind"]["strict_p"], out["field"]["strict_p"]]); out["kind"]["strict_p_holm"], out["field"]["strict_p_holm"] = hp
    surv = [s for s in slots if ctl["kind"]["per_slot"][s]["p_holm"] < .05 and (out["kind"]["per_slot"][s]["p_holm"] or 1) < .05]
    out["method_passes_kind"] = bool(out["strict_pairs"] >= 10 and hp[0] < .05 and ctl["kind"]["p"] < .05 and ctl["kind"]["accuracy"] > ctl["kind"]["baseline_accuracy"])
    out["method_passes_field"] = bool(out["strict_pairs"] >= 10 and hp[1] < .05 and ctl["field"]["p"] < .05 and ctl["field"]["accuracy"] > ctl["field"]["baseline_accuracy"])
    out["slots_passing_control_and_heldout_kind"] = surv
    # unknown words in the surviving slots, both sides of the split, at least two texts in the slot, not read as a name by the glosser
    Td, Sd = load("dev"), None; Sd = collect(Td, keys); cand = []
    for s in surv:
        tx, nm = collections.defaultdict(set), set()
        for x in Sd.get(s, []) + S.get(s, []):
            if x[3] == "unknown":
                tx[x[2]].add(x[0])
                if x[7] == "name": nm.add(x[2])
        fok = ctl["field"]["per_slot"][s]["p_holm"] < .05 and (out["field"]["per_slot"][s]["p_holm"] or 1) < .05
        for w, t in sorted(tx.items(), key=lambda a: -len(a[1])):
            if len(t) >= 2 and w not in nm: cand.append({"word": w, "slot": s, "texts": sorted(t), "predicted_kind": P[s][0], "predicted_field": P[s][1] if fok else "", "field_supported": fok})
    out["candidates"] = cand
    json.dump(out, open(HERE / "heldout.json", "w"), indent=1, ensure_ascii=False)
    for name in ("kind", "field"): print(name, {k: v for k, v in out[name].items() if k != "per_slot"})
    print({k: v for k, v in out.items() if k not in ("kind", "field", "candidates")}); print(len(cand), "candidates")


if __name__ == "__main__": {"control": control, "heldout": heldout}[sys.argv[1]]()
