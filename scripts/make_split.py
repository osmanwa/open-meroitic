"""Build data/splits.json: the frozen development / held-out split of the 393 reliable texts.

    python scripts/make_split.py            # write data/splits.json
    python scripts/make_split.py --check    # exit 1 if the file on disk differs from a fresh build

The unit is the text family, never the single text, so that a test cannot see a copy of its own answer.
Two texts are in one family when

  1. they are parts of one REM number (REM 0091A, B, C; REM 1044 B to E), or
  2. their letters are identical, or
  3. both have at least 8 letters, their lengths differ by at most 20%, and the edit distance between
     their letters is at most 20% of the longer one.

Rule 3 is looser than the 15% used in src/preprocessing/audit.py to find the copies that were removed
from the reliable corpus. It also ties a few short texts that share a formula and are not copies. That
is harmless: a family that is too large only moves texts together.

Families are then put in strata by kind of text and site (sites with fewer than 8 reliable texts count
as "other"), ordered inside each stratum by sha256 of the seed and the family id, and every fourth text
in that order goes to the held-out side. No random number generator is used, so the result is the same
on every machine.
"""
import collections, hashlib, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.base import inscriptions, letters, lev, SEED      # noqa: E402
from src.preprocessing.corpus import DROP, site            # noqa: E402

OUT = ROOT / "data" / "splits.json"
HELD_OUT_SHARE = 0.25
NEAR, MIN_LETTERS, SMALL_SITE = 0.20, 8, 8


def reliable():
    return sorted((r for r in inscriptions() if r["quality"] != "ocr" and r["id"] not in DROP), key=lambda r: r["id"])


def rem_number(r):
    m = re.match(r"REM_(\d{4})", r["id"])
    return m.group(1) if m else None


def bag_gap(cx, cy):
    """A lower bound on the edit distance: the letters one text has and the other lacks."""
    return max(sum((cx - cy).values()), sum((cy - cx).values()))


def families(R):
    parent = {r["id"]: r["id"] for r in R}

    def find(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a

    def join(a, b, why):
        a, b = find(a), find(b)
        if a != b: parent[max(a, b)] = min(a, b)
        reasons[frozenset((a, b))] = why

    reasons = {}; links = []
    by_rem = collections.defaultdict(list)
    for r in R:
        if rem_number(r): by_rem[rem_number(r)].append(r["id"])
    for n, ids in sorted(by_rem.items()):
        for b in ids[1:]: join(ids[0], b, "rem"); links.append([ids[0], b, "parts of one REM number", None])
    L = [(r["id"], letters(r["text"])) for r in R]; C = {i: collections.Counter(x) for i, x in L}
    for k, (a, x) in enumerate(L):
        for b, y in L[k + 1:]:
            if x and x == y:
                join(a, b, "same"); links.append([a, b, "identical letters", 0.0]); continue
            n = max(len(x), len(y))
            if min(len(x), len(y)) < MIN_LETTERS or abs(len(x) - len(y)) > NEAR * n or bag_gap(C[a], C[b]) > NEAR * n: continue
            d = lev(x, y) / n
            if d <= NEAR: join(a, b, "near"); links.append([a, b, "near-copy", round(d, 3)])
    F = collections.defaultdict(list)
    for r in R: F[find(r["id"])].append(r["id"])
    return {k: sorted(v) for k, v in sorted(F.items())}, links


def genre(r):
    k = (r["kind"] or "unknown").split(" (")[0]
    return "unknown" if k == "non-funerary" else k


def build():
    R = reliable(); by_id = {r["id"]: r for r in R}
    F, links = families(R)
    n_site = collections.Counter(site(r) for r in R)
    place = lambda r: site(r) if n_site[site(r)] >= SMALL_SITE and site(r) != "unknown" else "other"
    stratum = lambda fid: f"{genre(by_id[fid])} | {place(by_id[fid])}"
    key = lambda fid: hashlib.sha256(f"{SEED}:{fid}".encode()).hexdigest()
    order = sorted(F, key=lambda fid: (stratum(fid), key(fid)))
    side, owed = {}, 0.0
    for fid in order:
        n = len(F[fid]); owed += HELD_OUT_SHARE * n
        if owed >= n / 2: side[fid] = "heldout"; owed -= n
        else: side[fid] = "dev"
    dev = sorted(i for fid in F for i in F[fid] if side[fid] == "dev")
    held = sorted(i for fid in F for i in F[fid] if side[fid] == "heldout")
    table = collections.defaultdict(lambda: {"dev": 0, "heldout": 0})
    for fid in F: table[stratum(fid)][side[fid]] += len(F[fid])
    return {
        "about": "Frozen split of the reliable texts. Develop on dev. Test once on heldout. Built by scripts/make_split.py; do not edit by hand.",
        "seed": SEED,
        "held_out_share": HELD_OUT_SHARE,
        "family_rule": f"parts of one REM number; identical letters; or at least {MIN_LETTERS} letters each, lengths within {int(NEAR * 100)}%, edit distance at most {int(NEAR * 100)}% of the longer text",
        "texts": len(R), "families": len(F),
        "dev": dev, "heldout": held,
        "family_of": {i: fid for fid, ids in F.items() if len(ids) > 1 for i in ids},
        "links": links,
        "strata": {k: table[k] for k in sorted(table)},
    }


def load():
    """(dev ids, held-out ids) from the frozen file."""
    d = json.loads(OUT.read_text(encoding="utf-8"))
    return d["dev"], d["heldout"]


if __name__ == "__main__":
    text = json.dumps(build(), ensure_ascii=False, indent=1) + "\n"
    if "--check" in sys.argv:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("data/splits.json matches a fresh build" if same else "data/splits.json DIFFERS from a fresh build"); sys.exit(0 if same else 1)
    OUT.write_text(text, encoding="utf-8")
    d = json.loads(text); print(f"{d['texts']} texts in {d['families']} families: {len(d['dev'])} dev, {len(d['heldout'])} held out")
