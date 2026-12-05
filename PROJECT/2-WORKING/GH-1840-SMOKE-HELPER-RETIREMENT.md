---
gh_issue: 1840
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1840
title: "start-task: smoke and other helper clones can never be retired (dirty and unpushed by design)"
status: "Active (2-WORKING)"
created: 2026-12-05
updated: 2026-12-05
owner: start-task
doc_type: bugfix
effort: 1
complexity: 2
risk: 2
phases: 1
goal: "A /start-task smoke run leaves no cell clones behind: each cell whose run leaves output in its checkout is a throwaway fixture whose complete local delta is captured as evidence and which the smoke script itself removes; a cell whose capture fails stays on disk and is reported."
---

# GH-1840 · start-task smoke cells are throwaway fixtures, not helpers

## Status

| What was just completed | What's next |
|---|---|
| Plan QA round 1 FAIL (Codex): fingerprint + "evidence directory exists" does not bind the helper to PR content, the fingerprint pipeline can hide failures, a direct Trash path after a dirty refusal would skip the driver's later checks, and the red control did not exercise the shipped text. Plan redesigned (round 2 below). | Codex plan QA round 2. |

## Rating (2026-12-05, existing `rated` vocabulary)

`pri 40 / sev 35 / appeal 50 / effort 80`. Consequence: disk is consumed and never reclaimed (the #1790 run left six 352 MB clones, about 2.1 GB, on a machine already low on space), and an operator or later session must hand-verify each clone before deleting it. No work is lost; the failure mode is safe but costly. Recurrence: one observed run (#1790, 2026-12-03) in the last 14 days; zero in the 14 before, but multi-cell smokes are new with the GH-1088 smoke rule and Form 2 clone probes, so the trend is unknown rather than flat. Same class as the open umbrella #1359. Appeal neutral (no operator value given).

## Observed problem

1. Step 7 (`skills/1-hourly/start-task/SKILL.md:336`) tells the agent to record smoke clones in the Checkout Manifest, which makes every smoke cell a sibling helper that Step 9 must retire.
2. A smoke cell whose run leaves output in its checkout (the #1790 cells: an edited relay file plus harness commits on a local-only branch) can never pass Step 9. The published-PR driver returns `PRESERVE_DIRTY` (observed on the #1790 `codex-verbatim` cell); `scan_clones.py:1262-1267` returns on a dirty tree before its stash, query, unpushed and linked-worktree checks, so no driver-side exception is small. The fallback for helpers outside the driver's scope (`SKILL.md:495-503`) requires a clean tree and no unpushed commits.
3. The same Step 7 paragraph already has the right rule for a close cousin: synthetic repro commits go in "a throwaway repo that the probe script creates and tears down in its own `EXIT` trap on a canonicalized, non-empty path (`WORKTREE-SAFETY.md` §3), not on a helper clone's tracked branch", with the command, output and verdict committed under `TESTS-RESULTS/` (GH-1729, `SKILL.md:336-340`). Smoke cells that are mutated by the run are the same kind of object and were not covered.
4. On 2026-12-05 the six #1790 cells were checked by hand against PR #1800's `TESTS-RESULTS/2026-12-03+GH-1790/cells/` and deleted; only absolute paths replaced by `<TMPDIR>`/`<WORKSPACE>` differed (issue #1840 body).

## Preflight bet check

- **Outcome sought:** a smoke run stops leaving clones on disk, with each cell's run output preserved in the PR and nothing deleted that was not captured.
- **Smallest viable bet:** extend the existing GH-1729 throwaway-repo rule to smoke cells the run mutates. The cell lives under the task's scratch directory, the smoke script captures its complete local delta into `TESTS-RESULTS/` and checks that capture, and the script removes the cell in its own `EXIT` trap only when the capture succeeded. A failed capture leaves the cell, which the existing Step 9 scratch audit then preserves (it refuses any scratch directory containing a `.git`, `SKILL.md:505-510`).
- **Not built:** no change to `merge_cleanup.py`, `scan_clones.py` or any disposition; no fingerprint; no redacted-evidence matcher; no new helper suffix; no new script, suite, registry entry or fixture (GH-831); no change to `-gate`/`-verify` rules.
- **Alternatives rejected:** (a) round-1 fingerprint + direct Trash after a driver refusal — rejected by plan QA round 1 (no content binding, bypasses the scanner's later checks); (b) a driver `--evidence` mode — needs an exception ahead of the scanner's dirty return (`scan_clones.py:1262`) and threading through `refresh_for_teardown`, a protected shared tool, plus matching redacted evidence; larger than the defect; (c) keep cells as sibling helpers and hand-verify — the current failure.
- **Rollback / containment:** documentation-only change to one skill file; revert the commit. Deletion happens only in a script-owned scratch path after a checked capture; any failure keeps the cell.

## Plan

All edits are in `skills/1-hourly/start-task/SKILL.md`, Step 7 paragraph at `:335-340` (existing subsystem and writer: the GH-1729 throwaway-repo rule; the agent following the skill is the only writer).

1. **Step 7, beside the GH-1729 sentence.** Replace "Record gate, verify and smoke clones in the Checkout Manifest" with: record gate and verify clones, and any smoke clone the run does not modify, in the Checkout Manifest. A smoke cell whose run leaves output in its checkout (edited files, commits on a local-only branch) is a throwaway fixture under the same rule as synthetic repro repos, with these requirements:
   - created by the smoke script under the task's recorded scratch directory (Step 3 manifest already lists scratch directories), on a canonicalized, non-empty path (`WORKTREE-SAFETY.md` §3), never as a sibling helper;
   - before removal the script writes the cell's complete local delta under `TESTS-RESULTS/` (redacting absolute paths as the receipt requires): every local-only commit with its patch (`git -C "$CELL" log --reverse -p --binary <base>..HEAD`, where `<base>` is the recorded commit the cell was cloned at), the uncommitted tracked changes (`git -C "$CELL" diff --binary HEAD`), and the untracked file list with each file's content (`git -C "$CELL" ls-files -o --exclude-standard`), plus `git -C "$CELL" stash list` and the cell's branch and tag list;
   - each capture command's exit status is checked, and a non-empty capture file is required where the run is known to have changed something; any failure, or any stash or extra ref the capture cannot account for, makes the script keep the cell and exit nonzero;
   - only then does the `EXIT` trap remove the cell (`rm -rf` on the validated scratch path, as §3 shows). A kept cell is reported by path with its reason, and Step 9's scratch audit preserves it.
2. **No Step 9 edit is needed** for the normal path: the cell is gone before Step 9, and the existing scratch-directory audit (`SKILL.md:505-510`) already preserves a scratch directory that still contains a checkout. One short clause is added to that audit's preservation reason only if plan QA finds the kept-cell report insufficient.

## Acceptance checks

Each check follows the shipped skill text, baseline versus candidate, on the same fixture: a smoke cell cloned from the task clone at a recorded base, given one local-only commit, one uncommitted tracked edit and one untracked file.

- **A1 (baseline preserves, red control):** following the baseline Step 7/9 text, the cell is a manifest sibling helper; the driver preview `--retire-published-pr <PR> --checkout <cell>` returns `PRESERVE_DIRTY`, and the fallback's clean-tree requirement (`SKILL.md:497`) also refuses it. Result: the cell stays. This is the unfixed behaviour #1840 reports.
- **A2 (candidate removes after capture):** following the candidate Step 7 text, a smoke script built from it creates the cell under scratch, captures the delta, and its `EXIT` trap removes the cell. Observed: the cell path no longer exists, and the capture files under the receipt contain the commit's patch, the tracked edit and the untracked file's content.
- **A3 (candidate keeps on failed capture):** the same script with one capture command made to fail (for example a wrong `<base>`) keeps the cell, exits nonzero and reports the path; the Step 9 scratch audit's `find <dir> -name .git -print -quit` prints the cell, so the audit preserves it.
- **A4 (no regressions):** the existing suites that read this skill run in a disposable full clone: `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh`, `test/gh616-start-task-commensurate-envelope.sh`. Round 1 noted that `gh615` may already fail on base for a wording mismatch (`test/gh615-start-task-reinforce.sh:33,41` vs `SKILL.md:328`); the base result is recorded first, and a pre-existing failure is reported as such, not fixed or hidden in this change. Plus PDDA `utils/pdda/pdda.sh run` and the final gate per the changed-path classifier.

## Test scope

No new tests, suites or registry entries (GH-831). A1–A3 are a manual smoke recorded under `TESTS-RESULTS/2026-12-05+GH-1840/` with `provenance.jsonl`: the fixture script, its output and exit status, the capture files, and `ls` of the cell path after the run. The A1 driver preview runs against this task's PR once it exists, or against #1800's head if run earlier; the cell for A1 is removed by hand after the observation and recorded as fixture teardown.

## Issue mapping

#1840's Acceptance: "A smoke run like #1790's leaves no cell clones after its PR is ready, or names each one it kept with a reason that is not 'dirty by design'" → A2/A3. "A cell clone with a change not present in the PR's evidence is still preserved" → the capture covers the full local delta and A3 keeps the cell on any capture failure. #1840's Ask proposed two mechanisms (manifest-listed `<folder>-<suffix>` helpers; a driver that matches evidence); this plan reaches the Acceptance by a different, smaller route and does neither. Other skills' helpers stay with #1359. Whether the PR writes `Closes #1840` or `Refs #1840` follows the Step 9 rule after final QA.

## Non-goals

- Changing `merge_cleanup.py`, `scan_clones.py` or any driver disposition.
- Cells left by runs before this change (they were cleaned by hand for #1790).
- Other skills' helpers (kickstart, flywheel, conveyor); #1359 tracks those.

## Risks

- A capture that misses something the run wrote to an ignored path. Containment: the rule names the capture set; anything the smoke needs from an ignored path must be copied into the receipt by the smoke script, as today.
- A script author skips the capture check. Containment: plan and final QA read the smoke script; the receipt shows capture files and exit status.

## Checkout Manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1840.

## Lessons Learned

(filled at handoff)
