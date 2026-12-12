# GH-1903 manual checks (2026-12-12)

Driver: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`. Suite: `test/gh436-merge-cleanup.py` (existing; 8 methods added, no new file).

| Check | Command (from `test/`) | Result |
|---|---|---|
| New methods on the new driver | `python3 -m unittest -k slow_path -k changes_requested gh436-merge-cleanup` | `Ran 8 tests ... OK` |
| Whole existing suite | `python3 -m unittest gh436-merge-cleanup` | `Ran 286 tests in 499.891s OK` |
| Doc guards | `python3 -m unittest gh534_phase_c_tests.TestParityGuard gh534_phase_c_tests.TestGh623DriveLoopDocContract` | `Ran 11 tests ... OK` |
| Skill drift | `bash test/gh660-skill-drift.sh` | `7 pass, 0 fail` |
| Lint | `ruff check` on the driver and the suite | no issues |
| Red control | the 8 new methods against the driver at the parent commit | all 8 red: `red-control-old-driver.txt` |
| Smoke, real CLI | `merge_cleanup.py --primary . --prs 7@abc1234 --slow-path-receipt 7@abc1234` | `error: argument --slow-path-receipt: --slow-path-receipt needs N@<full 40-hex head SHA>, got '7@abc1234'` |

Limits, stated plainly:

- Red control: six of the eight old-driver failures are the unknown `--slow-path-receipt` option, so they show
  the flag is new, not that each decision is tested. `test_changes_requested_is_never_merged` fails on the
  decision itself (the old loop merges).
- The plan's single-predicate mutation controls were not run. The operator closed the round as good enough
  on 2026-12-12.
- No live GitHub landing was made with the flag. No repository here carries a `hold: slow-path` PR.

## After the final review (gpt-6.3-astra, changes requested)

Two findings, both fixed: receipt lines split on CR/LF only with paired-or-no backticks on the head line; a
flagged PR's non-OPEN poll snapshot is never prepared. Focused re-run:
`python3 -m unittest -k slow_path -k changes_requested -k hold gh436-merge-cleanup` → `Ran 11 tests ... OK`.
No re-review ran; the landing is under the operator's 2026-12-12 override.
