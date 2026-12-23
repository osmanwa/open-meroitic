# Research log

All on 23 December 2026.

**Round 1**
1. Audit. Machine readings far worse than stated, so they were excluded.
2. Names and sex. Learned from parents, blind test on stated sex. Kept.
3. Blessing verbs. Water and bread verbs of the same text disagree in form but not in number. Kept.
4. Spelling and date. No single spelling passes. Combined scale weak.
5. Word classes. Works above chance. Its best "finds" were all already in Rilly.
6. Related languages. No signal on independent lists. The test itself was checked on known relatives.
7. Sign pairs that never meet. The method failed its own check and was dropped.
8. REM 0407. Two closing words follow different gods. Proposed as a semantic pair.

**Reviews**
9. A blind reader reached the same account of the blessing verbs and suggested that the preceding sound is what matters. It recalled that this is in the literature.
10. A hostile reviewer refuted item 8, found Schenkel 1973 for item 3, and found eight faults in the code.

**Round 2**
11. Counted the lost *k* by preceding sound. Clear result.
12. Tested the word-class model between genres and on personal names. It failed both, so it was marked down from a tool to an indication.
13. Fixed the faults and reran everything. The plural count became cleaner (11 of 18 against 4 of 135). Other numbers moved little.
14. Added 18 published meanings the first version had missed. *mno* turned out to be a god's name that the model had called a common noun.
15. Page numbers printed by the look-up tool were one too low after p. 55, because the scan lacks p. 56. The lexicon on `main` was checked and is right in almost every case (`data/citation_check.csv`).

**Stopped because** a further round would have meant looking for patterns in the same 393 texts with no new known answers to test them on.

**Round 3** (asked to go on looking for meanings; new evidence was needed)
16. Fixed five predictions before opening any new text (`PREREGISTRATION_ROUND3.md`), then wrote and committed the test code (`src/validation/round3.py`). On the old corpus it returns the known counts.
17. Accounts: looked for a word meaning "total" by matching sums. Three sums matched where about four are expected by chance, and no word fitted twice. Rejected.
18. Added 18 entries from Rilly 2020 that the lexicon lacked, mostly from the war reports. *wse, wsi* are read "his or her" in REM 0094 only; *wsi* there had been wrongly read as "O Isis".
19. Compared every frame in which a known and an unknown word share the same neighbours. The strongest case was *mtr* in REM 0094 ("northwards to Philae, its *mtr*"), which points to "boundary". Zyhlarz and Millet had already said so. The method therefore finds a true meaning, but not a new one.
20. REM 0408: *yelbi-li-se* stands beside *dime-li-se* "of the cow". Suspected a misprint for *xlbi* "bull". The 1911 edition prints *ye*, repeats the word as *yelebi-l*, and writes *x* differently in the same text. Rejected; the meaning stays unknown.
21. Typed 184 texts from the *Meroitic Newsletter* and ran the five fixed predictions once. One confirmed, four not. The duplicate filter had a fault; a repaired run is reported beside the registered one.
22. Read the war reports in the new texts. In REM 1333 an unexplained verb follows counts of donkeys. Found that *dm* "take" is in Rilly 2003 with counted cattle, and that *henese* and *anese* share a slot. Rilly 2003 (both volumes), Rilly 2020 and Carrier 2001 do not link them.
23. A hostile reviewer checked both against the page and the literature. Not refuted, marked down from C to D (the link of *ttmdebxelo* to *dm* to E). Accepted.
24. Searched only open copies. Two commercial books on file-sharing sites were left alone.
