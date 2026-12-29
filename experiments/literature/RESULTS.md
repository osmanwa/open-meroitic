# Open literature sweep, 2016 to 2026 (board tasks 13 and 14)

Date: 2026-12-29. Agent: literature.

## Conclusion

Open-access work from 2016 to 2026 gives 45 word forms (47 rows) that the project lexicon lacks or holds with a different meaning. They are in `proposed_additions.csv`. All are published meanings. None is a discovery and none counts toward the 25.

Nearly all of it is one author, Claude Rilly, in eight open papers. Of the 47 rows, 21 are given by their author as settled, 24 as proposed, and 2 are meanings the source rejects. Few bear on the 393 reliable texts: most forms come from graffiti, new Sedeinga epitaphs, the Qasr Ibrim tablets and royal names.

No test was run on Meroitic data, so nothing was sealed and `ledger_rows.csv` has only its header.

For task 14, of the works listed as not verified: 2 were opened and read here (Rilly 2017, Rilly 2022); 4 were already held and harvested in round 3 (Millet 1973, Millet 2003, Meeks 1973 and Hintze 1974, all in the *Meroitic Newsletter*); Schenkel 1972, Rowan's thesis and Starostin 2017 have open copies that I skimmed or did not read; for the rest I found no open copy or did not look. The table below has one line per work.

## What the rows are

Numbers are from `results.json`, written by `make_additions.py`.

| Kind | Rows |
|---|---|
| Form not in the lexicon, with a meaning | 17 |
| Form held as unknown (class U) or unglossed, now with a published meaning | 11 |
| Held meaning changed by a later paper (*aribet*, *kroro*, *mseqorose*, *ptroti*) | 4 |
| A second word with the same spelling as a held one (*pl*, *ar*, *bohe*) | 3 |
| Author now leaves a held meaning untranslated (*nete*, *pke*) | 2 |
| In Rilly 2003 already, missing from the lexicon (*armte*, *kisri*, *sdk*) | 3 |
| Grammar items (copula *-kwi*, *-s-o*, *-id*, *-to*, *-selw*) | 5 |
| Meanings the source rejects (two older readings of *aleqese*) | 2 |

Items most useful to the project, because the form occurs in the reliable texts:

- *aleqese* (class U, 3 texts): Rilly 2017 gives "verily" as tentative; Ferrandino and van Gerven Oei 2020 argue for an adverb and reject "his monument".
- *wrtxn* (class U, 1 text): "sacred musician", an Egyptian loan. Rilly 2003 reports that loan as rejected by Hintze, Leclant and Millet; in 2018 and 2022 he uses it without a hedge. This is a known loan the M1 loan test could use as a hidden answer.
- *yinnidte* (class U, REM 1001, 4 tokens): "shower your gifts", tentative.
- *dqebesewi* (class U, REM 1003): "their houses (?)".
- *sxe*, *dxe*, *qr*, *tdb(to)*, *mloqorebr* (all class U): see the CSV.
- *aribet*, *kroro*, *ptroti*, *nete*, *pke*, *mseqorose*: the lexicon's gloss is older than the author's current one.

Each row says what Rilly 2003 has for the form, from the local OCR. Where I could not confirm the printed page I say so. "Not found" means not found in that OCR, which is patchy for words with *h* and *x*.

## Venues searched

| Venue | How | Result |
|---|---|---|
| HAL | Open API, query "meroitic OR méroïtique", years 2016 to 2026 | 67 records. Two have an open full text on the language: hal-03956626 and hal-03925556. Both were already in `vendor/hal/` but not cited in `research/`. Both read in full |
| UCLA Encyclopedia of Egyptology (eScholarship) | Direct download returns 403; Wayback Machine copies used | Rilly 2022 "Meroitic Writing" read (examples section). Kuckertz 2021 "Meroe and Egypt" searched by keyword only (titles such as *apote arome-li-se*); the terms seen are held already |
| Dotawo | pages.sandpoints.org fails on TLS; eScholarship 403; Wayback used | Issue 7 contents opened. Cooper 2017 (Dotawo 4) passage read. Rilly 2020 re-scanned in the local copy: 5 glosses were missing from the lexicon |
| Sudan & Nubia | Free PDFs on sudarchrs.org.uk | Three read: Rilly 2017 (appendix), Rilly and Francigny 2018, Ferrandino and van Gerven Oei 2020 |
| Der Antike Sudan (MittSAG) | Publisher site at Heidelberg sits behind a bot check; Wayback used | Rilly 2017 read in full. Rilly 2022 read in the HAL copy |
| Persée | Article page opens; PDF is behind a captcha | Rilly 2019 (CRAI 163) not read. Only the first page came back as text |
| Mnamon (SNS Pisa) Meroitic resource page | Fetched | Used as an index of open copies |
| Journal of Language Relationship (jolr.ru) | Fetched | Starostin 2017 downloaded; it names Meroitic twice and gives no Meroitic meaning |

## Could not be opened

- Emam, thesis on Meroitic funerary amulets, L'Orientale, Naples (unora.unior.it): Cloudflare check, 403. No Wayback copy. Not read. A person with a browser can open it.
- Rilly 2019, CRAI 163, on Persée: open to read online, PDF behind a captcha. Not read. Its first page says the three REM volumes can be downloaded from Persée (collection aibl); that matters for milestone M2.
- Rilly 2016, "The Wadi Howar Diaspora" (Faits de Langues 47, Brill): 403.
- Heidelberg journal site for Der Antike Sudan: bot check. I did not list its issues, so other articles there from 2016 to 2025 were not checked. Only the contents pages of issues 28 and 29 on sag-online.de were seen.
- Ferrandino's 2016 thesis (Naples): no open copy found.
- Not searched at all: Beiträge zur Sudanforschung, Meroitica, Polish Archaeology in the Mediterranean, Egyptian and Sudanese university journals, Sudan & Nubia issues other than the three articles above (among them Rilly and Bashir 2023 on Kedurma), Dotawo issues other than 4 and 7, Zibelius-Chen 2024 and Breyer 2024 (seen only as titles in a search result).

## Task 14: the works listed as not verified

| Work | Open copy | Read here | What it gives |
|---|---|---|---|
| Rilly 2017, "Upon Hintze's Shoulders", MittSAG 28, 25-33 | Yes, publisher PDF (via Wayback) | Yes, all | New values for *x* and *h* in native words (velar nasal), p. 29; *sxe* "beget", p. 32; plural copula *-kwi*, p. 31; *elxmni*, p. 28 |
| Rilly 2022, "Meroitic Writing", UEE | Yes, eScholarship (via Wayback) | Examples section, pp. 8-9 | *kisri* "Caesar"; the rest is held |
| Rowan, SOAS thesis, "Meroitic: a phonological investigation" | Yes: eprints.soas.ac.uk/29209, and a Wayback snapshot of the PDF exists | No | Phonology. Not downloaded, so nothing is claimed about its contents |
| Trigger 1964, Kush 12 | None found | No | Rilly 2017, p. 31, says it used data from Zyhlarz and surface resemblances only |
| Millet 1968 thesis (Yale) | None found | No | Millet's own later version, JSSEA 32 (2005), is a free PDF on the SSEA site: https://news.thessea.org/images/SSEA_assets/journals/JSSEA_32.pdf. Downloaded; only its first page was read. It says 80 texts were planned |
| Millet 1973, Kharamadoye | Yes, MNL 13, pp. 31-45 | Already harvested in round 3 | See `vendor/mnl_typed/published_meanings.csv` (cites MN13 pp. 43, 44) |
| Millet 2003 | Yes, MNL 30, from p. 57 | Already harvested in round 3 | Same file (cites MN30 pp. 60-71) |
| Meeks 1973, word list | Yes, MNL 13 | Already harvested in round 3 | Same file (cites MN13 pp. 6-20) |
| Hintze 1974, kinship terms | Yes, MNL 14 | Already harvested in round 3 | Same file (cites MN14 pp. 41-49) |
| Schenkel 1972, "Meroitisches und Barya-Verb" | Yes, MNL 11 | Skimmed (introduction) | Tense suffixes proposed by analogy with Barya (Nara). No word meanings taken |
| Heyler and Leclant, MNL articles | Yes, meroiticnewsletter.org; 30 PDFs are in `vendor/meronews/`, 29 with text (MN29 has no text file) | Not re-read | |
| Hintze 1989, BzS 4, 95-106 | None found | No | Rilly 2017, pp. 26 and 31, summarises it |
| Hintze 1955; Hintze 1999; Priese 1971; Abdalla 1999 | None seen; not searched one by one | No | |
| Trigger and Heyler 1970, Arminna West | None found (catalogue entries only) | No | |
| Starostin 2017, JLR 15 | Yes, jolr.ru | Scanned | No Meroitic meanings. Starostin 2015 was not looked for |
| Güldemann 2018 | Not looked for | No | |
| Hallof, Qasr Ibrim editions | None found; print only | No | Rilly 2022 (BSFE), p. 10 n. 24, says they publish 779 documents, 2011 to 2020. The *abese* "gazelle" tablets are there |
| Ouellette and Longpre 1999 | Not looked for | No | |

## Hypotheses tested

None. This task reads and records; it tests nothing.

## Novelty and limits

- Nothing here is new. Every row has a printed source and page.
- Books not read by me or by anyone on the project: Hintze 1979, Hofmann 1981, Millet 1996, Rilly 2007 and 2010, Rilly and de Voogt 2012, Hallof's dictionary and editions. Several rows point into Rilly 2007 and 2010 for their argument; the CSV says where.
- Three rows rest on a report of Rilly's view by other authors, not on his own passage (*nsi*, *sdk*, the verb *bohe*). The notes say so.
- Many of the proposed meanings lean on comparison with Nubian and Nara. Under this project's rules that is the author's argument, not independent evidence, and such a meaning must not be used to support the NES link.
- "Settled" and "proposed" are the author's own wording, as I read it. Where he writes "probably", "I suspect", "(?)" or "tentatively", I put "proposed".
- Page numbers for the two HAL papers are pages of the HAL author PDF. The journal pages were not seen.
- Licences are as stated on the copy I read. For Sudan & Nubia and Der Antike Sudan I saw no licence statement, only that the PDFs are free.

## What was not checked, and the next step

1. A person with a browser should open the four blocked items above and add their meanings. The Emam thesis and Rilly 2019 are the likely ones to hold more.
2. The Heidelberg run of Der Antike Sudan and the Sudan & Nubia contents lists for 2016 to 2025 need a full pass for short epigraphic notes.
3. Millet 2005 (JSSEA 32) is free to read and holds Gebel Adda texts that `data/not_open.jsonl` lists as closed (34 records name Gebel Adda). It is still in copyright, so the texts cannot be copied into the repository, but it can be read for meanings and checked against REM. That is a task for the lead to decide.

## Files

- `proposed_additions.csv`: the 47 rows.
- `make_additions.py`: writes the CSV and `results.json`.
- `check_held.py`: looks a form up in the lexicon files and counts it in the 393 texts.
- `gloss_pairs.py`: lists `form "gloss"` pairs in a text whose form is not held. A reading aid only.
- `fetch.sh`: download helper. Downloads are in `raw/`, which is not committed.
- `ledger_rows.csv`: header only; no test was run.
