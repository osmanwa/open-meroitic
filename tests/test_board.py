"""The task board: first claim wins, dependencies gate a task, finished work is logged. The seeded board is well formed."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "board"))
import board as B      # noqa: E402


def fresh(tmp_path, monkeypatch):
    f = tmp_path / "board.json"; f.write_text(json.dumps({**B.EMPTY, "milestones": {"M1": "one"}})); monkeypatch.setattr(B, "STATE", str(f))
    assert B.main(["add", "--milestone", "M1", "--title", "a"]) == 0 and B.main(["add", "--milestone", "M1", "--title", "b", "--deps", "1"]) == 0
    return lambda: json.loads(f.read_text())


def test_first_claim_wins(tmp_path, monkeypatch):
    state = fresh(tmp_path, monkeypatch)
    assert B.main(["claim", "x", "1"]) == 0 and B.main(["claim", "y", "1"]) == 1 and state()["tasks"][0]["owner"] == "x"


def test_dependencies_gate_a_task(tmp_path, monkeypatch):
    state = fresh(tmp_path, monkeypatch)
    assert B.main(["claim", "y", "2"]) == 1
    assert B.main(["claim", "x"]) == 0 and B.main(["done", "1", "--agent", "x", "--verdict", "negative", "--path", "p", "--summary", "s"]) == 0
    assert B.main(["claim", "y"]) == 0 and state()["tasks"][1]["owner"] == "y" and state()["landed"][0]["verdict"] == "negative"


def test_seeded_board_is_well_formed():
    b = json.loads((ROOT / "board" / "board.json").read_text(encoding="utf-8")); ids = {t["id"] for t in b["tasks"]}
    assert {"M1", "M2", "M3", "M4", "M5", "M6"} <= set(b["milestones"])
    for t in b["tasks"]: assert t["milestone"] in b["milestones"] and set(t["deps"]) <= ids and t["title"], t["id"]  # tasks added mid-round may lack needs and done_when
    for m in ("M1", "M2", "M3", "M4", "M5", "M6"): assert sum(t["milestone"] == m for t in b["tasks"]) >= 2, m
