# Findings

No new word was deciphered. The project measured how far the known evidence reaches, gave firmer numbers to three known points of grammar and naming, noticed one weak pattern in names that may be new, and showed that several attractive routes to new meanings do not work.

No finding reached class C (new, with several independent lines of evidence).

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

### C04. Names ending in *-r* belong to men.

- **Class:** B. **Status:** accepted
- **Is it new?** Not new: Griffith proposed it and Rilly calls it solid (Rilly 2003 II, p. 197). The count is new as far as our sources show.
- **Evidence:** 0 of 128 mothers against 21 of 123 fathers, one vote per family of similar names (corrected p = 0.000006). It holds outside Karanog (0 of 54 against 5 of 42).
- **Against it:** Three possible women with the ending are on record. One, *xr* in REM 0234, was left out here because names under three signs were skipped.
- **Rests on:** mothers and fathers in epitaphs
- **Reproduce:** `src/inference/names_gender.py`

### C06. The shape of a name carries some information about the sex of its bearer.

- **Class:** B. **Status:** accepted
- **Is it new?** New measurement of a tendency known in part.
- **Evidence:** Learned from parents, tested on 29 deceased people whose sex is stated separately: ranking score (AUC) 0.87, balanced accuracy 0.79, p = 0.012. Between sites the AUC is 0.66 to 0.67.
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
- **Evidence:** Morfessor finds 65% of known stem boundaries (precision 62%); a random cut finds 18%.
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
- **Against it:** Outside Karanog the lean is the same but not significant (22 of 54 against 11 of 42, p = 0.19). Many men have it, including the viceroy Abratoye. It gives no meaning.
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

## Observation only (class E)

### C09. In REM 0407 the clauses about Isis end in *yesebohetowi* and those about Horus and Amun in *ytkidetowi*.

- **Class:** E. **Status:** observation only; the reading proposed here failed review
- **Is it new?** Not found in the sources held here.
- **Evidence:** 3 of 3 and 4 of 4 inside one text.
- **Against it:** The text opens *yesebohe qore*, a royal name with its title, so *yesebohe-to-wi* most simply means 'of Yesebokhe', the king himself. The three repeats are one composition copied three times. *ytkide* occurs nowhere else.
- **Rests on:** REM 0407
- **Reproduce:** `src/inference/slots.py`
