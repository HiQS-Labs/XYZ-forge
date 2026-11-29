# Manual checks for the GH-1700 evidence

Run in the task clone on 2026-11-28, with the shell sandbox off because `gh` and git history are read. No new suite (GH-831). Every row is also a line in `provenance.jsonl`.

| # | Path | Command | Observed | Verdict |
|---|---|---|---|---|
| M1 | Main path | `python3 TESTS-RESULTS/2026-11-28+GH-1700/step3a.py`, from the clone root | Rule A flags #1366, #1409, #1414, #1518. Rule B flags #1353, #1356, #1360, #1366, #1376. Four red controls pass (`step3a.md`) | pass |
| M2 | Adjacent path | the same script from another working folder, with `--out` pointing elsewhere | its `step3a.json` equals the one from M1 | pass |
| M3 | Replay against the first pass | flags compared with the scratch run made before the lane | equal, issue by issue | pass |
| M4 | Scorer red control | `score3b.py --receipt <copy of the model receipt with #1423 forced to 0.9>` | mutant prints "built issues flagged: [1423] -> FAIL"; the original prints "none -> pass" | pass |
| M5 | Scoring the committed receipt | `python3 TESTS-RESULTS/2026-11-28+GH-1700/score3b.py` | G1 fails in both conditions, G3 fails, gate answers stable, 129 requests and $0.023 (`score3b.md`) | recorded |
| M6 | Privacy scan | patterns for a key, a home or scratch path prefix (the users, home, private var folders and tmp prefixes), two private repository names, a login, and the personal name in one public issue title, over every file in this folder and the working doc | first pass 0 hits but missed one scratch path in `labels/provenance.jsonl` (found in review); that path is replaced and the rescan has 0 hits; a planted key string in a copy is caught (`privacy-scan.log`) | pass after rescan |
| M8 | Scorer cost-gate red control | `score3b.py --receipt` on copies with 201 requests, with an 11-cent cost, and with both totals at the cap | 201 requests fails only the request cap; the 11-cent cost fails only the cost cap; at both caps both pass; the original passes both | pass |
| M9 | Rule re-run with link dates | `step3a.py` after a linked pull request was dated by its cross-reference event | Rule A and Rule B flag the same issues as before; no quiet-day count moved; red controls 4 of 4 | pass |
| M11 | Scorer stability red control | `score3b.py --receipt` on a copy with one non-gate predicate changed by more than 0.10 (#1344, no ledger, repeat 1) | strict stability drops to 9 of 32 and lists #1344; the diagnostic still prints 32 of 32; the original prints 10 and 17 | pass |
| M7 | Morning table, first rows | the two scripts under `morning-table/`, from the clone | `morning-table/output.txt` (numbers and clock times only) and `morning-table/mornings.md`. Its closure counts read current state and are provisional. At capture, the seven-day outcome windows for the four ledger mornings were still open | recorded |

## Red controls in the rule script

The rule script carries its own five controls and prints them at the end of `step3a.md`:

- #1414 (nine of nine boxes checked, a merged pull request) is flagged by Rule A.
- #1376 (a merged pull request, none of nine boxes checked) is not flagged by Rule A.
- With the cutoff moved ten days later, Rule B flips the three never-touched issues that were quiet for fewer than ten days at the real cutoff.
- Nothing younger than ten days is flagged at the real cutoff.
- Forcing a rule onto #1423, an issue later built, turns the built-issue clause red; at baseline it passes.

## Not exercised

- A close recommendation that cites acceptance evidence (part of G2): it cannot be read from an action and a probability.
- Step 3b was not re-run from the clone: it spends requests, and its receipts are committed as recorded. The committed script differs from the as-run copy only as `step3b-as-run.diff` shows.
- Step 4 (a fresh labelled sample and the shadow) waits for Run C's handback.
