# Rejected hypotheses

Kept so that nobody has to try them again.

### X01. Meroitic resembles the Northern East Sudanic languages more than chance on independent word lists.

- **Class:** X. **Status:** not supported here; not disproved
- **Is it new?** Published view: Rilly 2010.
- **Evidence:** Mean z = 0.13; p = 0.51 against random groups. Only *wle* 'dog' ranks first for its own meaning.
- **Against it:** The same test detects 7 of 9 known pairs across these branches. Reconstructed Proto-Nubian does reach p = 0.007, but that list was built with the link in mind.
- **Rests on:** ASJP word lists
- **Reproduce:** `src/comparative/relatives.py`

### X02. Unknown words can be given meanings from look-alike words in related languages.

- **Class:** X. **Status:** rejected
- **Is it new?** A common approach.
- **Evidence:** For words of known meaning, the true one ranks first in 1 of 14 cases and in the top five in 1 of 14. Random languages do as well.
- **Against it:** None.
- **Rests on:** ASJP word lists
- **Reproduce:** `src/comparative/relatives.py`

### X03. Pairs of signs that never meet reveal hidden sound changes.

- **Class:** X. **Status:** rejected
- **Is it new?** Tried here.
- **Evidence:** The method does not recover the best known change (*s* + *l* written *t*).
- **Against it:** It fails its own check.
- **Rests on:** word list
- **Reproduce:** `src/linguistics/sandhi.py`

### X04. *yesebohe* and *ytkide* are a pair of words for a ruler's tie to a goddess and to a god.

- **Class:** X. **Status:** rejected
- **Is it new?** Raised here from REM 0407.
- **Evidence:** The two words follow different gods inside REM 0407.
- **Against it:** The independent review showed that *yesebohe* is the king's name in this text. Royal names also join it to male gods.
- **Rests on:** REM 0407
- **Reproduce:** `src/inference/slots.py`

### X05. *atepedemo*, *mleke*, *wosqer*, *mesen* and nine place names are discoveries of this project.

- **Class:** X. **Status:** rejected as new; kept as published proposals
- **Is it new?** All are in Rilly 2003, at the pages given in the lexicon.
- **Evidence:** The word-class model flagged them as titles or places without being told.
- **Against it:** They were missing from this project's lexicon, not from the scholarship.
- **Rests on:** established vocabulary
- **Reproduce:** `src/inference/categories.py`

### X06. The word-class model gives reliable classes for single unknown words.

- **Class:** X. **Status:** rejected
- **Is it new?** Tried here.
- **Evidence:** It agrees with 29 of 43 published proposals.
- **Against it:** 45% of personal names, which belong to none of its classes, score above 0.7.
- **Rests on:** established vocabulary
- **Reproduce:** `src/validation/extras.py`

### X07. Single spellings date a text.

- **Class:** X. **Status:** rejected
- **Is it new?** Tried here.
- **Evidence:** Best candidate: *wosi* later than *wisi*.
- **Against it:** Corrected p = 0.066, and no other comes close.
- **Rests on:** Griffith's lettering stages
- **Reproduce:** `src/inference/chronology.py`

### X08. Certain titles belong to one sex.

- **Class:** X. **Status:** not supported
- **Is it new?** Tried here.
- **Evidence:** *slhs* stands with 6 men and no women.
- **Against it:** Fathers and mothers are listed differently in the formulas, which could produce this alone.
- **Rests on:** people in epitaphs
- **Reproduce:** `src/inference/slots.py`

### X09. A word in the account lists means 'total'.

- **Class:** X. **Status:** rejected
- **Is it new?** Tried here.
- **Evidence:** Three numbers equal the sum of those before them.
- **Against it:** About four are expected by chance (p = 0.83), and no word fits in two texts.
- **Rests on:** account ostraca
- **Reproduce:** `src/inference/totals.py`

### X10. *yelbi-* beside 'of the cow' in REM 0408 is a misprint for *xlbi* 'bull'.

- **Class:** X. **Status:** rejected; meaning unknown
- **Is it new?** Raised here.
- **Evidence:** 'Bull' and 'cow' are paired in REM 0064.
- **Against it:** Griffith's 1911 type has *ye*, repeats the word as *yelebi-l*, and has a different sign for *x* in the same text.
- **Rests on:** REM 0408 in Garstang, Sayce and Griffith 1911, p. 68
- **Reproduce:** `src/validation/novelty.py`
