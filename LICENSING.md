# Licensing

Three licences apply, by kind of file. The short version: code is MIT, our own text and tables are CC BY 4.0, and the inscription data is CC BY 4.0 with credit to the projects it came from.

| What | Where | Licence |
|---|---|---|
| Code | `src/`, `scripts/`, `tests/`, `board/`, `dashboard/build.py`, `run_all.sh`, `.github/` | MIT, see [LICENSE](LICENSE) |
| Our own text | `README.md`, `CONTRIBUTING.md`, `docs/`, `research/`, `prereg/`, `experiments/`, the wording of the entries in `translations/` | CC BY 4.0 |
| Lexicon file and derived tables | `data/lexicon.tsv`, `data/glosses.jsonl`, `data/evidence_registry.csv`, `data/splits.json`, the other files in `data/` not listed below, `reports/` | CC BY 4.0 |
| Inscription data | `data/inscriptions.jsonl` and the readings quoted in `translations/` and in the parquet files | CC BY 4.0, with the per-source terms below |
| Reconstructed forms from Wiktionary | `data/proposed_cognates.csv` | CC BY-SA, as its source |

CC BY 4.0: <https://creativecommons.org/licenses/by/4.0/>. Credit "Open Meroitic" and link to the repository. [CITATION.cff](CITATION.cff) has a citation.

## Per-source terms for the inscription data

These are the terms recorded in [SOURCES.md](SOURCES.md). Each record in `data/inscriptions.jsonl` names its own source, edition and licence.

| Source | What came from it | Terms |
|---|---|---|
| wraitii/meroitic (Lancelot de Ferrière) | 634 readings: 23 checked by a person, 611 machine readings of the REM drawings | CC BY 4.0 |
| MikeKovetsky/meroitic (Mike Kovetsky) | 396 readings transcribed from Griffith's editions of 1911 to 1925 | The editions are public domain. The transcription is CC BY 4.0 |
| Griffith's lettering notes and English renderings, 1911 and 1922 | Relative dates, and the comparison in the dashboard | Public domain |

If you reuse the inscription data, credit both projects and Griffith.

## Meanings

The meanings in the lexicon are the work of the scholars cited in its `citation` column, mainly Claude Rilly. They are paraphrased in English, not copied. The file is ours to license; the scholarship is theirs to be credited. Cite the scholar, not this repository, for a meaning.

Rilly's 2020 article in *Dotawo* 7 is CC BY-NC 4.0. It is cited with page numbers, and its readings of the war passages are credited in each entry that uses them. Its text is not copied here.

## What is not in the repository, and why

- **Copyrighted or unlicensed editions.** 256 inscriptions are found only in such editions. [NOT_INCLUDED.md](NOT_INCLUDED.md) lists them with where to find them. Their texts are not here.
- **The 151 texts typed from the *Meroitic Newsletter*.** Round 3 tested its predictions on them. The typed texts are under copyright and stay on the maintainer's machine. `reports/round3.json` holds the counts, the parents' names used in the test and the list of dropped texts, not the texts.
- **PDFs and scans.** Rilly's thesis, the *Newsletter* issues and the other publications in [SOURCES.md](SOURCES.md) are not redistributed. `vendor/` is ignored by git, and `scripts/check.py` fails if a PDF or an image is tracked.
- **The ASJP word lists.** CC BY 4.0, used for the comparison test and not copied here.
- **Jochen Hallof's editions.** In print only.
- **Joshua-Otten/Meroitic-Corpus.** It has no licence, so it was not used.

## Contributions

By opening a pull request you agree that your code is released under MIT and your text and tables under CC BY 4.0. Do not add scans, page images or texts from editions that are still in copyright. If you offer data, its terms are agreed with you in the issue before anything is published.

## Credit

Project structure modelled on Open Indus (MIT). `board/board.py`, `board/run.sh` and `scripts/check_prereg_hashes.py` are adapted from that project and say so in their headers.
