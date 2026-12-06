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
complexity: 1
risk: 2
phases: 1
goal: "At Step 9, every smoke cell clone the cleanup driver keeps for dirty or unpushed state is shown to the operator with a comparison against its receipt at the live PR head, and moves to Trash on the operator's explicit yes for that cell; without a yes it is kept and named with its receipt path."
---

# GH-1840 · Step 9 compares kept smoke cells with their receipts and retires them on operator approval

## Status

| What was just completed | What's next |
|---|---|
| Two automatic designs failed review: v1 (skill-prose proof, 3 FAIL rounds, `relay-system/2026-12-05/gh1840-plan-qa.md`) and v2 (driver evidence mode, 3 FAIL rounds plus a failed restricted fourth review, `gh1840-plan-qa-v2.md`). Each round found new Git states a machine proof of "nothing unique remains" could miss. A sanity check (2026-12-05) found the bare "name the kept cell with its receipt path" rule adds almost nothing over today's `PRESERVE_DIRTY` report. The operator chose this v3: the agent prepares the comparison, the operator decides. | v3 round 1 FAIL (Codex): first-match verdicts hide binding reasons, clean smoke cells could go through the ordinary execute batch, the yes was not bound to what was shown, and the receipt mapping was implicit. Revised: smoke cells leave the ordinary batch, hidden-state checks, exact re-check before the move, explicit receipt map, all local branches compared. Next: Codex round 2. |

## Rating (2026-12-05, existing `rated` vocabulary)

`pri 40 / sev 35 / appeal 50 / effort 80` (unchanged). Consequence: disk is consumed and never reclaimed (the #1790 run left six 352 MB clones, about 2.1 GB, on a machine low on space), and the operator must investigate each clone from scratch before deleting it. No work is lost. Recurrence: one observed run in 14 days; trend unknown. Same class as umbrella #1359.

## Observed problem

1. Step 7 records smoke clones in the Checkout Manifest (`skills/1-hourly/start-task/SKILL.md:336`), so Step 9 must retire them.
2. A smoke cell whose run leaves output in its checkout is preserved by the published-PR driver as `PRESERVE_DIRTY` (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:1262-1267`) or `PRESERVE_UNPUSHED` (`:1285-1288`), and the helper fallback requires a clean tree (`SKILL.md:495-503`). Step 9 reports it kept and stops. Nobody is told where its output was saved, so the operator starts from zero.
3. On 2026-12-05 the six #1790 cells were compared by hand with PR #1800's receipts in a few minutes and deleted; only absolute paths replaced by `<TMPDIR>`/`<WORKSPACE>` differed (issue #1840 body). That comparison is what this plan has the agent prepare.

## Why the operator decides, not the driver

`WORKTREE-SAFETY.md:53-55`: "Disposable" is an operator-owned lifecycle, not a Git property; a clone with unpushed commits or other local state is valued. Two review cycles showed that a driver proof that such a clone holds nothing unique keeps admitting new Git edge cases (normalized bytes, reflog-only commits, tags, binary patches, moving PR heads). This plan does not attempt that proof. It keeps every driver safety verdict binding and moves only the final "is this local state disposable?" judgment to the operator, with the evidence in front of them.

## Preflight bet check

- **Outcome sought:** a smoke run's leftover clones are reclaimed after one informed operator yes per cell, instead of a from-scratch investigation, and none is deleted without that yes.
- **Smallest viable bet:** three edits to `skills/1-hourly/start-task/SKILL.md`; no code.
- **Not built:** no driver, scanner or script change; no automatic retirement of a dirty clone; no new suite or registry entry (GH-831).
- **Alternatives rejected:** v1 and v2 automatic proofs (failed review); the bare kept-cell report (sanity check: nearly today's behaviour); deferring #1840 (the comparison is cheap and the cost recurs with every multi-cell smoke).
- **Rollback / containment:** documentation-only; revert the commit. Deletion stays the existing recoverable Trash move, only after an explicit per-cell yes.

## Plan

All edits in `skills/1-hourly/start-task/SKILL.md`.

1. **Naming (`:145-152`).** Add: a smoke cell clone is `<folder>-smoke-<cell>`, in the same location as `-gate`/`-verify`, with the canonical origin. The resume scan ignores it like the other helpers.
2. **Step 7 (`:336`).** Replace "Record gate, verify and smoke clones in the Checkout Manifest" with: record gate, verify and smoke clones in the Checkout Manifest; for each smoke cell also record its base commit, its `TESTS-RESULTS/` receipt directory, and an explicit **receipt map**: each output the run leaves in the cell (a dirty path, a local commit by subject) paired with the receipt file that holds it (for #1790: relay file → `relay-after.md`, turn commit → `turn.diff`, setup commit → `setup-delta.diff`).
3. **Step 9: manifest smoke cells leave the ordinary batch.** Manifest smoke cells are never passed to the driver's `--execute` batch, to the early helper retirement at `:445-448`, or to the out-of-scope fallback at `:495-503`. They get a driver **preview only**, then this rule:
   - **Eligible verdicts:** `SAFE_REMOVE_CLONE`, `PRESERVE_DIRTY` or `PRESERVE_UNPUSHED`. Any other verdict (lock, claim, process, unverified session or query, stash, ignored worktree files, dependent worktree, unsafe root, admission refusal) is binding: report it and offer nothing.
   - **Checks the first-match verdict can hide** (the scanner returns `PRESERVE_DIRTY` before query, stash, unpushed and dependent-worktree reasons, `scan_clones.py:1262-1294`), run read-only from outside the cell; any failure is binding and offers nothing: `.git` is a directory; `git -C <cell> worktree list --porcelain` lists only the cell; `git -C <cell> stash list` is empty; every command below exits 0. The PR head used is the live head the driver verified for the task's own checkout in this same Step 9 pass (a failed verification there stops all retirement, as today).
   - **Comparison** (decision support, not proof), from outside the cell: the PR head SHA; `git -C <cell> status --porcelain=v1 --untracked-files=all --ignored`, every entry listed; every local-only commit, `git -C <cell> log --oneline --branches --tags HEAD --not <base>` (all local branches and tags, not only HEAD), with the ref names that reach it; for each staged change (`git diff --cached`), each unstaged change (`git diff`), each untracked or ignored file and each local-only commit, the receipt-map entry diffed against `git show <PR head>:<receipt path>`, labelled `identical`, `differs only in <placeholder> paths`, `differs` or `not in receipt`. An item with no receipt-map entry is `not in receipt`. Nothing is summarised away.
   - **Per-cell yes:** show the comparison and the exact path, and ask yes or no for that cell. Silence, a general approval or an earlier approval is a no.
   - **Bound to what was shown:** on yes, immediately re-run the preview, the hidden-state checks and the comparison. Move the cell to recoverable Trash only when the verdict is exactly the one shown, the PR head SHA is unchanged and the comparison output is byte-identical to the one approved, the CWD is outside the cell and the path matches the manifest. Any change keeps the cell and re-presents the refreshed comparison for a new answer. Record the comparison, the approval and the Trash path in the closeout.
   - **No yes:** keep the cell and list it in the closeout with its path, receipt path and "kept: awaiting operator review".
   This is an operator decision on a valued clone (`WORKTREE-SAFETY.md:53-55`). The sentence "a driver safety refusal is binding" (`SKILL.md:503`) gains "except `PRESERVE_DIRTY`/`PRESERVE_UNPUSHED` on a manifest smoke cell the operator approves under the smoke-cell rule".

## Acceptance checks

A walk of the edited Step 9 text against concrete cells, recorded under `TESTS-RESULTS/2026-12-05+GH-1840/` with `provenance.jsonl`. Fixture: a sibling `<this task folder>-smoke-fixture` cloned from this task clone with canonical origin, given one local-only commit and one dirty tracked file, whose receipt (with a receipt map) is committed to this task's branch; checks run against this task's open, non-draft PR, with the PR head pinned across A1 and A2 and A1 recorded before any move.

- **A1 (red control, same input):** the unedited Step 9 text on the fixture: preview `PRESERVE_DIRTY`; the text offers no path; kept with no receipt pointer.
- **A2 (comparison and approval):** the edited text on the same fixture: both items `identical`; with the operator's explicit yes, the re-run matches and the cell moves to `~/.Trash`.
- **A3 (missing evidence shown):** an extra untracked file and an extra commit on a second local branch, neither in the receipt map: both listed `not in receipt`.
- **A4 (no answer keeps):** kept and named with receipt path and reason.
- **A5 (binding verdicts):** a `sleep` holding the CWD: `ACTIVE_PROCESS`, nothing offered. A dirty cell with a registered linked worktree (preview still `PRESERVE_DIRTY`): the hidden-state check refuses, nothing offered.
- **A6 (clean smoke cell):** a clean cell with no local state, preview `SAFE_REMOVE_CLONE`: not in the execute batch; kept until a yes.
- **A7 (changed after yes):** after the comparison is shown, remove the dirty file (verdict becomes `PRESERVE_UNPUSHED`): the yes expires, the cell is kept and re-presented.
- **A8 (no regressions):** in a disposable full clone, baseline then candidate for `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh` (known pre-existing failure at `:33,41` vs `SKILL.md:328`), `test/gh616-start-task-commensurate-envelope.sh`; then PDDA (`utils/pdda/pdda.sh run`) and the classified final gate.

## Test scope

No new suites or registry entries (GH-831). A1-A7 are a manual walk with real driver previews; A2 needs the operator's actual yes for the fixture cell, requested at that point. Fixtures left afterwards are removed and recorded as fixture teardown.

## Issue mapping

- "Leaves no cell clones after its PR is ready, or names each one it kept with a reason that is not 'dirty by design'" → A2 (retired on approval), A4 (kept: awaiting operator review, with receipt path), A5 (binding verdict named), A6 (clean cell kept until a yes).
- "A cell clone with a change not present in the PR's evidence is still preserved" → A4 (preserved by default) and A7 (a change after approval keeps the cell); A3 shows unmatched evidence is disclosed before any decision. Deletion needs an informed yes bound to the comparison shown.
- The Ask's automatic evidence-matching retirement is not built (two failed designs, linked above). Expected link: `Refs #1840`; the closeout records that automatic evidence-matching retirement and other helper suffixes remain open.

## Non-goals

- Changing `merge_cleanup.py`, `scan_clones.py` or any driver disposition.
- Cells left by runs before this change.
- Other skills' helpers (kickstart, flywheel, conveyor): #1359.

## Risks

- An operator approves without reading the comparison: contained by the per-cell question, the listing of anything not in the receipt, and the recoverable Trash move.
- A state the comparison commands do not show (for example a reflog-only commit): the operator decides with what is shown; Trash keeps it recoverable. The comparison is decision support, not a proof.

## Checkout Manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1840.

## Lessons Learned

(filled at handoff)
