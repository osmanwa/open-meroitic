# Experiments

Each piece of new work lives in its own folder here: `experiments/<area>/`. One folder per task or per contributor. Nobody edits another person's folder.

Rounds 1 to 3 were done before this folder existed. Their code is in `src/`, their write-ups in `research/`, their numbers in `reports/`, and their tests are listed in `docs/test_ledger.csv`.

## What a folder must hold

| File | Contents |
|---|---|
| Code | Scripts that run from the repository root: `.venv/bin/python -I experiments/<area>/x.py`. Use the seed in `src.base.SEED`. Compute jobs go through `board/run.sh` |
| `RESULTS.md` | The write-up, conclusion first. See below |
| `results.json` | The key numbers, in a form a script can read |
| `ledger_rows.csv` | One row per test you ran, in the columns of `docs/test_ledger.csv` |
| `raw/` | Downloads, if any. Not committed. See the download rules in `docs/AGENT_BRIEF.md` |

A folder that tests anything on held-out or new texts also has a sealed file in `prereg/`, with its line in `prereg/HASHES.txt` committed before the results.

## RESULTS.md

1. **The conclusion**, in one or two plain sentences. A negative result is stated as plainly as a positive one.
2. **Each finding**, with:
   - its numbers and the null they are compared with;
   - its p value or interval, and how many tests were run;
   - the known-answer control: what was hidden and how often it was recovered;
   - the held-out result;
   - the counter-evidence and what would prove it wrong;
   - whether it is new, where you looked, and which books you could not read.
3. **A table of the hypotheses tested**, with a verdict for each: supported, refuted or inconclusive.
4. **What was not checked**, and what the next experiment would be.

## ledger_rows.csv

Same columns as `docs/test_ledger.csv`:

```
id,date,area,hypothesis,test,n,statistic,p,preregistered,verdict,path
```

- `id`: leave empty. The maintainer numbers the rows on merge.
- `date`: the day the test was run, `YYYY-MM-DD`.
- `preregistered`: `yes` only if the test is fixed in a sealed file. Anything decided after seeing results is `no`.
- Leave a cell empty when there is no figure. Do not estimate one.
- Every test you ran gets a row, including the ones that showed nothing. The count of tests is part of the evidence.

## What not to put here

- Scans, page images or texts from editions still in copyright.
- Changes to `data/`, `src/` or `scripts/`. Open an issue if one of them is wrong.
- A claim of class C or better made by you alone. Classes are set at review, after a red team.
