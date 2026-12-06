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
| Two automatic designs failed review: v1 (skill-prose proof, 3 FAIL rounds, `relay-system/2026-12-05/gh1840-plan-qa.md`) and v2 (driver evidence mode, 3 FAIL rounds plus a failed restricted fourth review, `gh1840-plan-qa-v2.md`). Each round found new Git states a machine proof of "nothing unique remains" could miss. A sanity check (2026-12-05) found the bare "name the kept cell with its receipt path" rule adds almost nothing over today's `PRESERVE_DIRTY` report. The operator chose this v3: the agent prepares the comparison, the operator decides. | Codex plan QA v3 (fresh thread, round 1/3). |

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
2. **Step 7 (`:336`).** Replace "Record gate, verify and smoke clones in the Checkout Manifest" with: record gate, verify and smoke clones in the Checkout Manifest; for each smoke cell also record its base commit and the `TESTS-RESULTS/` receipt directory holding that cell's output in the PR.
3. **Step 9, new bullet after the driver bullet (`:477-492`).** For a manifest smoke cell that the driver preview keeps **only** as `PRESERVE_DIRTY` or `PRESERVE_UNPUSHED`:
   - Every other verdict (active lock, claim or process, unverified session or query, stash, ignored files, dependent worktree, unsafe root, admission refusal) stays binding: report it and do not offer retirement.
   - Prepare a comparison from outside the cell, read-only: the PR head (the live head already verified for the task's other checkouts); `git -C <cell> status --porcelain=v1 --untracked-files=all --ignored`; `git -C <cell> stash list`; `git -C <cell> for-each-ref`; `git -C <cell> log --oneline <base>..HEAD`; and, for each dirty file and each local-only commit, `diff` against the matching file in the receipt at the PR head (`git show <PR head>:<receipt path>`), labelled `identical`, `differs only in <placeholder> paths`, `differs` or `not in receipt`. Anything the receipt does not hold is listed, never summarised away.
   - Show the operator the comparison and the exact path, and ask a yes or no for that cell. Silence, a general approval or an earlier approval is a no.
   - On yes: re-run the driver preview for that cell; if the verdict is still only `PRESERVE_DIRTY`/`PRESERVE_UNPUSHED`, the CWD is outside the cell and the exact path still matches the manifest, move the cell to recoverable Trash. Record the comparison, the approval and the Trash path in the closeout.
   - On no or no answer: keep the cell and list it in the closeout with its path, receipt path and the reason "kept: awaiting operator review".
   This is an operator decision on a valued clone (`WORKTREE-SAFETY.md:53-55`), not an exception to "a driver safety refusal is binding" (`SKILL.md:503`): that sentence gains "except a manifest smoke cell the operator approves under the smoke-cell bullet".

## Acceptance checks

A walk of the edited Step 9 text against concrete cells, recorded under `TESTS-RESULTS/2026-12-05+GH-1840/` with `provenance.jsonl`. Fixture: a sibling `<this task folder>-smoke-fixture` cloned from this task clone with canonical origin, given one local-only commit and one dirty tracked file, whose receipt is committed to this task's branch; checks run against this task's open, non-draft PR.

- **A1 (red control, same input):** the unedited Step 9 text on the fixture: the driver preview prints `PRESERVE_DIRTY`, the text offers no path, the cell is kept with no receipt pointer.
- **A2 (comparison and approval):** the edited text on the same fixture: the comparison shows both items `identical` against the receipt at the PR head; with the operator's explicit yes, the re-run preview is still `PRESERVE_DIRTY` and the cell moves to `~/.Trash`.
- **A3 (missing evidence is shown):** a second fixture with an extra untracked file not in the receipt: the comparison lists it as `not in receipt`.
- **A4 (no answer keeps):** without a yes, the cell is kept and named with its receipt path and reason.
- **A5 (binding verdict):** a fixture with a `sleep` holding its CWD: the preview prints `ACTIVE_PROCESS`; no comparison or approval is offered.
- **A6 (no regressions):** in a disposable full clone, baseline then candidate for `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh` (known pre-existing failure at `:33,41` vs `SKILL.md:328`), `test/gh616-start-task-commensurate-envelope.sh`; then PDDA (`utils/pdda/pdda.sh run`) and the classified final gate.

## Test scope

No new suites or registry entries (GH-831). A1-A5 are a manual walk with real driver previews; A2 needs the operator's actual yes for the fixture cell, requested at that point. Fixtures left afterwards are removed and recorded as fixture teardown.

## Issue mapping

- "Leaves no cell clones after its PR is ready, or names each one it kept with a reason that is not 'dirty by design'" → A2 (retired on approval), A4 (kept: awaiting operator review, with receipt path), A5 (binding verdict named).
- "A cell clone with a change not present in the PR's evidence is still preserved" → A3 (shown as `not in receipt` before any decision) and A4. Preservation is the default; deletion needs an informed yes.
- The Ask's automatic evidence-matching retirement is not built (two failed designs, linked above). Expected link: `Refs #1840`, recording that automatic retirement stays open.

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
