# Red team of round 3 (board tasks 15, 16, 17)

Agent: redteam1. Date: 29 December 2026. Plans sealed before any test: `prereg/2026-12-29_redteam_round3_1.md`, `_2.md`, `_3.md` (commit `42a21e3`).

## Verdicts

1. **P3 (names and sex on new texts) stands.** It reproduces exactly (AUC 0.762, p = 0.004). It survives a stricter name-family rule (AUC 0.761, p = 0.004, 17 mothers and 17 fathers) and labels permuted inside each site (p = 0.008). My own cruder extraction of the names missed its own control mark and is reported below as a weaker second line. On the repaired 158-text set the result is thinner (p = 0.03 inside sites).
2. **C13: keep at class D, with a narrower wording. C14: lower to class E.** The table "animals are never killed" does not reach significance however it is counted, and the idea is already in Carrier 2001, p. 33, which the registry says does not have it. For `tdmlo` the corpus gives no support for a prefix *t-*, and there is a rival division with an established word. For `henese` both cited lines of evidence are empty: every counted noun stands before its number, and "the same kind of verb" is claim C13.
3. **The frozen split leaks through names.** 17 of the 38 held-out texts that name a parent share a parent's name family with a dev text (45%). 4 held-out texts have the same mother and father as a dev text. One held-out text (REM 0289) contains a dev text (REM 0219) almost whole. Inside dev, the name-and-sex model scores AUC 0.95 on linked names and 0.74 on unlinked ones. The split is not unusual in this (fresh splits average 17.3 linked texts), so the fault is in the family rule, not in the draw. A clean held-out list of 68 texts is proposed in `splits_v2_proposal.json`. `data/splits.json` was not changed.

Nothing here is a positive result that needs a red team. No new meaning is claimed.

---

## Task 15. P3: names and sex

### What I attacked

The registered result: a model trained on the parents' names of the 393 texts ranks new mothers above new fathers, AUC 0.76, p = 0.003, 19 mothers and 17 fathers.

Two lines of attack, 11 sealed tests on my own reimplementation (`p3.py`, `p3_results.json`), then the same attacks on the original extraction (`p3_posthoc.py`, `p3_posthoc.json`). The second set was added after the fact, because my own extraction failed its control. It is marked "not sealed" in the ledger.

### My reimplementation failed one of its two controls

- My parent rule takes the single word before the filiation word. It finds 209 of the 278 names the original code finds: 75%, below the 80% mark I set. The original joins several words into one name; mine keeps only the last.
- One mislabel is confirmed: in REM 1342 my rule takes `dxeye` (a mother's name that begins like the word for "born of") as the filiation word and labels `sdpke` a mother.
- The second control passed: 10-fold cross-validation by name family on the old corpus gives AUC 0.77 (mark 0.6).

So the numbers from my own extraction are a second, cruder look. The verdict rests on the original extraction.

### Numbers

| # | Attack | Mothers, fathers | AUC | p | Sealed |
|---|---|---|---|---|---|
| | Original code, registered set, rerun | 19, 17 | 0.762 | 0.004 | no |
| | Original names: stricter family rule S1 | 17, 17 | 0.761 | 0.004 | no |
| | Original names: labels permuted inside each site | 19, 17 | 0.762 | 0.008 | no |
| | Original names: S1 and no shared run of 5 letters | 13, 14 | 0.874 | 0.0004 | no |
| | Original names of 12 letters or fewer | 16, 11 | 0.926 | 0.0001 | no |
| | Original names over 12 letters | 3, 6 | 0.278 | 0.86 | no |
| | Original names, mother and father in one text | 8 texts, mother higher in 7 | | 0.035 | no |
| | Repaired set: all | 22, 19 | 0.706 | 0.012 | no |
| | Repaired set: S1 | 20, 19 | 0.700 | 0.017 | no |
| | Repaired set: inside each site | 22, 19 | 0.706 | 0.030 | no |
| A1 | My extraction, registered model | 12, 14 | 0.804 | 0.004 | yes |
| A1 | My extraction, naive Bayes on first and last letters | 12, 14 | 0.750 | 0.017 | yes |
| A2 | S1 | 10, 13 | 0.800 | 0.007 | yes |
| A3 | S2: S1 and no shared run of 5 letters | 9, 11 | 0.758 | 0.029 | yes; under 10 on one side |
| A4 | S3: no shared run of 4 letters | 5, 7 | 0.629 | 0.26 | yes; untestable, too few names |
| A5 | Labels permuted inside each site | 12, 14 | 0.804 | 0.008 | yes |
| A6 | Labels permuted inside each reader | 12, 14 | 0.804 | 0.002 | yes |
| A7 | Mother and father in one text | 5 texts, mother higher in 5 | | 0.031 | yes |
| A8 | Names of 12 letters or fewer | 12, 14 | 0.804 | 0.004 | yes; same set as A1, my rule makes no long names |
| A9 | Repaired set, S1 | 12, 14 | 0.690 | 0.054 | yes |
| A9 | Repaired set, inside each site | 14, 15 | 0.714 | 0.067 | yes |

p values are one-sided, from 20,000 label permutations. No correction was applied in favour of the claim. S1 drops a new name within edit distance max(1, 25% of the shorter name) of any old parent or old deceased name.

### What I found

- **Close names did not carry it.** The stricter rule removes 2 of 36 names and changes nothing (0.761). Removing every name that shares 5 letters in a row with an old name raises the AUC.
- **Site did not carry it.** The new parents come from Nag Gamus, Arminna, Sedeinga, Debeira West, Kerma, Qustul and Karanog, with both sexes at most sites. Inside-site p = 0.008. Caveat: 12 of the 36 names have no usable site ("not stated in MN6", "see MN4"); the permutation treats each of those two labels as one site.
- **Length and -ye did not carry it.** Name length alone: AUC 0.50. "Ends in -ye" alone: 0.60. The model with the -ye end features removed still gives 0.80 on my set.
- **The run-together names hurt the result, they do not make it.** 9 of the 36 registered "names" are longer than 12 letters and are several words joined by the parser (`sedxnyitokeqoodslipeboliedxliendpo`). On those the model is below chance (0.28). On the 27 real-looking names it is 0.93. The registered AUC of 0.76 is a mix of the two.
- **The repaired duplicate rule is the weak point.** With 158 texts the original extraction gives p = 0.012 overall and 0.030 inside sites. My cruder extraction gives 0.054 and 0.067. The sign holds everywhere; the margin is small.
- **The readers' knowledge of the formulas.** For the Newsletter 6 texts (22 of my 26 names) the source is the REM computer printout, which prints the editors' own segment codes beside each line: 13B for the mother's clause and 13C for the father's (seen on pdf pages 37 and 43). The labels there come from the editors, not from the reader. I checked 4 names on those two pages against the image (`pmreye`, `kdiliye`, `piyese`, `mloye`): all four are typed as printed. I planned 8 names from a fixed random sample and did 2 of the 8 (`pmreye`, `piyese`) plus two more on the same pages. The other 6 were not checked. I am a language model, so this is a consistency check only.

### Verdict by the sealed rule

The rule asked for three things. A2 and A5 pass (p = 0.007 and 0.008). A1 asked for my AUC within 0.03 of 0.76; mine is 0.804, outside the band on the high side, and my extraction failed its 80% control. I therefore do not rest the verdict on my extraction. The original code path reproduces to the digit and passes both attacks. **P3 stands.** It supports C06 (name shape carries some information about sex). It does not support any meaning of any word.

What would break it: an independent re-reading of the names in which the mother or father label changes for several of the 36, or new parents from the south (Meroe, Sedeinga in number) on which the AUC falls to 0.55 or below.

Not checked: the stone or the photographs; 6 of the 8 planned spot checks; whether the readers copied restorations.

---

## Task 16. C13 and C14 in REM 1333

This section was written before I read `research/ADVERSARIAL_REVIEW.md` or `vendor/mnl_typed/review_dm.md`. The comparison with the first review is at the end.

Code: `c13c14.py`, numbers: `c13c14_results.json`. 8 sealed tests. Dev figures first, held-out in brackets.

### What was checked

**T8. The print.** I read Carrier 2001 (MN 28, p. 24, pdf page 32) from the page image. `ttmdebxelo`, `henese72tdmlo` and `anese29:tthdebxne` are typed as printed. The *h* of `henese` is printed without brackets, so the editor read it and did not restore it. There is no word divider between `ked` at the end of line 20 and `henese` at the start of line 21, and none between `72` and `tdmlo`. The four forms do not occur in the text layers of Rilly 2003 or Rilly 2016 held in `vendor/`.

**A fact the registry has wrong.** C13's novelty note says the idea was "not found in ... Carrier 2001". Carrier 2001, p. 33, after listing the counts, writes that the verb *ked* goes only with *brlh*, and that "si l'on tuait (?) les hommes, on prenait peut-être la précaution de capturer (?) le cheptel (?)". That is the core of C13: men are killed, animals are taken. What is left of C13 as possibly new is only the naming of `tdmlo` and `ttmdebxelo` as the verbs, and the link to *dm*.

**A second fact.** Carrier (note MM) follows Millet 1996, p. 612, in reading *anese* as "heads (of cattle) (?)". "Donkey" is Rilly 2020. The corpus held here has *anese* in two texts only, REM 1333 and REM 1088, and both belong to the same man, Abratoye. It is in none of the 393 reliable texts.

**T1. The ked table.** By my mechanical count from the typed text: 3 of 10 counts of men are followed by *ked*, 0 of 5 counts of animals. Fisher one-sided p = 0.26, two-sided 0.51. Without `henese` among the animals (its being an animal is C14): 0 of 4, one-sided p = 0.33. The registry's own table, 4 of 9 against 0 of 5, gives 0.13 one-sided and 0.22 two-sided, so the 0.13 in the registry is the one-sided figure. On every count the table supports nothing by itself. Most counts of men (5 of 9 or 7 of 10) have no *ked* either, so "no *ked*" does not mark a clause as being about taking.

**T2. A known verb inside the word.** 2 of 608 unknown word types of 4 to 7 letters contain *dm* (0.3%; held-out 2 of 146, 1.4%). 14 of 608 contain any 2-letter verb stem (2.3%; held-out 4.1%). 30 of 608 contain any known verb stem (4.9%; held-out 8.2%). All are under my 5% mark for the 2-letter case, so this attack does not land: *dm* inside a short word is not what chance usually gives. The reading was made after seeing the word, and any of 58 verb forms could have been matched, so the fair figure is the 5 to 8%, not the 0.3%. The part of the test on words ending in *-lo* was empty (no unknown type of that shape in the list) and says nothing.

**T3. A prefix t- on verbs.** The control passed on dev: *y-/ye-*, the established prefix, ranks 2nd of 15 consonants. *t-* ranks 12th of 15. Against random stems of the same lengths p = 0.77. The only two hits are `tbqo` and `tkbte`, and `tkbte` is the published stem *tk* with *-b-te*, not *t-* + *kb*. On held-out *t-* ranks 3rd (p = 0.12), but there the control fails (*y-* ranks 5th), so that figure says nothing. **The corpus gives no support for dividing `tdmlo` as t-dm-lo.**

**T4. Other divisions.**
- `tdmlo` also contains the established word *mlo* "good" (Rilly 2003 II, p. 132). 10 word types in the reliable texts end in *-mlo* (`semlo`, `lemlo`, `pxemlo`, `tomlo`, `xmlo` and others). No word type in the 393 texts contains *tdm*. So td-mlo is a rival division with at least as much backing in the word list as t-dm-lo. 18% of unknown types of 4 to 6 letters hold two or more lexicon items, as `tdmlo` does (held-out 20%).
- `ttmdebxelo` holds no lexicon item of 2 letters or more. The run *tmde* occurs in 12 word types of the reliable texts and 14 of the new ones, and every one is the kin word *yetmde* "nephew or niece" (established) or *stmde-*. A division t-tmde-bxe-lo, with the *tmde* of *yetmde*, explains the *-de-* that the *dm* reading leaves unexplained. I do not claim it is right. It is a rival that the registry does not weigh.
- `tthdebxne` in line 24 follows `anese 29`. It is the same frame as `anese 100 kelw ttmdebxelo` and differs in one letter of the stem, *h* for *m*. Carrier himself calls h, m and s the "trio infernal" of this stone. If the two are one verb, the stem is tt?de- with an uncertain third letter, and the equation *tm* = *dm* loses its one fixed consonant. The endings also differ: *-bxe-lo* against *-bx-ne*.
- In favour of C13: `ttmdebxelo` ends like `kbxelo` and `tkbxelo`, which Rilly 2020 analyses as verb + *-bxe-* + *-lo*, and *-debx-* also ends `kedebx`. So the word is probably a verb with a plural object. That part rests on a published analysis and does not depend on C14.

**A rival for the syntax (noticed while reading the text, not a sealed test).** `nmro` follows a count four times: `ttmdebxelo : nmro`, `tdmlo : nmro`, `[...]e 70 nmro`, `brlh 50 nmro`. In two of the four there is no other word between the count and `nmro`. `nmro` may be the predicate, or it may open the next clause. If it is the predicate, `tdmlo` need not be a verb at all. The registry does not mention `nmro`.

**T5. h- against a-.** No pair of variants of an established word differs by *a-* against *h-* or *he-*. Among word types there is no pair (*a*+R, *h*+R) or (*a*+R, *he*+R) on either side of the split. Other consonants give 0 to 3 such pairs on dev. The control passed: *a-* against nothing gives 22 pairs on dev against a median of 6 for a consonant (held-out 4 against 1). **Nothing in the corpus supports *h(e)-* as a spelling of *a-*.**

**T6. Rival readings.** None of `henese`, `menese`, `senese`, `nese`, `enese`, `xenese`, `kedhe` occurs as a word anywhere else in the 393 texts or the 151 new ones. Two reliable word types end in *-nese* (`ssornese`, `tnese`). So no rival reading is attested either. Within REM 1333 the scribe writes *anese* three times with *a* (lines 16, 19 to 20, 24) and this form once. One odd spelling among four in nine lines is more easily a different word or a miscut sign than a free variant.

**T7. Number order.** In the dev documents all 59 numerals follow a word. In REM 1333 all 19 do. "Both stand before a number" is true of every counted noun and does not tie `henese` to `anese`.

### Verdict for each reading

**C13: keep at class D, reworded.** What survives: after counts of *anese*, the words `ttmdebxelo` and `tthdebxne` are probably verb forms with a plural object (the *-bx(e)-* of Rilly 2020), and the known verbs after animal counts in this text are verbs of seizing. That is plausible and weak, and the first half is Carrier's. What does not survive at D:
- "`tdmlo` contains *dm*": lower to class E. No prefix *t-* in the corpus (rank 12 of 15, p = 0.77), a rival division td-mlo with an established word, and `nmro` as a possible predicate.
- "`ttmdebxelo` contains *dm*": already class E. It now has a rival (*tmde*) and a sister form with *h* for *m*.
- The table of *ked* should not be cited as evidence: p = 0.13 to 0.33 one-sided depending on the count.
- The novelty note must name Carrier 2001, p. 33.

**C14: lower to class E.** Its two cited lines are "before a number" (true of all counted nouns, 59 of 59 and 19 of 19) and "the same kind of verb" (which is C13, class D; a claim may not rest on class D). Nothing contradicts the reading, so it is not rejected. What speaks for it is only the rare ending *-nese* and the place in a list of booty. What speaks against: no *h-/a-* alternation anywhere, and three plain *anese* by the same hand in the same lines. It also inherits the doubt about *anese* itself (Millet "heads of cattle", Rilly "donkey", two texts of one man).

What would settle them: the photograph already asked for (lines 20, 21, 24), with the question put as "is the third sign of `ttmdebxelo` and of `tthdebxne` the same sign, and is the first sign of line 21 *h*, *m*, *s* or *a*". And one more text with `nmro` after a count.

Books not read: Hintze 1979, Hofmann 1981, Millet 1996 (known only through Carrier's citation), Rilly 2007 and 2010, Rilly and de Voogt 2012, Hallof.

### Compared with the first review (read afterwards)

I read `vendor/mnl_typed/review_dm.md` after writing the section above. `research/ADVERSARIAL_REVIEW.md` does not discuss REM 1333.

- **Already found by the first reviewer:** Carrier p. 33 has the slot argument; `tthdebxne` may be the same verb; `nmro` shows the slot after a number is not always a verb; no *h-*/vowel alternation; the *ked* table is weak. I found these independently, so they are confirmed, not new. The registry text was not brought into line with that review: its novelty note for C13 still says "not found in Carrier 2001".
- **New here:** the count for the prefix *t-* with a passing control (rank 12 of 15, p = 0.77); the count of *a-*/*h(e)-* pairs with a passing control (0); the rival td-mlo; the number-order check (59 of 59); the note that 0.13 is one-sided and that a mechanical count gives 0.26; that *anese* itself is in two texts of one man and was read differently by Millet.
- **Where the first reviewer answers my rival:** *yetmde* is a noun that takes the plural *-leb*, not *-bx*, so t-tmde-bxe-lo is a poor division. I accept that. The reviewer's own rival, ttm-de-bxe-lo with the verb or causative *de* (compare `kedebx`, `idebx`, `edebx`), is better and also leaves no *dm* in the word.
- **Where we differ:** the first reviewer keeps C14 at D, "at the strong end", on the ending *-nese* after a numeral in a list where *anese* stands three times. That ending is rare: 2 of 3,017 word types in the reliable texts end in *-nese*. My sealed rule looked only at the two lines of evidence the registry cites, and both are empty, so by that rule it is E. If the registry is rewritten to cite the rare ending and the list position instead, and to say "the word *anese*, miswritten or misread" in place of "another spelling", D is defensible. As it is written, "another spelling" is the part with nothing behind it.

---

## Task 17. Leaks across the frozen split

Code: `split_leaks.py`, numbers: `split_leaks_results.json`. Dev 296 texts, held-out 97 (60 funerary). No reading was tested on the held-out side; the two sides were only compared.

Controls: all 8 links in `splits.json` are on one side. Planted control: 10 dev parent names with one letter changed, attached to 10 held-out texts, were all found (10 of 10).

| | Measure | Count |
|---|---|---|
| M1 | Held-out texts sharing a parent's name family with a dev text, repository's `people()` | 17 of 38 with a parent (45%); 18% of all 97 |
| M1 | The same with my own parent rule | 16 of 35 (46%) |
| M2 | Sharing a name family of any role (parents and deceased) | 28 of 53 with a name (53%); 29% of all 97 |
| M2 | Sharing exactly the same name | 16 of 97 |
| M3 | Same mother and same father as a dev text | 4: REM 0289 with REM 0219; REM 0231 with REM 0229 and 0329; REM 0244 with REM 0248; REM 0316 with REM 0250 and 0259 |
| M4 | 4-gram overlap over 0.6 of the longer text | 1: REM 0051 with REM 0052 (0.85; `bkelo ere berekel semlo` in both) |
| M4 | 4-gram overlap over 0.75 of the shorter text | 14, mostly short texts inside a long one; the real one is REM 0289, whose first 136 letters are REM 0219 (0.88) |
| M4 | The same on funerary texts with the 40 commonest formula words removed | 0 over either mark; median best overlap 0.32 of the shorter |
| M5 | Held-out tokens whose word type occurs in dev | funerary 63%, documents 51%, royal 43%, graffiti 44%; 9 of 60 funerary texts are over 80% |
| M6 | Same object description and site | 1 (Meroe_28 with Meroe_27 and 31: `ato mlo elxte at mlo` in both) |
| M6 | Consecutive REM number, same site, shared parent family | 4 (REM 0278/0279, 0508/0507, 0051/0052, 0238/0237) |

**Null.** 200 fresh splits of the same families in the same strata give 17.3 linked texts on average for M1 (range 10 to 26) and 28.1 for M2 (19 to 39). The frozen split sits in the middle (60% and 56% of fresh splits have at least as many). A split by name family would give 0.

**M7. Does the link matter? (dev only, 1 test.)** 20 pseudo-splits inside dev. On average 63 test names, 22% of them linked to the training side. AUC on linked names 0.954, on unlinked 0.738, on all 0.786. Linked is higher in 20 of 20 splits (sign test p = 0.000002). A name test on the frozen held-out side would be inflated by about 0.05 AUC, and the linked names are close to a memory test.

The 25% edit rule chains loosely on short names, so M1 and M2 are upper counts. The exact-name count (16) and M3 (4) are lower ones.

### Which tests this can bias

- **Names (sex from shape, name endings, name families):** strongly. Use only the clean list, or split by name family.
- **Slot meanings in epitaphs (M3):** the title and kin words that follow a parent's name travel with the person. A held-out text of the same family repeats the dev text's titles in the same slots. REM 0289 against REM 0219 repeats a whole clause chain (`ssor mnpse`, `ant mnpse`, `yetmdelowi`, `stelowi`). A slot prediction "word X after a father's name is a title" would be confirmed there by the same people, not by new ones.
- **Formula grammar (blessing verbs, plural marking):** the formulas are shared by design and M4 shows no hidden copies once they are removed. The risk is in counting: one family's two epitaphs are not two observations. Count one vote per family of people.
- **Accounts and documents:** no link found beyond REM 0051/0052. Low risk.
- **Royal and temple texts:** REM 0005 (held-out) opens with the full text of REM 0041 (dev) (`ntkmni mnitore`), and Meroe_28 repeats Meroe_27. Short shared labels; low risk for word meanings, real risk for any test on royal names.

### Proposal

17 of 38 is over my 10% mark, so I propose a rule. Two options; the file implements the first.

1. **A clean held-out list (no text changes side).** `splits_v2_proposal.json` copies dev and held-out unchanged and adds `heldout_names_clean`: the 68 held-out texts that have no name-family link to dev (any role), no 4-gram overlap over 0.6 of the longer text, and no shared object description. It leaves out 29 texts and lists the dev partner of each. By kind the clean list has 34 funerary, 14 royal or temple, 12 documents, 6 graffiti, 2 unknown. Any test that involves names, persons, titles after names, or epitaph slots should be sealed against this list. Other tests can use all 97. Nothing is moved into dev, so nothing held-out is exposed.
2. **For any future split or new texts:** build families as now, then also join two texts when they share a name of any role within edit distance max(1, 25%) and at least 4 letters, or when one text's 4-grams cover 75% of the other's after the 40 commonest formula words are removed. Then draw as before.

Not checked: tombs. The corpus has no tomb or grave field (the `object` field says only "Altar" or "Stela" for most epitaphs), so "same tomb" could not be measured except through names and consecutive REM numbers. The Karanog grave numbers in Griffith 1911 would allow it.

---

## Hypotheses tested

| Hypothesis | Verdict |
|---|---|
| P3 falls under a stricter name-family rule | refuted (0.761, p = 0.004) |
| P3 is a site effect | refuted (inside-site p = 0.008) |
| P3 is a reader effect | refuted on my extraction (p = 0.002); 22 of 26 names come from one reader, so the test is weak |
| P3 rests on badly cut names | refuted: they lower it |
| P3 survives the repaired duplicate rule | supported on the original extraction (p = 0.012; 0.030 inside sites); inconclusive on mine (0.054, 0.067) |
| The ked table supports "animals are taken, not killed" | inconclusive: p = 0.13 to 0.33 |
| A random short word holds *dm* as often as `tdmlo` does | refuted (0.3% to 1.4%), with the caveat on free choice of verb |
| There is a verbal prefix *t-* in the corpus | refuted on dev (rank 12 of 15, p = 0.77) |
| `tdmlo` and `ttmdebxelo` have only one division | refuted: td-mlo, t-tmde-bxe-lo |
| *h(e)-* alternates with *a-* | refuted: 0 pairs |
| A rival reading of `henese` is attested | refuted: none is |
| "Before a number" ties `henese` to `anese` | refuted: all counted nouns stand there |
| Held-out texts are tied to dev texts by names | supported: 17 of 38 |
| The link inflates a name test | supported: 0.95 against 0.74, 20 of 20 |

Tests run: 11 sealed and 10 unsealed for P3, 8 sealed for C13 and C14, 7 measurements and 1 test for the split.

## What was not checked

- Any photograph or the stone.
- Six of the eight planned spot checks of typed names.
- Hintze 1979, Hofmann 1981, Millet 1996, Rilly 2007 and 2010, Rilly and de Voogt 2012, Hallof.
- Tomb numbers for the split.
