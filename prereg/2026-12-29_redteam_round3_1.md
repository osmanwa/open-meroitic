# Red team of P3 (names and sex on new texts). Board task 15

Written 29 December 2026 by agent redteam1, before any of the tests below was run.

**What I had seen when this was written.** `reports/round3.json` (the two lists of new names, AUC 0.76, p = 0.003; repaired rule AUC 0.71, p = 0.013), `src/inference/names_gender.py`, `src/validation/round3.py`, `prereg/2026_round3.md`, and the typed text of REM 1333. I had not computed anything on the names. This is a test after the fact on texts that were already used once. It can break or weaken P3. It cannot make P3 stronger than the registered result.

**Hypothesis under attack.** A model trained on the parents' names of the 393 reliable texts ranks the mothers above the fathers in the 151 new Newsletter texts (`vendor/mnl_typed`, local only).

## Reimplementation

My own code, in `experiments/redteam_round3/p3.py`. From the repository I use only `src.base` (`words`, `lev`, `SEED`, `inscriptions`) and `src.preprocessing.corpus` (`core`, `site`), not `people()`, not the glosser's clause parser, not `names_gender.py`, not `round3.py`.

- **Parent rule (mine).** In the word list of a text, a word that matches `^[ty]?e?dxe` marks a mother and a word that matches `^[ty]?e?rike` marks a father. The name is the one word directly before it. Lost signs are removed, a final `lowi`, `owi` or `eqwi` is cut, and names under 3 letters are skipped. A name that occurs with both labels is dropped.
- **Old set.** All 393 reliable texts (P3 was trained on all of them; the frozen split came later and is not used here).
- **New set.** The typed texts kept by the registered duplicate rule. I take the list of kept ids from the registered rule's own output (the ids not in `dropped` of `reports/round3.json`), and as a second set those kept by the repaired rule.
- **Model R1.** Logistic regression (C = 0.3, balanced classes) on binary character 1 to 3-grams of `^name$`. This is the registered model, rebuilt.
- **Model R2.** A different model, so that the result does not hang on one fitting choice: naive Bayes with add-one smoothing on six features, the first 1, 2, 3 and the last 1, 2, 3 letters, written in numpy.
- **Score.** AUC of mothers against fathers. p from 20,000 permutations of the labels, one-sided.
- **Known-answer control for my extraction.** On the old corpus my rule must find at least 80% of the parent names that the original code finds (`reports/names_gender.json` gives 128 mothers and 123 fathers after family grouping; I compare with a direct call of the original `data()` only for this count). In the old corpus, 10-fold cross-validation by name family with R1 must give AUC above 0.6. If either fails, my reimplementation is faulty and I say so.

## The attacks (11 tests, fixed here)

| # | Attack | Exact test |
|---|---|---|
| A1 | Does it reproduce? | R1 and R2 on the registered new set, old-name exclusion as registered (edit distance <= 1 to any old parent name), one vote per name family (rule of `names_gender.family`, reimplemented: edit distance <= max(1, 25% of the shorter name)). AUC and p for each. 2 tests |
| A2 | Stricter name-family rule S1 | Drop a new name if its edit distance to any old parent or old deceased name is <= max(1, 25% of the shorter). R1. 1 test |
| A3 | Stricter rule S2 | S1, and also drop a new name that shares a run of 5 or more letters with any old parent name. R1. 1 test |
| A4 | Stricter rule S3 | As S2 with a run of 4 or more letters. R1. 1 test |
| A5 | Site | R1 scores from A1. Labels permuted only inside each site (`site()` of the new text; sites with one parent are fixed). p. 1 test |
| A6 | Reader | The same, labels permuted only inside each reader file. 1 test |
| A7 | Same text | For texts that give both a mother and a father: the share of texts in which the mother scores higher than the father, with an exact sign-flip p. 1 test |
| A8 | Badly cut names | A1 with R1 restricted to names of at most 12 letters (longer strings are several words run together). 1 test |
| A9 | Repaired duplicate rule | A2 (rule S1) and A5 (site) on the 158-text set. 2 tests |

Descriptive, no p value: the table of site by label; the AUC of name length alone; the AUC of "ends in -ye" alone; R1 AUC when the feature set has no `ye$` n-grams (names ending in -ye left in).

**Shuffled null.** The label permutations above. A5 and A6 keep site and reader fixed.

**Spot check of the typing (if time allows).** 8 of the new parents, drawn with `random.Random(20261223).sample` from the A1 list sorted alphabetically. For each I read the page image and note whether the name and the formula word agree with the typed text. I am a language model, so this is a consistency check and not evidence about the stone.

## Verdict rule

- **Stands:** A1 reproduces (R1 AUC within 0.03 of 0.76 and p < 0.05), and p < 0.05 in A2 and in A5.
- **Weakened:** A1 reproduces, but A2 or A5 gives p >= 0.05 with AUC still above 0.60, or a stricter set has fewer than 10 names on one side (then that test is reported as untestable, not as a failure).
- **Broken:** A1 does not reproduce, or A2 or A5 gives AUC <= 0.55 with at least 10 names on each side.

No correction is applied in favour of the claim: P3 has to survive each attack on its own. I report all 11 p values and the count of tests.

**If it fails:** I report which attack broke it, with the numbers, and recommend the class of C06 be reviewed.
