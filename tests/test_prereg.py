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
