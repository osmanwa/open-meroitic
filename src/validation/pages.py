"""Check every page cited in the lexicon against the headwords in the local scan of Rilly 2003 vol. II.
The scan lacks p. 56: file n is p. n-2 up to file 57 and p. n-1 from file 58. Output data/citation_check.csv."""
import csv, re, unicodedata
from src.base import ROOT, DATA
def strip(t): return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))
def printed(n): return n - 2 if n <= 57 else n - 1
def text():
    return {printed(int(f.stem)): strip(f.read_text()) for f in sorted((ROOT / "vendor/ocr").glob("*.txt"))}
SUB = {"x": "[xhbk]", "h": "[hbn]", "q": "[qg]", "w": "[wv]", "l": "[l/i1]", "e": "[ec]", "s": "[s]"}
def pat(w, head): return re.compile((r"^\s*[-*]*" if head else r"(?<![a-z])[-*]*") + "".join(SUB.get(c, re.escape(c)) for c in w) + r"(?![a-z])", re.I | re.M)
def main():
    T = text(); out = []
    for r in csv.DictReader(open(DATA / "lexicon.tsv", encoding="utf-8"), delimiter="\t"):
        fs = [f for f in [r["form"]] + r["variants"].split(",") if f]
        for q in map(int, re.findall(r"Rilly 2003 II, p\. (\d+)", r["citation"])):
            has = lambda p, h: any(pat(f, h).search(T.get(p, "")) for f in fs)
            ev = {p: ("headword" if has(p, True) else "mention" if has(p, False) else "") for p in (q, q + 1, q - 1)}
            new, how = next(((p, k + " on page") for k in ("headword", "mention") for p in ev if ev[p] == k), (q, "not found by machine"))
            out.append({"form": r["form"], "status": r["status"], "page_cited": q, "page_found": new, "check": how})
    with open(DATA / "citation_check.csv", "w", newline="") as f:
        w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
    import collections
    print(len(out), collections.Counter((o["page_found"] - o["page_cited"], o["check"]) for o in out)); print([(o["form"], o["page_cited"], o["page_found"]) for o in out if o["page_found"] != o["page_cited"] or "not" in o["check"]])
if __name__ == "__main__": main()
