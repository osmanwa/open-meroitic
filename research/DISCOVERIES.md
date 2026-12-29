# Findings

No word was securely deciphered. A third round, on 151 newly read texts, produced two plausible readings in one inscription: a verb for taking captured animals, and a second spelling of the word for donkey. Both need checking against the stone and against books we could not consult. Five predictions fixed in advance were tested on the new texts and one was confirmed. The rest of the study measures how far the known evidence reaches and shows that several attractive routes to new meanings do not work.

No finding reached class C (new, with several independent lines of evidence). C13 and C14 are the closest and stand at class D.

## Known results, now measured (class B)

### C01. The machine readings in this collection are far less accurate than their author states: about 25% of signs are wrong inside the stretch they cover, 34% overall, and 31% of words match a printed edition.

- **Class:** B. **Status:** accepted
- **Is it new?** New measurement. The author's 80 to 95% estimate was repeated in this project's README.
- **Evidence:** 242 texts that have both a machine reading and a printed or checked one; 95% intervals 23 to 27% and 30 to 38%.
- **Against it:** The printed side was itself transcribed by machine, so a few errors are on that side.
- **Rests on:** texts with two readings
- **Reproduce:** `src/preprocessing/audit.py`

### C02. The blessing ending written *-hte* is, in most cases, the ordinary ending *-k(e)te* with its *k* lost after *h* or *x*.

- **Class:** B. **Status:** accepted
- **Is it new?** Not new. Schenkel (1973, Meroitic Newsletter 12) made the same argument from the same pairs of verbs; Hintze (1979) followed; Millet, Hofmann and Zibelius disagreed (Rilly 2003 II, p. 106).
- **Evidence:** After *h* or *x* the *k* is missing in 59 of 66 text-and-context pairs; after *r* or *l* in 2 of 96. Of 38 epitaphs with *-hte* on the water verb and a readable bread verb, 31 show a *k* form on the bread verb and none shows *-xrte*.
- **Against it:** In the other 7 of the 38 the bread verb is bare, so *-hte* may be a true singular there. *k* is sometimes kept after *x* (*psitxkete*). 
- **Rests on:** blessing formulas in epitaphs
- **Reproduce:** `src/linguistics/k_loss.py`

### C03. *-b-* or *-bx-* in blessing verbs marks more than one recipient.

- **Class:** B. **Status:** accepted
- **Is it new?** Not new: Griffith, Schenkel, Hintze and Rilly (2020, pp. 22-38).
- **Evidence:** 11 of 18 texts with several deceased have it, against 4 of 135 with one (odds ratio 51, p = 2e-9).
- **Against it:** The 4 are texts where the program missed a second person. Of the 7 without it, 3 are real exceptions (REM 0208, 0209, 0260).
- **Rests on:** blessing formulas in epitaphs; people in epitaphs
- **Reproduce:** `src/inference/benediction.py`

### C04. In this corpus, names ending in *-r* belong to men.

- **Class:** B. **Status:** accepted
- **Is it new?** Not new: Griffith proposed it and Rilly calls it solid (Rilly 2003 II, p. 197). The count is new as far as our sources show.
- **Evidence:** 0 of 128 mothers against 21 of 123 fathers in the old corpus, one vote per family of similar names (corrected p = 0.000006). It holds outside Karanog (0 of 54 against 5 of 42).
- **Against it:** Not confirmed on new texts: none of 17 new fathers has it, so it may be regional. Three possible women with the ending are on record. One, *xr* in REM 0234, was left out here because names under three signs were skipped.
- **Rests on:** mothers and fathers in epitaphs
- **Reproduce:** `src/inference/names_gender.py`

### C06. The shape of a name carries some information about the sex of its bearer.

- **Class:** B. **Status:** accepted
- **Is it new?** New measurement of a tendency known in part.
- **Evidence:** Learned from parents, tested on 29 deceased people whose sex is stated separately: ranking score (AUC) 0.87, balanced accuracy 0.79, p = 0.012. Confirmed in advance-registered form on 36 parents in new texts: AUC 0.76, p = 0.003. Between sites the AUC is 0.66 to 0.67.
- **Against it:** 22 of the 29 are women, so always answering 'woman' gets as many right (22) as the model does. Scores below 0.7 are no better than chance.
- **Rests on:** C04; sex stated by kin terms
- **Reproduce:** `src/inference/names_gender.py`

### C08. In the frame '[title] X*-te-l-o-wi*', X is usually a place.

- **Class:** B. **Status:** accepted
- **Is it new?** Not new: this is the known locative.
- **Evidence:** 11 of 13 known words in the slot are places, against 12% of known words in general.
- **Against it:** Partly circular, because the frame helped identify some of the places. The two misses are a title ending in *-te* and the word for 'west'.
- **Rests on:** established vocabulary
- **Reproduce:** `src/inference/slots.py`

### C11. Simple statistics can recover known Meroitic word endings without being told them.

- **Class:** B. **Status:** accepted
- **Is it new?** Expected from other languages.
- **Evidence:** Morfessor finds about 65% of known stem boundaries (63 to 67% from run to run; precision 62 to 63%); a random cut finds 18%.
- **Against it:** It learns spellings. It says nothing about what an ending means.
- **Rests on:** word list
- **Reproduce:** `src/linguistics/morphology.py`

### C12. A hidden word can often be restored in epitaphs but almost never elsewhere.

- **Class:** B. **Status:** accepted
- **Is it new?** Matches earlier work (Kovetsky 2026).
- **Evidence:** From its neighbours alone, 31% of words in epitaphs are restored exactly and 6% in other texts.
- **Against it:** This measures repetition, not understanding.
- **Rests on:** reliable texts
- **Reproduce:** `src/linguistics/structure.py`

## Possibly new, weak (class D)

### C05. Names ending in *-ye* are more often women's.

- **Class:** D. **Status:** open
- **Is it new?** Not found in the sources held here. *-ye* is known as a name suffix, without a sex tendency.
- **Evidence:** 46 of 128 mothers against 18 of 123 fathers (corrected p = 0.006).
- **Against it:** New texts: 7 of 19 mothers against 2 of 17 fathers, the same lean but p = 0.09, so not confirmed. Outside Karanog the lean is the same but not significant (22 of 54 against 11 of 42, p = 0.19). Many men have it, including the viceroy Abratoye. It gives no meaning.
- **Rests on:** mothers and fathers in epitaphs
- **Reproduce:** `src/inference/names_gender.py`

### C07. The words around an unknown word show its class (title, place, common noun) more often than chance.

- **Class:** D. **Status:** open
- **Is it new?** The method is standard. No earlier controlled test on Meroitic was found.
- **Evidence:** 86 known words hidden in turn: 60% right against 36% for always guessing the commonest class; p = 0.016. New words in new texts: average recall 0.50 against 0.19 with shuffled labels.
- **Against it:** It fails to carry over between epitaphs and other texts (51% against 42%; 43% against 41%) and at Meroe (42% against 53%). It scores personal names as titles. Scholars sorted many known words by the same slots the model reads.
- **Rests on:** established vocabulary
- **Reproduce:** `src/inference/categories.py`

### C10. A set of formula spellings changes together with the style of the lettering, so spelling may carry some date information.

- **Class:** D. **Status:** open
- **Is it new?** Spelling change is known. This combined scale was not found in the sources held here.
- **Evidence:** One scale explains 34% of spelling variation (chance maximum 23%) and follows Griffith's lettering stages at Karanog (rho 0.27, p = 0.03, 65 texts).
- **Against it:** It rests on the seven earliest texts. Without them rho is 0.16 and p = 0.26. No single spelling passes correction for multiple tests.
- **Rests on:** Griffith's lettering stages
- **Reproduce:** `src/inference/chronology.py`

### C13. In REM 1333 *tdmlo* and *ttmdebxelo* follow counts of 72 and 100 donkeys and look like verb forms with a plural object. *tdmlo* may contain the known verb *dm* 'take, receive'. What each word means is not known.

- **Class:** D. **Status:** open; needs a new photograph of lines 20, 21 and 24
- **Is it new?** The general idea is in print: Carrier (2001, p. 33) guessed that men were killed and livestock captured, and Rilly (2020) says the *-l-o* forms after counted animals in this text are participles of verbs like 'take'. The readings of these two words were not found in Rilly 2003 (both volumes), Rilly 2016, 2020 or 2022, Carrier 2001 or the Newsletter. Millet 1996, Rilly 2007 and 2010, and Rilly and de Voogt 2012 were not read in full, so they may be in print.
- **Evidence:** After counted animals the known verbs in this text are ones of seizing (*kbxelo*, *arohebx*), never *ked* 'kill'. *-bxe-l-o* is built like *kbxe-l-o* 'seized'. *dm* takes counted animals in REM 0064: 'receive this: 3 bulls and also 24 cows' (Rilly 2003 I).
- **Against it:** The link of *ttmdebxelo* to *dm* is only class E: *-de-* is unexplained, and *t* for *d* is not attested in this verb. The link of *tdmlo* to *dm* is also class E after the round 4 red team: the corpus shows no prefix *t-* above chance (p = 0.77, a test with little power), and td-*mlo*, with the established word *mlo* 'good', is a rival division. Verbs with and without *t-* are in print (*dxe* and *t(e)-dxe*, *erike* and *t-erike*), which does not show that this is one. The counts are small: 0 of 5 animal counts against 4 of 9 for men have *ked*, p = 0.13. It was noticed after reading the text.
- **Rests on:** REM 1333 in Carrier 2001, Meroitic Newsletter 28; published meanings in Rilly 2003 and 2020
- **Reproduce:** `src/validation/round3.py`

## Observation only (class E)

### C09. In REM 0407 the clauses about Isis end in *yesebohetowi* and those about Horus and Amun in *ytkidetowi*.

- **Class:** E. **Status:** observation only; the reading proposed here failed review
- **Is it new?** Not found in the sources held here.
- **Evidence:** 3 of 3 and 4 of 4 inside one text.
- **Against it:** The text opens *yesebohe qore*, a royal name with its title, so *yesebohe-to-wi* most simply means 'of Yesebokhe', the king himself. The three repeats are one composition copied three times. *ytkide* occurs nowhere else.
- **Rests on:** REM 0407
- **Reproduce:** `src/inference/slots.py`

### C14. *henese* (REM 1333, line 21) is another spelling of *anese* 'donkey'.

- **Class:** E. **Status:** open; needs a new photograph
- **Is it new?** Carrier 2001 lists both forms without linking them. Not found elsewhere; the same books remain unread.
- **Evidence:** Both stand before a number and before a verb read as 'take' under C13, one line apart. *anese* comes a third time in line 24.
- **Against it:** No secure case of *h-* alternating with a vowel was found. The *h* is the first sign of line 21; Carrier prints it without brackets, and warns that *h, m, s* look alike on this stone. The round 4 red team lowered this from class D: every counted noun in the text stands before its number, so that says nothing, and the verb rests on C13.
- **Rests on:** REM 1333 in Carrier 2001; published meaning of anese in Rilly 2020
- **Reproduce:** `src/validation/round3.py`
