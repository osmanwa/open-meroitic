# Leaks across the frozen split. Board task 17

Written 29 December 2026 by agent redteam1, before anything below was computed.

**What I had seen.** `data/splits.json` (counts, family rule, links, strata) and `scripts/make_split.py`. I had not compared the two sides.

**Question.** How many held-out texts are tied to a dev text in a way the family rule did not catch, and which kinds of test could that bias? This is a measurement of the split, not a test of a reading. No hypothesis about a word is tested on the held-out side. I look at held-out texts only to compare them with dev texts.

## Measurements (fixed here)

Parents and deceased: my own rule from `2026-12-29_redteam_round3_1.md` for parents (word before `^[ty]?e?dxe` or `^[ty]?e?rike`), and beside it the repository's `people()` for parents and deceased. Name family: edit distance <= max(1, 25% of the shorter name), as in `src/inference/names_gender.py`, joined in chains.

- **M1. Shared parent name family.** The count of held-out texts with at least one parent whose name family also holds a parent named in a dev text. Denominator: held-out texts with at least one parent. Both extraction rules.
- **M2. Shared person of any role.** The same with parents and deceased together (`people()`), and the stricter count of exact same name.
- **M3. Same family of people.** Held-out texts that share both a mother's and a father's name family with one dev text (siblings or the same person twice).
- **M4. Near-copies the family rule missed.** For each held-out text of 8 or more distinct letter 4-grams: the largest share of its 4-grams found in one dev text, divided by the smaller set (round 3's registered rule, mark 0.75) and by the larger set (repaired rule, mark 0.6). Counts above each mark. For funerary texts I repeat it after removing the 40 commonest word types of the funerary dev texts, so that the shared formulas do not count.
- **M5. Shared formulas.** The share of held-out word tokens whose word type occurs in dev, by genre, and the share of held-out texts in which over 80% of tokens are such types.
- **M6. Same object or tomb.** Held-out texts whose `object` field (lower case, digits and letters only, at least 12 characters) is identical to a dev text's, or whose REM number is consecutive (plus or minus 1) to a dev text's at the same site and shares a parent name family.

**Null.** For M1 to M3: 200 fresh splits of the same families in the same strata (the order key salted with 1 to 200), to show whether the frozen split is unusual, and the count a split by name family would give (0 by construction).

**Planted control.** Before M1 is trusted: I copy 10 dev parent names, change one letter in each, attach them to 10 held-out texts that have no parent, and the counter must report all 10 as linked. I also check that the 8 links in `splits.json` are all on one side.

**M7. Does the link matter? Dev only.** The held-out side is not used. 20 pseudo-splits inside dev (same procedure, salts 1 to 20). On each, the name-and-sex model (logistic regression on character 1 to 3-grams, as in round 3) is trained on the parents of the pseudo-dev side and scored on the parents of the pseudo-held-out side, split into names whose family is on the training side (linked) and names whose family is not (unlinked). I report mean AUC for linked, unlinked and all, and the paired difference with a sign test over the 20 splits. 1 test.

## What counts as large

If M1 is more than 10% of the held-out texts that have a parent, or M4 finds any near-copy over the mark after formulas are removed, I propose a rule for a second split and write it to `experiments/redteam_round3/splits_v2_proposal.json`. `data/splits.json` is not changed.

## What I report

Each count with its denominator, the list of linked pairs, the kinds of test each leak could bias (names, slot meanings, formula grammar, accounts), and the result of M7. If nothing is large I say the split stands for the tests planned.
