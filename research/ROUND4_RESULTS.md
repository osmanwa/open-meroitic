# Round 4: results

29 December 2026. Six lines of work from the task board, run by six agents in parallel, 59 tests in all. Every test on Meroitic data was sealed in `prereg/` before it was run.

**No new meaning was established. The score stays 0 of 25.** Nothing came back positive, so no result went to a second red team.

| Line | Result | Where |
|---|---|---|
| Egyptian, Demotic and Greek loans | **Negative.** A sound-only matcher finds the donor of a known loan far better than chance (p = 0.0001) but cannot name it: the true donor is in the first ten for 2 of 18 known loans on the Demotic list and 0 of 12 on the Coptic list, against a sealed pass mark of half. It was therefore not run on unknown words. | `experiments/loans/` |
| Better readings | **Missed its mark, narrowly.** One reader, ten Karanog texts read blind from Griffith's hand copies: 12.2% of signs wrong (mark 12%) and 52.6% of words matching the edition (mark 60%). The machine reading of the same texts has 26.4% and 27.5%. Not extended to the machine-only texts. | `experiments/readings/` |
| Slot meanings | **Negative.** The slot a word stands in does not predict the class of a word it has not seen: 22 of 60 right on held-out texts against 17.1 expected (p = 0.087). No unknown word gets a prediction. | `experiments/slots/` |
| REM 1333 | *tdmlo*, *ttmdebxelo* and *henese* were not found translated in any source that could be read. The general idea behind C13 is already in Carrier 2001 (p. 33) and Rilly 2020. | `experiments/rem1333/`, with a one-page question for a specialist in `SPECIALIST_PAGE.md` |
| Open literature, 2016 to 2026 | 47 published meanings that the lexicon lacks or holds differently, from 8 open papers. They are other people's results and do not count toward the 25. Not yet merged into the lexicon. | `experiments/literature/proposed_additions.csv` |
| Red team of round 3 | The one confirmed prediction (names and sex, P3) **stands** (AUC 0.762, p = 0.004, and p = 0.008 with labels permuted inside each site). C13 stays class D with narrower wording. **C14 is lowered to class E.** The frozen split leaks through names. | `experiments/redteam_round3/` |

## What changed because of it

- `data/evidence_registry.csv`: C13 reworded, C14 lowered to E.
- `data/splits_v2.json`: a list of 68 held-out texts with no name link to the dev side, to be used for any test that involves names or epitaph slots.
- Two figures corrected: the Morfessor score is not stable from run to run (63 to 67% of known stem boundaries, precision 62 to 63%), so the files now give the range; the related-languages test ran on 12 words, not 14.
- One page citation corrected in the lexicon: *atri* "Hathor" is on p. 51 of Rilly 2003 II, not p. 50.
- A side finding to check: 60 of the 366 machine-only texts appear to have a printed reading already under another id (Shablul, Meroe and second copies of Faras texts). If that holds, 306 texts are truly machine-only.

## What would move things now

1. The three volumes of the *Repertoire d'epigraphie meroitique* are on Persee, which blocks scripted downloads. Downloaded by hand, they give a drawing for every machine-only text.
2. A second blind re-reading with two readers, counting only the signs they agree on.
3. A specialist's answer to `experiments/rem1333/SPECIALIST_PAGE.md`.
4. Loans with a second constraint: a semantic field first, then sound.
