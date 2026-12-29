# REM 1333, the two class D readings: results (board tasks 10, 11, 12)

**Verdict.** None of the three forms (*tdmlo*, *ttmdebxelo*, *henese*) was found translated or linked in any source that could be read. But two parts of C13 are not new, and one piece of its counter-evidence is wrong as worded. The test for *t-* is inconclusive: it has almost no power at this corpus size. No word meaning is established. The score stays 0.

## Task 10. Are the readings in print?

| Form | Found in print? | Where it does occur |
|---|---|---|
| *tdmlo* | Not found with a meaning. | Carrier 2001, *Meroitic Newsletter* 28, p. 24 (transliteration, line 21) and p. 33 (list of number phrases: "henese72tdmlo"). No note, no translation. |
| *ttmdebxelo* | Not found with a meaning. | Carrier 2001, p. 24 (line 20). No note, no translation. |
| *henese* | Not found with a meaning, and not linked to *anese*. | Carrier 2001, p. 24 and p. 33. Printed with *h* (underlined h), no brackets, no dot. |

What is already in print and bears on C13 and C14:

1. **The general idea of C13 is Carrier's.** Carrier 2001, p. 33, after listing the number phrases: the verb *ked* goes only with *brlh*, and "si l'on tuait (?) les hommes, on prenait peut-être la précaution de capturer (?) le cheptel (?)". So "men killed, livestock captured" is a published guess. Carrier does not name the verb.
2. **Rilly 2020 states the frame.** Rilly 2020 (Dotawo 7, section 4.5 to 4.6, CC BY-NC) says of REM 1333 that the verbs of the second clauses are "take" vel sim., and that "the forms ending with -l-o in REM 1333 are very probably periphrastic, as they include participles followed by the article -l and the copula -o". His Table 2 lists for REM 1333 the "seize" verbs *kbxelo* (line 14), *arohe-bx* and *tk-bxe-l-o* (lines 16 to 17). For line 20 (*ked*) and line 24 (*kede-bx*) the "seize" cell is empty. He does not list *ttmdebxelo*, *tdmlo* or *tthdebxne*. So the specific readings are not in Rilly 2020, but the claim "an -l-o form after counted animals in this text is a participle of taking" is his frame, not ours.
3. ***anese*.** Rilly 2003 II p. 28 (entry *anese*; page number read from the scan) gives REM 1088, 1333 and 1066A, a variant *anise*, and Millet's "head of cattle". No *henese*. Rilly 2020 has *anese* "donkey" (example 20, REM 1333 line 16).
4. **A third instance was not in the registry text.** Line 24 ends *anese 29 : tthdebxne* (Carrier p. 24). Carrier warns (p. 33) that *h, m, s* are "trois lettres au tracé presque semblable". So *tthdebxne* may be the same word as *ttmdebxelo* with another ending. This is an observation from the printed text, not a test.
5. **The *h* of *henese*.** The registry says it "stands at a damaged edge". What can be checked: it is the first sign of line 21, and Carrier prints it without brackets. I found no statement by Carrier that the edge is damaged there. The plates were not examined. The registry sentence needs a source or should say "line-initial".

### Places searched

Read in full or searched as text (local copies in `vendor/`, not in the repository):

- Carrier 2001, MN 28, p. 21 to 53: every lettered note A to UU and the section on numbers. The three forms occur only in the transliteration and the number list.
- *Meroitic Newsletter* 1 to 28 and 30 (OCR text; no. 29 has no text layer): string search for the three forms and for *tdml, ttmd, tthd, henes*. Only MN 28 has them. MN 30 (Millet on the Kharamadoye text) cites REM 1333 for *kdi-m-dxe* and *asebe* only.
- Rilly 2003, both volumes (OCR of the scan, and the HAL text of volume 1): no hit for any form. Volume 1 p. 137 to 139 cites REM 1333 lines 13 and 14 only (*ked*).
- Rilly 2016 (UEE), Rilly 2020 (Dotawo 7), Rilly 2022 (BSFE 205), Rilly 2022 (Der Antike Sudan 33), Rilly "L'écriture méroïtique": no hit.
- Web search, 7 queries on 29 December 2026, with the three forms, "Abratoye", "REM 1333", "anese": no page holds any of the three forms outside Carrier.

### Could not be read

- **Millet 1996** ("The Wars against the Noba", Simpson Festschrift II, p. 609 to 614). It treats the parallel text on Abratoye's offering table (REM 1088), not the stela. The Harvard Giza host did not resolve, and the Wayback index has no copy of the chapter. Copies on file-sharing sites were left alone. Known only through Carrier p. 31 and Rilly 2003 (*anese* = "head of cattle", p. 612).
- **Rilly 2007** (*La langue du royaume de Méroé*), **Rilly 2010**, **Rilly and de Voogt 2012**. Not open. A search snippet shows that Rilly and de Voogt quote REM 1333 line 16 (*kdi mdxe 35 anese 25 kelw arohe-bx*); I did not open the file-sharing copy, so I cannot say whether lines 20, 21 or 24 are treated.
- **Rilly and Francigny 2011** (Sudan & Nubia 15): cites REM 1333 for *mdxe* by snippet only. Not read.
- **Hintze 1979, Hofmann 1981, Hallof's editions and dictionary.** Not available.
- Carrier's plates X to XIII (two photographs, 1961 and June 2000, a facsimile and a cursive transcription) were not examined.

"Not found" here means not found in the works above.

## Task 12. Is any verb attested both with and without *t-*?

**Answer: yes for one stem, and it is already in print. The statistical test cannot tell *t-* from chance.**

Sealed plan: `prereg/2026-12-29_rem1333.md` (commit 27851df, sealed with the code and `dev.json` before the held-out run).

Test: count stems X such that X and *t*X are both word types on one side of the split, X has two or more signs, and X is verb-like by form (lexicon verb, filiation predicate, or blessing verb). Null: first signs shuffled among types of the same length, 10,000 times.

| Side | Sign | Pairs | Stems | Null mean | p | Holm p |
|---|---|---|---|---|---|---|
| dev (296 texts, 2,210 types) | *t* | *dxe / tdxe*, *dxelowi / tdxelowi*, *bqo / tbqo* | 2 | 1.14 | 0.32 | |
| dev | *te* | *dxelowi / tedxelowi* | 1 | 0.97 | 0.64 | |
| held-out (97 texts, 680 types) | *t* | *dxelowi / tdxelowi* | 1 | 0.28 | 0.25 | 0.28 |
| held-out | *te* | *dxelowi / tedxelowi* | 1 | 0.15 | 0.14 | 0.28 |

- Sealed prediction: 0 to 2 stems on the held-out side, most likely 1. Observed: 1. The one stem is *dxe*, which was already paired on dev. No new stem.
- Pass mark (at least 2 stems and Holm p < 0.05): not met. Verdict by the sealed rule: **inconclusive**.
- Known-answer control, dev: of three established prefixes hidden in turn, *e-* is recovered (4 stems against 0.73, p = 0.008); *y-* (p = 0.42) and *p-* (p = 0.35) are not. On the held-out side none is recovered (*e-* p = 0.07, *p-* p = 0.53, *y-* no pair).
- Planted control at held-out size: detected in 25% of runs with 1 planted pair, 80% with 2, 97% with 3, 99% with 4.
- Power at held-out size, from 200 random sets of 97 dev texts: 4.5%.
- Tests run: 2 sealed (held-out), 2 on dev, a scan of all 23 first signs on dev, plus power and planted runs.

What the pairs are:

- *dxe* "born" with *tdxe* / *tedxe*, and *erike* with *terike* (the second fails the "X attested as a clean type" rule on these sides, but is the same pattern). Rilly 2020, section 4.6: "te-dxe-l (or t-dxe-l) and t-erike-l ... include a prefixed element t(e)-, the participles dxe 'born' and erike 'begotten,' and the final article". He reads *t(e)-* as a worn form of a noun *yet-* "person", not as a verbal prefix.
- *bqo* "control" with *tbqo*, a title. Rilly 2003 II p. 227 thinks the title is built on the verb.

**Effect on C13.** The sentence "No verb is securely known both with and without *t-*" should be replaced. Suggested text, for the lead to apply: "An element *t(e)-* stands before the participles *dxe* and *erike* in the filiation words (Rilly 2020, section 4.6), and the title *tbqo* is built on the verb *bqo* (Rilly 2003 II p. 227). Rilly reads that *t(e)-* as a noun 'person', not as a verbal prefix. A shuffle test finds no more such pairs than chance (held-out: 1 stem against 0.28, p = 0.25; power 4.5%)." This neither strengthens nor weakens C13 by test. It does give *t-dm-l-o* a printed structural parallel (*t-dxe-l-o-wi*), which a specialist can judge. That parallel is my observation and is not evidence.

## Task 11

`experiments/rem1333/SPECIALIST_PAGE.md`. Every statement in it is tied to a registry row, a printed page, or this file.

## Hypotheses tested

| Hypothesis | Verdict |
|---|---|
| C13 or C14 is already in print as a specific reading | Not found in the works read; five works unread |
| The general idea of C13 (livestock captured, not killed) is new | Refuted: Carrier 2001 p. 33; Rilly 2020 section 4.5 to 4.6 |
| H1: *t* stands before verb-like words more often than chance (sealed) | Inconclusive (p = 0.25, power 4.5%) |
| H2: the same for *te* (sealed) | Inconclusive (p = 0.14) |
| "No verb is known with and without *t-*" (registry wording) | Refuted as worded: *dxe / t(e)-dxe*, *erike / t-erike* are in print |

## Not checked, and what would make it feasible

- Millet 1996, Rilly 2007 and 2010, Rilly and de Voogt 2012, Hallof: a library copy. Ten minutes each with the index for REM 1333.
- Carrier's plates X to XII: they are probably in the MN 28 scan or on the Newsletter site. Someone should look at the start of line 21 on both photographs before asking for a new one.
- The *t-* test needs about three times as many verb-like types to reach useful power. Hallof's editions or the M2 re-readings would supply them.
- REM 1333 itself is not among the 393 reliable texts in this repository (it is one of the typed Newsletter texts, held locally). Nothing here tests the readings on the stela.
