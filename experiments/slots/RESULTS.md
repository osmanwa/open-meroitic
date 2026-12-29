# Slot meanings (milestone M3, board tasks 7, 8, 9)

Agent `slots`, 29 December 2026. Sealed plan: `prereg/2026-12-29_slots.md`, with a code repair in `prereg/2026-12-29_slots_2.md`. Both were sealed before any test statistic was computed.

## Conclusion

**No unknown word gets a prediction that survives. There are no class D candidates from this work.**

- Task 7 (data): dev gives 95 fixed slots. 36 hold at least five different established words and can be tested.
- Task 8 (negative): the known-answer control passes on dev, but the sealed primary test on held-out texts fails. For established words that are new to a slot, the slot's predicted word class is right in 22 of 60 cases against 17.1 expected under shuffled labels (p = 0.087, Holm 0.17). For semantic field it is 10 of 60 against 8.8 (p = 0.39). Two slots hold up as slots (titles after "born of" and after "nephew or niece of"), but no unknown word stands in either of them in two texts.
- Task 9 (untestable): only 3 nouns with a published meaning stand directly before a number in the dev documents, each in one document. A control needs at least 10.

What the slots can do: they say that a title often follows a filiation formula. That is the known order of the epitaph (`research/GRAMMAR.md`). What they cannot do, on this corpus: tell the class or field of a word they have not seen.

## Task 7. The fixed slots

Method. A slot is fixed by surface context only: the word directly after or before a fixed neighbour, the word between two fixed neighbours, or the stem before a predicate ending. A fixed neighbour is a word whose base stands in at least 10 dev texts (27 words), or start of text, end of text, a number, one of the three filiation words, or a blessing verb. The kind of the filler is never used. Dev split only (296 texts).

Counts. 292 candidate frames. 95 stand in at least 5 dev texts with at least 3 different fillers; these are the rows of `slots.csv`. **36 hold at least five different established words.** Each row gives the definition, the number of dev texts, the genres, the established words with kind and field, the published proposals, the unknown words, and how many fillers the glosser reads as personal names.

The fixed positions by kind of text, with what stands in them on dev:

| Position | Slot | Dev texts | What stands there |
|---|---|---|---|
| Epitaph, invocation | `AFTER:START`, `AFTER:wosi` | 257, 144 | *wosi* opens 134 texts; *soreyi* follows it in 128 |
| Epitaph, name of the deceased | `END:qo-wi`, `AFTER:soreyi` | 88, 124 | personal names (97 and 94 name types); 1 and 8 established words |
| Epitaph, mother and father | `BEFORE:BORN`, `BEFORE:BEGOTTEN` | 115, 104 | personal names (107 and 97 name types); 3 and 7 established words |
| Epitaph, title after a filiation word | `AFTER:BORN`, `AFTER:BEGOTTEN`, `AFTER:RELATIVE` | 108, 104, 51 | 12, 20 and 18 established words; titles are 10, 13 and 13 of them; *ato* "water" also stands here when the blessing follows at once |
| Epitaph, relative's rank | `BEFORE:RELATIVE` | 51 | 15 established words: 8 titles, 5 places, 2 gods |
| Epitaph, priest of Amanap | `BEFORE:amnp` | 24 | 9 established words, 8 of them titles |
| Epitaph, place (C08) | `END:-te-l-o-wi`, `END:-te-l-o` | 23, 14 | 6 established stems, 3 of them places; 3 established stems, all places |
| Epitaph, kin statement | `END:-l-o-wi` | 125 | *sem*, *wi*, *ste*, *kdi*, *mlo*, *kroro* |
| Offering formula, the food | `BEFORE:mhe` | 125 | *at* "bread" 107 texts, *ato* "water" 105; 2 established words only |
| Offering formula, the adjective | `AFTER:at`, `AFTER:ato`, `BEFORE:BLESSVERB` | 115, 123, 138 | *mhe* and *mlo*; 2 established words only |
| Offering formula, the verb | `AFTER:mhe`, `BETWEEN:mhe\|at` | 122, 85 | 88 and 36 "unknown" forms, which are spellings of the blessing verbs, not unknown words |
| Royal and temple labels | `AFTER:mk`, `BEFORE:mk`, `END:qo` | 6, 9, 31 | at most 3 established words each |
| Accounts | `BEFORE:NUM`, `AFTER:NUM`, `BETWEEN:NUM\|NUM`, `BEFORE:li` | 32, 24, 10, 11 | 11, 13, 6 and 2 established words; 67 unknown types before a number |

Two things follow from the table. The offering formula has no testable slot: its positions are fixed so tightly that two words fill each. The royal labels have none either: no label slot reaches five established words on dev.

Limits of the slot list. Words with a lost sign are left out. An unknown word is not split into stem and ending except for predicate endings, so plural or case forms of known titles count as unknown (for example *psetoleb* beside *peseto*). The ending slots take the longest predicate ending, which misreads a few known words (*kdi* in `END:-se-l-o-wi` is *kdise* "sister" in its assimilated spelling).

## Task 8. Predicted class and field, control and held-out test

Prediction for each of the 36 slots: the commonest kind and the commonest field among its established words on dev (`predictions.csv`, sealed). Fields are in `fields.csv` (sealed), set from kind and gloss alone.

### Control on dev (established words hidden in turn)

| | Pairs | Right | Shuffled labels | Commonest-label baseline | p |
|---|---|---|---|---|---|
| Word class | 305 | 134 (43.9%) | 26.4% | 33.4% | 0.0010 |
| Semantic field | 305 | 75 (24.6%) | 11.8% | 17.7% | 0.0016 |

Null: labels shuffled among the 103 established word types of dev inside three frequency strata, 5,000 shuffles. Both pooled controls pass. The method recovers hidden known words above the null, but it is right less than half the time.

Per slot, Holm over 36: four slots pass for class (`AFTER:BEGOTTEN` 13 of 20, `AFTER:BORN` 10 of 12, `AFTER:RELATIVE` 13 of 18, `BEFORE:amnp` 8 of 9; all predict "title"). One passes for field (`BEFORE:amnp`, "priestly office", 7 of 9). The place slot `END:-te-l-o-wi` does not pass in this form (2 of 6).

### Held-out test (run once, 97 texts, 70 established word types)

Primary, strict: only words that did not fill the slot on dev.

| | Pairs | Right | Expected under shuffled labels | p | Holm (2 tests) |
|---|---|---|---|---|---|
| Word class | 60 | 22 (36.7%) | 17.1 | 0.087 | 0.17 |
| Semantic field | 60 | 10 (16.7%) | 8.8 | 0.39 | 0.39 |

**Both fail the pass mark (Holm p < 0.05).** 60 pairs is above the sealed minimum of 10, so this is a failure and not an underpowered result. The direction is right for class and flat for field.

Secondary, per slot, words seen on dev included: 24 slots have at least 3 established words on held-out. Holm over 24. Two pass for class: `AFTER:BORN` 7 of 8 titles (p = 0.001, Holm 0.023) and `AFTER:RELATIVE` 5 of 6 (p = 0.0008, Holm 0.019). None passes for field. `BEFORE:amnp` gives 6 of 7 titles (p = 0.009) but Holm 0.21. `AFTER:BEGOTTEN` gives 3 of 6 (Holm 1.0). This test mostly sees the same titles again, so it shows the slot is stable across texts, not that it predicts an unseen word. In `AFTER:BORN` the four words new to the slot are all titles (*stmdese*, *peseto*, *slh*, *apote*); four cases in one slot were not a sealed test and carry no claim.

### Unknown words

The sealed rule asked for unknown words that fill a slot passing both the control and the held-out test, in at least two texts, and that the glosser does not read as a name. Two slots qualify (`AFTER:BORN`, `AFTER:RELATIVE`). **No unknown word meets the rule: 0 candidates.** Every unknown filler of these slots stands there in one text only. Because the primary test failed, nothing would have been put forward in any case.

Evidence against using these slots for single words, even where they pass:

- `AFTER:BORN` holds 56 name types on dev, more than all other fillers together (X06: names are mistaken for titles). `AFTER:BEGOTTEN` holds 25.
- *ato* "water" stands in all three title slots (17, 25 and 10 dev texts), because the blessing can follow the filiation directly. A word here can be the start of the next formula.
- After the fact, and only as a reading aid: several single-text unknowns in these slots look like other spellings or forms of known titles (*xrpene* and *xrpne* beside *xrpxene*, *psetoleb* beside *peseto*, *aptelh* beside *apotelh*). That is my impression from the list. It is not evidence and was not tested.

## Task 9. Accounts: words directly before a number

Verdict: **untestable.** No test was run. Numbers from `accounts.json` and `accounts.csv`, dev documents only:

- 34 dev documents; 25 contain a number; 59 entries of a word directly before a number; 53 different words.
- 45 of the 53 are unknown, 2 are damaged or numbers, 6 have a published meaning.
- Of the 6, three are grammar words (*qo*, *qoli* "this", *kene* "and (?)"). Three are nouns: *asr* "meat, animal" and *ns* "offering" (both in F_O_40 only) and *do* "unit of weight" (F_O_23 only). All three are short strings matched by the glosser (*sr*, *nse*, *dote*), so even these are weak.
- *arbte*, the one published measure, stands in 4 dev documents and **never directly before a number** (0 of 4). In all four a word ending in *-l*, *-li* or *-lw* stands between it and the number (*arbte menetel w 7*, *arbte antliselw 1*, *arbte trodeseli tkinelw 9 2*, *arbte dliketel 4*). The note "always before a number" in `data/semantic_hypotheses.csv` is not exact for the dev texts: it is always followed by another word and then a number.
- Only three words stand before a number in two or more documents: *li* (3, after *qo* each time, so it is the second half of the heading *qo li*), *qo* (3) and *te* (2).

So there are 3 known nouns, each in one text, against a need of at least 5 known words in each of at least two classes (10 in all) to tell measures from goods from people. 43 of the 45 unknown words stand before a number in a single document, so even a working control would have almost nothing to predict. X09 (a word for "total") was not repeated.

What would make it testable: published readings of more account ostraca with their word meanings (Qasr Ibrim, and any account vocabulary in Rilly 2007, Rilly and de Voogt 2012 or Hallof's editions, none of which could be read), giving at least 10 known account words.

## Hypotheses tested

| Hypothesis | Test | Verdict |
|---|---|---|
| A slot predicts the class of a hidden established word (dev control) | 134 of 305, p = 0.001 | supported |
| A slot predicts the field of a hidden established word (dev control) | 75 of 305, p = 0.0016 | supported |
| Per-slot control, class, 36 slots | 4 pass Holm | supported for 4 title slots, not for 32 |
| Per-slot control, field, 36 slots | 1 passes Holm | supported for `BEFORE:amnp` only |
| Dev predictions give the class of words new to the slot on held-out texts (primary) | 22 of 60, p = 0.087, Holm 0.17 | refuted at the sealed pass mark |
| Same for field (primary) | 10 of 60, p = 0.39 | refuted |
| Per-slot held-out, class, 24 slots (secondary) | 2 pass Holm | supported for `AFTER:BORN` and `AFTER:RELATIVE` as stable title slots |
| Per-slot held-out, field, 24 slots (secondary) | 0 pass | refuted |
| Some unknown word gets a surviving class prediction | 0 words meet the sealed rule | refuted |
| Account words before numbers can be sorted into measures, goods and people | 3 known nouns, 10 needed | inconclusive (untestable) |

Tests run: 2 pooled control, 72 per-slot control, 2 strict held-out, 48 per-slot held-out. 124 in all, every one fixed in the sealed files. Rows are in `ledger_rows.csv`.

## Deviation from the first sealed file

`test.py` stopped with an error on its first run, before it computed anything: a formula word with a lost sign was counted as an established word. `test_v2.py` leaves words with a lost sign out of that count, as the slot lists already did, and changes nothing else. It was sealed in `prereg/2026-12-29_slots_2.md` before the control and the held-out test were run.

## Novelty

Nothing new is claimed, so no word was looked up in Rilly 2003. That titles follow the filiation formulas is the known order of the epitaph (`research/GRAMMAR.md`). Not read: Hintze 1979, Hofmann 1981, Millet 1996, Rilly 2007 and 2010, Rilly and de Voogt 2012, Hallof's dictionary and editions.

## What was not checked, and what next

- Published proposals (class B) were not used as known answers. Using them would add word types to the control, but the held-out side has now been used once for this design, so a new run would need new texts.
- Unknown words were not split into stem and ending. A sealed rule that strips plural and case endings before the lookup would move many "unknown" fillers of the title slots to known titles and would show what is left.
- The place slot was tested without the condition "after a title" that C08 uses. That narrower slot was not built or tested here.
- The held-out side is spent for slot prediction. The next real test needs new texts (milestone M2 or Hallof's editions): the two title slots `AFTER:BORN` and `AFTER:RELATIVE`, with the prediction "title" for words new to the slot, at least 20 such words.

## Files

| File | What it is |
|---|---|
| `slotlib.py`, `slots.py`, `test.py`, `test_v2.py`, `make_fields.py`, `accounts.py` | code; run from the repository root |
| `slots.csv` | the 95 slots (task 7) |
| `slots_dev.json`, `predictions.csv`, `fields.csv` | sealed inputs of the test |
| `control.json`, `heldout.json` | every number of the control and the held-out test, per slot |
| `accounts.csv`, `accounts.json` | the words before numbers in dev documents (task 9) |
| `results.json`, `ledger_rows.csv` | key numbers and ledger rows |
