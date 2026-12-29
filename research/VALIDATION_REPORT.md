# Validation report

All tests hide something already known and see whether the method gets it back.

| Test | n | Result | Baseline | p |
|---|---|---|---|---|
| Sex of a deceased person from the name, balanced accuracy | 29 | 79% | 50% | 0.012 |
| Same, plain accuracy | 29 | 76% | 76% (always "woman") | |
| Same, ranking (AUC), trained at Karanog and tested elsewhere | 91 | 0.66 | 0.50 | 0.004 |
| Class of a hidden word, Top-1 | 86 | 60% (interval 50 to 71%) | 36% | 0.016 |
| Class, average recall over five classes | 86 | 51% | 19% shuffled, 32% frequency and length | 0.016 |
| Class, new words in new texts, average recall | split 12 ways | 50% | 19% | |
| Meaning from related languages, Top-1 | 14 | 1 | 0.5 for random languages | |
| Meaning from related languages, Top-5 | 14 | 1 | 1.0 for random languages | 0.76 |
| Stem boundary found by Morfessor | 147 | 63 to 67% across runs (precision 62 to 63%) | 18% | |
| Hidden word restored in epitaphs, Top-1 / Top-5 | 3,797 | 31% / 42% | 7% / 24% | |
| Hidden word restored elsewhere, Top-1 / Top-5 | 1,945 | 6% / 8% | 0.1% / 1% | |

## Word-class model in detail

| Class | Known words | Recall | Precision |
|---|---|---|---|
| Place | 12 | 73% | 60% |
| Title | 28 | 70% | 75% |
| Noun or adjective | 31 | 63% | 67% |
| Verb | 6 | 32% | 34% |
| God | 9 | 20% | 18% |

| Held out | Accuracy | Commonest class |
|---|---|---|
| Karanog | 67% | 46% |
| Faras | 61% | 46% |
| Meroe | 42% | 53% |
| Epitaphs, trained on the rest | 51% | 42% |
| Other texts, trained on epitaphs | 43% | 41% |

Removing any one source of information costs little (average recall 48 to 55%), so no single feature carries it. Naive Bayes reaches 38%. It agrees with 29 of 43 meanings that scholars have proposed but not settled.

**Failure.** Personal names belong to none of the five classes, yet 45% of them score above 0.7, mostly as titles. Of the 12 word forms it labelled in this study, most are already discussed in print, and *mno*, which it first called a common noun, is a god's name in Rilly.

## Names by score

| Score | Right, on parents | n |
|---|---|---|
| 0.5 to 0.6 | 51% | 78 |
| 0.6 to 0.7 | 55% | 58 |
| over 0.7 | 80% | 142 |

Only scores over 0.7 are used in the experimental translations, and the 80% is quoted beside them.

## Independent review

A reviewer working separately tried to break each claim (`ADVERSARIAL_REVIEW.md`). One failed: the reading of REM 0407. It also showed that the lost *k* was published in 1973 and found eight faults in the code. All were fixed or are reported, and the numbers here are from after the fixes. A second reader, given only raw passages, reached the same account of the lost *k* and proposed the wider rule about the preceding sound, which was then counted.

## Tests of the software

`tests/` checks that the published files are unchanged, that source texts are copied exactly, that damage, uncertainty and unknown meaning stay apart, that no claim rests on speculation, and that the numbers quoted in the claims match the reports.
