"""Check prereg/HASHES.txt against the files in the repository.
Adapted from scripts/check_prereg_hashes.py in Open Indus (HarshInvader/open-indus, MIT licence).

    python scripts/check_prereg_hashes.py               # every sealed file still matches its hash
    python scripts/check_prereg_hashes.py --base REV    # also: HASHES.txt only grew since REV

Standard library only. Read-only. Exits 1 on any problem.

Each line of HASHES.txt is `<sha256>  <path>  <UTC time>`. Lines that start with # are comments.
A path may be sealed more than once: the last line is the seal in force. For each sealed path:

  ok        the file matches its last line
  earlier   the file matches an older line, not the last one (problem)
  mismatch  the file matches no line (problem)
  missing   the file is not in the repository (problem)

--base REV fails if a line that HASHES.txt had at REV is gone or changed. Sealed lines are added at the
end and never edited. If REV cannot be resolved (the first push of a branch), that part is skipped and
the script says so.
"""
import argparse, hashlib, pathlib, re, subprocess, sys
from collections import Counter

LINE = re.compile(r"^([0-9a-f]{64})\s+(\S+)")
REL = "prereg/HASHES.txt"


def sealed(text):
    """path -> list of hashes, in file order."""
    out = {}
    for l in text.splitlines():
        m = LINE.match(l)
        if m: out.setdefault(m.group(2), []).append(m.group(1))
    return out


def status(root, path, hashes):
    p = root / path
    if not p.is_file(): return "missing"
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    return "ok" if h == hashes[-1] else "earlier" if h in hashes else "mismatch"


def lost_lines(root, base):
    """Lines of HASHES.txt at `base` that are no longer there. None if `base` cannot be read."""
    git = ["git", "-C", str(root)]
    if subprocess.run(git + ["rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"], capture_output=True).returncode != 0: return None
    r = subprocess.run(git + ["show", f"{base}:{REL}"], capture_output=True)
    if r.returncode != 0: return []                     # the file did not exist yet at base
    now = Counter((root / REL).read_text(encoding="utf-8").splitlines())
    return [l for l in (Counter(r.stdout.decode("utf-8").splitlines()) - now) if l.strip()]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check the sealed pre-registrations.")
    ap.add_argument("--base", help="git revision; fail if HASHES.txt lost or changed a line since then")
    ap.add_argument("--root", default=str(pathlib.Path(__file__).resolve().parent.parent), help="repository root (for tests)")
    a = ap.parse_args(argv); root = pathlib.Path(a.root)
    res = {p: status(root, p, hs) for p, hs in sealed((root / REL).read_text(encoding="utf-8")).items()}
    n = Counter(res.values())
    print(f"{len(res)} sealed files: " + (", ".join(f"{n[k]} {k}" for k in ("ok", "earlier", "mismatch", "missing") if n[k]) or "none"))
    bad = [(p, s) for p, s in res.items() if s != "ok"]
    for p, s in bad: print(f"  {s:9s} {p}")
    gone = []
    if a.base:
        gone = lost_lines(root, a.base)
        if gone is None: print(f"append-only: cannot resolve {a.base}; skipped"); gone = []
        for l in gone: print(f"  line removed or changed since {a.base}: {l[:110]}")
    if bad or gone:
        print(f"FAIL: {len(bad)} broken seal(s), {len(gone)} sealed line(s) removed or changed"); return 1
    print("PASS"); return 0


if __name__ == "__main__":
    sys.exit(main())
