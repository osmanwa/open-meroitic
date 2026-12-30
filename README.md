```text
                                      ___
                ___                   / \                    ___
                / \                  /   \                   / \
     ___       /   \                /     \       ___       /   \
     / \      /     \      ___     /       \      / \      /     \     ___
    /   \    /       \     / \    /         \    /   \    /       \    / \
   /     \  /         \   /   \  /           \  /     \  /         \  /   \
  /_______\/____[#]____\ /_____\/_____[#]_____\/_______\/____[#]____\/_____\
______________________________________________________________________________

                          O P E N   M E R O I T I C
              reading the language of ancient Kush, in the open
```

[![checks](https://github.com/osmanwa/open-meroitic/actions/workflows/checks.yml/badge.svg)](https://github.com/osmanwa/open-meroitic/actions/workflows/checks.yml)
[![new meanings](https://img.shields.io/badge/new_meanings-0_of_25-9c3a1c)](https://openmeroitic.org/findings.html)
[![texts](https://img.shields.io/badge/texts-773-16242f)](https://openmeroitic.org/texts.html)
[![words understood](https://img.shields.io/badge/running_words_understood-38%25-2f6b4f)](https://openmeroitic.org/)
[![ideas rejected](https://img.shields.io/badge/ideas_tested_and_rejected-10-6b5e4c)](https://openmeroitic.org/closed.html)
[![code MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)
[![data CC BY 4.0](https://img.shields.io/badge/data-CC_BY_4.0-blue)](LICENSING.md)
[![site](https://img.shields.io/badge/site-openmeroitic.org-d9a441)](https://openmeroitic.org/)
[![X](https://img.shields.io/badge/X-@openmeroitic-000000)](https://x.com/openmeroitic)

# Open Meroitic

**Goal: establish 25 new Meroitic word meanings by the end of 2027.** The score today is 0.

Meroitic was the written language of Kush, in what is now Sudan, from about 300 BCE to 400 CE. Griffith worked out the script in 1911, so the texts can be read aloud. The language is another matter: about 100 words are securely understood (Rilly 2016) and no substantial bilingual text exists. **Meroitic is not deciphered.**

This repository holds 773 inscriptions from open sources, a word-by-word gloss of each, as much English as the evidence allows, and every test run on them, including the ones that failed. A Meroitic specialist should check anything here before it is cited.

**[Read the texts on the site](https://openmeroitic.org/)** · [Findings](https://openmeroitic.org/findings.html) · [Closed routes](https://openmeroitic.org/closed.html) · [For specialists](https://openmeroitic.org/experts.html) · [Contribute](CONTRIBUTING.md)

## Run it

Works from a clean checkout. No downloads beyond the Python packages.

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest -q tests                  # the tests
.venv/bin/python scripts/check.py                    # must report 0 problems
.venv/bin/python scripts/check_prereg_hashes.py      # every sealed file still matches its hash
.venv/bin/python site/build.py                       # the whole site, into site/dist
```

`./run_all.sh` re-runs every analysis as well. Some of its steps need the source downloads in `vendor/`, which are not in the repository; see [Rebuilding](#rebuilding).

## What counts as a new meaning

A reading counts toward the 25 only when all four hold:

1. **Sealed first.** The prediction is written down and its sha256 is committed to [`prereg/HASHES.txt`](prereg/HASHES.txt) before the test is run.
2. **Held-out texts.** It holds on texts it was not fitted to, against a stated null.
3. **Red team.** Someone who did not make the claim tries to break it and fails.
4. **A specialist accepts it,** by name and in public.

What is and is not counted (a new spelling of a known word is not, nor a broad field such as "a title") is fixed in [research/METHODOLOGY.md](research/METHODOLOGY.md#what-counts-toward-the-25).

Every claim carries an evidence class: A established scholarship, B a strong scholarly proposal or a measurement that agrees with one, C new with several independent lines of evidence, D plausible but weak, E speculative, X rejected. Nothing in this project has reached class C.

## Where things stand

| | |
|---|---|
| New meanings established | 0 of 25 |
| Readings waiting for a specialist and a photograph | 1, in REM 1333 ([C13](https://openmeroitic.org/findings.html#C13)) |
| Running words with an established meaning, in the 393 reliable texts | 38.4% |
| With a published proposal as well | 46.7% |
| Predictions sealed in advance and tested on new texts | 5, of which 1 confirmed and still standing after a red team |
| Round 4 (29 December 2026) | 6 lines of work, 59 tests, no new meaning ([research/ROUND4_RESULTS.md](research/ROUND4_RESULTS.md)) |
| Ideas tested and rejected | 10 ([docs/CLOSED_ROUTES.md](docs/CLOSED_ROUTES.md)) |

## Start here

- [REM 0289](translations/REM_0289.md): epitaph of a woman with a long list of priestly relatives
- [REM 1003](translations/REM_1003.md): the great stela of Queen Amanirenas and Prince Akinidad
- [REM 0018](translations/REM_0018.md): a short royal prayer, "give them life"
- [REM 0094](translations/REM_0094.md): King Kharamadoye at Kalabsha
- [INDEX.md](INDEX.md): all 773

## How to help

| You are | The most useful thing you can do |
|---|---|
| A Meroiticist, Egyptologist or Nubian-language linguist | Read [docs/EXPERT_GATES.md](docs/EXPERT_GATES.md), or check one entry and [report what is wrong](https://github.com/osmanwa/open-meroitic/issues/new?template=report-error.yml) |
| A museum, archive or excavator | [Offer photographs or unpublished texts](https://github.com/osmanwa/open-meroitic/issues/new?template=offer-data.yml). More reliable texts is what would move the count most |
| Someone with a proposed reading | [Submit it](https://github.com/osmanwa/open-meroitic/issues/new?template=submit-reading.yml). It is tested the same way as ours |
| A programmer or statistician | Take a task from the [board](board/README.md), or try to break a finding |

Contact: contact@openmeroitic.org

The rules of evidence are in [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/AGENT_BRIEF.md](docs/AGENT_BRIEF.md).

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

## What the research found

**It securely deciphered no new word.** One reading in the stela of Abratoye (REM 1333) is plausible and still needs checking; a second was lowered to speculative in round 4 ([research/ROUND3_RESULTS.md](research/ROUND3_RESULTS.md), [research/ROUND4_RESULTS.md](research/ROUND4_RESULTS.md)). Start with [research/EXECUTIVE_SUMMARY.md](research/EXECUTIVE_SUMMARY.md). Layered translations are in `translations/established`, `translations/reconstructed` and `translations/experimental`. `./run_all.sh` rebuilds everything, the site included.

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

## Credits and licence

Maintained by Waleed Osman. The inscription data comes from [wraitii/meroitic](https://github.com/wraitii/meroitic) and [MikeKovetsky/meroitic](https://github.com/MikeKovetsky/meroitic), and the meanings from the work of Claude Rilly and F. Ll. Griffith ([SOURCES.md](SOURCES.md)). The project structure is modelled on [Open Indus](https://github.com/HarshInvader/open-indus) (MIT). The site shows the texts in Noto Sans Meroitic (OFL).

Code is MIT. Data and text are CC BY 4.0, with per-source terms in [LICENSING.md](LICENSING.md). To cite the project, use [CITATION.cff](CITATION.cff).
