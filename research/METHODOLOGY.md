# Method

## Rules

1. Only the 393 reliable texts are used as evidence, with duplicate copies removed.
2. A finding is tested on words or people whose answer is known from somewhere else, and compared with a simple baseline and with shuffled data.
3. Spellings of one name or word stay on the same side of every split.
4. When many features are tried, p values are corrected for the number tried (Holm).
5. A claim may rest on data or on claims of class A, B or C, never on class D or E. `tests/test_registry.py` checks this.
6. A language model's opinion is not evidence. Two were used, only as critics: one read the raw passages without being told the conclusions, and one tried to break each claim.

## Evidence classes

A established scholarship. B a strong scholarly proposal, or a measurement that agrees with one. C new, with several independent lines of evidence. D plausible but weak. E speculative. U unknown. X rejected.

Nothing in this project reached class C.

## Models

| Question | Method | Checked against |
|---|---|---|
| Sex from a name | Logistic regression on one to three letters | Deceased people whose sex is stated by a kin term |
| Class of an unknown word | Logistic regression on neighbours, endings, position and formula slot; also naive Bayes | 86 known words hidden in turn; held-out sites and genres; five ablations |
| Word endings | Morfessor (compression) and branching entropy | 147 known splits |
| Lost *k* in blessings | Counts by preceding sound, and pairs inside one text | Singular against plural verbs |
| Date from spelling | First component of eight spelling choices | Griffith's lettering stages |
| Related languages | Sound-class similarity with shuffled meanings, 11,540 word lists | Pairs of languages known to be related |
| Restoring hidden words | Neighbouring words, leaving each text out | Frequency baseline |

## Validation details

- Scores of the word-class model are roughly calibrated for its five classes: scores near 0.5, 0.7 and 0.9 are right 53%, 75% and 82% of the time. That holds only for words that belong to one of the five classes. Personal names do not, and 45% of them score above 0.7. For this reason no probability is attached to a single word's class anywhere in the translations.
- Known meanings were hidden from the program. They could not be hidden from the language models, which may have read Rilly and Griffith. Their agreement is therefore never counted as support.
- Random seed 20261223. `run_all.sh` rebuilds everything in about three minutes on a laptop. No paid service was used.
