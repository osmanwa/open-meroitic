"""Download the open sources, each at the exact commit used, into vendor/ (not committed)."""
import subprocess
from common import *
SOURCES = [
 ("wraitii_meroitic", "https://github.com/wraitii/meroitic", "7fb52c914c92db138e7565bdf2f8f70cfa49f102"),
 ("MikeKovetsky_meroitic", "https://github.com/MikeKovetsky/meroitic", "145af0836c071e7c9796d37d4b36add00d347c8a"),
 ("richardsondx_meroitic-decipherment", "https://github.com/richardsondx/meroitic-decipherment", "1e25da9e241f5b8758a4f023033f566c649cb59f"),
]
for name, url, commit in SOURCES:
    d = VENDOR / name
    if not d.exists():
        d.mkdir(parents=True)
        for a in (["init", "-q"], ["remote", "add", "origin", url], ["fetch", "-q", "--depth", "1", "origin", commit], ["checkout", "-q", "FETCH_HEAD"]):
            subprocess.run(["git", "-C", str(d), *a], check=True)
    head = subprocess.run(["git", "-C", str(d), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    print(name, "ok" if head == commit else f"WRONG COMMIT {head}")
