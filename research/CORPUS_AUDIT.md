# Corpus audit

The published corpus was only read, never changed. One metadata error is corrected in a separate file, `data/metadata_corrections.csv`.

## What is there

| | Texts |
|---|---|
| Entries, all with a unique number | 773 |
| Griffith's printed editions, transcribed by machine | 384 |
| Checked by a person (not a specialist) | 23 |
| Unchecked machine readings only | 366 |
| Near-duplicate pairs | 19 |
| Used for inference (reliable, one copy of each) | 393 texts, 6,472 words, 3,188 different spellings |

The number 773 is right as a count of entries. It is not a count of 773 usable texts, because almost half have only a machine reading.

## The machine readings are much worse than stated

Their author estimates that 80 to 95% of signs are right, and this project's README repeated that. For 242 texts there is also a printed or checked reading, so the claim can be tested.

| Measure | Result |
|---|---|
| Signs that differ, whole text | 34% (95% interval 30 to 38%) |
| Signs that differ, only inside the stretch the machine covered | 25% (23 to 27%) |
| Texts with more than 20% error inside that stretch | 65% |
| Machine words that match a word of the edition | 31% (792 of 2,552) |

59% of the errors are signs the machine left out. Differences of spelling convention explain about 2 points. The printed side was also transcribed by machine and has some errors of its own, so 20 to 25% is a fair figure for the covered stretch. The machine tool's own doubt rate does track its real error (r = 0.76).

**Consequence:** the 366 machine-only texts are left out of every analysis, and they get no experimental interpretation.

## The 265 texts where nothing was recognised

| Cause | Texts |
|---|---|
| Machine reading too poor | 207 |
| Printed edition: fragments, labels, accounts, or words nobody has explained | 57 |
| Checked reading | 1 |

66 of the 265 have fewer than eight signs. Some printed ones were recognisable after all: REM 0050, REM 0061, Meroe 31, 37 and 45 contain damaged blessing formulas. After adding published meanings the first version had missed, 21 of the 265 show at least one.

## Metadata

`data/normalized_corpus.parquet` has one row per text and `data/tokens.parquet` one row per word. Anything not known is written `unknown`. No absolute date is given for any text, because the sources used here do not give one. For Karanog, Griffith's stage of lettering is recorded as a relative date where he stated it.

Damaged signs, uncertain readings and words of unknown meaning are three separate fields and are never combined.

Run: `python -m src.preprocessing.audit`
