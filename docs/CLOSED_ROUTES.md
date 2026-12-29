# Closed routes

Check this page before you start anything. Each route below was tried and closed. Do not repeat one unless your task brings the new data named in its last line.

The registry (`data/evidence_registry.csv`) and `research/REJECTED_HYPOTHESES.md` hold the full record for X01 to X10. The numbers here are copied from them and from `reports/`.

## Rejected or unsupported hypotheses

### X01. Meroitic resembles the Northern East Sudanic languages more than chance on independent word lists

- **Tried:** Meroitic words of known meaning compared with the same meanings in the ASJP lists of 11,540 languages, by classes of similar consonants, with meanings shuffled as the null.
- **Number:** mean z = 0.13, p = 0.51 against random groups of languages. Only *wle* "dog" ranks first for its own meaning.
- **Why closed:** no signal. The same test detects 7 of 9 known pairs across branches of that family, so it could have found a link that close. Reconstructed Proto-Nubian does reach p = 0.007 on 20 words, but that list was partly built with Meroitic in view. Status: not supported here, not disproved. This does not refute Rilly, whose case also rests on grammar and sound correspondences that a word-list test cannot weigh.
- **Would reopen it:** more Meroitic words of secure meaning on the basic list (14 is few), or reconstructions made without reference to Meroitic.
- **Code:** `src/comparative/relatives.py`, `src/comparative/power.py`

### X02. Unknown words can be given meanings from look-alike words in related languages

- **Tried:** each of 14 known words treated as unknown and matched against 100 meanings in the four language groups.
- **Number:** the true meaning comes first in 1 of 14 cases and in the first five in 1 of 14. Random sets of languages do as well (p = 0.76).
- **Why closed:** the method does not recover known meanings, so its output for unknown words means nothing.
- **Would reopen it:** a stated set of regular sound correspondences, fixed in a sealed file, that recovers hidden known words above the same control.
- **Code:** `src/comparative/relatives.py`

### X03. Pairs of signs that never meet reveal hidden sound changes

- **Tried:** observed against expected counts for 296 pairs of consonants in the word list.
- **Number:** the method does not recover the best known change, *s* + *l* written *t*.
- **Why closed:** it fails its own check.
- **Would reopen it:** a version that first recovers *s* + *l* written *t* without being told.
- **Code:** `src/linguistics/sandhi.py`

### X04. *yesebohe* and *ytkide* are a pair of words for a ruler's tie to a goddess and to a god

- **Tried:** raised from REM 0407, where the two words close clauses about different gods.
- **Number:** 3 of 3 clauses about Isis and 4 of 4 about Horus and Amun, inside one text.
- **Why closed:** the independent review showed that *yesebohe* is the king's name in this text. The text opens *yesebohe qore*, a royal name with its title. Royal names also join the word to male gods. The repeats are one composition copied three times.
- **Would reopen it:** another text in which *ytkide* occurs. It occurs nowhere else in the corpus held here.
- **Code:** `src/inference/slots.py`

### X05. *atepedemo*, *mleke*, *wosqer*, *mesen* and nine place names are discoveries of this project

- **Tried:** the word-class model flagged them as titles or places without being told.
- **Number:** all are in Rilly 2003, at the pages given in the lexicon.
- **Why closed:** they were missing from this project's lexicon, not from the scholarship. They are kept as published proposals.
- **Would reopen it:** nothing. The lesson stands as the novelty rule in `docs/AGENT_BRIEF.md`.
- **Code:** `src/inference/categories.py`

### X06. The word-class model gives reliable classes for single unknown words

- **Tried:** a logistic regression on neighbours, endings, position and formula slot, tested on 86 known words hidden in turn, then on personal names.
- **Number:** 60% right against 36% for the commonest class on known words. But 45% of personal names, which belong to none of its classes, score above 0.7. Between kinds of text it scores 51% against 42% and 43% against 41%.
- **Why closed:** it mistakes names for titles and does not carry over between epitaphs and other texts. It is an indication about groups of words, not a tool for one word.
- **Would reopen it:** a model that has a class for personal names, passes the names control, and holds when trained on one kind of text and tested on another.
- **Code:** `src/inference/categories.py`, `src/validation/extras.py`

### X07. Single spellings date a text

- **Tried:** 11 spelling choices against Griffith's stages of lettering.
- **Number:** the best candidate, *wosi* later than *wisi*, has corrected p = 0.066. No other comes close.
- **Why closed:** nothing passes correction for the number of spellings tried. The combined scale (C10) stays open at class D.
- **Would reopen it:** texts with dates that do not depend on Griffith's judgement of lettering at one site. No text in the corpus held here has an absolute date.
- **Code:** `src/inference/chronology.py`

### X08. Certain titles belong to one sex

- **Tried:** titles counted against people of known sex in epitaphs.
- **Number:** *slhs* stands with 6 men and no women.
- **Why closed:** fathers and mothers are listed differently in the formulas, which could produce this alone. Status: not supported.
- **Would reopen it:** people whose sex is known apart from their place in the formula. Only 29 deceased have their sex stated by a kin term.
- **Code:** `src/inference/slots.py`

### X09. A word in the account lists means "total"

- **Tried:** in the account ostraca, numbers equal to the sum of those before them, scored against shuffled numbers. Registered in `prereg/2026_round3.md`.
- **Number:** three sums match where about four are expected by chance (p = 0.83). No word fits in two texts.
- **Why closed:** the matches are what chance gives.
- **Would reopen it:** more account texts, and a candidate word that fits in at least two of them.
- **Code:** `src/inference/totals.py`

### X10. *yelbi-* beside "of the cow" in REM 0408 is a misprint for *xlbi* "bull"

- **Tried:** suspected because "bull" and "cow" are paired in REM 0064.
- **Number:** none. Checked against the 1911 edition (Garstang, Sayce and Griffith, p. 68).
- **Why closed:** Griffith's type has *ye*, repeats the word as *yelebi-l*, and has a different sign for *x* in the same text. The meaning stays unknown.
- **Would reopen it:** a photograph of REM 0408 that shows the sign.
- **Code:** `src/validation/novelty.py`

## Other routes closed in the research files

### Machine-only readings as evidence

- **Tried:** the 366 machine-only readings were compared with printed or checked readings for the 242 texts that have both.
- **Number:** about 25% of signs are wrong where the machine read, 34% over the whole text, and 31% of words match the edition.
- **Why closed:** too many errors to carry a statistical argument about words. They are left out of every analysis (C01).
- **Would reopen it:** new readings from drawings or photographs that pass a blind check against printed editions. That is milestone M2 on the board.

### Another round of pattern search on the same 393 texts

- **Tried:** two rounds of looking for patterns in the reliable corpus.
- **Why closed:** a further round would have meant looking for patterns in the same texts with no new known answers to test them on (`research/RESEARCH_LOG.md`).
- **Would reopen it:** new texts, new known answers, or a sealed prediction tested on the held-out side of `data/splits.json`.

### Reconstructed word lists as independent evidence

- **Number:** Proto-Nubian scores z = 2.7, p = 0.007 on 20 words. Proto-Taman (p = 0.44) and Proto-Nyima (p = 0.89) show nothing.
- **Why closed:** the Nubian reconstructions were partly made with Meroitic in view, so the result is not an independent check.
- **Would reopen it:** reconstructions documented as made without Meroitic.

### A language model's agreement as support

- **Why closed:** the models used as critics may have read Rilly and Griffith. Known meanings could be hidden from the program but not from them. Their agreement is never counted (`research/METHODOLOGY.md`).
- **Would reopen it:** nothing.

### Unpublished or self-published decipherments as evidence

- **Why closed:** they were not used as evidence (`SOURCES.md`). A proposed reading can still be submitted and tested under the same rules as any other.

## Weakened, not closed

These are still open, but a task that leans on them must say so.

| Finding | What weakened it |
|---|---|
| C04, *-r* for men | Not confirmed on new texts: none of 17 new fathers has it. It may be regional |
| C05, *-ye* for women | Same lean on new texts, 7 of 19 mothers against 2 of 17 fathers, but p = 0.09 |
| C07, word class from context | Fails between kinds of text and at Meroe; scores names as titles |
| C10, spelling as a date scale | Rests on the seven earliest texts. Without them rho is 0.16 and p = 0.26 |
| Comparing repeated frames | It pointed to "boundary" for *mtr* in REM 0094. Zyhlarz and Millet had already proposed that. The method found a true meaning, but not a new one |
