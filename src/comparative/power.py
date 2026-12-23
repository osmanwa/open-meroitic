"""Could the comparison test see a real relationship? Put known relatives in Meroitic's place with the same concepts.
Then a second Meroitic test on the fuller reconstructed lists (Rilly 2010 via Wiktionary)."""
from src.comparative.relatives import *
def z(a, b, reps=3000):
    cs = [c for c in a if c in b]; n = len(cs)
    A = np.array([[max(sim(x, y) for x in a[p] for y in b[q]) for q in cs] for p in cs]); o = np.trace(A) / n
    nul = A[np.arange(n), np.array([rng.permutation(n) for _ in range(reps)])].mean(1); return float((o - nul.mean()) / nul.std()), n, float((1 + (nul >= o).sum()) / (reps + 1))
def main():
    L, W = load(); con = list(M); out = {"known_relatives": []}
    get = lambda l, cs: {c: W[l][c] for c in cs if W[l].get(c)}
    N = [l for l in W if L[l]["classification_wals"] in ("ESu.NUBIAN", "ESu.NARA", "ESu.TAMAN", "ESu.NYIMANG")]; full = sorted({c for l in N for c in W[l]}); sub = lambda l: L[l]["classification_wals"][4:]
    for cs, tag in ((con, "same 14 concepts"), (full, "all concepts")):
        R = collections.defaultdict(list)
        for i, a in enumerate(N):
            for b in N[i+1:]:
                x, y = get(a, cs), get(b, cs); n = len(set(x) & set(y))
                if n >= 6: q = z(x, y, 300); R["within one branch" if sub(a) == sub(b) else "between branches"].append(q)
        for k, v in R.items(): out["known_relatives"].append({"lists": tag, "pairs": k, "n_pairs": len(v), "mean_concepts": float(np.mean([t[1] for t in v])), "mean_z": float(np.mean([t[0] for t in v])), "detected_at_p05": float(np.mean([t[2] <= .05 for t in v]))})
    # reconstructed lists
    d = json.load(open(ROOT / "vendor/richardsondx_meroitic-decipherment/data/asjp-nes-comparative.json"))["concepts"]
    MER = {"water": "ato", "man": "abr", "woman": "kdi", "dog": "wle", "foot": "st", "big": "lh", "good": "mlo", "kill": "ked", "give": "l", "meat": "asr", "earth": "adb", "eat": "xr", "drink": "h", "milk": "yer", "sister": "kdise", "brother": "wi", "child": "mte", "mother": "ste", "love": "tke", "like": "tke", "take": "are", "god": "mk", "gold": "nbr", "cow": "dime", "bread": "at", "boy": "ar", "bull": "xlbi", "life": "pwrite", "land": "adb", "wife": "sem"}
    cls = {**CA, "ɲ": "N", "ŋ": "N", "ɟ": "S", "ʃ": "S", "ɖ": "T", "ɗ": "T", "ɽ": "R", "c": "S", "h": "K", "ʈ": "T"}
    out["reconstructed"] = {}
    for br in ("proto_nubian", "proto_taman", "proto_nyima"):
        a, b = {}, {}
        for r in d:
            g = re.split(r"[ ,;/(]", r["english_gloss"].replace("to ", "").strip())[0].lower(); fs = [skel(f, cls) for f in re.findall(r"\*([^\s;,/()~]+)", r.get(br) or "")]; fs = [f for f in fs if f]
            if g in MER and fs: a[g] = {skel(MER[g], CM)}; b.setdefault(g, set()).update(fs)
        if len(a) >= 5: q = z(a, b); out["reconstructed"][br] = {"z": q[0], "concepts": q[1], "p": q[2], "words": sorted(a)}
    out["contact_languages"] = []                     # Egyptian and Coptic lists hold only 3 of these words, too few to test
    for l in ("BEDJA_BEDAWI", "COPTIC", "LATE_EGYPTIAN"):
        b = get(l, con); a = {c: {skel(M[c][0], CM)} for c in b}; out["contact_languages"].append([l, len(b), z(a, b) if len(b) >= 6 else None])
    save("comparative_power", out); print(json.dumps(out, ensure_ascii=False, indent=0))
if __name__ == "__main__": main()
