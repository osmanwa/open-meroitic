"""Does any word mark a total in the accounts? Predicted: number after it = sum of the numbers before it. -> reports/totals.json
'10 1' may be 10 + 1 or 10 and a tenth, and '1 3' may be 1.3, so both readings are tried and both are tried on shuffled numbers."""
from src.preprocessing.corpus import *
import itertools, numpy as np
rng = np.random.default_rng(SEED); isn = lambda w: re.fullmatch(r"[0-9]+", w)
def entries(w):
    E, i = [], 0
    while i < len(w):
        if isn(w[i]) and i:
            j = i
            while j < len(w) and isn(w[j]): j += 1
            E.append((w[i-1], [int(x) for x in w[i:j]])); i = j
        else: i += 1
    return E
def val(n, mode): return sum(n) if mode == "sum" else n[0] + (n[1] / 10 if len(n) > 1 else 0) if n[0] < 10 or len(n) < 2 or mode == "tenths" else sum(n)
def hits(T, mode):
    H = []
    for t, E in T.items():
        v = [val(n, mode) for _, n in E]
        for k in range(2, len(v)):
            for a in range(0, k - 1):
                if abs(sum(v[a:k]) - v[k]) < .05: H.append((t, E[k][0], a, k, v[k]))
    return H
def main():
    T = {r["id"]: entries(r["words"]) for r in core() if "document" in r["kind"] or r["id"] in ("REM_0544", "REM_1044_B", "REM_0101")}; T = {k: v for k, v in T.items() if len(v) >= 3}; out = {"texts": {k: v for k, v in T.items()}}
    for mode in ("sum", "tenths", "mixed"):
        h = hits(T, mode); nul = []
        for _ in range(2000):
            S = {}
            for t, E in T.items(): p = rng.permutation(len(E)); S[t] = [(E[i][0], E[p[i]][1]) for i in range(len(E))]
            nul.append(len(hits(S, mode)))
        rep = collections.Counter(w for w in {(x[0], x[1]) for x in h}); wd = collections.Counter(w for _, w in rep); out[mode] = {"hits": h, "expected_by_chance": float(np.mean(nul)), "p": float((1 + sum(n >= len(h) for n in nul)) / 2001), "words_fitting_in_2_texts": [w for w, n in wd.items() if n > 1]}
    save("totals", out); print(json.dumps(out, default=str)[:3500])
if __name__ == "__main__": main()
