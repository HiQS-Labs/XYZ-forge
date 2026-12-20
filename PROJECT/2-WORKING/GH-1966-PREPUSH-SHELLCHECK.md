---
title: Shebangs for the GH-1910 race probes, and pre-push shellcheck of pushed .sh files
status: Implemented and verified — awaiting final QA
created: 2026-12-19
updated: 2026-12-19
owner: Noel Saw
gh_issue: 1966
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1966
doc_type: bugfix
branch: fix/XYZ-forge-gh1966-race-probe-shebangs-2026-12-19
goal: Make `ci-local.sh --fast` green again and catch a shellcheck-failing .sh file when it is pushed, not at qualification.
non_goals:
  - Changing `utils/ci-route.sh` routing of `TESTS-RESULTS/*`
  - Excluding `TESTS-RESULTS/` from any scan, or a global `shell=bash`
  - A new `test/` suite, `validate.sh` TESTS entry or new assertions for the new behaviour (GH-831)
  - Touching PR #1960 or PR #1968
---

# GH-1966 — race-probe shebangs and pre-push shellcheck

## Status

| What was just completed | What's next |
|---|---|
| Part A approved and verified. Part B delta plan QA Approved round 1 (`relay-system/2026-12-19/gh1966-plan-qa-2.md`), implemented (`9a7f66671`), hook suites green and real-push probe A-E as planned (`TESTS-RESULTS/2026-12-19+GH-1966/`). | Final Codex QA on the committed diff, then `ci-local.sh --fast` and the full-gate push from a disposable clone; ready PR. |

## Problem (observed)

`bash ci-local.sh --fast` runs `shellcheck_tracked` (`ci-local.sh:199-201`). On base `94e0e8b38` it exits 1 on two
SC2148 findings: `TESTS-RESULTS/2026-12-12+GH-1910/race-probe.sh` and `race-probe-2.sh` (no shebang; line 1 is
`set -eu`). Hosted CI never sees them: `utils/ci-route.sh:65` routes `TESTS-RESULTS/*` as docs and
`.github/workflows/ci.yml:317-318` skips its shellcheck step on that route. The pre-push docs route runs only the PDDA
gate (`githooks/pre-push:428-437`). So a broken script committed under `TESTS-RESULTS/` is found only when someone runs
the qualifying `ci-local.sh`, on an unrelated branch.

Recurrence since the GH-1455 fix (2026-11-13), from `git log --diff-filter=A`: shebang-less
`TESTS-RESULTS/2026-12-03+GH-1790/controls/issued-probe.sh` (`c9413c580`, fixed by #1862), and the two GH-1910 probes
(`5a62371cd`, `95303f48c`, 2026-12-12); also the non-shebang SC1073 in `TESTS-RESULTS/2026-12-05+GH-1840/walk/walk_a3_a7.sh`
(`a3be3b2ea`, fixed by #1862). Every one surfaced only at a later qualifying run.

## Operator decision (GH-831)

AGENTS.md *No new tests* (GH-831) bars new gate machinery without an operator decision.
`PARKED/2026-11-13-pre-push-shellcheck.md` recorded that decision as **paused** and named its trigger: "A third
shebang-less script lands after the GH-1455 fix". The trigger is met. On 2026-12-19 the operator wrote: "I approve
re-enabling the pre-push shellcheck of changed `.sh` files, per `PARKED/2026-11-13-pre-push-shellcheck.md`." That is the
GH-831 operator decision for Part B. It authorizes the hook step only; no new suite.

## Preflight bet

- **Outcome sought:** a `.sh` file that fails `shellcheck -S error` is refused at the push that adds or modifies it,
  on every route, including the docs route `TESTS-RESULTS/` takes.
- **Smallest viable bet:** Part A, two shebangs. Part B, the PARKED note's "cheapest form": one function in
  `githooks/pre-push` that lints the pushed `.sh` files, reusing the ranges the hook already resolves. Not built: a
  repo-wide scan on every push, a `ci-route.sh` change, a new suite.
- **Alternatives rejected:** (a) route `TESTS-RESULTS/*.sh` as code in `ci-route.sh`: every evidence commit would pay
  the full gate, and hosted CI still would not run on the docs-only commits that matter. (b) Scan all 708 tracked
  scripts on every push: about 47 s serial (measured below) on every push, the reflex-bypass cost the hook header warns
  about. (c) Keep relying on `ci-local.sh`: four incidents in five weeks show it finds them late.
- **Rollback / containment:** `git revert` of the hook commit restores the old hook. A wrong refusal is recoverable with
  the hook's announced bypasses. The lint runs after the delete-only exit and after `XYZ_SKIP_PREPUSH`.

## Part A — shebangs (done, approved)

Insert `#!/usr/bin/env bash` as line 1 of both probes; nothing else changes. Resulting blobs are byte-identical to the
same hunk in open PR #1960 (`c9571054c`, `2bcd9aa85`), so the two PRs do not conflict on these paths.
Evidence: `TESTS-RESULTS/2026-12-19+GH-1966/README.md`.

## Part B — pre-push shellcheck of pushed .sh files

**Where.** A new function `check_pushed_scripts` in `githooks/pre-push`, called once after routing is computed
(after line 477) and before the route dispatch (`if [ "$_route" = "docs" ]` becomes `elif`). A failure sets
`_gate_name` to the shellcheck step and `_rc=1`, so the existing refusal block (`githooks/pre-push:556-568`) prints
"push REFUSED" with the `--no-verify` hint. A refused push spends no time on `validate.sh` or PDDA.

**Which files.** Added or modified `*.sh` files, by
`git diff --no-renames --name-only --diff-filter=AM <base> <local> -- '*.sh'` per pushed ref:

- When `resolve_base_pairs` succeeded, the bases are `_base_pairs`, the same ranges `classify_push` and the tier-2
  paths file use (after GH-1537 replaces them with the branch's own-diff pairs, those). `--no-renames` matches
  `classify_push`, so a renamed script appears as added and is linted.
- When it did not (URL push, several push URLs, unverifiable or stale base, force push): per pushed ref, the remote
  SHA when this clone has that commit, otherwise the empty tree, which lints every `.sh` in the pushed commit. The full
  gate runs on that path anyway. A pushed SHA that is not a readable commit (never true for a real `git push`; the
  gh544 fixtures feed synthetic ones) is skipped with a note.
- A `git diff` that fails for a readable pair refuses the push (the same rule as the tier-2 paths file at line 502).

**How.** `git show <local>:<path> | shellcheck -S error -` per file, under the hook's existing `pipefail`, so the
pushed bytes are checked rather than the working tree. Findings are printed under the file's path. Same severity as
`ci-local.sh`. No `TESTS-RESULTS/` exclusion, no `shell=bash`. Measured on this repo: the stdin form gives the same
verdicts as the file form over all 708 tracked scripts (2 failures at `94e0e8b38`, the two probes; 0 at `7c04c6454`),
47 s serial for the whole corpus. A typical push lints a handful of files.

**No `.sh` in the push.** The function returns before looking for the binary: no output, no cost.

**`shellcheck` not installed (the open choice).** Print a loud warning naming the number of unlinted files and the
`brew install shellcheck` hint, then continue the push. Why: `ci-local.sh` (whose prerequisite check already requires
shellcheck, `ci-local.sh:172-187`) and hosted CI on code routes still scan, and blocking every push on a device without
the binary would teach `--no-verify`, which skips the whole gate (hook header lines 9-14). The warning says that
`TESTS-RESULTS/` scripts are only caught by `ci-local.sh` in that case.

**Existing suites kept truthful (no new assertions).**

- `test/gh544-pre-push-gate.sh` drives the real hook in throwaway repos. Twelve fixtures write a shebang-less
  `utils/hq/hq.sh` containing `x` and push it through the tier-2 and fallback routes. With Part B those pushes would be
  refused for SC2148 before the route under test runs. Edit only those creation lines to write
  `#!/usr/bin/env bash` then `x`, so each case still tests its route. No assertion changes.
- `test/gh365-shellcheck-parallel.sh` S1 pins the shellcheck scan sites as "exactly the two canonical scan sites
  (ci-local.sh + hosted workflow)" and its header says `ci-local.sh` is the one local scan site. Add
  `githooks/pre-push` to the S1 file list and wording (three sites), and update the matching `ci-local.sh:191-193`
  comment. The census exists so "a new scan site must be an explicit decision"; this is that decision.

**Parked note.** Per `PARKED/README.md` (promote, then mark the item `Promoted: <link>`), keep
`PARKED/2026-11-13-pre-push-shellcheck.md` as the record and add a dated "Reversed 2026-12-19" section at the top: the
decision, why (the GH-1910 probes and #1966 surfaced only at qualification, the note's own trigger), and
`Promoted: #1966`.

## Acceptance (manual checks, GH-831)

Recorded under `TESTS-RESULTS/2026-12-19+GH-1966/` with `provenance.jsonl`. Part B runs in a throwaway full clone of the
task branch that pushes to a local bare repository added as a second remote (`origin` stays canonical, so the hook's
accounting admission still matches):

1. **Refused:** push a commit adding a shebang-less `TESTS-RESULTS/.../probe.sh` → hook exits 1, prints SC2148 for that
   path and "push REFUSED"; the bare remote does not receive the branch.
2. **Allowed after the fix:** add the shebang, push again → the shellcheck step reports the file clean, the push
   proceeds to its usual route, exit 0.
3. **Unaffected:** push a commit with no `.sh` change → no shellcheck output; same route and result as before.
4. **No binary (adjacent path):** item 1's commit with `shellcheck` removed from `PATH` → the warning, then the usual
   route; exit 0.
5. **Red control on the old hook:** item 1's push through the base hook (`94e0e8b38:githooks/pre-push`) → accepted.
   This shows the checks above detect the change and not something else.
6. Existing suites in a disposable full clone: `test/gh544-pre-push-gate.sh`, `test/gh365-shellcheck-parallel.sh`,
   `test/gh35-test-tiers.sh`, all green. gh544 before the fixture edit (with the new hook) is expected red on the
   tier-2 cases; record that once as the reason for the edit.
7. Final qualification: `ci-local.sh --fast` on the approved commit, then the push from a disposable qualification
   clone whose installed hook runs the full `validate.sh` (the hook change routes to the full gate).

## Rating (PRS, `roadmap pickup`)

**pri 40 / sev 25 / appeal 50 / effort 75.** Severity: no runtime or data effect, but the local qualifying gate goes red
on unrelated branches and hides other steps. Priority: four same-class incidents since 2026-11-13, each found only at a
later qualifying run, and the operator approved the fix. Appeal neutral (no operator value). Effort: one hook function,
mechanical fixture edits, manual probes.

## Rollback

Revert the Part B commit (hook, suite edits, note); Part A is independent.
