"""Hostile review: place slot (distinct lemmas, independent anchors), blind names, OCR error split, spelling features one by one against Karanog style."""
from src.inference.names_gender import *
C = core()
def main():
    par, dec = data(); seen = {}
    for d in dec: seen.setdefault(d[0], d)
    D = [d for i, d in enumerate(seen.values()) if not re.search("kdi|mkse$|dxe?ito|dxeto", d[0])]
    X = [k[0] for k in par]; y = np.array([k[1] == "mother" for k in par], int); keep = [i for i, n in enumerate(X) if min(lev(n, d[0]) for d in dec) > 1]
    for lab, S in (("all", list(seen.values())), ("without the published female elements kdi, mkse, dxeto", D)):
        m = model().fit([X[i] for i in keep], y[keep]); s = m.predict_proba([d[0] for d in S])[:, 1]; yd = np.array([d[1] == "f" for d in S], int); a = auc(yd, s)
        p = np.mean([auc(rng.permutation(yd), s) >= a for _ in range(5000)]); print("blind", lab, len(S), "f", yd.sum(), "hits", int(((s > .5) == yd).sum()), "always-female hits", yd.sum(), "auc", round(a, 3), "p", p)
    # published elements removed from the training/CV names: what is left?
    Z = [(n, l) for n, l in zip(X, y) if not re.search("r$|kdi|mkse$|dxe?ito|dxeto", n)]; Xz, yz = [a for a, _ in Z], np.array([b for _, b in Z]); fam = family(Xz)
    q = cross_val_predict(model(), Xz, yz, groups=fam, cv=GroupKFold(10), method="predict_proba")[:, 1]; print("without published elements CV auc", len(Z), round(auc(yz, q), 3))
    f = {}; [f.setdefault((g, l), []).append(n) for n, l, g in zip(Xz, yz, fam)]
    for e in ("e", "ye", "li", "te"):
        F = [any(n.endswith(e) for n in v) for (g, l), v in f.items() if l]; M = [any(n.endswith(e) for n in v) for (g, l), v in f.items() if not l]; print("  -" + e, sum(F), len(F), sum(M), len(M), fisher_exact([[sum(F), len(F) - sum(F)], [sum(M), len(M) - sum(M)]])[1])
    # same, ending -r: names written on with the formula vs written apart
    for r in C:
        for x in re.finditer(r"([a-z]+r)[ :/]*(ye)?t?e?dxe", r["text"].replace("?", "")): print("  -r before a mother formula in the raw text:", r["id"], x[0], "|", r["text"][max(0, x.start() - 30): x.end() + 10])
    # place slot with every title, any ending -te-l-; how many unknown X could be tested independently
    n = collections.Counter()
    for r in C:
        for a, b in zip(r["ds"], r["ds"][1:]):
            m = re.fullmatch(r"(.{2,}?)te(l|li|lo|lowi|leb|lebkwi)", b["form"].replace("?", ""))
            if m: n["after title" if a["kind"] == "title" else "after something else", (LEX.get(m[1]) or LEX.get(m[1] + "te") or {"kind": "unknown"})["kind"]] += 1
    print("X-te-l by preceding word and kind (tokens)", dict(n))
    print("\nye- before the parent formula")
    F = [w for r in C if "funerary" in r["kind"] for w in r["words"]]
    a = [sum(bool(re.match(p, w)) for w in F) for p in ("yet?e?dxe", "t?e?dxel", "yet?erike", "t?erikel")]; print("  mother ye-/plain", a[:2], "father ye-/plain", a[2:], fisher_exact([a[:2], a[2:]]))
    nx = [(p["role"], nm(p)) for r in C for p in people(r) if p["role"] in ("mother", "father")]
    print("  if every stranded final -ye were the prefix: mothers -ye", sum(n.endswith("ye") for r, n in nx if r == "mother"), "fathers", sum(n.endswith("ye") for r, n in nx if r == "father"))
    # does the deceased set (sexed by kin statement, no parent formula next to it in most texts) also show -e / -ye?
    d2 = {d[0]: d[1] for d in dec}; print("  deceased -e", collections.Counter((s, n.endswith("e"), n.endswith("ye")) for n, s in d2.items()))
if __name__ == "__main__": main()
