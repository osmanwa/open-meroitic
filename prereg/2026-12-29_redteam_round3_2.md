# Second red team of C13 and C14 (REM 1333). Board task 16

Written 29 December 2026 by agent redteam1, before any of the tests below was run and before reading `research/ADVERSARIAL_REVIEW.md` or `vendor/mnl_typed/review_dm.md`.

**What I had seen.** The registry rows C13 and C14, `research/ROUND3_RESULTS.md`, the lexicon's list of verbs, and the typed text of REM 1333. While reading that text to write this plan I noticed one thing, which I state here because it was seen before sealing: the last line has `anese 29 tthdebxne`, a third count of donkeys followed by a word very close to `ttmdebxelo`, with `h` where the other has `m`.

**Claims under attack.** C13: `tdmlo` and `ttmdebxelo` are verbs of taking, and `tdmlo` contains `dm` "take". C14: `henese` is a spelling of `anese` "donkey".

Both readings were made after reading one text. Nothing here can confirm them. The tests ask whether the evidence cited for them is more than chance would give.

Word lists: word types from `core()` on the dev side of `data/splits.json`. Each rate is then computed once on the held-out side and reported beside the dev figure. REM 1333 is not in the 393 texts; it is read from `vendor/mnl_typed` (typed by a reader from Carrier 2001).

## Tests (8, fixed here)

**T1. The ked table, recounted.** In the typed REM 1333 a count is a numeral; its noun is the word directly before it; its verb is looked for in the two words after it. Men: noun `brlh` or a noun starting `kdi`. Animals: `anese`, `henese`, `mreke`, `aqese`. I report the table "has ked or not" by men and animals, Fisher two-sided and one-sided, (a) as I count it, (b) with `henese` left out of the animals, because its being an animal is claim C14. Reading: p >= 0.05 means the table supports nothing.

**T2. A known verb inside the word.** Verb stems V: every form and variant of kind `verb` in `data/lexicon.tsv` and in `ADD`, `LATER`, `HARVEST` of `src/translation/additions.py`, of 2 letters or more. Null rate: the share of word types of unknown meaning (class U in `data/experimental_lexicon.csv`) of 4 to 7 letters that contain (a) `dm`, (b) any 2-letter stem of V, (c) any stem of V, anywhere. Also the same for types that end in `lo`. Reading: if (b) is 5% or more, "contains a known 2-letter verb" is what chance gives and is no evidence.

**T3. Is there a prefix t- on verbs?** For each consonant c, the ratio: word types that are c + a stem of V + anything, over all word types that start with c. I report the rank of `t`. **Known-answer control:** the prefix `y-`/`ye-` is established (`ked`, `yeked`; `lxte`, `yelxte`), so `y` (types `y`+V or `ye`+V) must rank first or second. If it does not, T3 is reported as "method failed its control" and says nothing. Null: stems shuffled (each stem replaced by a random string of the same length drawn from the corpus letter frequencies, 1,000 times); p for t = share of shuffles in which t's ratio is at least the observed one.

**T4. Other divisions of ttmdebxelo.** Inventory: every form and variant in `data/lexicon.tsv` and the additions, of 2 letters or more. I list every inventory item found inside `ttmdebxelo`, `tthdebxne` and `tdmlo`, and count them. Null: the same count for the unknown word types of 9 to 11 letters (for the two long words) and of 4 to 6 letters (for `tdmlo`); I give the percentile. I also list the corpus word types (all 393 texts and the typed new texts) that start with `tt`, that contain `debx`, or that contain `mde` or `tmde`.

**T5. h- against a-.** (a) Among the variants of established lexicon entries, the count of pairs that differ only by initial `a` against initial `h` or `he`. (b) Among word types, the count of pairs (`a`+R, `he`+R) and (`a`+R, `h`+R) with R of 3 letters or more, beside the same count for every other consonant in place of `h`. **Known-answer control:** the established alternation initial `a-` against nothing (`asoreyi`, `soreyi`) must give more pairs (`a`+R, R) than the median consonant gives pairs (c+R, R). If not, T5b says nothing.

**T6. Rival readings of henese.** The editor says h, m and s look alike on this stone. I list which of `henese`, `menese`, `senese`, `nese`, `enese`, `anese` occur anywhere (393 texts, typed new texts), with counts and texts, and every word type that ends in `nese`. I also test the other word division: the line breaks inside words in this text (`a / nese`), so `ked / henese` could be `kedhe nese` or `kede nese`. I report whether `kedhe`, `kede` and `nese` occur as words.

**T7. Number before or after.** For `anese` and `henese` in REM 1333, and for nouns before numerals in the dev account texts, the share of counts where the numeral follows the noun. This checks "both stand before a number" is more than the normal order for any counted noun.

**T8. Print check.** I read the page image of Carrier 2001 (MN 28, p. 24) for lines 20, 21 and 24 and say whether `ttmdebxelo`, `henese`, `tdmlo` and `tthdebxne` are typed as printed, and which letters the editor marks as restored or doubtful. I also search the text layers of Rilly 2003 and 2016 in `vendor/` for the four forms. This is a check of the typing, not of the stone.

## Verdict rule, for each reading

- **Keep at D:** no attack lands: the cited evidence is above the null in at least one line that does not depend on the other class D reading.
- **Lower to E:** every line of cited evidence is at chance level or rests on the other class D reading, but nothing contradicts the reading.
- **Reject:** a positive finding contradicts it (for example the print has another letter, or a rival division is attested and the claimed one is not).

Books I cannot read: Hintze 1979, Hofmann 1981, Millet 1996, Rilly 2007 and 2010, Rilly and de Voogt 2012, Hallof. I say so in the results.

**If the attacks fail:** I report "keep at D" and list what was checked.
