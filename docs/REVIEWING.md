# How contributions are reviewed

Every pull request gets a reply. A result is merged only if it reproduces and follows the rules in [CONTRIBUTING.md](../CONTRIBUTING.md). If something is wrong, the reply says exactly what to change and the pull request stays open.

The maintainer and the agent team run these steps in order.

## 1. Safety first

Contributed code is untrusted until it has been read.

- Read every changed script in full before running anything.
- Do not run code that uses the network, writes outside its own `experiments/<area>/` folder, or does anything unexplained. Ask about it in the review.
- Changes to `.github/workflows/` must keep `permissions: contents: read`, trigger on `pull_request` (never `pull_request_target`) and use no secrets.
- Run in a separate git worktree, through `board/run.sh`, with `.venv/bin/python -I`.
- No scans, page images or texts from editions in copyright (see [LICENSING.md](../LICENSING.md)). No personal data and no local machine paths.

## 2. Mechanical checks

- `scripts/check_prereg_hashes.py --base <base>` passes: each line in `prereg/HASHES.txt` matches its file, and no earlier line was edited or removed.
- The seal is in its own commit, before the commit with results.
- `python -m pytest -q tests` and `python scripts/check.py` pass.
- Files stay in the contributor's own `experiments/<area>/` folder, plus their prereg file, their `HASHES.txt` line and their ledger rows. A change to `data/`, `src/` or `scripts/` needs a reason in the description.
- The task was claimed in an issue. If two people did the same task, the first claim wins and the second is offered a place as an independent replication.

## 3. Reproduce

- Rerun the code from a clean worktree. Files in `vendor/`, which the repository does not hold, are linked read-only from the maintainer's checkout when a script needs them.
- Compare the key numbers with `results.json` and `RESULTS.md`. Any difference is reported with both values.
- A run too long for the laptop limits is rerun with fewer repeats if the script allows, and the review says so.

## 4. Method

Check each result against the rules of evidence:

- Only the 393 reliable texts are used as evidence. No machine-only reading carries a claim.
- Built on the dev side of `data/splits.json` and tested once on the held-out side. Nothing tuned on held-out texts. No text family on both sides of any further split.
- A fair null: a simple baseline and a shuffle that keeps word frequencies, text lengths, genre and site.
- A known-answer control that hides something the method could not see and shows the method finds it.
- The analysis follows the sealed plan. Anything decided after seeing results is labelled as after the fact, as in `research/ROUND3_RESULTS.md`.
- The number of tests is stated and p values are corrected for it.
- Novelty was checked against Rilly 2003 and the lexicon, and the unread books are named.
- The class given to each claim fits the definitions in `research/METHODOLOGY.md`, and no claim rests on one of class D or E.

## 5. Decide and reply

| Outcome | When | The reply says |
|---|---|---|
| Merge | It is safe, it reproduces and its method holds | what was reproduced, and any caveats carried into the results |
| Changes requested | It is fixable | each change, numbered, and why. The pull request stays open |
| Not merged | It duplicates claimed work, breaks a rule that cannot be fixed, or is unsafe | why, and what would make it useful, for example as a replication |

The reply is in plain words, conclusion first, and quotes the reproduced numbers.

## 6. After a merge

- Move the rows of the contributor's `ledger_rows.csv` into `docs/test_ledger.csv`.
- If the result is positive, add a red-team task under milestone M6 on the board. Someone other than the author takes it.
- If a claim changes class, change it in `src/validation/claims.py` and rebuild the registry. `tests/test_registry.py` must still pass.
- Close the claim issue and credit the contributor in the results file.

## What review cannot do

Review covers conditions 1 to 3 of the goal. Condition 4, acceptance by a named specialist, is outside it. A meaning that passes review is listed as waiting for a specialist, not as established.
