# Manual checks for the GH-1700 evidence

Run in the task clone on 2026-11-28, with the shell sandbox off because `gh` and git history are read. No new suite (GH-831). Every row is also a line in `provenance.jsonl`.

| # | Path | Command | Observed | Verdict |
|---|---|---|---|---|
| M1 | Main path | `python3 TESTS-RESULTS/2026-11-28+GH-1700/step3a.py`, from the clone root | Rule A flags #1366, #1409, #1414, #1518. Rule B flags #1353, #1356, #1360, #1366, #1376. Four red controls pass (`step3a.md`) | pass |
| M2 | Adjacent path | the same script from another working folder, with `--out` pointing elsewhere | its `step3a.json` equals the one from M1 | pass |
| M3 | Replay against the first pass | flags compared with the scratch run made before the lane | equal, issue by issue | pass |
| M4 | Scorer red control | `score3b.py --receipt <copy of the model receipt with #1423 forced to 0.9>` | mutant prints "built issues flagged: [1423] -> FAIL"; the original prints "none -> pass" | pass |
| M5 | Scoring the committed receipt | `python3 TESTS-RESULTS/2026-11-28+GH-1700/score3b.py` | G1 fails in both conditions, G3 fails, gate answers stable, 129 requests and $0.023 (`score3b.md`) | recorded |
| M6 | Privacy scan | patterns for a key, a machine path, two private repository names, a login, and the personal name in one public issue title, over every file in this folder | 0 hits; a planted key string in a copy is caught (`privacy-scan.log`) | pass |
| M7 | Morning table, first slice | the two scripts under `morning-table/`, from the clone | `morning-table/output.txt`, numbers and clock times only | recorded |

## Red controls in the rule script

The rule script carries its own four controls and prints them at the end of `step3a.md`:

- #1414 (nine of nine boxes checked, a merged pull request) is flagged by Rule A.
- #1376 (a merged pull request, none of nine boxes checked) is not flagged by Rule A.
- With the cutoff moved ten days later, Rule B flips the three never-touched issues that were quiet for fewer than ten days at the real cutoff.
- Nothing younger than ten days is flagged at the real cutoff.

## Not exercised

- Step 3b was not re-run from the clone: it spends requests, and its receipts are committed as recorded. The committed script differs from the as-run copy only as `step3b-as-run.diff` shows.
- Step 4 (a fresh labelled sample and the shadow) waits for Run C's handback.
