# Adversarial review of the eight claims

Reviewer's scripts: `src/validation/review_names.py`, `review_bened.py`, `review_chron.py`, `review_cat_ocr.py`, `review_misc.py`. Every number below comes from them unless marked otherwise.

Evidence classes: A established scholarship, B strong scholarly, C novel with several independent lines, D plausible but weak, E speculative. "Not found" means not found in the sources available here. Rilly 2007, Hintze 1979, Hainsworth's name studies and Rilly 2003 volume III were not available, so "not found" is a weak statement.

| # | Claim | Verdict | Class | Novelty |
|---|---|---|---|---|
| 1 | Names predict sex | SURVIVES WEAKENED | A for -r, D for -e/-ye | -r published since Griffith 1911; -e/-ye not found |
| 2 | -hte hides -k(e)- | SURVIVES, WEAKENED for a minority of cases | B | published by Schenkel 1973 |
| 3 | Spelling chronology | SURVIVES WEAKENED | D | the -kte/-kete part appears to be in use already |
| 4 | -bx- is plural | SURVIVES | A | Griffith, Hintze, Rilly |
| 5 | Place slot | SURVIVES WEAKENED | A for the grammar, D for new places | Griffith; Rilly 2003 |
| 6 | yesebohe / ytkide pair | FAILS | E | not found, but the text is misread |
| 7 | Category classifier | SURVIVES WEAKENED | D | method, not a finding about the language |
| 8 | Machine reading error | SURVIVES as a disagreement rate, WEAKENED as "misreading" | not applicable | not applicable |

## 1. Names

**What holds.** No sign of role leakage was found through word division. The formula is written on to the name in 28 of 164 mother cases and 15 of 147 father cases, but limiting the test to one-word names without a title leaves the result intact (-r 0/113 mothers, 17/88 fathers, p = 3e-7). The variant prefix ye- on the formula is about equally rare for both parents (3 of 160 and 5 of 134), so it gives no sign that the edition moved a ye- on to mothers' names in particular. It does not exclude it either.

**Site transfer.** With all spelling relatives of training names removed:

- Train on Karanog, test on the rest (91 names): AUC 0.66, balanced accuracy 0.60, p = 0.004.
- Train on the rest, test on Karanog (169 names): AUC 0.67, balanced accuracy 0.63, p = 0.002.

This is above chance and clearly below the cross-validated 0.75. The -r rule holds outside Karanog (0/54 against 5/42, p = 0.014). The -e and -ye rules do not reach significance there (32/54 against 18/42, p = 0.15; 22/54 against 11/42, p = 0.19). Final -e that is not -ye shows nothing (25/116 against 17/102, p = 0.39), so the feature is -ye, not -e.

**Strongest counterargument.**

- The strongest part is not new. Rilly 2003 II, p. 197, gives -r as an ending of men's names, credits Griffith, and calls the thesis generally accepted. He also lists -kror as male (p. 110) and kdi, mkse and -dxeto as parts of women's names.
- "0 of 128" leaves out a known disputed case. Rilly cites Hainsworth's three possible female names in -r, one of them REM 0234/4. The corpus has it as `xrtedxelowi`, "xr, born of", written as one word. The tokeniser needs three letters before the formula and does not split it, and `names_gender.py` also drops names under three letters. Rilly judges these cases inconclusive, but the claim should say 0 of 128 plus one disputed name excluded by a length rule.
- In the blind set the classifier gets 22 of 29 right. Always answering "female" also gets 22 of 29. Only the ranking (AUC 0.87, p = 0.001) and balanced accuracy (0.79) show skill. Without the names holding a published female element, 21 names remain, AUC 0.83, p = 0.007.

With -r and the published female elements removed from the parents' names, cross-validated AUC is still 0.73, so there is a remainder, mostly -ye.

**Class:** A for -r. D for -ye. **Novelty:** -r published; -ye as a female leaning not found.

## 2. The verb in -hte

**What holds.** My own ending parser gives the same count: of 51 texts with a water verb in -hte, 31 have a bread verb with -k(e)te, 7 have a bare bread verb, 13 have none. No `-xrte` occurs in a blessing (the one string match, `yixrtenkelw`, is another word). The plurals behave the same way: psixrbxte, holbxte and pholbxte lose the -k- after x, while the singulars of xr and hol never do. That is a real second line of evidence, because it ties the loss to the preceding consonant and not to the water verb.

**Strongest counterargument.** This is a published result.

- Schenkel, "Zur Struktur des Verbalkomplexes in den Schlußformeln der meroitischen Totentexte", Meroitic Newsletter 12 (1973), notes that the drink verb takes -te where the eat verb of the same text takes -ke-te. He finds that forms without -ke occur after a final h or x sound, including the plurals, and explains them by assimilation of k. Source: http://www.meroiticnewsletter.org/MeroNews12.pdf
- Rilly 2020 (`vendor/dotawo/rilly.txt`, lines 126 to 128) says -kte or -kete "can be reduced to -te as a result of assimilation with the first suffix", crediting Hintze for the analysis of the endings.

**The singular alternative.** Rilly gives -te as the singular optative and a bare verb as the singular imperative, perhaps addressed to Isis alone. So the 31 of 31 count leaves out the evidence for the alternative by requiring a -te ending. A bare bread verb goes with -hte in 7 of 38 texts and with -hekete in 0 of 27 (Fisher p = 0.036). In those 7 texts -hte may be a true singular. The denominator should be 38, not 31.

**Exceptions.** -to forms (psoheto beside psixrto) are singular in Rilly's analysis and do not count against the claim. -bxte supports it. Single forms such as yihkete, psohketese, psohekte and psoxte show that the contraction was optional in writing. If the hidden suffix -x(e)- is present, as Hintze and Rilly hold, the rule should be stated as h + (x) + k(e) + te.

**Class:** B. **Novelty:** published.

## 3. Spelling chronology

**What holds.** Base value 0.272 (n = 65, p = 0.029). A plain count of long endings and pso- gives 0.264 (p = 0.029), so the SVD is not creating it. Thresholds of 1 and 2 features give 0.28 with p = 0.014 and 0.016. The sign of the axis is arbitrary and only the size matters. Building the axis on Karanog alone gives 0.267.

**Strongest counterargument.**

- The effect is small and near the limit. The p value rises to 0.10, 0.10 and 0.08 when any one of three water features is dropped, to 0.08 at a threshold of 4, and to 0.07 at a threshold of 5.
- It rests on seven texts. Without the archaic and transitional group (n = 58) the correlation is 0.155, p = 0.26.
- It is uneven by object. In records marked as stelae it is 0.16 (n = 18, p = 0.52); in the others 0.37 in size (n = 47, p = 0.01). None of the dated texts is tagged as an offering table, so that worry cannot be tested on the dated set.
- The composite is called pre-specified, but the same file tests the single features against the same dates. None survives Holm correction (best 0.066). The composite should be called exploratory unless a dated record shows otherwise.
- The style labels come from a pattern match on machine-read descriptions, by one scholar, for one site.

**Could spelling have influenced Griffith?** The descriptions speak of lettering, type and named sign forms, not of spelling. No direct sign of influence was found. It cannot be excluded, since he edited the texts while judging them.

**The covariation is partly built in.** The highest pair, pis- in the water verb with pis- in the bread verb (r = 0.78), is one scribal choice made twice.

**Class:** D. **Novelty:** a web search summary says the Sedeinga 2011 report uses -kte (before the third century) against -kete (later) for dating. I could not open the report (access refused), so this needs checking. A composite axis over the benedictions was not found.

## 4. Number

**What holds.** I read the texts behind the exceptions. The four texts with a plural verb and fewer than two parsed deceased are parser failures: REM 0131, 0228, 0242 and 0304 either name more than one person or use a plural kin formula.

The 14 plural texts without -bx- fall into these groups:

- **Pattern misses, 3:** REM 0135 (yoheb, yixrb, yitkb), REM 0299 (psohebhte) and Sh 14 (psoheb, psixrb) do have a plural b. The pattern looks only for bx.
- **One blessing for each person, 3:** REM 0231, 0294 and 0301.
- **Probably one person, 5:** REM 0087, 0261 and 0297 have `kdi qo(wi)`, "is a woman", counted as a second deceased. In REM 0133 `wetrri`, an epithet in the invocation, is counted as a person. REM 0236 has one blessing, after the second person.
- **Real exceptions, 3:** REM 0209, REM 0260 and the first blessing of REM 0208.

There are two possible counterexamples the other way. In REM 0299 psohebhte follows one person. In REM 0292 pholb stands with one parsed deceased, though a second name may be present.

**Strongest counterargument.** It is not a finding. Rilly 2020 quotes Griffith calling -bx "a plural ending in the funerary formulae", and Schenkel 1973 repeats it. The Fisher p value adds nothing to that.

**Class:** A. **Novelty:** published.

## 5. Place slot

**Is it circular?** Partly. The locative -te is established (Rilly 2003 II, p. 229), and Griffith found places through such phrases. Names resting mainly on this slot cannot confirm the rule. The lexicon marks simlo, akine and tmne as proposed, not established.

- The 13 of 14 count npte and np, which are both Napata, as two words, and `tene`, "west", as a place by a hand-written exception. A hand-written table of aliases is applied to three words, all of which count as hits.
- Established places alone: bedewe, pilqe, pedeme, atiye, nlote, phrse, sye, npte. That is 8 distinct names, fixed largely by Egyptian, Greek or modern forms. 8 of 8 gives a 95% lower limit of 63%.
- The one miss, `ssimete`, is a title that ends in -te. It shows how the rule fails.

**Strongest counterargument.** The slot means "in or at X". X can be a direction (west), a building or an institution. Without a title before it, 23 of 36 known tokens are places. Most of the 11 unknown words in the slot occur once, and none has outside support.

**Class:** A for the locative construction, D for any single unknown word. **Novelty:** published.

## 6. REM 0407

**Verdict: FAILS.** The text opens `pedemk soborete kempl yesebohe qore`. The sequence `yesebohe qore`, "Yesebokhe, ruler", is a royal name with its title. Search extracts of Fontes Historiae Nubiorum III, no. 277, describe this text as a stela of King Yesebokheamani for Apedemak; I did not see the full entry. Rilly 2003 II, p. 270, lists yesebohe as part of the names of three kings and as a personal name at Shablul.

The refrain `pl yesebohe-to-wi` therefore most simply reads "pl of Yesebokhe", with -to from -se-l-o. That is the king's own name in the genitive, not a term for a relation to a goddess.

**Other problems.**

- The three repeats differ only in the place (Philae, Sedeinga, Tebwe). They are one composition copied three times, so 3/3 and 4/4 are close to one observation each.
- The first line sets the same word beside Apedemak, a male god, in the same text.
- ytkide is attested only in this text in the corpus.

**What survives.** In this text the clause about Isis ends in yesebohetowi, and the clauses about Horus (`ar`) and Amun end in ytkidetowi. That is a fact about one text. The Amun clause has a different frame, without `pl`. What ytkide means is open. It could be another person's name or a noun.

**Class:** E for the proposed pair. **Novelty:** no such proposal was found.

## 7. Category classifier

**What holds.** I found no leakage large enough to explain the score.

| Test | Macro recall |
|---|---|
| As published (86 words) | 0.52 |
| Stem only, no variant merging and no glosser (138 words) | 0.55 |
| Same, words with 3 or more tokens (80) | 0.46 |
| New words in new texts (words and texts both held out, 12 splits) | 0.50, range 0.40 to 0.59; shuffled labels 0.19 |
| Near-parallel texts dropped (44 of 393) | 0.54 |
| Own ending only | 0.38 |
| Context without own ending | 0.54 |

Merging variants and the dictionary lookup do not help the known words. The neighbours still inform when the texts are disjoint.

**Strongest counterargument.** The labels are not independent of the features. Scholars classed many titles and places from the same slots the classifier reads, so it partly measures how well it repeats their method. The known words are also far better attested (median 7.5 tokens) than the unknown ones (median 1). Predictions are made only from 3 tokens up, where the stem-only score is 0.46. "New texts" still use the same formulas, so this is skill at reading formula slots.

**Class:** D for any single prediction. **Novelty:** no equivalent test was looked for in depth.

## 8. Machine readings

**What holds.** I get the same 33.7% overall and 24.7% inside the covered stretch, on 242 texts and 23,944 signs. Spelling convention explains very little of it.

| Folding applied to both sides | Overall | Covered stretch |
|---|---|---|
| none | 33.7% | 24.7% |
| x = h | 33.7% | 24.7% |
| x and h swapped in the machine reading | 37.0% | 28.6% |
| all a removed | 33.8% | 24.6% |
| i, y, o, e treated as one | 31.6% | 22.2% |
| controls (t = k, l = r, no o) | 33.5 to 33.6% | 24.5 to 24.6% |

There is no h/x convention swap: swapping makes it worse. Convention accounts for at most about 2 points overall and 2.5 in the covered stretch, and some of that is real vowel misreading.

**Strongest counterargument.** "Disagree on 34% of signs" is mostly omission. 59% of the errors are signs missing from the machine reading and 10% are extra signs. The machine reading is under 80% of the edition's length in a third of the texts. The 71 worst texts (over 60% error) hold 42% of all errors; without them the overall rate is 23.7%. Some of those are fragments or a different part of the object. Reversed line order fits better in 4 texts (REM 0023, 0114, 0525, 0537), which is small.

The edition is itself a machine transcription, stated as 95 to 98% right, so roughly 2 to 5 points may be errors on the edition's side. The covered-stretch figure is the fairer one, stated as "about 20 to 25%, conventions and edition errors allowed for".

## Code problems to fix

1. **`corpus.py` / `data/inscriptions.jsonl`:** REM 0407 is tagged "funerary". It is a royal stela in a temple. It enters every funerary filter and the genre feature of the classifier.
2. **`benediction.py`:** the plural test misses bare -b and -bh- (REM 0135, 0299, Sh 14). The pattern `x[mb]lo` also takes the personal name `xmloye` (REM 0526) for "good meal" and reads `hrkebe` as its verb.
3. **`corpus.py`, `people()`:** `kdi qo(wi)`, "is a woman", is counted as a deceased person's name (REM 0087, 0261, 0297), and `wetrri` in REM 0133. This breaks the count of deceased and the claim 4 table.
4. **`gloss.py`, `resegment()` and `names_gender.py`:** short names are dropped without a report, including `xr` in REM 0234, the one disputed female name in -r.
5. **`slots.py`:** npte and np are counted twice, and `tene` is counted as a place by a hand exception.
6. **`sandhi.py`:** the 31 of 31 leaves out the 7 texts with a bare bread verb. Report 31 of 38.
7. **`categories.py`:** the branch "words not seen elsewhere" computes nothing, so that promised test was never run.
8. **`names_gender.py`:** report the always-female score (22 of 29) beside the blind hits.
