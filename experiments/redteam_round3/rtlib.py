"""Shared helpers for the red team. Own code: parent rule, name families, typed-text loader, models."""
import sys, pathlib, json, re, collections, random
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.base import words, lev, SEED, inscriptions            # noqa: E402
from src.preprocessing.corpus import core, site               # noqa: E402
import numpy as np                                             # noqa: E402
HERE = pathlib.Path(__file__).resolve().parent
TYPED = ROOT / "vendor/mnl_typed"
MO, FA = re.compile(r"^[ty]?e?dxe"), re.compile(r"^[ty]?e?rike")


def clean(n):
    return re.sub(r"(lowi|owi|eqwi)$", "", re.sub(r"[^a-z]", "", n))


def parents(ws):
    """[(name, 'mother'|'father')] by my rule: the one word directly before the filiation word."""
    out = []
    for i, w in enumerate(ws):
        if i == 0: continue
        lab = "mother" if MO.match(w) else "father" if FA.match(w) else None
        if not lab: continue
        n = clean(ws[i - 1])
        if len(n) >= 3 and not MO.match(ws[i - 1]) and not FA.match(ws[i - 1]): out.append((n, lab))
    return out


def near(a, b):
    return lev(a, b) <= max(1, .25 * min(len(a), len(b)))


def families(names):
    g = list(range(len(names)))
    def f(i):
        while g[i] != i: g[i] = g[g[i]]; i = g[i]
        return i
    for i, a in enumerate(names):
        for j in range(i):
            if abs(len(a) - len(names[j])) <= max(1, .25 * min(len(a), len(names[j]))) and near(a, names[j]): g[f(i)] = f(j)
    return [f(i) for i in range(len(names))]


def typed():
    """The typed Newsletter texts (local only). Same cleaning as described in round 3: lower case, ':' to space, other marks to space."""
    if not TYPED.exists(): return None
    R = []
    for f in sorted(TYPED.glob("reader*.jsonl")):
        for l in open(f, encoding="utf-8"):
            if not l.strip(): continue
            r = json.loads(l)
            t = re.sub(r"\s+", " ", re.sub(r"[^a-z?./ \[\]0-9]", " ", r["text"].lower().replace(":", " "))).strip()
            R.append({"id": r["id"].strip(), "site": r.get("site") or "", "reader": f.stem, "text": t, "source": r.get("source", ""), "raw": r["text"]})
    return R


def auc(y, s):
    y, s = np.asarray(y), np.asarray(s, float); p, n = s[y == 1], s[y == 0]
    return float((p[:, None] > n).mean() + .5 * (p[:, None] == n).mean())


def lr_model():
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    return make_pipeline(CountVectorizer(analyzer="char", ngram_range=(1, 3), preprocessor=_wrap, binary=True, lowercase=False),
                         LogisticRegression(C=.3, class_weight="balanced", max_iter=2000))


def _wrap(s): return "^" + s + "$"


class NB:
    """Naive Bayes, add-one smoothing, on first 1-3 and last 1-3 letters."""
    def feats(self, n): return [f"s{k}:{n[:k]}" for k in (1, 2, 3)] + [f"e{k}:{n[-k:]}" for k in (1, 2, 3)]
    def fit(self, X, y):
        self.c = {0: collections.Counter(), 1: collections.Counter()}; self.n = {0: 0, 1: 0}
        for n, l in zip(X, y):
            self.n[int(l)] += 1
            for f in self.feats(n): self.c[int(l)][f] += 1
        return self
    def score(self, X):
        out = []
        for n in X:
            s = 0.0                      # balanced prior
            for f in self.feats(n): s += np.log((self.c[1][f] + 1) / (self.n[1] + 2)) - np.log((self.c[0][f] + 1) / (self.n[0] + 2))
            out.append(s)
        return np.array(out)
