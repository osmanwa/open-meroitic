# Sealed pre-registrations

A prediction counts only if it was written down and sealed before the test was run. This folder holds the sealed files. `HASHES.txt` holds one SHA-256 line per sealed file.

## Seal a file

1. Write `prereg/YYYY-MM-DD_<area>.md`. It must state:
   - the hypothesis;
   - the exact test, and which side of `data/splits.json` or which new texts it runs on;
   - the null;
   - the pass mark;
   - the known-answer control: which established words are hidden, and what counts as recovering them;
   - how many tests the file fixes;
   - what will be reported if it fails.
2. Hash it:
   ```
   shasum -a 256 prereg/YYYY-MM-DD_<area>.md
   ```
3. Add one line at the end of `prereg/HASHES.txt`:
   ```
   <sha256>  <path>  <UTC time>
   ```
   Append only, for example with `>>`. Never edit or remove a line.
4. Commit the file and its line on their own, before any commit that holds results. The commit time is the public record that the prediction came first.
5. Do not edit a sealed file. If the plan has to change, write a new file, seal it, and say in the results why it changed. A script or table that the plan fixes can be sealed the same way.

## The check

```
python scripts/check_prereg_hashes.py                  # every sealed file still matches its hash
python scripts/check_prereg_hashes.py --base origin/main   # and HASHES.txt has only grown since that revision
```

The check runs on every pull request. A sealed file that no longer matches its line fails it. So does a line that was changed or removed.

## What is sealed so far

| File | Sealed | Notes |
|---|---|---|
| `2026_round3.md` | commit `f8ce09a`, 23 December 2026 | Five predictions about names and blessing verbs, and the accounts test. Results: `research/ROUND3_RESULTS.md` |

**The round 3 file was sealed by commit, before hashing existed.** It was committed as `research/PREREGISTRATION_ROUND3.md` in `f8ce09a` ("Fix predictions before reading new texts"). The test code followed in `e43506f` and the results in `027d829`. The file was moved here unchanged when this folder was made, and its hash was added to `HASHES.txt` at that point. The time on its line is the time of commit `f8ce09a`. Anyone can confirm the file is unchanged:

```
git show f8ce09a:research/PREREGISTRATION_ROUND3.md | shasum -a 256
```

The test code for round 3 was not sealed by hash. The results commit changed `src/validation/round3.py` to add a second run with a repaired duplicate rule. That run is reported as after the fact, and the registered rule is still the default in the code.
