"""Task 9. Words that stand directly before a number in the documents of the dev split. Descriptive only; no test is run.
Writes experiments/slots/accounts.csv and accounts.json.
    .venv/bin/python experiments/slots/accounts.py
"""
import collections, csv, json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from slotlib import load, ident, key, fields, HERE, GENRE


def main():
    T = [r for r in load("dev") if GENRE(r) == "document"]; F = fields(); W = collections.defaultdict(lambda: {"texts": set(), "before": collections.Counter(), "after": collections.Counter(), "nums": []})
    with_num = 0; entries = 0
    for r in T:
        ds = r["ds"]; nums = [d["status"] == "number" for d in ds]; with_num += any(nums)
        for i, d in enumerate(ds):
            if nums[i] or i + 1 >= len(ds) or not nums[i + 1]: continue
            entries += 1; b = ident(d["form"]); j = i + 1; run = []
            while j < len(ds) and nums[j]: run.append(ds[j]["form"]); j += 1
            prev = "START" if i == 0 else ("NUM" if nums[i - 1] else ident(ds[i - 1]["form"])[0]); nxt = "END" if j >= len(ds) else ident(ds[j]["form"])[0]
            w = W[b]; w["texts"].add(r["id"]); w["before"][prev] += 1; w["after"][nxt] += 1; w["nums"].append(" ".join(run))
    rows = []
    for (base, status, kind, gloss), w in sorted(W.items(), key=lambda a: (-len(a[1]["texts"]), a[0][0])):
        rows.append({"word": base, "status": status, "kind": kind, "published_meaning": gloss, "field": F.get(base, ""), "texts": len(w["texts"]), "text_ids": " ".join(sorted(w["texts"])),
                     "numbers_after": "; ".join(w["nums"]), "word_before": "; ".join(f"{k} x{n}" for k, n in w["before"].most_common()), "after_the_numbers": "; ".join(f"{k} x{n}" for k, n in w["after"].most_common())})
    with open(HERE / "accounts.csv", "w", newline="", encoding="utf-8") as f: c = csv.DictWriter(f, fieldnames=list(rows[0])); c.writeheader(); c.writerows(rows)
    pub = [r for r in rows if r["status"] in ("established", "proposed")]; content = [r for r in pub if r["kind"] == "noun"]
    arb = [(r["id"], " ".join(r["words"])) for r in T if "arbte" in r["words"]]
    arb_direct = sum(1 for r in T for i, w in enumerate(r["words"][:-1]) if w == "arbte" and r["ds"][i + 1]["status"] == "number")
    out = {"dev_documents": len(T), "documents_with_a_number": with_num, "entries_word_before_number": entries, "different_words_before_a_number": len(rows),
           "damaged_or_number": sum(r["status"] in ("damaged", "number") for r in rows), "unknown": sum(r["status"] == "unknown" for r in rows),
           "with_published_meaning": [[r["word"], r["status"], r["kind"], r["published_meaning"], r["field"], r["texts"]] for r in pub],
           "published_nouns": [[r["word"], r["published_meaning"], r["field"]] for r in content],
           "words_in_two_or_more_documents": [[r["word"], r["status"], r["texts"]] for r in rows if r["texts"] >= 2],
           "arbte_texts": arb, "arbte_directly_before_a_number": arb_direct}
    json.dump(out, open(HERE / "accounts.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
