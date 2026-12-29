<!-- Thanks for helping toward the goal: establish 25 new Meroitic word meanings by the end of 2027.
     A pull request that reports a result needs the two sections marked "required".
     Fixes to code, documents or the site that report no result can skip them. -->

## What this changes

<!-- One or two sentences, conclusion first. Link the issue or board task, e.g. "Closes #12 (task 10)". -->

## Pre-registration (required for a result)

- Pre-registration file: `prereg/...`
- SHA-256: `...`
- Line in `prereg/HASHES.txt` committed in commit: `...` <!-- this commit must come before the commit with your results -->
- [ ] The file was sealed before any held-out or new text was looked at.
- [ ] Nothing was tuned on held-out texts.

## Known-answer control (required for a result)

<!-- Show that your method gets back something already known: established words hidden in turn, or a pattern planted in shuffled data. -->

- What was hidden or planted:
- How often it was recovered, against what null:
- Code:

If no control applies, write "not applicable" and say why.

## Result

- Verdict: supported / refuted / inconclusive
- Key numbers: effect, null, p value or interval, and how many tests you ran
- Held-out result:
- Is it new? Where you looked (Rilly 2003, the lexicon), and which books you could not read:
- What would prove this wrong:

## Checklist

- [ ] Work is in a new `experiments/<area>/` folder, with `RESULTS.md` (conclusion first), `results.json` and `ledger_rows.csv`.
- [ ] Only the 393 reliable texts are used as evidence. No machine-only reading carries a claim.
- [ ] No text family is on both sides of a split.
- [ ] Code runs from the repository root with `.venv/bin/python -I`.
- [ ] `python -m pytest -q tests`, `python scripts/check.py` and `python scripts/check_prereg_hashes.py` pass.
- [ ] No scans, page images or texts from editions in copyright are added (see `LICENSING.md`).
- [ ] No files in `data/`, `src/` or another contributor's folder are changed, or the description says why.
