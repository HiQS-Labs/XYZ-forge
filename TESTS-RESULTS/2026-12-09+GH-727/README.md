# GH-727 manual checks — 2026-12-09

These are manual checks; no test or `validate.sh` entry was added (GH-831).

- **Fix:** `3a1292368`
- **Base:** `76d07bbd1` (`development`)
- **Where:** disposable full clone `XYZ-forge-gh727-retire-leaderboard-md-2026-12-09-verify` with the
  canonical origin. `LEADERBOARD_OUTPUT`, `LEADERBOARD_DB` and `CHANGELOG_WRITES` were unset; projections
  were at their default.

## Checks 1, 2 and 6: the renderer (fix vs base, same state: no root `LEADERBOARD.md`)

| Check | Fix | Base (red control) |
|---|---|---|
| 1. `git ls-files LEADERBOARD.md` | empty | `LEADERBOARD.md` |
| 2a. bare `bash utils/leaderboard.sh > out.md` | exit 0, 123967 bytes of Markdown on stdout, empty stderr, root file **not created** | exit 0, stdout is only `leaderboard: wrote …/LEADERBOARD.md` (124 bytes), root file **created** |
| 2b. full `cmp out.md explicit.md` against `LEADERBOARD_OUTPUT=<tmp>` render | **equal** (123967 bytes each) | differ |
| 2c. `--check`, no root view, no override | exit **2**, `leaderboard: nothing to check — LEADERBOARD.md is not adopted here; set LEADERBOARD_OUTPUT to name a file`, root absent | exit 1, `… is stale`, root absent |
| 6. stale sentinel at root, then bare run | exit 0, `leaderboard: wrote <clone>/LEADERBOARD.md`, sentinel replaced, equals the explicit render | same (unchanged behaviour) |

## Check 3: a ledger write (main path)

On the fix head, `releases_app.py roadmap pickup --issue-num 999997 … --rated 10/10/50/50` exited 0.
`git status --porcelain --untracked-files=all` showed only ` M releases.db` and ` M releases.sql`.
`LEADERBOARD.md` was absent afterward. As the plan notes, this already held on base after #827; it
witnesses the candidate.

## Check 4: real local reconcile (adjacent path)

Per run: HEAD checked equal to the pinned SHA, then
`python3 utils/py/wave_reconcile.py --pr 1885 --skip-branch-check --skip-pull > $LOG 2>&1`
(`$LOG` outside the checkout), then HEAD re-checked. PR #1885 is merged into `development`.

| Run | Exit | HEAD unchanged | `grep -Fxc` skip line | `grep -Fxc 'wave-reconcile:   -> leaderboard.sh'` | Root file after |
|---|---|---|---|---|---|
| Fix `3a1292368` | 0 | yes | **1** | 0 | **absent** |
| Base `76d07bbd1` | 0 | yes | 0 | **1** | nonempty, modified (` M LEADERBOARD.md`) |

The skip line is exactly
`wave-reconcile:   (skipping leaderboard.sh — LEADERBOARD.md is not adopted here)`. The base run is the
churn this change removes: one reconcile rewrote the committed file. Both runs ran from a clean tree.
`git clean` was not used between runs (a local safety hook refused it); the fix run left only a modified
tracked `MARATHON-PLAN-2026-12-09.md`, restored with `git checkout --` before the base run, and
`git status --porcelain --untracked-files=all` was empty before each run.

## Check 5: an in-flight branch that edited `LEADERBOARD.md` merges the fix

On a detached HEAD off base: append a line to `LEADERBOARD.md` and add a scratch ledger row (GH-999996),
commit (`fdbb039e6`), then `git merge 3a1292368` (`MERGE_HEAD` set).

- Before resolution: `LEADERBOARD.md` unmerged as `UD` (stages 1 and 2 only), plus `UU releases.db`
  and `UU releases.sql`.
- `releases.sql` taken from the fix side and staged, then `bash utils/releases-merge-resolve.sh`:
  exit 0, logged `honoured the DELETION of LEADERBOARD.md (un-adopted on one side) — not regenerating it`.
- After: `git ls-files -u` empty; `LEADERBOARD.md` absent from the index and disk. The scratch row was
  replayed through `roadmap pickup`, the merge committed (`056369431`, unreferenced), and
  `LEADERBOARD.md` was absent from the merge tree. `releases_app.py check`: clean (0 failures).

## Check 7: existing suites (fix head, verify clone)

| Suite | Result |
|---|---|
| `test/gh103-timeline-exporter.sh` | 45 passed, 0 failed |
| `test/gh57-live-merge-resolve.sh` | 62 pass, 0 fail |
| `test/gh202-wave-reconcile-issue-state.sh` | 52 pass, 0 fail |
| `test/gh267-express-skill.sh` | pass=130 fail=0 |
| `test/gh424-roadmap-status-marker.sh` | OK |
| `test/gh568-releases-md-retired.sh` | ALL PASSED |
