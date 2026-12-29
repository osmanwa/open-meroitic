"""Seal a pre-registration: append its sha256 to prereg/HASHES.txt and commit both, in one step under a lock.

    python scripts/seal.py prereg/2026-12-29_loans.md [more files the plan fixes ...]

Run it BEFORE the test. The commit time is the public record that the plan came first. A sealed file is never edited again.
"""
import datetime, fcntl, hashlib, pathlib, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
H = ROOT / "prereg/HASHES.txt"


def main(files):
    if not files: sys.exit(__doc__)
    paths = [pathlib.Path(f).resolve().relative_to(ROOT) for f in files]
    if not str(paths[0]).startswith("prereg/"): sys.exit("the first file must be in prereg/")
    with open(ROOT / "prereg/.seal.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        listed = {l.split()[1] for l in H.read_text().splitlines() if l.strip() and not l.startswith("#")}
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"); lines = []
        for p in paths:
            if str(p) in listed: sys.exit(f"{p} is already sealed; write a new file instead of changing it")
            lines.append(f"{hashlib.sha256((ROOT / p).read_bytes()).hexdigest()}  {p}  {now}")
        with open(H, "a") as f: f.write("\n".join(lines) + "\n")
        add = ["prereg/HASHES.txt"] + [str(p) for p in paths]
        for k in range(10):  # another agent may hold the git index for a moment
            r = subprocess.run(["git", "-C", str(ROOT), "commit", "-q", "-m", f"Seal: {paths[0].stem}", "--only", "--"] + add, capture_output=True, text=True) \
                if subprocess.run(["git", "-C", str(ROOT), "add", "--"] + add, capture_output=True).returncode == 0 else None
            if r is not None and r.returncode == 0: break
            time.sleep(2)
        else: sys.exit("could not commit the seal: " + (r.stderr if r else "git add failed"))
    print("\n".join(lines))


if __name__ == "__main__": main(sys.argv[1:])
