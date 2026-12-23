"""Where does the -k- of the benediction ending -k(e)te go? Tested on the sound before the ending, not on the verb.
Prediction (blind reader, before counting): k is lost directly after h or x, kept after r, l or a vowel. -> reports/k_loss.json"""
from src.inference.benediction import *
from src.inference.benediction import instances
def main():
    I = instances(); tab = collections.defaultdict(collections.Counter); ex = collections.defaultdict(collections.Counter); rows = []
    for x in I:
        m = re.fullmatch(r"(.*?)(kete|kte|ke|k|te|to)(se)?", x["verb"])
        if not m or not m[1]: continue
        prev = m[1][-1]; prev = "e" if prev == "e" else prev; e = m[2]; form = "bx" if re.search("bx?$|bxe$", m[1]) else "simple"
        tab[prev][e] += 1; ex[prev, e][x["verb"]] += 1; rows.append((x["id"], x["site"], x["food"], prev, e, form))
    for p, c in sorted(tab.items(), key=lambda t: -sum(t[1].values())): print(p, dict(c), {e: ex[p, e].most_common(5) for e in c})
    # each text once per environment
    K = {(i, p in "hx", e.startswith("k")) for i, s, f, p, e, fo in rows if p in "hxrl" and e in ("kte", "kete", "te")}
    n = collections.Counter((a, b) for _, a, b in K); t = [[n[True, False], n[True, True]], [n[False, False], n[False, True]]]
    # same text, water verb without k beside bread verb with k
    by = collections.defaultdict(dict)
    for i, s, f, p, e, fo in rows: by[i][f] = (p, e, fo)
    pair = collections.Counter((("".join(v["water"][:2]), v["water"][2]), ("".join(v["bread"][:2]), v["bread"][2])) for v in by.values() if "water" in v and "bread" in v)
    sites = collections.Counter((s, p + e) for i, s, f, p, e, fo in rows if p in "hxe")
    o = {"after_sound": {p: dict(c) for p, c in tab.items()}, "examples": {f"{p}|{e}": c.most_common(6) for (p, e), c in ex.items()}, "texts_h_x_vs_r_l": t, "fisher_p": fisher_exact(t)[1],
         "pairs_water_bread": [[a[0], a[1], b[0], b[1], n] for (a, b), n in pair.most_common()], "sites": [[*k, v] for k, v in sites.most_common()]}
    save("k_loss", o); print(t, o["fisher_p"]); print(pair.most_common(30))
if __name__ == "__main__": main()
