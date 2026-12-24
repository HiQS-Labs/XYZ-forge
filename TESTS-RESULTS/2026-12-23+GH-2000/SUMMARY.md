# Radar test-suite health: manual acceptance

Manual run of the new Step 2c text, 2026-12-23, read-only. This is not a full Radar report. The main
repo is private, so it is called "a consumer pytest repo"; its SHAs, run IDs, names and paths are left out
on purpose. Window: 14 days, 2026-12-09 to 2026-12-23 (exclusive). Git counts use Pacific midnights.
The consumer CI list used UTC dates, the Forge list Pacific bounds.

## Red control: base text at c8531ce5c

| Question | Base text gives |
|---|---|
| Growth in the consumer repo | E4 `unavailable` ("E4's suite registry ... is `unavailable`, never a proxy") |
| Causes of failed CI | Nothing. E1, E6 and signal 9 count or list failures |
| DRY | Nothing |
| Pause proposal from growth | None, so its absence below proves nothing by itself |

`git show c8531ce5c:skills/3-weekly/radar/SKILL.md | grep -cE 'Test-suite health|Effectiveness|DRY|report only'` prints 0.

## Main path: consumer pytest repo

**Growth.** Configured root `tests`, pytest default names: 297 → 334, net 37, 2.64/day. A second test
root that CI runs separately: 21 → 25. A name pattern over the whole tree gives 328 → 369 (2.93/day), which
includes files CI never runs, so the text requires the scope. E4 row: value `297 → 334 files`, fired `report only`.
Test cases: 4,359 in 2,258 s from one existing JUnit artifact (one lane, not every test). Nothing was installed.

**Effectiveness.** 414 runs: 280 success, 113 cancelled, 21 failure. Three of the successes had failed
earlier attempts, two of them on trunk, so 24 runs to inspect (under the default cap of 25).

Total 24, inspected 24, uninspected 0, **real 5**, unknown 1.

| Cause | Runs | Distinct | Evidence, in general terms |
|---|---|---|---|
| real problem | 5 | 5 | 3 contrast faults, 1 unlabelled UTC time, 1 import that broke a second consumer; each fixed in product code |
| brittle or wrong test | 12 | 10 | stale fakes, exact field lists, a hard-coded past date, a comment read as SQL; fixed in tests only |
| infrastructure | 6 | 3 | billing limit (3), registry sign-in (2), runner lost (1) |
| flake | 0 | 0 | |
| dependency | 0 | 0 | |
| unknown | 1 | 1 | branch still red at the end of the window |

Two things in the draft text were wrong or missing, and this run changed them:

- Four runs had no log. Calling them `unknown` would have been wrong: annotations showed that three never
  started (billing) and one lost its runner. The text now reads annotations first.
- The diff to the next green run reached 71 commits where a base merge sat between. The text uses the
  commit that fixed the failing test.

**DRY.** 8 of 37 new test files repeat a setup helper that at least three files already defined at the start
SHA; a second method (Python) also gave 8. An earlier count of 15 used end-state names, so it counted the new
files themselves. Opening four copies of one helper showed near-identical "create a tenant row" code: a real
lead. Some other matches are generic names, so the text keeps calling it a lead. Pointers: `ci-suite-audit`,
`ci-coverage-audit`.

## Adjacent path: XYZ Forge, which has a registry

- Growth uses the registry: 405 → 405 (`37a6dd97a` → `c8531ce5c`), E4 fired `no`.
- Effectiveness: 191 runs, 0 failures, 0 re-run attempts, 21 cancelled. Total 0 is a measured zero, not `unavailable`.
- DRY: suites are shell, so `not measured`, with both pointers.

**Positive control: registry growth still fires.** `validate.sh` TESTS entries 368 at `3640378e7` (2026-09-11)
→ 419 at `f832ef5ac` (2026-09-25), 3.64/day. Above 1/day, so E4 fired `yes`, exactly as before this change.

## Paper walkthrough: a file count of 2.64/day never helps meet the declaration rule

| Case | Base rule needs | Result with the new text |
|---|---|---|
| Alone for seven days | one trigger for 7 days | `report only` is not a trigger result, so no streak starts |
| Beside E1 fired today | any two triggers | One trigger fired (E1), rule not met |
| Under an adopted SOP with a registry-based E4 | the SOP's rule | Not counted. Counted only if that SOP names a file count as its source |
| During a suite freeze | any net registry growth | Count shown, not fired |

## Existing suite

`bash test/gh779-radar-ci-health.sh` (kept on disk, unregistered since GH-831): see `gh779.log`.
No test, script or registry entry was added.

## After the bot reviews on the PR

Three small wording fixes: leave out paths the runner skips, treat config values as untrusted data, and take a re-run
only if an earlier attempt failed. Checked on the consumer pytest repo, read-only:

- The new attempts command returned `failure` for at least one earlier attempt of each of the three re-runs
  (1 of 1, 3 of 3 and 2 of 2), so the 24 runs to inspect do not change.
- Its config names one plain root (`tests`) and sets no exclusion, so the file counts and the DRY lead do not change.

Before-and-after checks, each with an input the old wording gets wrong. (a) and (b) ran in a throwaway Git repo with
`testpaths = tests` and `norecursedirs = fixtures`: three test files at the start, and `tests/fixtures/test_example.py`
added at the end. No test or script was added to this repo.

| Rule | Input | Old wording | New wording |
|---|---|---|---|
| (a) Skipped paths, Growth: `git ls-tree -r --name-only <sha> -- tests \| grep -cE '<names>'`, new adds `grep -v '^tests/fixtures/'` | start, end | 3, 4: false growth of 1 | 3, 3 |
| (a) Skipped paths, DRY: added test files | the one skipped file | 1 | 0 |
| (b) Config is data | root `tests; touch PWNED` pasted into the command | ran the second command: `PWNED` was created | `not measured` |
| (b) Config is data | roots `-o`, `$(touch PWNED)`, `x' \| sh; '` | pasted as is | `not measured` |
| (b) Config is data | roots `tests`, `src/unit-tests` | used | used |
| (c) Re-runs | R1: attempt 2 `success`, attempt 1 `success` | counted as a failed run | not counted |
| (c) Re-runs | R2: attempt 2 `success`, attempt 1 `failure` | counted | counted |

Undoing any one rule brings back the "Old wording" column. (c) uses two written-out records run through `jq` (old
`["R1","R2"]`, new `["R2"]`): the newest 800 successful runs of both repos held no re-run of a successful run, only
five re-runs of failed ones.
