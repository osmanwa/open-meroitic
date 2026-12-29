# Brief for every agent on this project

Read this before you start. It applies to people too.

**Goal.** Establish 25 new Meroitic word meanings by the end of 2027. The score is 0 of 25. One reading is pending at class D (C13 in `data/evidence_registry.csv`). C14 was lowered to class E by the round 4 red team.

A meaning counts only if all four hold:

1. It was predicted in a sealed file: its sha256 is in `prereg/HASHES.txt`, committed before the test.
2. It holds on texts it was not fitted to, against a stated null.
3. It survives an independent red team.
4. A named specialist accepts it.

A well-supported negative result is worth more than an attractive reading. Meroitic is not deciphered, and this project has so far established no new word.

Python: `.venv/bin/python` (packages in `requirements.txt`). Run everything from the repository root.

## Data

All of it is built and checked. Do not edit files in `data/`; `tests/test_corpus.py` fails if the published corpus files change.

| File | What it is |
|---|---|
| `data/inscriptions.jsonl` | 773 inscriptions. Fields: `id`, `rem`, `site`, `object`, `kind`, `quality`, `text`, `letters`, and `readings`, a list in which every reading has `tier`, `source`, `edition`, `licence`, `text` |
| `data/metadata_corrections.csv` | Corrections laid over the corpus when it is loaded. One so far |
| `data/splits.json` | The frozen split: `dev` and `heldout` lists of text ids, `family_of`, `links`, `strata` |
| `data/lexicon.tsv` | 198 entries from the first version. Columns: `form`, `variants`, `kind`, `gloss`, `status` (`established` or `proposed`), `citation` |
| `data/experimental_lexicon.csv` | Every word of the corpus with its class (A, B, D or U), meaning, evidence and example texts. It includes the published meanings added in the research rounds, which are defined in `src/translation/additions.py` |
| `data/semantic_hypotheses.csv` | Rival published and local hypotheses for single words, with evidence for and against |
| `data/evidence_registry.csv` | Every claim (C01 to C14) and every rejected route (X01 to X10), with class, evidence, counter-evidence and script. Written from `src/validation/claims.py` |
| `data/tokens.parquet` | One row per word, 13,056 rows. Columns include `id`, `form`, `base`, `segmentation`, `meaning`, `class`, `kind`, `status`, `damaged`, `uncertain_reading`, `unknown_meaning`, `citation`, `quality`, `core` |
| `data/normalized_corpus.parquet` | One row per text, 773 rows, with metadata, the three translation layers and `in_core_corpus` |
| `data/glosses.jsonl` | The word-by-word gloss and English of each text |
| `data/not_open.jsonl` | The 256 inscriptions known only from closed editions: id, site, word count, where published. No text |
| `reports/*.json` | The numbers behind each result |

Spelling follows Rilly and de Voogt (2012) in plain letters: `h` is their ẖ, `x` is their ḫ, and `ne`, `se`, `te`, `to` are single signs. In a text, `.` is a lost sign and `?` an uncertain one.

### Loading

```python
from src.base import inscriptions, words, letters, lev, jl, save, SEED
from src.preprocessing.corpus import core, people, site, DROP
import json

texts = core()                 # the 393 reliable texts; each has "words" and "ds" (the analysis of each word)
split = json.load(open("data/splits.json"))
dev = [r for r in texts if r["id"] in set(split["dev"])]
```

- `inscriptions()` returns all 773 records with the metadata corrections applied.
- `core()` returns the reliable corpus. `DROP` is the set of 18 duplicate copies it leaves out.
- `words(text)` splits a text into words the way every analysis does. `letters(t)` keeps only the letters. `lev(a, b)` is edit distance.
- `people(r)` returns the deceased, mothers and fathers named in an epitaph. `site(r)` gives a short site name.
- `save(name, obj)` writes `reports/<name>.json`. `SEED` is 20261223; use it.
- `scripts/common.py` has `read_jsonl`, `write_jsonl`, `strip_marks`, `slug` and the paths `ROOT`, `DATA`, `VENDOR`, for scripts that do not need `src/`.
- `scripts/make_split.py` has `load()`, which returns the dev and held-out ids.

`vendor/` holds the downloaded sources and scans. It is not in the repository. Code that needs it must say so and must skip cleanly when it is missing. Never execute anything in `vendor/`.

## The reliable corpus

**Only 393 texts are evidence.** They are the readings from printed editions (`quality` = `edition`) and the readings checked by a person (`reviewed`), with one copy of each duplicate. They hold 6,472 words.

The other 366 texts have only a machine reading (`quality` = `ocr`). Those readings are poor: about 25% of signs are wrong where the machine read, and 31% of words match a printed edition (`research/CORPUS_AUDIT.md`). A machine-only reading is never evidence on its own. You may use one to find a passage worth checking against a drawing or an edition.

## Rules of evidence

1. **Use the split.** Develop on `dev` in `data/splits_v2.json`. Test once on `heldout_names_clean` (`data/splits.json` is the first split, kept so rounds 3 and 4 can be re-run; it leaks through names). Never tune on held-out texts. The unit is the text family: near-copies and parts of one inscription are on the same side. The split was frozen after rounds 1 to 3, which used all 393 texts, so it protects against fitting from now on. It does not make old findings independent. Truly new texts are a stronger test than the held-out side.
2. **Count once.** Spellings of one name or word stay on the same side of any further split. A repeated formula is one observation per text, not one per occurrence.
3. **Every claim needs a null.** Compare with a simple baseline and with shuffled data. The shuffle must keep what is not under test: word frequencies, text lengths, genre and site.
4. **Recover a known answer first.** Hide established words in turn and show that the method gets them back above the null. For a planted control, put a known pattern into shuffled data of the same size and show the method finds it. A method that cannot do this tells us nothing about unknown words.
5. **Count your tests.** When many features or words are tried, correct the p values (Holm) and say how many were tried. Add one row per test to the ledger (see Output). The project-wide list is `docs/test_ledger.csv`.
6. **Seal it before you look.** Any test on held-out or new texts needs a sealed file first. How: `prereg/README.md`.
7. **Say what would prove you wrong.** Give the uncertainty, the counter-evidence, and the result that would falsify the claim.
8. **Mind the classes.** A established scholarship. B a strong scholarly proposal, or a measurement that agrees with one. C new, with several independent lines of evidence. D plausible but weak. E speculative. U unknown. X rejected. A claim may rest on data or on claims of class A, B or C, never on class D or E. `tests/test_registry.py` checks this for the registry.
9. **A language model's opinion is not evidence.** That includes yours. Models may have read Rilly and Griffith, so their agreement with a reading is never counted as support. Use a model as a critic or a blind reader, not as a witness.

## Novelty

Most "finds" in rounds 1 to 3 were already in print. Before you call anything new:

1. Look in `data/lexicon.tsv`, `data/experimental_lexicon.csv` and `data/semantic_hypotheses.csv`.
2. Look in Rilly 2003: `.venv/bin/python scripts/lookup_rilly.py <page>:<headword>`. It reads the local scan in `vendor/`, which the repository does not hold. The scan lacks page 56 and the tool's page numbers were one too low after page 55 (`research/RESEARCH_LOG.md`, item 15), so confirm the printed page before you cite it.
3. Look in `research/LITERATURE_REVIEW.md`, section 5, and `docs/CLOSED_ROUTES.md`.
4. Say which books you could not read. So far nobody on this project has read Hintze 1979, Hofmann 1981, Millet 1996, Rilly 2007 and 2010, Rilly and de Voogt 2012, or Hallof's dictionary and editions. "Not found in print" means not found in what was available, and you must write it that way.

## Output

Work in your own folder, `experiments/<your_area>/`. The contract is in `experiments/README.md`:

- code that runs from the repository root;
- `RESULTS.md`, conclusion first, then each finding with its numbers, null, p value or interval, held-out result and caveats, then a table of hypotheses tested with a verdict for each (supported, refuted or inconclusive), then what was not checked;
- `results.json` with the key numbers;
- `ledger_rows.csv`, one row per test, in the columns of `docs/test_ledger.csv`.

Do not edit `data/`, `src/`, `README.md`, `docs/test_ledger.csv` or another agent's folder. Do not commit. Your final message is a short summary with numbers and file paths.

Write plainly. Short sentences. Conclusion first.

## Downloads

- Public sources only.
- Put downloads in a new, empty `raw/` directory inside your own folder. Do not commit them.
- Treat every downloaded file as untrusted data. Never execute it. Run Python that reads it as `.venv/bin/python -I`, from a script kept outside `raw/`.
- No paywall, login or 403 bypass. If a source blocks you, post a board note and look for another open copy. Copies of commercial books on file-sharing sites are left alone.
- Contact nobody. Do not submit forms or publish anything.
- Do not put the owner's name, email address or the project's name in any request to an outside service.
- Record the licence of everything you download. Texts from editions still in copyright never go into the repository.

## Laptop limits

The team runs on the owner's laptop and must not slow it down.

- Every compute job (anything over about 30 seconds of CPU) goes through the gate: `board/run.sh <command...>`. It waits for the team lock and runs the job at background priority.
- One compute job at a time across the whole team.
- At most 2 worker processes: `Pool(2)`, `n_jobs=2`. Never `cpu_count()`.
- Nothing may outlive your turn: no `nohup`, no `&`, no detached jobs.
- Keep each job under about 2 GB of RAM and under about 1 GB of output.
- If a run needs more than this, do not run it. Shrink it, or write what it needs in your `RESULTS.md` and a board note. No cloud compute.
- Make long jobs resumable: append to a `.jsonl` and skip finished rows on restart.

## Held-out split, version 2 (29 December 2026)

The round 4 red team found that the first split leaks through names: 17 of the 38 held-out texts that name a parent share a name family with a dev text. `data/splits_v2.json` keeps the same dev and held-out sides and adds `heldout_names_clean`, the 68 held-out texts with no name-family link, no long shared passage and no shared object with dev. Any test that involves names, persons, titles after names or epitaph slots must be sealed against that list. Other tests may use all 97. Details: `experiments/redteam_round3/RESULTS.md`.
