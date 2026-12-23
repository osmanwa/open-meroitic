# Meroitic texts

773 Meroitic inscriptions from ancient Kush, collected from open sources, with a word-by-word gloss and as much English as the evidence allows.

**Meroitic is not deciphered.** The script can be read aloud, but only about 100 words are securely understood (Rilly 2016) and no substantial bilingual text exists. Most entries here are therefore partial, and the gaps are left visible. A Meroitic specialist should check anything here before it is cited.

Start with [INDEX.md](INDEX.md), or with these:

- [REM 0289](translations/REM_0289.md): epitaph of a woman with a long list of priestly relatives
- [REM 1003](translations/REM_1003.md): the great stela of Queen Amanirenas and Prince Akinidad
- [REM 0018](translations/REM_0018.md): a short royal prayer, "give them life"
- [REM 0094](translations/REM_0094.md): King Kharamadoye at Kalabsha

## Reading an entry

- **Translation** uses only words with an established meaning, plus names identified by the formula they stand in. `‹word›` is a word nobody can securely translate. `[...]` is damage.
- **Best guess (speculative)** also uses meanings that scholars have proposed. A `(?)` marks the doubtful ones. It is left out when it would add nothing.
- **Word by word** gives the status of each word. The citation for each meaning is in `data/lexicon.tsv`.

Spelling follows Rilly and de Voogt (2012) in plain letters: `h` is their ẖ, `x` is their ḫ, and `ne`, `se`, `te`, `to` are single signs.

## How the translations were made

A script (`scripts/gloss.py`) matches each word against a lexicon of 198 entries, recognises the fixed formulas and builds the English. 22 texts also have wording or notes written by hand, mostly the royal texts and epitaphs the script could not parse. The other 751 were not translated individually. Claude (an AI model) wrote the scripts, the lexicon file and the hand-written entries, working from the publications in [SOURCES.md](SOURCES.md).

## How much is understood

Share of words by how reliable the reading of the text is:

| Reading | Texts | Words | Established | Names | Numbers | Proposed | Unknown | Damaged |
|---|---|---|---|---|---|---|---|---|
| Griffith's printed editions | 384 | 5,168 | 44% | 13% | 3% | 6% | 28% | 6% |
| Checked by a person | 23 | 1,445 | 19% | 3% | 3% | 7% | 56% | 12% |
| Machine reading only | 366 | 6,439 | 5% | 7% | 0% | 1% | 58% | 29% |

- The person-checked group scores low because it holds the long royal texts, which are the hardest.
- The machine readings are poor. Their author estimates 80 to 95% of signs right, but against printed editions about 25% of signs are wrong where the machine read, and only 31% of words match. An earlier version of this page repeated the author's figure. The entries themselves still carry it.
- 265 texts have no word that can be translated or identified as a name. Their entries say so or show only gaps.
- "Established" counts grammar words and titles too. Some titles are known only as "a kind of priest" or "a kind of official".

## Research branch

`research/decipherment` adds a study of what the corpus can and cannot show. **It securely deciphered no new word**, and proposes two readings that still need checking ([research/ROUND3_RESULTS.md](research/ROUND3_RESULTS.md)). Start with [research/EXECUTIVE_SUMMARY.md](research/EXECUTIVE_SUMMARY.md), or open `dashboard/index.html` in a browser. Layered translations are in `translations/established`, `translations/reconstructed` and `translations/experimental`. `./run_all.sh` rebuilds everything.

## Checks, and where this disagrees with others

**Griffith (1911, 1922).** Three random samples of 30 epitaphs, out of 127 that can be compared, were read side by side with his English. This was done by eye and not scored, and the rules were corrected along the way, so it is not an independent test. The deceased, the parents and the main titles agree in most. Differences that remain:

- *yetmde*: he has "kin of", this has "nephew or niece of" (Rilly).
- He repeats "truly" when "born of" is written twice; this gives it once.
- He translates *mete* and *wide mete* differently from the "child" and "brother" used here (REM 0217, 0267).
- REM 0225: the closing list should probably read "nephew of princes and viceroys"; the script leaves it as loose words.
- REM 0242: two further people, Derepehi and Brtr, are shown as unknown words instead of names.
- REM 0290 and 0269: some titles or relatives differ or are left untranslated.
- Names are given in bare signs (Tpotemser), where he adds vowels (Tapetemakher).

**Royal texts.** No complete published translation of REM 1003, 1044 or 0094 was found in open sources, so only passages were compared, using Rilly's 2020 article. That comparison showed a real mistake: *kdisel* in the war passages means "each woman", and had been read as "sister". It is fixed. His readings ("I killed each man; I took each woman") now appear in the best guess, with page numbers. Printed translations such as *Fontes Historiae Nubiorum* III and Millet's articles were not consulted.

**Re-reading.** 20 random entries were read against their source text. One false meaning was found (*wi* alone read as "brother") and fixed everywhere.

**Lexicon citations.** Each citation to Rilly's 2003 lexicon was searched for in a scan of the book. Two wrong page numbers were corrected and two entries that could not be confirmed were removed. The scan is imperfect, so a match shows the word is on or next to that page, not that the meaning was proofread.

## Rebuilding

```
python3 scripts/collect.py        # download the sources at fixed commits
python3 scripts/merge.py          # data/inscriptions.jsonl
python3 scripts/build_lexicon.py  # data/lexicon.tsv
python3 scripts/gloss.py          # translations/, INDEX.md
python3 scripts/check.py          # must report 0 problems
```

What is missing, and why, is in [NOT_INCLUDED.md](NOT_INCLUDED.md).
