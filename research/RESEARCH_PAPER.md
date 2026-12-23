# What 393 Meroitic texts can and cannot tell us: a controlled computational study

*Working paper, 23 December 2026. Not peer reviewed. Prepared by an AI system.*

## Abstract

Meroitic can be read aloud but only about a hundred words are securely understood. We assembled 773 inscriptions from open sources, tested the quality of their readings, and ran a set of statistical analyses on the 393 reliable ones, each checked against known answers and shuffled data. No new word meaning was established. A later round on 151 newly read texts gave two weak proposals for REM 1333 and confirmed one of five predictions fixed in advance (`ROUND3_RESULTS.md`). We report counts that support Schenkel's 1973 account of the blessing ending *-hte*; a quantified and partly validated relation between the form of a name and the bearer's sex, including a weak female leaning of *-ye* that we did not find in the literature available to us; and negative results for cognate look-up, single-spelling dating and word-class prediction across genres. Unchecked machine readings of the texts agree with printed editions on only 31% of words.

## 1. Introduction

Griffith read the script by 1911. Progress since has come from Egyptian loans, names and the repeated wording of epitaphs [rilly2003; rilly2011; rilly2016]. Recent computational work has either measured properties of the corpus [smith2007; otten2025] or proposed readings that did not survive checking [kovetsky2026]. We asked a narrower question: which claims can the open corpus support when every method is first tested on what is already known? Sources and earlier proposals are reviewed in `LITERATURE_REVIEW.md`; keys refer to `references.csv`.

## 2. Material

There are 773 texts: 384 from Griffith's editions, 23 checked by a person and 366 with only a machine reading. On 242 texts with two readings, the machine differs from the edition on 34% of signs, or 25% inside the stretch it covered. We excluded machine-only texts and duplicate copies, leaving 393 texts and 6,472 words.

## 3. Methods

See `METHODOLOGY.md`. Each analysis has a baseline, a shuffled control and, where possible, a second source of evidence. A register links each claim to its data and forbids any claim resting on a weak one. Two critics worked separately: one read raw passages without our conclusions, the other tried to refute each claim.

## 4. Results

**4.1 The blessing ending.** Verbs in *h* or *x* lack the *k* of *-kete* in 59 of 66 text-and-context pairs, and verbs in *r* or *l* in 2 of 96. Plural forms (*-hbx-te*, *-xrbx-te*) behave the same way, which ties the loss to the sound and not to the verb. Of 38 epitaphs with *-hte* and a readable bread verb, 31 have a *k* form on the bread verb. In the other 7 it is bare, and a singular address remains possible. This supports Schenkel [schenkel1973] and Hintze against later objections.

**4.2 The plural mark.** *-b-* or *-bx-* occurs in 11 of 18 texts with several deceased and 4 of 135 with one. The four are errors of our parser. This confirms Griffith.

**4.3 Names.** Among 251 parents, one vote per family of similar names, *-r* occurs with 0 of 128 mothers and 21 of 123 fathers, and *-ye* with 46 and 18. A model trained on parents ranks 29 deceased people of independently known sex with an AUC of 0.87, but between sites it falls to 0.66. Plain accuracy equals always guessing "woman", because 22 of the 29 are women.

**4.4 Word classes.** Context predicts the class of a hidden known word 60% of the time against 36%. It does not carry over between epitaphs and other texts, and gives high scores to personal names.

**4.5 Related languages.** Meroitic resembles Northern East Sudanic word lists no more than random groups (p = 0.51), although the same test finds 7 of 9 known pairs across those branches. Reconstructed Proto-Nubian does score above chance (p = 0.007), but was built with Meroitic in view. Cognate look-up recovers 1 known meaning in 14.

**4.6 Spelling and time.** Eight spelling choices share one scale that follows Griffith's lettering stages weakly (rho 0.27, p = 0.03). It depends on the seven earliest texts.

## 5. A claim that failed

In REM 0407 the clauses about Isis end in *yesebohetowi* and those about Horus and Amun in *ytkidetowi*. We first took these as two terms for a ruler's tie to a goddess and a god. The reviewer pointed out that the text opens *yesebohe qore*, the name of King Yesebokheamani before "ruler". The refrain is most simply "of Yesebokhe". We withdrew the claim. *ytkide*, found only here, stays unexplained.

## 6. Discussion

The formulas that made Meroitic partly legible also set its limit. Methods do well where the wording repeats and poorly in the royal texts, where most unknown words are. The word-class model rediscovered several titles and places already in Rilly's lexicon, which shows that it works and also how little is left for it to find. More reliable texts would help more than more computation.

## 7. Limits

See `LIMITATIONS.md`. Above all, no specialist has reviewed this, and Hintze 1979, Hofmann 1981, Rilly 2007 and 2010 and Hallof's editions were not available.

## References

Full details, with how each work was checked, are in `references.csv`.
