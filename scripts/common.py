"""Shared paths and spelling helpers.

Working spelling: Rilly & de Voogt (2012) in plain letters.
  h = 4th h (labialised), x = 3rd h; ne, se, te, to = the syllabic signs.
  ':' word divider, '/' line end, '.' lost sign, '?' uncertain sign.
"""
import json, pathlib, re, unicodedata
ROOT = pathlib.Path(__file__).resolve().parent.parent
VENDOR = ROOT / "vendor"
DATA = ROOT / "data"

def read_jsonl(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

def write_jsonl(p, rows):
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

def from_corpus(t):
    """Kovetsky/Millet-style ASCII (S = s, s = se, N = ne, X = h) to the working spelling."""
    return t.replace("s", "\0").replace("S", "s").replace("\0", "se").replace("N", "ne").replace("X", "h")

def strip_marks(t):
    """Drop underdots etc. (Unicode) but keep letters."""
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))

def slug(s):
    return re.sub(r"[^A-Za-z0-9]+", "_", strip_marks(s)).strip("_")
