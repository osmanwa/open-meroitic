"""Hostile review of the category classifier (leakage) and of the OCR error rate (conventions)."""
import sys
from src.inference.categories import *
def cvm(T, K, n=5, **k): r = [macro(*cv(T, K, seed=s, **k)[:2]) for s in range(n)]; return round(float(np.mean(r)), 3)
def rawtable(C):
    """what an unknown word gets: key = stem only, no variant merging, no glosser"""
    T = {}
    for r, i, w, s, f in tokens(C):
        t = T.setdefault(s, {"f": collections.Counter(), "n": 0, "sites": set(), "ids": set(), "e": LEX.get(s) or LEX.get(w), "forms": collections.Counter()})
        t["f"].update(set(f)); t["n"] += 1; t["ids"].add(r["id"]); t["forms"][w] += 1
    return T
def cat():
    C = core(); T = table(C); K = known(T); print("as published", len(K), cvm(T, K))
    # singletons: tokens per word, known vs unknown
    print("median tokens known", np.median([T[k]["n"] for k in K]), "unknown", np.median([t["n"] for k, t in T.items() if not t["e"]]))
    P = np.zeros(len(K)); y = None
    for s in range(5): y, p, _ = cv(T, K, seed=s); P += (p == y) / 5
    n = np.array([T[k]["n"] for k in K]); print("recall by frequency", {f"{a}-{b}": (int(((n >= a) & (n < b)).sum()), round(float(P[(n >= a) & (n < b)].mean()), 2)) for a, b in ((1, 2), (2, 3), (3, 6), (6, 20), (20, 999))})
    R = rawtable(C); KR = known(R); print("stem only, no merging", len(KR), cvm(R, KR), "3+ tokens", len([k for k in KR if R[k]["n"] >= 3]), cvm(R, [k for k in KR if R[k]["n"] >= 3]))
    # words AND texts held out: train on half the texts, test unseen words in the other half
    out = []; maj = []; null = []
    for s in range(12):
        q = np.random.default_rng(s); fl = q.random(len(C)) < .5; A, B = rawtable([r for r, f in zip(C, fl) if f]), rawtable([r for r, f in zip(C, fl) if not f]); ka, kb = known(A), known(B)
        pre = sorted({k[:4] for k in kb}); q.shuffle(pre)
        Y, Z, N = [], [], []
        for f in range(5):
            h = set(pre[f::5]); te = [k for k in kb if k[:4] in h]; tr = [k for k in ka if k[:4] not in h]; V = vocab_of(A, tr); yt = np.array([KIND[A[k]["e"]["kind"]] for k in tr]); XA, XB = matrix(A, tr, V), matrix(B, te, V)
            Y += [KIND[B[k]["e"]["kind"]] for k in te]; Z += list(lr().fit(XA, yt).predict(XB)); N += list(lr().fit(XA, q.permutation(yt)).predict(XB))
        out.append(macro(np.array(Y), np.array(Z))); null.append(macro(np.array(Y), np.array(N)))
    print("new words in new texts, stem only: macro", round(float(np.mean(out)), 3), "range", round(min(out), 3), round(max(out), 3), "null", round(float(np.mean(null)), 3), round(max(null), 3))
    print("known words glossed by their slot (ending in title or place slot) - end feature only:", cvm(T, K, drop=("w", "e-", "e1", "e2", "slot", "genre", "pos", "len")), "context only:", cvm(T, K, drop=("end=", "len")))
    # near-duplicate text families: remove texts sharing >=50% of word trigrams with an earlier text
    seen, keep = [], []
    for r in C:
        g = set(zip(r["words"], r["words"][1:])); 
        if len(g) >= 3 and any(len(g & h) >= .4 * min(len(g), len(h)) for h in seen if len(h) >= 3): continue
        seen.append(g); keep.append(r)
    D = rawtable(keep); KD = known(D); print("near-parallel texts dropped", len(C) - len(keep), "words", len(KD), "macro", cvm(D, KD))
def align(a, b):
    n, m = len(a), len(b); D = np.zeros((n + 1, m + 1), int); D[:, 0] = range(n + 1); D[0] = range(m + 1)
    for i in range(1, n + 1):
        for j in range(1, m + 1): D[i, j] = min(D[i-1, j-1] + (a[i-1] != b[j-1]), D[i-1, j] + 1, D[i, j-1] + 1)
    i, j, o = n, m, []
    while i or j:
        if i and j and D[i, j] == D[i-1, j-1] + (a[i-1] != b[j-1]): i -= 1; j -= 1; o.append((a[i], b[j]))
        elif i and D[i, j] == D[i-1, j] + 1: i -= 1; o.append((a[i], "-"))
        else: j -= 1; o.append(("-", b[j]))
    return o[::-1]
def local(a, b):
    """best stretch of a for all of b (free ends in a), as in the audit"""
    n = len(a); prev = [0] * (n + 1)
    for j in range(1, len(b) + 1):
        cur = [j]
        for i in range(1, n + 1): cur.append(min(prev[i-1] + (a[i-1] != b[j-1]), prev[i] + 1, cur[-1] + 1))
        prev = cur
    return min(prev)
def ocr():
    rows = []
    for r in inscriptions():
        t = {}
        for x in r["readings"]: t.setdefault(x["tier"], x)
        if "ocr" in t and "edition" in t:
            a, b = letters(t["edition"]["text"]), letters(t["ocr"]["text"])
            if len(a) >= 8 and b: rows.append((r["id"], a, b, t["edition"]["text"], t["ocr"]["text"]))
    A = sum(len(a) for _, a, *_ in rows); B = sum(len(b) for _, _, b, *_ in rows)
    fold = {"identity": lambda s: s, "x=h": lambda s: s.replace("x", "h"), "x and h SWAPPED in ocr": None, "no word-initial/any a": lambda s: s.replace("a", ""), "x=h, no a": lambda s: s.replace("x", "h").replace("a", ""),
            "x=h, no a, no e": lambda s: re.sub("[ae]", "", s.replace("x", "h")), "vowel i=y=e=o": lambda s: re.sub("[iyo]", "e", s), "control: t=k": lambda s: s.replace("k", "t"), "control: l=r": lambda s: s.replace("r", "l"), "control: no o": lambda s: s.replace("o", ""), "d=t": lambda s: s.replace("d", "t")}
    sw = str.maketrans("xh", "hx")
    for k, f in fold.items():
        P = [((a, b.translate(sw)) if f is None else (f(a), f(b))) for _, a, b, *_ in rows]; P = [(a, b) for a, b in P if a and b]
        print(f"{k:28s} full {sum(lev(a, b) for a, b in P) / sum(len(a) for a, _ in P):.3f}  local {sum(local(a, b) for a, b in P) / sum(len(b) for _, b in P):.3f}")
    c = collections.Counter(); 
    for _, a, b, *_ in rows: c.update(p for p in align(a, b) if p[0] != p[1])
    tot = sum(c.values()); print("texts", len(rows), "signs", A, "ocr signs", B, "errors", tot, "deletions", sum(v for (x, y), v in c.items() if y == "-") / tot, "insertions", sum(v for (x, y), v in c.items() if x == "-") / tot); print([(p, n, round(n / tot, 3)) for p, n in c.most_common(24)])
    e = sorted(((lev(a, b) / len(a), i, len(a), len(b)) for i, a, b, *_ in rows), reverse=True); print("worst", e[:25]); bad = [x for x in e if x[0] > .6]; print(">60% error texts", len(bad), "share of errors", sum(x[0] * x[2] for x in bad) / tot, "rate without them", (tot - sum(x[0] * x[2] for x in bad)) / (A - sum(x[2] for x in bad)))
    # reversed line order test
    imp = 0
    for i, a, b, ta, tb in rows:
        ls = [letters(p) for p in tb.split("/")]
        if len(ls) > 1 and lev(a, "".join(ls[::-1])) < lev(a, b) - 3: imp += 1; print("line order better reversed", i)
    ed = [len(a) for _, a, *_ in rows]; print("OCR shorter than 80% of edition:", np.mean([len(b) < .8 * len(a) for _, a, b, *_ in rows]))
if __name__ == "__main__": (cat if sys.argv[1] == "cat" else ocr)()
