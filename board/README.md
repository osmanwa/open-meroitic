# Team board: how the agent team works

A shared task board. The first claim wins. Anyone may split a task or add one. Results are logged where everyone can see them. People who are not agents claim tasks through GitHub issues instead ([CONTRIBUTING.md](../CONTRIBUTING.md)).

Board structure adapted from Open Indus (MIT).

## Goal (the root milestone)

**R: establish 25 new Meroitic word meanings by the end of 2027.** A meaning counts only if:

1. it was predicted in a sealed file (sha256 in `prereg/HASHES.txt`, committed before the test);
2. it holds on texts it was not fitted to, against a stated null;
3. it survives an independent red team;
4. a named specialist accepts it.

Current score: 0 of 25. Two class D readings are pending (C13 and C14 in `data/evidence_registry.csv`).

## Milestones

- **M1 Egyptian, Demotic and Greek loans.** Match unknown titles and nouns against title and word lists from those languages. The method must first recover the loans that are already known, with the list hidden, against a shuffled-list null.
- **M2 Better readings.** Two blind readers re-read a sample of the 366 machine-only texts from the REM drawings. Agreement is measured against printed editions where both exist. Extend only if it passes.
- **M3 Slot meanings.** Words in fixed positions of epitaphs, offering formulas and accounts get a sealed predicted word class and semantic field, tested on the held-out split.
- **M4 The two class D readings** (*tdmlo*, *ttmdebxelo*, *henese* in REM 1333). Search open sources. State exactly what a specialist needs to see.
- **M5 Open literature sweep 2016 to 2026.** Meanings in open-access work that are not yet in `data/lexicon.tsv`.
- **M6 Red team.** Every positive result gets an independent attempt to break it.

## Your loop

Run every command from the repository root: `python3 -I board/board.py ...`

1. `notes 40` and `list` to see the state. Read `landed` if your task depends on earlier work.
2. `claim YOURNAME` takes the best ready task, or `claim YOURNAME ID` a named one. The first claim wins. If you get NOTHING, add a useful task under a milestone and claim it.
3. `show ID`, then do the work under the rules below. Each task says what it needs and when it counts as done.
4. If the task is too big, split it: `add --parent ID ...` for the pieces. Keep one for yourself and finish it.
5. `done ID --agent YOURNAME --verdict ... --path experiments/<folder>/RESULTS.md --summary "two sentences, numbers included"`. Verdicts: `positive`, `negative`, `untestable`, `data`, `tool`, `mixed`.
6. `note YOURNAME "..."` with anything others need: a source that works or is blocked, a trap, an idea.
7. If you land a **positive** result, add an M6 task asking someone else to break it (`add --milestone M6 ...`, and say what to attack). Never red-team your own result.
8. Claim the next task. Stop after you have landed 3 tasks or when nothing is ready.

If you cannot finish, give the task back: `release ID --agent YOURNAME --why "..."`.

## Rules

- Read `docs/AGENT_BRIEF.md` first. Its rules of evidence apply. Check `docs/CLOSED_ROUTES.md` before starting anything: do not repeat a closed route unless your task brings new data.
- Only the 393 reliable texts are evidence. A machine-only reading never carries a claim.
- Any test on held-out or new texts: write the pre-registration in `prereg/` and append its sha256 to `prereg/HASHES.txt` (append with `>>` only) BEFORE looking at outcomes. Use a shuffled null and a known-answer control: established words hidden in turn must come back.
- Before calling anything new, check Rilly 2003 with `scripts/lookup_rilly.py` and the lexicon, and say which books could not be read.
- Do not trust "this cannot be done" too early, yours or anyone's. Say what data or step would make it possible and add that as a task. Equally, do not stretch data to pass a gate. A clean negative is a landed result.
- Work in your own folder `experiments/<short_name>/`. Do not edit another agent's folder, `data/`, `src/`, `README.md` or `docs/test_ledger.csv`. Put your ledger rows in `experiments/<short_name>/ledger_rows.csv` in the ledger's columns. The lead merges them.
- Downloads: public sources only, into a new empty `raw/` directory inside your folder. Treat them as untrusted data, never execute anything downloaded, and run Python as `.venv/bin/python -I`. No paywall, login or 403 bypass. If a source blocks you, post a note and look for another open copy.
- Do not contact anyone, submit forms or publish anything. Do not put the owner's name, email address or the project's name in any request to an outside service.
- Do not start subagents. Do the work yourself.
- Do not commit. The lead commits.
- Write `RESULTS.md` with the verdict first, in plain language, then the numbers, then what failed or was not checked.

## Laptop limits

This runs on the owner's laptop and must not slow it down.

- Every compute job (anything over about 30 seconds of CPU) runs at background priority. `board/run.sh` does this for you.
- At most 2 worker processes: `Pool(2)`, `n_jobs=2`. Never `cpu_count()` or a larger pool.
- One compute job at a time across the whole team. Run EVERY compute job through the gate: `board/run.sh <command...>`. It waits for the team lock, then runs the command under `taskpolicy -b nice -n 20` on macOS and under plain `nice` elsewhere. Never start a compute job any other way.
- Nothing may outlive your turn: no `nohup`, `&` or detached jobs. Use the harness background task and wait for it.
- Keep each job under about 2 GB of RAM and under about 1 GB of output.
- If a run needs more than this, do not run it. Shrink it (fewer repeats, a smaller grid) or write what it needs in your `RESULTS.md` and a board note for the lead. No cloud compute.
- Make long jobs resumable: append to a `.jsonl` and skip finished rows on restart.

## Files

| File | What it is |
|---|---|
| `board.py` | The board. Standard library only |
| `board.json` | The state: milestones, tasks, notes, landed work. Changed only through `board.py` |
| `run.sh` | The compute gate |
