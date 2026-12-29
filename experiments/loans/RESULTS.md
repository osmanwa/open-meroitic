# Loans from Egyptian, Demotic and Greek (milestone M1, board tasks 1 to 3)

**Verdict: negative. No candidate reading.** A matcher that knows only sound correspondences does far better than chance at finding the donor of a known loan (p = 0.0001 on both lists), but it cannot name the donor: the true word is in the first ten for 2 of 18 known loans in the Demotic list and for 0 of 12 in the Coptic list. The sealed pass mark was half of them. The matcher was therefore not run on unknown words, as the plan requires.

Plan: `prereg/2026-12-29_loans.md`, sealed in commit `7c34864` together with `matcher.py`, `known_loans.csv` and `build_lists.py`, before any Meroitic word was scored against any donor form. Numbers: `results.json`, `control.json`, `posthoc.json`.

## Task 1. The loans already known

`known_loans.csv` has 51 rows: Meroitic form, donor form, donor language, status, the list entries of the donor, the page, and the wording of the source. All pages were read in the local scan of Rilly 2003, vol. II (printed page numbers checked against the page headers), and in Rilly 2016.

| Status | Rows | Of which titles and nouns |
|---|---|---|
| settled | 15 | 7: *ant*, *apote*, *pelmos*, *perite*, *tewiseti*, *ssor*, *nbr* |
| probable | 8 | 2: *peseto*, *plsn* |
| disputed | 28 | most |

- The other settled rows are five gods (*amni*, *ar*, *asori*, *wos*, *atri*), one place (*pilqe*) and two personal names (*beke*, *pxome*).
- **Fewer than 10 settled loans are ordinary words (7).** The control has to lean on the names of gods, which are transcriptions more than loans.
- **No Greek loan is settled.** *tlt* "talents", *armeyose* "Roman" and *arbte* "artaba" are all doubted in the source. A Greek matcher has no known answer to recover, so Greek was not tested.
- "Settled" follows the source's wording. *ant*, *ssor* and *nbr* are called loans without reserve in Rilly 2016 but with reserve in Rilly 2003; the last column of the table says so.
- Not read: Hintze 1979, Hofmann 1981, Millet 1996, Rilly 2007 and 2010, Rilly and de Voogt 2012, Hallof. Loans proposed only there are missing from the table.

## Task 2. Open word lists

| List | Source | Licence | Entries | Period | Used |
|---|---|---|---|---|---|
| Demotic lemmas | Thesaurus Linguae Aegyptiae, Demotic sentences, corpus v18 premium (Hugging Face, `thesaurus-linguae-aegyptiae/tla-demotic-v18-premium`) | CC BY-SA 4.0 | 5,683 lemma ids in 13,383 sentences; 310 tagged as titles | sentences dated 664 BCE to 475 CE | yes: 3,609 entries after leaving out personal names and function words |
| Coptic lexicon | Comprehensive Coptic Lexicon v1.2, 2020 (GitHub `KELLIA/dictionary`, DOI 10.17169/refubium-2333) | CC BY-SA 4.0 | 11,283 entries with English, German and French meanings | Coptic, later than most Meroitic texts; the only list with vowels | yes: 7,971 single-word entries |
| Greek | Dodson's Greek Lexicon (GitHub `biblicalhumanities/Dodson-Greek-Lexicon`) | public domain, CC0 file in the repository | 5,408 entries | New Testament vocabulary, first century CE | no: no settled Greek loan to test against. It has few administrative titles |
| Late Egyptian lemmas | TLA, Late Egyptian sentences, corpus v19 premium (Hugging Face) | CC BY-SA 4.0 | 3,030 lemma ids in 3,606 sentences | 1539 to 664 BCE | no: earlier than the period asked for. Rilly dates several loans to the New Kingdom, so it may matter later |

- The downloads are in `experiments/loans/raw/` (not committed). Their sha256 values are in `build_lists.py`. `build_lists.py` writes the lists used to `raw/derived/`.
- Neither list used was compiled from Meroitic comparisons. The Demotic list does hold a few Meroitic titles written in Demotic at Philae (*qrnyꜣ*, *ꜣrbtgꜥyꜣ*); a match with those is a transcription.
- The TLA sentence files give a lemma's transliteration and word class but not its meaning. Meanings were read from the German translations of the sentences.
- Named, not downloaded: the Chicago Demotic Dictionary, the Demotisches Namenbuch and Trismegistos (no open licence found); the full TLA lemma lists and the Liddell-Scott lexicon of the Perseus project (licences not checked here; not needed once the control had failed). A list of Greek administrative titles of Ptolemaic and Roman Egypt under an open licence was not found.

## Task 3. The matcher and its control

**Method.** Both spellings become strings of sounds. The score is the cost of the best alignment divided by the longer string. Consonants of one broad class are cheap to exchange, and a correspondence seen in other known loans becomes cheaper (the article *p-*, *r* written *l*, lost *ḥ*). Against Demotic the Meroitic vowels are dropped; against Coptic they are kept. Details: the sealed plan and `matcher.py`.

**Control.** Each known loan was hidden in turn, with the rules learned from the others only. Loans sharing a donor element were hidden together. Every entry of the list was then ranked for the hidden loan.

| | Demotic | Coptic |
|---|---|---|
| Entries in the list | 3,609 | 7,971 |
| Known loans tested | 18 | 12 |
| Geometric mean rank of the true donor | 63 | 67 |
| The same under the shuffled list (10,000 shuffles) | 1,493 | 3,042 |
| p, one-sided | 0.0001 | 0.0001 |
| Median rank of the true donor (ties counted against) | 121.5 | 56.5 |
| True donor in the first ten | 2 of 18 | 0 of 12 |
| Needed to pass | 9 | 6 |
| Titles and nouns alone: in the first ten | 0 of 9 | 0 of 7 |
| Upper bound, rules not hidden: in the first ten | 6 of 18 | 1 of 12 |

- p = 0.0001 is the smallest value 10,000 shuffles can give. Two tests were fixed; both pass the first mark (p ≤ 0.025) and fail the second.
- The two Demotic hits are *pilqe* "Philae" and *amnp* "Amanap", both plain transcriptions of names.
- Ranks, Demotic: *apote* 18, *amni* 20, *asori* 24, *tewiseti* 32, *xs* 57, *nbr* 87, *pelmos* 116, *plsn* 127, *ar* 135, *mt* 142, *atri* 176, *ant* 450, *perite* 593, *ssor* 669, *wos* 824, *peseto* 1,677.
- Ranks, Coptic: *ant* 11, *amni* 11, *plsn* 26, *asori* 46, *tewiseti* 53, *atri* 54, *perite* 59, *pelmos* 71, *ar* 107, *nbr* 204, *ssor* 2,091, *wos* 2,336.

**Why it fails.** These are observations, not tests.

- The words are short. Without vowels *ant* is `nt`, *apote* is `pt`, *amni* is `mn`. *amni* matches *Ꞽmn* perfectly and still shares first place with 19 other entries.
- The best match is often a false friend. For *pelmos* "general" the best Coptic entry is ⲡⲟⲗⲉⲙⲟⲥ "war" (Greek *polemos*), ahead of the true ⲗⲉⲙⲏⲏϣⲉ at rank 71. A reader would find that match convincing. It is wrong.
- The settled loans are irregular. *ant* loses the *m* of *ḥm-nṯr*, *peseto* compresses *pꜣ sꜣ nsw*, *wos* does not fit *Ꜣs.t* (Rilly: "sérieux problèmes de correspondances phonologiques", p. 259), and *ssor* does not fit *sẖ*.

**Disputed loans (descriptive, rules from all control loans, no null).** The proposed donor ranks 6 of 3,609 for *xrpxe* (*ḫrp*), 14 for *amero* (*ꜥmr*, a perfect consonant match), 130 for *wte* (*wḏꜣ.t*) and 651 for *yed* (*ḥḏ*) in the Demotic list; 19 of 7,971 for *qelile* (ⲕⲗⲁⲗ), 27 for *yer* (ⲉⲓⲟⲟⲣ) and 282 for *yed* (ϩⲁⲧ) in the Coptic list. Since settled loans rank no better than this, these ranks neither support nor weaken the proposals.

**After the fact, not in the plan.** Would a list of titles alone be enough? Among the 308 Demotic entries tagged as titles, the true donor of the 7 known title loans is in the first ten for 1 (*apote*); the median rank is 48 (`posthoc.py`). So a shorter list does not rescue the method either.

## Hypotheses

| Hypothesis | Verdict |
|---|---|
| H1a. Sound correspondences alone place the true donor of a known loan higher than chance (Demotic list) | supported, p = 0.0001 |
| H1a, Coptic list | supported, p = 0.0001 |
| H1b. They place it in the first ten for at least half of the known loans (Demotic) | refuted, 2 of 18 |
| H1b, Coptic | refuted, 0 of 12 |
| The matcher yields meanings for unknown titles and nouns | not tested: the control failed, so the plan forbids the run |
| Greek loans can be found the same way | untestable here: no settled Greek loan |

## What was not checked, and what would make this route work

- Nothing was run on the 21 dev and 104 held-out candidate words. No reading is proposed.
- The costs were written once and not tuned. Tuning them on 18 loans would overfit; I did not try.
- The Late Egyptian list and Greek were not matched.
- The route is closed for sound alone. It would reopen with a second, independent constraint that cuts the donor list from thousands to about ten before sounds are compared. Two candidates: (1) a sealed semantic field for the word from its slot in the text (milestone M3), so that only donors of that field are compared; (2) the Demotic and Greek graffiti of Philae and the Dodecaschoenus that name the same people as Meroitic texts, where a title can be matched person by person instead of by sound. Either needs data this task did not have: slot predictions for (1), an open edition of those graffiti for (2). Rilly cites Griffith 1937 and Burkhardt 1985 for them; I did not check whether either can be used.
- More settled loans would also help the control. Rilly 2007, Rilly 2010 and Rilly and de Voogt 2012 could not be read and may list more.
