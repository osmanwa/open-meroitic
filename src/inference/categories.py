"""Which KIND of word is an unknown word? Distributional classifier, tested blind on known words.
A tested word's meaning is hidden everywhere; the stemmer is the same for known and unknown words; one row per stem."""
from src.preprocessing.corpus import *
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import BernoulliNB
from sklearn.model_selection import StratifiedGroupKFold
rng = np.random.default_rng(SEED)
ENDS = sorted(["lowi", "lo", "low", "telowi", "telo", "teli", "tel", "te", "lebkwi", "leb", "li", "l", "selowi", "selo", "se", "lise", "liselowi", "teliselowi", "towi", "to", "qowi", "qo", "tebkwi", "telebkwi", "lw", "i"], key=len, reverse=True)
def strip(w):
    for e in ENDS:
        if w.endswith(e) and len(w) - len(e) >= 3: return w[:-len(e)], e
    return w, ""
KIND = {"title": "title", "god": "deity", "place": "place", "noun": "noun/adjective", "adjective": "noun/adjective", "verb": "verb"}
SLOT = {"born": "PARENT", "begotten": "PARENT", "relative": "KIN", "kin": "KIN"}
def tokens(C):
    for r in C:
        W = r["words"]; S = [strip(w) for w in W]; n = len(W)
        for i, w in enumerate(W):
            if "." in w or not re.fullmatch("[a-z]+", w): continue
            f = [f"end={S[i][1]}", f"genre={r['kind'][:8]}", f"len={min(len(S[i][0]), 8)}", "pos=" + ("start" if i < 2 else "end" if i >= n - 2 else "mid")]
            for o in (-2, -1, 1, 2):
                j = i + o; x = W[j] if 0 <= j < n else "#"
                f.append(f"w{o}={'NUM' if re.fullmatch('[0-9.]+', x) else x}"); f.append(f"e{o}={S[j][1] if 0 <= j < n else '#'}")
                if 0 <= j < n and r["ds"][j]["role"] in SLOT: f.append(f"slot{o}={SLOT[r['ds'][j]['role']]}")
            yield r, i, w, S[i][0], f
def table(C):
    T = {}
    for r, i, w, s, f in tokens(C):
        d = r["ds"][i]; e = LEX.get(w) or LEX.get(s) or (LEX.get(d["base"]) if d["status"] in ("established", "proposed") else None)
        key = e["form"] if e else s; t = T.setdefault(key, {"f": collections.Counter(), "n": 0, "sites": set(), "ids": set(), "e": e, "forms": collections.Counter()})
        t["f"].update(set(f)); t["n"] += 1; t["sites"].add(site(r)); t["ids"].add(r["id"]); t["forms"][w] += 1
    return T
def matrix(T, keys, vocab, drop=()):
    X = np.zeros((len(keys), len(vocab)))
    for a, k in enumerate(keys):
        for f, c in T[k]["f"].items():
            if f in vocab and not any(f.startswith(d) for d in drop): X[a, vocab[f]] = c / T[k]["n"]
    return X
lr = lambda: LogisticRegression(C=2, class_weight="balanced", max_iter=3000)
def known(T, status=("established",)): return [k for k, t in T.items() if t["e"] and t["e"]["kind"] in KIND and t["e"]["status"] in status]
def vocab_of(T, keys, m=2):
    c = collections.Counter(f for k in keys for f in T[k]["f"]); return {f: i for i, f in enumerate(sorted(f for f in c if c[f] >= m))}
def cv(T, keys, drop=(), clf=lr, seed=0, y=None, thr=False):
    y = np.array([KIND[T[k]["e"]["kind"]] for k in keys]) if y is None else y; P = np.empty(len(y), object); Q = np.zeros(len(y)); g = [k[:4] for k in keys]
    for a, b in StratifiedGroupKFold(5, shuffle=True, random_state=seed).split(np.zeros(len(y)), y, g):
        V = vocab_of(T, [keys[i] for i in a]); m = clf().fit(matrix(T, [keys[i] for i in a], V, drop), y[a]); p = m.predict_proba(matrix(T, [keys[i] for i in b], V, drop)); P[b] = m.classes_[p.argmax(1)]; Q[b] = p.max(1)
    return y, P, Q
def macro(y, P): return float(np.mean([(P[y == c] == c).mean() for c in set(y)]))
def main():
    C = core(); T = table(C); K = known(T); out = {"known_words": len(K), "tokens": sum(T[k]["n"] for k in K), "classes": collections.Counter(KIND[T[k]["e"]["kind"]] for k in K)}
    runs = [cv(T, K, seed=s) for s in range(10)]; y = runs[0][0]; acc = [float((P == y).mean()) for y, P, _ in runs]; mac = [macro(y, P) for y, P, _ in runs]
    out["accuracy"] = [float(np.mean(acc)), min(acc), max(acc)]; out["macro_recall"] = [float(np.mean(mac)), min(mac), max(mac)]; maj = max(out["classes"].values()) / len(K); out["majority_accuracy"] = maj
    votes = [collections.Counter(P[i] for _, P, _ in runs).most_common(1)[0][0] for i in range(len(K))]; ok = np.array([v == t for v, t in zip(votes, y)]); bs = [ok[rng.integers(0, len(ok), len(ok))].mean() for _ in range(3000)]; out["voted_accuracy_ci"] = [float(ok.mean()), *map(float, np.percentile(bs, [2.5, 97.5]))]
    nul = [macro(*cv(T, K, y=rng.permutation(y), seed=s)[:2]) for s in range(60)]; out["permutation_macro"] = [float(np.mean(nul)), float(max(nul))]; out["perm_p"] = (1 + sum(v >= out["macro_recall"][0] for v in nul)) / 61
    freq = np.array([[T[k]["n"], len(k)] for k in K], float); P = np.empty(len(y), object)
    for a, b in StratifiedGroupKFold(5, shuffle=True, random_state=0).split(freq, y, [k[:4] for k in K]): P[b] = lr().fit(np.log(freq[a]), y[a]).predict(np.log(freq[b]))
    out["baseline_freq_length_macro"] = macro(y, P)
    out["ablation_macro"] = {n: float(np.mean([macro(*cv(T, K, drop=d, seed=s)[:2]) for s in range(3)])) for n, d in {"without neighbouring words": ("w-", "w1", "w2"), "without own ending": ("end=",), "without neighbour endings": ("e-", "e1", "e2"), "without formula slots": ("slot",), "without genre, position, length": ("genre", "pos", "len")}.items()}
    out["naive_bayes_macro"] = float(np.mean([macro(*cv(T, K, clf=lambda: BernoulliNB(binarize=.01), seed=s)[:2]) for s in range(3)]))
    out["per_class"] = {c: {"n": int((y == c).sum()), "recall": float(np.mean([(P[y == c] == c).mean() for _, P, _ in runs])), "precision": float(np.mean([(y[P == c] == c).mean() if (P == c).any() else 0 for _, P, _ in runs]))} for c in sorted(set(y))}
    # calibration, pooled over runs
    Q = np.concatenate([q for *_, q in runs]); O = np.concatenate([P == y for _, P, _ in runs]); out["calibration"] = [[lo, float(O[(Q >= lo) & (Q < lo + .1)].mean()), int(((Q >= lo) & (Q < lo + .1)).sum())] for lo in np.arange(.2, 1, .1).round(1) if ((Q >= lo) & (Q < lo + .1)).any()]
    # hold out whole places: train on contexts of other sites, test words never seen there
    out["held_out_site"] = {}
    for s in ("Karanog", "Faras", "Meroe"):
        A, B = table([r for r in C if site(r) != s]), table([r for r in C if site(r) == s]); ka = known(A); kb = [k for k in known(B)]
        hit = 0
        for f in range(5):
            te = [k for i, k in enumerate(sorted(kb)) if i % 5 == f]; t2 = [k for k in ka if k not in te]; V = vocab_of(A, t2); m = lr().fit(matrix(A, t2, V), [KIND[A[k]["e"]["kind"]] for k in t2]); hit += sum(m.predict(matrix(B, te, V)) == [KIND[B[k]["e"]["kind"]] for k in te])
        out["held_out_site"][s] = {"n": len(kb), "accuracy": hit / len(kb), "majority": max(collections.Counter(KIND[B[k]["e"]["kind"]] for k in kb).values()) / len(kb)}
    # predictions for words without an established meaning
    V = vocab_of(T, K); m = lr().fit(matrix(T, K, V), y); names = {G.clean if False else d["form"].replace("?", "") for r in C for d in r["ds"] if d["status"] == "name"}
    U = [k for k, t in T.items() if not (t["e"] and t["e"]["status"] == "established") and t["n"] >= 3 and len(k) >= 3 and not any(f in names for f in t["forms"])]; pr = m.predict_proba(matrix(T, U, V)); rows = []
    for k, p in zip(U, pr):
        o = p.argsort()[::-1]; e = T[k]["e"]; rows.append({"word": k, "forms": " ".join(f"{a}({b})" for a, b in T[k]["forms"].most_common(6)), "n": T[k]["n"], "texts": len(T[k]["ids"]), "sites": " ".join(sorted(T[k]["sites"])), "predicted": m.classes_[o[0]], "score": round(float(p[o[0]]), 3), "second": m.classes_[o[1]], "score2": round(float(p[o[1]]), 3), "scholarly_proposal": f"{e['kind']}: {e['gloss']}" if e else "", "ids": " ".join(sorted(T[k]["ids"])[:12])})
    rows.sort(key=lambda r: -r["score"]); out["unknown_scored"] = len(rows); pv = [r for r in rows if r["scholarly_proposal"] and r["scholarly_proposal"].split(":")[0] in KIND]
    out["agreement_with_scholarly_proposals"] = [sum(KIND[r["scholarly_proposal"].split(":")[0]] == r["predicted"] for r in pv), len(pv)]
    __import__("pandas").DataFrame(rows).to_csv(REP / "category_predictions.csv", index=False); save("categories", out); print(json.dumps(out, ensure_ascii=False, default=float)); [print(r["word"], r["forms"][:60], r["n"], r["predicted"], r["score"], "|", r["scholarly_proposal"]) for r in rows[:70]]
if __name__ == "__main__": main()
