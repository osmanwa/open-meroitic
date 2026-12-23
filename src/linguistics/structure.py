"""Corpus statistics on the core texts: signs, words, order, repetition, clustering. -> reports/structure.json"""
import math, numpy as np
from src.preprocessing.corpus import *
CL = lambda d: {"established": d["kind"] or "word", "proposed": d["kind"] or "word"}.get(d["status"], d["status"])
def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())
def clean(w): return re.fullmatch(r"[a-z]+", w) is not None
def main():
    C = core(); R = {}; rng = np.random.default_rng(SEED)
    T = [w for r in C for w in r["words"]]; ok = [w for w in T if clean(w)]; f = collections.Counter(ok)
    R["tokens"], R["types"], R["hapax_types"], R["undamaged_tokens"] = len(T), len(set(T)), sum(v == 1 for v in f.values()), len(ok)
    # sign level (alphasyllabary units: ne se te to are single signs)
    S = [re.findall(r"ne|se|te|to|[a-z]", w) for w in ok]; uni = collections.Counter(x for s in S for x in s)
    bi = collections.Counter((a, b) for s in S for a, b in zip(["#"] + s, s + ["#"])); pre = collections.Counter(a for (a, b), v in bi.items() for _ in range(v))
    R["sign_entropy"] = H(uni); R["sign_entropy_given_previous"] = H(bi) - H(pre)
    R["signs"] = uni.most_common(); R["first_sign"] = collections.Counter(s[0] for s in S).most_common(12); R["last_sign"] = collections.Counter(s[-1] for s in S).most_common(12)
    R["sign_ngrams"] = {n: [("".join(k), v) for k, v in collections.Counter(tuple(s[i:i+n]) for s in S for i in range(len(s) - n + 1)).most_common(15)] for n in (2, 3, 4)}
    # words
    R["frequent"] = f.most_common(40); big = collections.Counter(); left = collections.Counter(); right = collections.Counter()
    for r in C:
        for a, b in zip(r["words"], r["words"][1:]):
            if clean(a) and clean(b): big[a, b] += 1; left[a] += 1; right[b] += 1
    N = sum(big.values()); R["word_entropy"] = H(f); R["word_entropy_given_previous"] = H(big) - H(left)
    def g2(a, b):
        k = big[a, b]; o = [[k, left[a] - k], [right[b] - k, N - left[a] - right[b] + k]]; t = 0
        for i in (0, 1):
            for j in (0, 1):
                e = sum(o[i]) * (o[0][j] + o[1][j]) / N; t += o[i][j] * math.log(o[i][j] / e) if o[i][j] else 0
        return 2 * t
    R["collocations"] = [[a, b, v, round(math.log2(v * N / left[a] / right[b]), 2), round(g2(a, b), 1), round(v / left[a], 2)] for (a, b), v in sorted(((k, v) for k, v in big.items() if v >= 3), key=lambda x: -g2(*x[0]))[:60]]
    rep = collections.defaultdict(set)
    for r in C:
        w = r["words"]
        for n in (3, 4, 5, 6):
            for i in range(len(w) - n + 1):
                if all(map(clean, w[i:i+n])): rep[tuple(w[i:i+n])].add(r["id"])
    R["repeated_phrases"] = [[" ".join(k), len(v), sorted(v)[:12]] for k, v in sorted(rep.items(), key=lambda x: (-len(x[1]) * len(x[0]))) if len(v) >= 3][:60]
    # order of clause types and of modifiers (reported on known words, so it checks the frame, it does not discover it)
    order = collections.Counter(); adj = collections.Counter(); titles = collections.Counter()
    for r in C:
        cl = [c["type"] for c in G.translate([dict(d) for d in r["ds"]]) if c["type"] in ("invocation", "this is", "born", "begotten", "blessing")]
        seq = [x for i, x in enumerate(cl) if i == 0 or cl[i-1] != x]
        for i, a in enumerate(seq):
            for b in seq[i+1:]:
                if a != b: order[a, b] += 1
        ds = r["ds"]
        for a, b in zip(ds, ds[1:]):
            ka, kb = CL(a), CL(b)
            if "adjective" in (ka, kb): adj[ka, kb] += 1
            if ka == "title" and kb in ("god", "place") or kb == "title" and ka in ("god", "place"): titles[ka, kb] += 1
    R["clause_order"] = [[a, b, order[a, b], order[b, a]] for a, b in order if order[a, b] >= order[b, a] and order[a, b] > 9]
    R["adjective_neighbours"] = [[*k, v] for k, v in adj.most_common(12)]; R["title_neighbours"] = [[*k, v] for k, v in titles.items()]
    # clustering of texts on sign trigrams, scored against genre and site
    from sklearn.feature_extraction.text import TfidfVectorizer; from sklearn.cluster import KMeans; from sklearn.metrics import adjusted_mutual_info_score as ami
    L = [r for r in C if r["letters"] >= 30]; X = TfidfVectorizer(analyzer="char", ngram_range=(3, 3), min_df=3, sublinear_tf=True).fit_transform([" ".join(r["words"]) for r in L])
    genre = [r["kind"].split("(")[0].strip() or "unknown" for r in L]; s = [site(r) for r in L]
    for k in (2, 4, 8):
        lab = KMeans(k, n_init=10, random_state=SEED).fit_predict(X); nul = [ami(rng.permutation(genre), lab) for _ in range(200)]
        R.setdefault("clusters", []).append({"k": k, "n": len(L), "ami_genre": ami(genre, lab), "ami_site": ami(s, lab), "null_genre_max": max(nul), "make_up": [[int(c), collections.Counter(g for g, l in zip(genre, lab) if l == c).most_common(3)] for c in range(k)]})
    # can a simple model restore a hidden word? leave one text out; this measures formula, not meaning
    big_by = [(r["id"], ["#"] + r["words"] + ["#"]) for r in C]; tri, bl, br, un = (collections.defaultdict(collections.Counter) for _ in range(4))
    def add(w, s):
        for i in range(1, len(w) - 1):
            if clean(w[i]): tri[w[i-1], w[i+1]][w[i]] += s; bl[w[i-1]][w[i]] += s; br[w[i+1]][w[i]] += s; un[0][w[i]] += s
    for _, w in big_by: add(w, 1)
    hit = collections.defaultdict(list)
    for (i, w), r in zip(big_by, C):
        add(w, -1); top = [x for x, _ in un[0].most_common(5)]; gk = "epitaph" if "funer" in r["kind"].lower() else "other"
        for j in range(1, len(w) - 1):
            if not clean(w[j]): continue
            sc = collections.Counter()
            for c, k in ((tri[w[j-1], w[j+1]], 8), (bl[w[j-1]], 1), (br[w[j+1]], 1)):
                n = sum(v for v in c.values() if v > 0)
                for x, v in c.items():
                    if v > 0: sc[x] += k * v / (n + 1)
            best = [x for x, _ in sc.most_common(5)]
            for g in (gk, "all"): hit[g].append((best[:1] == [w[j]], w[j] in best, top[0] == w[j], w[j] in top))
        add(w, 1)
    R["restoration"] = {g: {"n": len(v), **dict(zip(("top1", "top5", "frequency_top1", "frequency_top5"), np.mean(v, 0).round(3).tolist()))} for g, v in hit.items()}
    save("structure", R); print({k: R[k] for k in ("tokens", "types", "hapax_types", "sign_entropy", "sign_entropy_given_previous", "word_entropy", "word_entropy_given_previous", "clause_order", "adjective_neighbours", "title_neighbours", "clusters", "restoration")}); print(R["collocations"][:15], R["repeated_phrases"][:12])
if __name__ == "__main__": main()
