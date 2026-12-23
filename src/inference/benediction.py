"""H-BEN: structure of the verbs in the funerary benedictions, tested against independent facts in the same text."""
from src.preprocessing.corpus import *
import numpy as np
from scipy.stats import fisher_exact
def instances():
    I = []
    for r in core():
        P = people(r); nd = sum(p["role"] == "deceased" for p in P); sex = {s for p in P if p["role"] == "deceased" for s in p["sex"]}
        ws = r["words"]; i = 0
        while i < len(ws):
            w = ws[i]; k = None
            if w in ("ato", "yeto", "ate") and i + 2 < len(ws) and ws[i+1] in ("mhe", "mlo"): k, j = "water", i + 2
            elif w == "at" and i + 2 < len(ws) and ws[i+1] in ("mhe", "mlo"): k, j = "bread", i + 2
            elif re.match(r"x[mb]lo", w) and w != "xmloye" and i + 1 < len(ws): k, j = "xmlol", i + 1
            elif re.match(r"xlh", w) and i + 1 < len(ws): k, j = "xlhl", i + 1
            if k:
                v = ws[j]
                if j + 1 < len(ws) and re.fullmatch(r"(bx)?(ke)?te(se)?|kete|kese|ketese", ws[j+1]): v += ws[j+1]
                if "." not in v and len(v) >= 4: I.append({"id": r["id"], "site": site(r), "food": k, "verb": v, "n": nd, "sex": "".join(sorted(sex))})
                i = j
            i += 1
    return I
V = re.compile(r"^(?P<pre>p[ios]?[ios]?s?[io]?|y[ie]?|b|h)??(?P<stem>h[eo]?|hol|xol|x[re]?r?|wi|t[xk]|x)(?P<rest>.*)$")
if __name__ == "__main__":
    I = instances(); print(len(I), collections.Counter(x["food"] for x in I))
    for f in ("water", "bread", "xmlol", "xlhl"): print(f, collections.Counter(x["verb"] for x in I if x["food"] == f).most_common(60))
    bx = lambda x: bool(re.search(r"b[xkh]|heb|(?<=[rhkxto])b$", x["verb"]))
    a = {x["id"]: (x["n"] >= 2) for x in I}; b = collections.defaultdict(bool)
    for x in I: b[x["id"]] |= bx(x)
    t = collections.Counter((a[i], b[i]) for i in a); f = fisher_exact([[t[1,1], t[1,0]], [t[0,1], t[0,0]]]); print("several deceased and a plural b", t, f)
    save("plural_recipients", {"several_deceased": {"with_b": t[1,1], "without": t[1,0]}, "one_deceased": {"with_b": t[0,1], "without": t[0,0]}, "odds_ratio": f[0], "p": f[1], "exceptions": [i for i in a if a[i] != b[i]]})
    print([(i, a[i]) for i in a if a[i] != b[i]])
    end = lambda v: next((e for e in ("ketese", "kese", "kete", "kte", "se", "te") if v.endswith(e)), "other")
    print(collections.Counter((x["site"], end(x["verb"])) for x in I)); print(collections.Counter((x["sex"], end(x["verb"])) for x in I)); print(collections.Counter((x["food"], end(x["verb"])) for x in I))
