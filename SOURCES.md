# Sources

## Texts

| Source | Commit | Used for | Terms |
|---|---|---|---|
| [wraitii/meroitic](https://github.com/wraitii/meroitic) (Lancelot de Ferrière) | `7fb52c914c92db138e7565bdf2f8f70cfa49f102` | 634 readings: 23 checked by a person, 611 machine readings of the REM drawings | CC BY 4.0 |
| [MikeKovetsky/meroitic](https://github.com/MikeKovetsky/meroitic) (Mike Kovetsky) | `145af0836c071e7c9796d37d4b36add00d347c8a` | 396 readings transcribed from Griffith's editions of 1911 to 1925 | Editions public domain; transcription CC BY 4.0 |
| [richardsondx/meroitic-decipherment](https://github.com/richardsondx/meroitic-decipherment) | `1e25da9e241f5b8758a4f023033f566c649cb59f` | Griffith's English for Karanog, for comparison only. Not copied here | Mixed |

Changes made: spelling converted to one system, records for the same inscription merged (every reading is kept), unfinished "TODO" lines removed. Each record in `data/inscriptions.jsonl` names its source, edition and licence.

## Meanings

- Claude Rilly, *Lexique méroïtique* (2003 thesis, volume II), [HAL tel-04793700](https://theses.hal.science/tel-04793700). The main authority. An entry is `established` when Rilly treats the meaning as settled here or in the 2016 list. Paraphrased in English.
- Claude Rilly, "Meroitic", *UCLA Encyclopedia of Egyptology* (2016), [eScholarship](https://escholarship.org/uc/item/3128r3sw).
- Claude Rilly, "Personal Markers and Verbal Number in Meroitic", *Dotawo* 7 (2020), [doi:10.5070/D67052246](https://doi.org/10.5070/D67052246), CC BY-NC 4.0. Used for the war passages of the royal texts, credited in each entry.
- F. Ll. Griffith, *Karanòg* (1911), *Meroitic Inscriptions* I and II (1911, 1912), and his Faras publication (1922).

The PDFs are not in this repository. Unpublished or self-published "decipherments" were not used as evidence.

## Reuse

The inscription data is CC BY 4.0: credit the two projects above and Griffith. Code is MIT. Our own text, the lexicon file and the derived tables are CC BY 4.0. The full terms, and what is not in the repository, are in [LICENSING.md](LICENSING.md).

## Added for the research branch

| Source | Used for | Terms |
|---|---|---|
| ASJP database (word lists of 11,540 languages) | Comparison test, `src/comparative` | CC BY 4.0; not copied here |
| Reconstructed Nubian, Taman and Nyima words from Wiktionary, after Rilly 2010, through `richardsondx/meroitic-decipherment` | `data/proposed_cognates.csv` | CC BY-SA |
| Rilly 2020, "Personal Markers and Verbal Number in Meroitic", *Dotawo* 7 | Verb grammar | CC BY-NC; cited, not copied |
| Schenkel 1973, *Meroitic Newsletter* 12 | The ending *-hte* | Cited, not copied |
| Griffith's lettering notes and English renderings, 1911 and 1922, through the two projects listed above | Relative dates; comparison in the dashboard | Public domain |

The other works consulted are in `research/references.csv`.
