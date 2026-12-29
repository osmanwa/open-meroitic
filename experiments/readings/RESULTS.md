# Better readings (M2, board tasks 4 and 5)

**Verdict, task 5: the blind re-reading failed its sealed pass mark. Do not extend to the machine-only texts yet.** One reader, ten Karanog texts read from Griffith's hand copies: 12.2% of signs wrong inside the covered stretch (mark: at most 12%), 12.1% over the whole text (mark: at most 15%, met), 52.6% of words matching the edition (mark: at least 60%). The machine reading of the same ten texts has 26.4%, 34.1% and 27.5%. The reading is about twice as good as the machine and still not good enough.

**Verdict, task 4: usable drawings exist for the texts that already have a printed reading, not yet for most machine-only texts.** The REM volumes that the machine read are on Persée but could not be fetched by script (403). Griffith's public-domain editions on archive.org hold the same hand copies for at least the 131 Karanog texts with two readings. For the 366 machine-only texts no drawing was obtained.

Nothing here is a claim about a Meroitic word. No positive result needs a red team.

## Task 4. Which drawings can be used

### The source the machine used

The 366 machine readings were made from the facsimiles in the three volumes of the *Répertoire d'épigraphie méroïtique* (Leclant and others, 2000), in the Persée scans (`vendor/wraitii_meroitic/README.md`). The files are `rem_0000-0000_2000_num_1_1_845.pdf` (REM 0001 to 0387), `..._num_2_1_847.pdf` (REM 0401 to 0851) and `..._num_3_1_849.pdf` (REM 1001 to 1278).

- They are not in `vendor/`. The vendored project left its image crops out of git for copyright reasons.
- The Persée page for volume I loads. The three PDF links answered **403** to a plain scripted request on 2026-12-29, and `robots.txt` on the site disallows all unnamed agents. I stopped there, as the download rules require. I made 8 requests to Persée in all (the volume page twice, robots.txt twice, the terms, three PDF links).
- Terms (persee.fr/cgu, article 5, read on 2026-12-29): a personal right to use the service for private, scientific or teaching purposes, not commercial. Article 12 keeps all rights in the site's content and grants no right to redistribute it. So a person may download the three PDFs in a browser and read them locally. The page images may not go into the repository. A new reading made from them is our own text.
- **What would unblock it:** the owner downloads the three PDFs by hand into `vendor/`. That would cover all 366 machine-only texts and all 245 with two readings, since every machine reading has a REM facsimile by construction.

### Open sources that were checked

| Source | Where | Terms | Checked how | Texts with two readings | Machine-only texts |
|---|---|---|---|---|---|
| Griffith, *Karanòg: The Meroitic Inscriptions of Shablûl and Karanòg* (1911), hand copies on pp. 129 to 181 | archive.org `karangmeroitic00grifuoft` | marked NOT_IN_COPYRIGHT; Griffith died in 1934 | downloaded (16.9 MB), pages viewed, 10 texts read | 131 (Kar. labels) | Sh. 1 to 19 have copies in the same pages; 19 machine-only ids (REM 0368 to 0386) seem to be these, see below. The other 12 ids in REM 0345 to 0386 were not located |
| Griffith, *Meroitic Inscriptions* I and II (1911, 1912) | archive.org `archaeologicals19egyp`, `archaeologicals20egyp` | published 1911 and 1912 | metadata only; plates not opened | 68 | 25 ids in REM 0001 to 0141, not located |
| Garstang, Sayce and Griffith, *Meroë* (1911) | archive.org `merocityofethiop00gars` | published 1911 | metadata only | 5 | 31 ids in REM 0401 to 0451, not located |
| Griffith, Faras funerary texts in the *Recueil Champollion* (1922) | archive.org `bibliothquedel234ecol` | published 1922 | metadata only; the vendor notes say it gives hand copies | 41 | 17 second copies (`_F2`), not located |
| *Meroitic Newsletter* scans | already in `vendor/meronews/` | in copyright, local only | not opened for this task | 0 | REM 1007 to 1278 (145 ids) were first published there; whether each has a drawing was not checked |

The counts by number range are in `results_analysis.json`. For the 91 ids in REM 0551 to 0707 and the 26 in REM 0801 to 0850 I found no open source and did not look far.

**How many texts have a drawing we may read today:** 131 of the 245 texts with two readings, verified. 0 of the 366 machine-only texts, verified. The other three Griffith volumes probably add most of the remaining 114 texts with two readings, but I did not open their plates.

### A side finding about the corpus

60 of the 366 machine-only ids appear to have a printed reading already, under another id in `data/inscriptions.jsonl`: 19 Shablûl texts (REM 0368 to 0386 beside `Sh_1` to `Sh_19`), 24 Meroë texts (REM 04NN beside `Meroe_N`) and 17 second copies of Faras texts (`REM_05NN_F2` beside `REM_05NN`). The pairing is by number. The audit's near-duplicate list confirms 3 Shablûl pairs, 2 Meroë pairs and 4 Faras pairs; the rest are not confirmed. If it holds, only 306 texts are truly machine-only, and these 60 pairs are a further set of known answers that the audit of 242 did not use.

## Task 5. Blind re-reading

Sealed plan: `prereg/2026-12-29_readings.md` (commit `b37e99b`), with the sample and the scoring script. The readings were sealed by `prereg/2026-12-29_readings_2.md` (commit `bc715bf`) before the script was run. It was run once.

### Design

- Frame: 128 Karanog texts with a machine reading and an edition reading. Three ids were left out before sealing because I had seen their owner's name.
- Sample: 10 texts drawn with seed 20261223. 1,094 edition signs.
- Reader: one, the agent (a language model with vision), from page images of the archive.org PDF. Each text got one pass.
- Measures: those of `src/preprocessing/audit.py`.

### Result

| | Reader | Machine, same 10 texts | Pass mark |
|---|---|---|---|
| Sign error inside the covered stretch | 0.122 (95% interval 0.090 to 0.166) | 0.264 (0.203 to 0.343) | at most 0.12: **missed** |
| Sign error, whole text | 0.121 (0.089 to 0.160) | 0.341 (0.227 to 0.488) | at most 0.15: met |
| Words matching the edition | 92 of 175, 0.526 | 30 of 109, 0.275 | at least 0.60: **missed** |
| Below the machine on both sign measures | yes | | required: met |

One test, one verdict: fail. The intervals are bootstrap intervals over ten texts and are wide. The first mark was missed by 0.002, which is inside the noise. The word mark was missed clearly.

Shuffled control: each reading scored against the edition of a different text gives 0.622 local error and 0.171 word match (machine: 0.656 and 0.073). So knowing the formulae alone gives about 17% of words. The reader's 52.6% is well above that.

| Text | Edition signs | Reader, whole text | Reader, local | Machine, whole text | Machine, local |
|---|---|---|---|---|---|
| REM_0208 | 166 | 0.120 | 0.123 | 0.223 | 0.253 |
| REM_0212 | 104 | 0.106 | 0.110 | 0.798 | 0.391 |
| REM_0219 | 136 | 0.088 | 0.090 | 0.588 | 0.467 |
| REM_0227 | 147 | 0.204 | 0.231 | 0.272 | 0.306 |
| REM_0228 | 111 | 0.108 | 0.105 | 0.342 | 0.333 |
| REM_0232 | 68 | 0.103 | 0.103 | 0.309 | 0.276 |
| REM_0244 | 73 | 0.041 | 0.041 | 0.178 | 0.194 |
| REM_0273 | 152 | 0.066 | 0.065 | 0.184 | 0.163 |
| REM_0280 | 32 | 0.406 | 0.414 | 0.688 | 0.512 |
| REM_0292 | 105 | 0.133 | 0.132 | 0.105 | 0.104 |

The reader beat the machine on 9 of 10 texts. On REM_0292 the machine was better.

### Kinds of error (looked at after scoring, not sealed)

`analyze.py`, `results_analysis.json`. Of 132 differences from the edition: 86 wrong signs, 34 missed signs, 12 extra signs. 37 of the 86 wrong signs are inside a group of look-alike signs (e/l/t, h/m/s, b/d, n/d, p/k). The commonest confusions: e and l (10), d and e (9), m and s (9), d and n (5). The machine's main fault was leaving signs out (59% of its errors in the audit). The reader's main fault is confusing similar signs, mostly in names and titles where no formula helps.

The two worst texts are REM_0280, a broken altar with 32 signs, and REM_0227.

### What this does and does not show

- A reader working from the drawing gets about twice as close to the edition as the machine did. That agrees with the vendored project that made the Karanog reference: it reports 89.0% of signs right from the hand copy alone on four texts (`vendor/MikeKovetsky_meroitic/data/expansion/karanog/README.md`). My 87.9% is the same order.
- About one sign in eight is still wrong, and half the words. That is too poor for statistics on words. The same vendored project reached 97.7% only after checking each reading against Griffith's typed tables. For the machine-only texts no such second witness exists.
- The reader is a language model. It may have met these texts in training, and it leaned on the known formulae. On unpublished texts or other genres it would do worse.
- The Karanog edition tier was itself made by model readers. Shared habits could raise agreement. Its own measured error is about 2 points, so some of the 12 points may belong to the reference.
- Only one reader. The task asked for two. Agreement between readers was not measured.
- Karanog copies are clean ink drawings of funerary texts. Nothing here covers graffiti, ostraca or photographs.
- The machine read the REM facsimile, I read Griffith's page. I assumed these show the same drawing and did not check.

### Hypotheses tested

| Hypothesis | Verdict |
|---|---|
| A blind reader of the drawing reaches at most 12% local sign error, at most 15% whole-text error and at least 60% word match, and beats the machine on the same texts (sealed) | refuted: two of the three marks missed |
| A blind reader of the drawing is better than the machine reading on the same texts | supported on this sample: 0.122 against 0.264 local, intervals do not overlap; 9 of 10 texts. Not a sealed test on its own |

Tests run: 1 sealed test with one verdict. No correction needed.

## What was not checked, and what would come next

1. The REM volumes themselves. Needs the owner to download three PDFs from Persée by hand.
2. The plates of *Meroitic Inscriptions* I and II, *Meroë* and the Faras article. I did not open them, so the count of 131 is a floor.
3. A second reader. Not possible here without a subagent.
4. A reading protocol with a check. The failure is in look-alike signs. A fair next test: two independent readers, a sign table drawn from Karanog texts outside the sample, signs on which they differ marked uncertain, and the score taken on the agreed signs only. New sample, new seal. The 60 paired ids above could serve as the known answers.
5. Task 6 was not started. Task 5 did not pass.

## Files

- `sample.py`, `sample.json`: the sealed sample.
- `blind_readings.jsonl`: the ten readings, sealed before scoring.
- `score.py`, `results_scores.json`: the sealed test and its output.
- `analyze.py`, `results_analysis.json`: error kinds and inventory counts, after the fact.
- `crop.py`, `signsheet.py`: image helpers. `raw/` holds the downloads and is not committed.
- `results.json`, `ledger_rows.csv`.

Downloads, all into `raw/`: the Karanog PDF and its text layer from archive.org (public domain; the text layer was not opened), metadata JSON for five archive.org items, and two HTML pages from Persée (the volume I page and the terms).
