"""The seal check must pass on the repository and fail on a tampered copy."""
import hashlib, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import check_prereg_hashes as H      # noqa: E402


def git(d, *a): subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@example.invalid", *a], check=True, capture_output=True)


def repo(tmp_path):
    """A small repository with one sealed file, committed."""
    (tmp_path / "prereg").mkdir(); f = tmp_path / "prereg" / "plan.md"; f.write_text("P1: x beats y, p < 0.05\n")
    (tmp_path / "prereg" / "HASHES.txt").write_text(f"# comment\n{hashlib.sha256(f.read_bytes()).hexdigest()}  prereg/plan.md  2026-01-01T00:00:00Z\n")
    git(tmp_path, "init", "-q"); git(tmp_path, "add", "."); git(tmp_path, "commit", "-q", "-m", "seal")
    return f


def run(tmp_path, *a): return H.main(["--root", str(tmp_path), *a])


def test_repository_seals_hold(): assert H.main([]) == 0


def test_every_prereg_file_is_sealed():
    listed = set(H.sealed((ROOT / "prereg" / "HASHES.txt").read_text()))
    assert {f"prereg/{p.name}" for p in (ROOT / "prereg").glob("*.md") if p.name != "README.md"} <= listed


def test_intact_seal_passes(tmp_path): repo(tmp_path); assert run(tmp_path, "--base", "HEAD") == 0


def test_edited_file_fails(tmp_path):
    f = repo(tmp_path); f.write_text("P1: x beats y, p < 0.10\n"); assert run(tmp_path) == 1


def test_missing_file_fails(tmp_path): repo(tmp_path).unlink(); assert run(tmp_path) == 1


def test_rehashing_an_edited_file_fails_against_base(tmp_path):
    f = repo(tmp_path); f.write_text("P1: x beats y, p < 0.10\n")
    (tmp_path / "prereg" / "HASHES.txt").write_text(f"# comment\n{hashlib.sha256(f.read_bytes()).hexdigest()}  prereg/plan.md  2026-01-01T00:00:00Z\n")
    assert run(tmp_path) == 0                      # the file and its new line agree, so only the base check can see it
    assert run(tmp_path, "--base", "HEAD") == 1


def test_appending_a_line_passes_against_base(tmp_path):
    repo(tmp_path); g = tmp_path / "prereg" / "second.md"; g.write_text("P2\n")
    with open(tmp_path / "prereg" / "HASHES.txt", "a") as h: h.write(f"{hashlib.sha256(g.read_bytes()).hexdigest()}  prereg/second.md  2026-01-02T00:00:00Z\n")
    assert run(tmp_path, "--base", "HEAD") == 0


def test_unknown_base_is_skipped_not_failed(tmp_path): repo(tmp_path); assert run(tmp_path, "--base", "0" * 40) == 0


def test_sealing_a_path_twice_fails(tmp_path):
    f = repo(tmp_path); f.write_text("P1: x beats y, p < 0.10\n")
    with open(tmp_path / "prereg" / "HASHES.txt", "a") as h: h.write(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  prereg/plan.md  2026-01-03T00:00:00Z\n")
    assert run(tmp_path) == 1


def test_reordering_lines_fails_against_base(tmp_path):
    repo(tmp_path); g = tmp_path / "prereg" / "second.md"; g.write_text("P2\n"); hs = tmp_path / "prereg" / "HASHES.txt"
    with open(hs, "a") as h: h.write(f"{hashlib.sha256(g.read_bytes()).hexdigest()}  prereg/second.md  2026-01-02T00:00:00Z\n")
    git(tmp_path, "add", "."); git(tmp_path, "commit", "-q", "-m", "second")
    c, a, b = hs.read_text().splitlines(); hs.write_text("\n".join([c, b, a]) + "\n")
    assert run(tmp_path) == 0 and run(tmp_path, "--base", "HEAD") == 1


def test_docs_state_the_grades_in_the_registry():
    """The contributor guide and the agent brief must not carry an older grade than the registry."""
    import csv
    reg = {r["id"]: r for r in csv.DictReader(open(ROOT / "data" / "evidence_registry.csv", encoding="utf-8"))}
    cls = next(k for k in next(iter(reg.values())) if k.lower() in ("class", "evidence_class"))
    pend = sorted(i for i, r in reg.items() if r[cls] == "D" and r["type"] == "semantic")
    want = f"pending at class D ({' and '.join(pend)} in `data/evidence_registry.csv`)"
    for f in ("CONTRIBUTING.md", "docs/AGENT_BRIEF.md"):
        assert want in (ROOT / f).read_text(encoding="utf-8"), f


def test_ledger_rows_all_have_the_same_fields():
    import csv
    rows = list(csv.reader(open(ROOT / "docs" / "test_ledger.csv", encoding="utf-8", newline="")))
    assert {len(r) for r in rows} == {len(rows[0])}
    assert len({r[0] for r in rows}) == len(rows)          # ids are unique
