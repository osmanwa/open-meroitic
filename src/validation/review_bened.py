"""Hostile review of the -hte claim, the -bx number claim and REM 0407."""
from src.inference.benediction import *
I = instances(); C = {r["id"]: r for r in core()}
def end(v):
    if re.search(r"k(e?)(te|to)(se)?$", v): return "k-te"
    if re.search(r"ke?se$|ke$|k$", v): return "k-only"
    if re.search(r"te(se)?$", v): return "te"
    if re.search(r"to$", v): return "to"
    return "bare"
def main():
    print("ALL texts, verb root x ending"); t = collections.Counter(); ex = collections.defaultdict(list)
    for x in I:
        v = x["verb"]; root = "he" if re.search(r"(ps|pis|pes|pw|y|bs)[io]*h(?!ol)", v) else "xr" if re.search(r"xr", v) else "hol" if "hol" in v or "hlk" in v else "tx" if "tx" in v else "other"
        b = "pl" if re.search(r"b[hx]?e?(k|te|$)", v) else "sg"; t[root, b, end(v)] += 1; ex[root, b, end(v)].append((x["id"], v))
    for k, n in sorted(t.items()): print("  ", k, n, ex[k][:6] if n < 25 else "")
    by = collections.defaultdict(dict)
    for x in I: by[x["id"]].setdefault(x["food"], x["verb"])
    hte = [i for i, d in by.items() if re.search(r"hte$", d.get("water", ""))]
    print("water in -hte:", len(hte)); 
    for f in ("bread", "xmlol"): print("  same text", f, collections.Counter(end(by[i][f]) if f in by[i] else "missing" for i in hte))
    hk = [i for i, d in by.items() if re.search(r"h(e)?k(e)?te$", d.get("water", ""))]
    for f in ("bread", "xmlol"): print("  -hekete texts,", f, collections.Counter(end(by[i][f]) if f in by[i] else "missing" for i in hk))
    # reduction k / ke inside the bread verb by water ending (is it only a general late / early lengthening?)
    print("  bread kte vs kete:", {n: collections.Counter("kte" if re.search("[^e]kte", by[i].get("bread", "")) else "kete" if "kete" in by[i].get("bread", "") else "-" for i in s) for n, s in (("hte", hte), ("hekete", hk))})
    # h e x: is a trace of -x(e)- seen, which Rilly's analysis needs?
    print("  water verbs with x or hx after root:", [(x["id"], x["verb"]) for x in I if x["food"] == "water" and re.search(r"h[ex]?x|oxte|ihx", x["verb"])])
    print("  words with -xte / -hte / -xrte / -xrte-like in whole corpus:", {p: collections.Counter(w for r in C.values() for w in r["words"] if re.search(p, w)).most_common(14) for p in ("[^b]xte$", "xrte", "hte$", "bxte$", "holte", "rte$")})
    print("\n-bx exceptions")
    a = {}; b = collections.defaultdict(list)
    for x in I: a[x["id"]] = x["n"]; b[x["id"]].append(x["verb"])
    for i, n in a.items():
        pl = any(re.search(r"b[hx]?e?(k|te|$)|bx", v) for v in b[i])
        if (n >= 2) != pl or n >= 2:
            print("  ", "EXC" if (n >= 2) != pl else "ok ", i, n, [("+".join(p["name"])) for p in people(C[i]) if p["role"] == "deceased"], b[i], "| born", sum(p["role"] == "mother" for p in people(C[i])), "beg", sum(p["role"] == "father" for p in people(C[i])))
if __name__ == "__main__": main()
