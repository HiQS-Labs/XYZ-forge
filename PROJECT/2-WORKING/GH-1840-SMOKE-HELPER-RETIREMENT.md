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
goal: "A /start-task smoke cell that its run mutates is retired at Step 9 once a re-run of its capture matches the receipt at the live PR head; any cell with content missing from that receipt, a change after capture, or a dependency is kept and named with its reason."
---

# GH-1840 · start-task retires captured smoke cells against the PR head

## Status

| What was just completed | What's next |
|---|---|
| Plan QA round 2 FAIL (Codex): the cell was deleted before its evidence was at the PR head, ignored files were not captured, no full-clone checks ran at disposal, and A1 lacked driver admission. Redesigned: the cell is kept until Step 9 and retired only when a re-run capture matches the receipt at the live PR head, after full-clone checks. Round 1 FAIL (fingerprint without content binding) was withdrawn earlier. | Codex plan QA round 3 (last in cap). |

## Rating (2026-12-05, existing `rated` vocabulary)

`pri 40 / sev 35 / appeal 50 / effort 80`. Consequence: disk is consumed and never reclaimed (the #1790 run left six 352 MB clones, about 2.1 GB, on a machine already low on space), and an operator or later session must hand-verify each clone before deleting it. No work is lost; the failure mode is safe but costly. Recurrence: one observed run (#1790, 2026-12-03) in the last 14 days; zero in the 14 before, but multi-cell smokes are new with the GH-1088 smoke rule and Form 2 clone probes, so the trend is unknown rather than flat. Same class as the open umbrella #1359. Appeal neutral (no operator value given).

## Observed problem

1. Step 7 (`skills/1-hourly/start-task/SKILL.md:336`) tells the agent to record smoke clones in the Checkout Manifest, which makes every smoke cell a sibling helper that Step 9 must retire.
2. A smoke cell whose run leaves output in its checkout (the #1790 cells: an edited relay file plus harness commits on a local-only branch) can never pass Step 9. The published-PR driver returns `PRESERVE_DIRTY` (observed on the #1790 `codex-verbatim` cell); `scan_clones.py:1262-1267` returns on a dirty tree before its stash, query, unpushed and linked-worktree checks, so no driver-side exception is small. The fallback for helpers outside the driver's scope (`SKILL.md:495-503`) requires a clean tree and no unpushed commits.
3. The Step 7 paragraph already puts synthetic repro commits in a script-created throwaway repo, with the evidence committed under `TESTS-RESULTS/` (GH-1729, `SKILL.md:336-340`), and Step 9 already audits task scratch directories (`SKILL.md:505-510`). Neither covers a smoke cell the run mutates.
4. On 2026-12-05 the six #1790 cells were checked by hand against PR #1800's `TESTS-RESULTS/2026-12-03+GH-1790/cells/` and deleted; only absolute paths replaced by `<TMPDIR>`/`<WORKSPACE>` differed (issue #1840 body). That hand comparison is the procedure this plan writes down.

## Preflight bet check

- **Outcome sought:** a smoke run stops leaving clones on disk, with each cell's run output preserved in the PR and nothing removed that the PR does not hold.
- **Smallest viable bet:** a mutated smoke cell lives under the task's scratch directory and its smoke script has a re-runnable `capture` function. Step 9 re-runs the capture and moves the cell to Trash only when the result is byte-identical to the receipt at the live PR head and the full-clone checks pass. Anything else keeps the cell, with its reason.
- **Not built:** no change to `merge_cleanup.py`, `scan_clones.py` or any disposition; no fingerprint; no new helper suffix; no new script, suite, registry entry or fixture (GH-831); no change to `-gate`/`-verify` rules.
- **Alternatives rejected:** (a) round 1's fingerprint plus a direct Trash move after a driver refusal (no content binding; skips the scanner's later checks); (b) round 2's deletion in the smoke script's `EXIT` trap (removes the cell before its evidence is at the PR head); (c) a driver `--evidence` mode (needs an exception ahead of the scanner's dirty return at `scan_clones.py:1262`, threaded through `refresh_for_teardown`, in a protected shared tool); (d) keep hand verification, which is the current failure.
- **Rollback / containment:** documentation-only change to one skill file; revert the commit. Retirement is a move to recoverable Trash after the checks; any failure keeps the cell.

## Plan

All edits are in `skills/1-hourly/start-task/SKILL.md`: the Step 7 helper sentence at `:335-340` and the Step 9 scratch audit at `:505-510`. Existing subsystem and writer: the start-task Checkout Manifest and Step 9 retirement audit; the agent following the skill is the only writer. Driver and scanner unchanged.

1. **Step 7: a mutated smoke cell is a scratch fixture with a re-runnable capture.** Replace "Record gate, verify and smoke clones in the Checkout Manifest" with: record gate and verify clones, and any smoke clone the run does not modify, as helpers. A smoke cell whose run leaves output in its checkout (edited files, commits on a local-only branch, new untracked or ignored files) is instead:
   - created by the smoke script as a standalone full clone (not `--shared`, not a linked worktree) at its own exact path under the task's recorded scratch directory, on a canonicalized, non-empty path (`WORKTREE-SAFETY.md` §3). The manifest records the cell by exact path, with its base commit and its receipt directory under `TESTS-RESULTS/`;
   - captured by a `capture` function in the smoke script. The function writes the cell's complete local state deterministically, with the receipt's path redaction applied from variables (the committed script holds no literal private path). It captures: every local-only commit with its patch (`git -C "$CELL" log --reverse -p --binary <base>..HEAD`); uncommitted tracked changes (`git -C "$CELL" diff --binary HEAD`); every non-tracked file, untracked **and ignored**, with its content (`git -C "$CELL" ls-files -z -o`, then each file); `git -C "$CELL" stash list`; and every local ref with its object (`git -C "$CELL" for-each-ref`). Each command's exit status is checked, and a failed command fails the capture;
   - left in place. The smoke script does not delete it.
2. **Step 9: retire a captured cell only against the live PR head.** Add to the scratch audit, before its "`.git` inside means leave the directory" rule: a manifest smoke cell moves to recoverable Trash only when all of the following hold. Check them in this order, before changing anything:
   - (a) the PR head is the live, same-origin, non-draft head already verified for the other checkouts;
   - (b) the cell's exact path matches its manifest entry, resolves without a symlink to a strict descendant of the scratch root, and is neither the current directory nor its ancestor;
   - (c) it is a standalone clone (`.git` is a directory), and `git worktree list --porcelain` lists only the cell;
   - (d) no live process holds it (`lsof +D` prints nothing);
   - (e) `stash list` is empty, and no local ref exists other than the cell's branch and the recorded base;
   - (f) re-running the smoke script's `capture` into a fresh temporary directory produces files byte-identical (`cmp`) to the receipt at the live PR head (`git show <PR head>:<receipt path>`), with no file missing on either side.
   
   Any failed check, mismatch or failed command keeps the cell and records the reason and the next action. After a cell moves, the scratch audit continues as written.

## Acceptance checks

Same fixture throughout: a cell built per item 1 from this task clone at a recorded base, then given one local-only commit, one uncommitted tracked edit, one untracked file and one new ignored file under `temp/` (`.gitignore:13`). Receipt commits on a disposable copy of the task branch stand in for the PR head and are labelled as stand-ins. The live-head check (a) is the existing Step 9 verification.

- **A1 (baseline keeps the cell; red control):** a baseline-style sibling helper, given canonical origin (`git remote set-url origin <canonical>`, `SKILL.md:145-148`) at an admitted sibling path. The driver preview `--retire-published-pr <PR> --checkout <cell>` returns `PRESERVE_DIRTY` and leaves the cell intact. The baseline text gives it no other path: the fallback requires a clean tree (`SKILL.md:497`).
- **A2 (retires on a matching head):** the stand-in head holds every capture file and checks (a)–(f) pass. Expected: the cell is in Trash, and the receipt holds the commit patch, the tracked edit, the untracked file and the ignored `temp/` file.
- **A3 (keeps the cell when evidence is missing):** the same fixture against a stand-in head that omits the ignored file's capture. Expected: check (f) names the missing file and the cell stays.
- **A4 (keeps the cell after a change since capture):** the same fixture, matching head, then one byte appended to the untracked file. Expected: check (f) mismatches and the cell stays.
- **A5 (keeps the cell with a dependent worktree):** the same fixture with a linked worktree added to the cell. Expected: check (c) refuses, and both paths stay usable.
- **A6 (no regressions):** the existing suites, run in a disposable full clone: `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh`, `test/gh616-start-task-commensurate-envelope.sh`. Record base results first. Report a pre-existing `gh615` wording failure (`test/gh615-start-task-reinforce.sh:33,41` vs `SKILL.md:328`) without fixing it here. Also run PDDA (`utils/pdda/pdda.sh run`) and the classified final gate.

## Test scope

No new tests, suites or registry entries (GH-831). A1–A5 are a manual smoke recorded under `TESTS-RESULTS/2026-12-05+GH-1840/` with `provenance.jsonl`: the fixture script, its output and exit statuses, the capture files, and the state of each cell path after each check. The A1 driver preview runs against this task's PR once it exists, or against #1800's head if run earlier. Fixtures left after the observations are removed by hand and recorded as fixture teardown, separately from the observations.

## Issue mapping

#1840's Acceptance has two items:
- "A smoke run like #1790's leaves no cell clones after its PR is ready, or names each one it kept with a reason that is not 'dirty by design'" → A2, where the cell is retired at Step 9 once its evidence is at the PR head, plus A3–A5, which name each kept cell and why.
- "A cell clone with a change not present in the PR's evidence is still preserved" → A3 and A4.

#1840's Ask proposed two mechanisms: manifest-listed `<folder>-<suffix>` helpers, and a driver that matches evidence. This plan builds the evidence match in the skill's Step 9 instead of the driver, and limits it to smoke cells. Other helpers stay with #1359. Step 9's rule decides `Closes #1840` versus `Refs #1840` after final QA.

## Non-goals

- Changing `merge_cleanup.py`, `scan_clones.py` or any driver disposition.
- Cells left by runs before this change (they were cleaned by hand for #1790).
- Other skills' helpers (kickstart, flywheel, conveyor); #1359 tracks those.

## Risks

- A `capture` function that is not deterministic (timestamps, unordered listings) fails check (f) and keeps the cell: safe failure, visible in the audit.
- A smoke author writes a `capture` that omits something. Containment: the rule names the capture set, and plan and final QA read the smoke script.

## Checkout Manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1840.

## Lessons Learned

(filled at handoff)
