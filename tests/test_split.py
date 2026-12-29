"""data/splits.json is frozen, rebuilds to the same bytes, and keeps every text family on one side."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import make_split as M      # noqa: E402
D = json.loads(M.OUT.read_text(encoding="utf-8"))
FRESH = M.build()


def test_script_rebuilds_the_committed_file(): assert json.dumps(FRESH, ensure_ascii=False, indent=1) + "\n" == M.OUT.read_text(encoding="utf-8")


def test_covers_the_reliable_texts_once():
    ids = [r["id"] for r in M.reliable()]
    assert len(ids) == 393 and sorted(D["dev"] + D["heldout"]) == sorted(ids) and not set(D["dev"]) & set(D["heldout"])


def test_no_family_straddles_the_split():
    dev, held = set(D["dev"]), set(D["heldout"]); fams = {}
    for i, fid in FRESH["family_of"].items(): fams.setdefault(fid, set()).add(i)
    assert fams and FRESH["links"]
    for members in fams.values(): assert members <= dev or members <= held, members
    for a, b, *_ in FRESH["links"]: assert (a in dev) == (b in dev), (a, b)


def test_parts_of_one_rem_number_stay_together():
    side = {i: "dev" for i in D["dev"]} | {i: "heldout" for i in D["heldout"]}
    assert len({side[i] for i in ("REM_0091A", "REM_0091B", "REM_0091C")}) == 1
    assert len({side[i] for i in ("REM_1044_B", "REM_1044_C", "REM_1044_D", "REM_1044_E")}) == 1


def test_about_a_quarter_is_held_out_overall_and_in_the_large_strata():
    assert 0.23 <= len(D["heldout"]) / 393 <= 0.27
    for k, v in D["strata"].items():
        n = v["dev"] + v["heldout"]
        if n >= 20: assert 0.15 <= v["heldout"] / n <= 0.35, k
