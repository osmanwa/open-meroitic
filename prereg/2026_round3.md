# Predictions fixed before reading the new texts

Written 23 December 2026, before any inscription in the *Meroitic Newsletter* scans was read for this project. The commit date is the proof. Nothing below may be changed afterwards; results go in a separate file.

**New data.** Funerary texts printed in *Meroitic Newsletter* 1 to 30 whose text is not in the 393 reliable texts here. Readers type them from the page images without being told these predictions. A text that turns out to be a copy of one already used is dropped. If a parent's name is within one letter of a parent's name already used, it is dropped too.

**Parents.** A name directly before *tedxe-* is a mother, one before *terike-* a father. One vote per family of similar names, as in `src/inference/names_gender.py`.

| | Prediction | Test | Counts as confirmed if |
|---|---|---|---|
| P1 | *-ye* is commoner in mothers' names than in fathers' | one-sided Fisher | p < 0.05 |
| P2 | *-r* is commoner in fathers' names than in mothers' | one-sided Fisher | p < 0.05 |
| P3 | the model trained on the old parents ranks the new ones | AUC, permutation of labels | p < 0.05 |
| P4 | *k* of the blessing ending is lost after *h* and *x*, kept after *r* and *l* | one-sided Fisher | p < 0.05 |
| P5 | *-b-* or *-bx-* goes with two or more deceased | one-sided Fisher | p < 0.05 |

If fewer than 15 mothers or 15 fathers are found, P1 to P3 are reported as untested and not as failed.

**Accounts.** In the ostraca already held, a word that means "total" should stand before a number equal to the sum of the numbers before it. Each candidate word is scored against shuffled numbers. A single hit is not a result; the word must fit in at least two texts.
