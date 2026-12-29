# Contributing to Open Meroitic

**The goal: establish 25 new Meroitic word meanings by the end of 2027.** The score is 0 of 25. One reading is pending at class D (C13 in `data/evidence_registry.csv`). C14 was lowered to class E by the round 4 red team.

A meaning counts only if all four hold:

1. It was predicted in a sealed file: its sha256 is in `prereg/HASHES.txt`, committed before the test.
2. It holds on texts it was not fitted to, against a stated null.
3. It survives an independent red team.
4. A named specialist accepts it.

You do not need to agree with any theory of the language to help. You need to follow the same rules of evidence as everyone else. A result that breaks one of ours is a contribution.

The scripts and drafts in this repository were written by Claude, an AI model. No specialist has checked them. Corrections are welcome.

## Pick a way in

| You are | The most useful thing you can do | Start here |
|---|---|---|
| A programmer or statistician | Re-run a finding from its description, give an old test a fairer null, or try to break the frozen split | Board tasks 12 and 17; any row of [docs/test_ledger.csv](docs/test_ledger.csv) |
| A Meroiticist, Egyptologist or Nubian-language linguist | Tell us whether a reading is already in print; judge the pending reading in REM 1333; check a sample of our readings against an edition | [docs/EXPERT_GATES.md](docs/EXPERT_GATES.md); the [error form](https://github.com/osmanwa/open-meroitic/issues/new?template=report-error.yml) |
| A museum or archive | Share photographs or readings. First on the list: a raking-light photograph of REM 1333, and photographs of texts that have only a machine reading here | [Offer data](https://github.com/osmanwa/open-meroitic/issues/new?template=offer-data.yml) |
| Someone with a proposed reading | Submit it. It is sealed and tested the same way as every other reading | [Submit a reading](https://github.com/osmanwa/open-meroitic/issues/new?template=submit-reading.yml) |
| Anyone careful | Compare an entry in `translations/` with its printed edition and report what differs; check a page citation in `data/lexicon.tsv` | The [error form](https://github.com/osmanwa/open-meroitic/issues/new?template=report-error.yml) |

The open tasks are on the board: `python3 -I board/board.py list`. Each says what it needs and when it counts as done. [board/README.md](board/README.md) explains the milestones.

Before you start, read [docs/CLOSED_ROUTES.md](docs/CLOSED_ROUTES.md). It lists what was tried and failed, with the numbers, so that nobody has to try it again.

## Claim a task

1. Open an issue titled with the task number and title, for example "Task 10: search open sources for tdmlo".
2. The maintainer marks it taken. The first claim wins. A claim that goes quiet for three weeks is released.
3. If the task tests anything, seal your pre-registration before you look at outcomes (below).
4. Open a pull request. The template asks for the hash and your control.

To propose a test that is not on the board, use the [test proposal form](https://github.com/osmanwa/open-meroitic/issues/new?template=propose-test.yml).

## The rules of evidence

Everyone follows these, agents and people. The full version is [docs/AGENT_BRIEF.md](docs/AGENT_BRIEF.md).

1. **Only the 393 reliable texts are evidence.** They are the printed editions and the readings checked by a person. The 366 machine-only readings have about a quarter of their signs wrong and are never evidence on their own.
2. **Build on one part, test on the other.** Develop on the `dev` side of `data/splits_v2.json`. Test once on `heldout_names_clean`. Never tune on held-out texts. The first split, `data/splits.json`, leaks through personal names and is kept only so that rounds 3 and 4 can be re-run. Every reliable text was already looked at in rounds 1 to 3, so a pass on this split is an internal check. A meaning counts toward the 25 only when it also holds on texts that were not in the corpus when the prediction was sealed.
3. **Every claim needs a null.** Compare with a simple baseline and with shuffled data. Name the one main test in advance, list every other test in the same family, and correct for all of them (Holm). Give the effect size with an interval, and the power: a test that could not have found the effect is reported as underpowered, not as evidence against it.
4. **Recover a known answer first.** Hide established words in turn and show that your method gets them back. If it cannot, its output for unknown words means nothing.
5. **Seal it before you look.**
6. **Check that it is new.** Look in Rilly 2003 and the lexicon before you call anything a discovery, and say which books you could not read.
7. **Say what would prove you wrong.** Give the uncertainty and the counter-evidence. Lead with the conclusion, in plain words.

### The evidence classes

Every claim in the registry has a class. They are defined in `research/METHODOLOGY.md`:

> A established scholarship. B a strong scholarly proposal, or a measurement that agrees with one. C new, with several independent lines of evidence. D plausible but weak. E speculative. U unknown. X rejected.

A claim may rest on data or on claims of class A, B or C, never on class D or E. Nothing in this project has reached class C.

## Seal a pre-registration

1. Write `prereg/YYYY-MM-DD_<area>.md`. Include:
   - the hypothesis;
   - the exact test and the data it runs on;
   - the null;
   - the pass mark;
   - the known-answer control;
   - what you will report if it fails.
2. Hash it, and any script or table it fixes:
   ```
   shasum -a 256 prereg/YYYY-MM-DD_<area>.md
   ```
3. Add the line at the end of `prereg/HASHES.txt`:
   ```
   <sha256>  <path>  <UTC time>
   ```
   Commit it on its own, before the commit with your results. The commit time is the public record that it came first.
4. Do not edit a sealed file. If the plan has to change, write a new file, seal it, and say in your results why it changed.

`scripts/check_prereg_hashes.py` checks every seal on every pull request. More detail: [prereg/README.md](prereg/README.md).

## Lay out your work

Put your work in a new folder, `experiments/<your_area>/`. Do not edit `data/`, `src/` or another contributor's folder; open an issue instead. Your folder needs:

- **Code** that runs from the repository root: `.venv/bin/python -I experiments/<your_area>/x.py`.
- **`RESULTS.md`**, conclusion first. Give each finding with its numbers and null, its p value or interval, its held-out result and its caveats. End with a table of the hypotheses tested and the verdict on each: supported, refuted or inconclusive.
- **`results.json`** with the key numbers, in a form a script can read.
- **`ledger_rows.csv`**, one row per test you ran, in the columns of `docs/test_ledger.csv`. The maintainer merges the rows.

The full contract is in [experiments/README.md](experiments/README.md).

## How review works

Every pull request gets a reply. We read your code before running it, check your seal, rerun the numbers, check the method against the rules above, and then merge, ask for numbered changes, or explain why not. The steps are in [docs/REVIEWING.md](docs/REVIEWING.md).

## Attack a result

A broken result is credited like any other contribution. To red-team a finding:

1. Pick one finding and say what you will attack: a confound, a leak between the two sides of the split, a weak null, or a reading already in print.
2. Open a [test proposal](https://github.com/osmanwa/open-meroitic/issues/new?template=propose-test.yml) with your pass and fail marks.
3. Seal it, run it, and report it whichever way it goes.

Nobody red-teams their own result.

## Report an error

Use the [error form](https://github.com/osmanwa/open-meroitic/issues/new?template=report-error.yml) for a misread sign, a wrong meaning or citation, a wrong findspot, a wrong number, or a broken link. Point to the edition, page or photograph if you can.

## Data and pictures

- Do not add scans, page images or texts from editions still in copyright. See [LICENSING.md](LICENSING.md).
- If you offer data, its terms of use are agreed with you before anything is published.
- No personal data and no paths from your own machine.

## Contact

GitHub issues for anything that can be public. For unpublished photographs or readings, or if you would rather not post, write to contact@openmeroitic.org.

## Credit

Every merged contribution is credited in the results file it changes. Meanings are credited to the scholars who proposed them, in the lexicon's citation column.

Project structure modelled on Open Indus (MIT).

## Conduct

Argue with results, never with people. The [code of conduct](CODE_OF_CONDUCT.md) applies to every issue and pull request.
