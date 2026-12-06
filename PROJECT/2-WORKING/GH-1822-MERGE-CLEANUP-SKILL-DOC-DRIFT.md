---
gh_issue: 1822
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1822
title: "merge-cleanup SKILL.md says things the code does not: ignored-file teardown, exit 4 coverage, override recording, duplicate Phase 5 heading"
status: "Active (2-WORKING)"
created: 2026-12-04
updated: 2026-12-04
owner: start-task
doc_type: docs
effort: 1
complexity: 1
risk: 1
phases: 1
goal: "Every corrected sentence in merge-cleanup SKILL.md is true against the code it cites, so an agent following it cannot skip a preserve rule or report Done early."
---

# GH-1822 · merge-cleanup SKILL.md doc drift

## Status

| What was just completed | What's next |
|---|---|
| Four doc fixes written, reviewed by an Amazon Ergo QA relay and two Codex + agy safety consults. | Gate, open the ready PR, await merge. |

## Rating (2026-12-04, existing `rated` vocabulary)

`pri 45 / sev 35 / appeal 50 / effort 90`. Consequence: a document an agent follows literally under-stated a data-preserving rule and over-stated an exit-code rule. Nothing was lost in the code, which behaves correctly. Recurrence: unknown trend (no history searched beyond open PRs #1792 and #1809, which also edit this file). Appeal is the neutral 50.

## Observed problem (recon, base `7373b482e`)

1. Phase 6 and Safety Guarantee 1 never state that a linked worktree with ignored files is preserved (`PRESERVE_IGNORED`, `scan_clones.py:1155-1163`, `:1270-1279`) or that a failed enumeration is `PRESERVE_UNVERIFIED_QUERY`. Standalone clones are not scanned for ignored files.
2. Recitation item 6 says exit 4 lasts until a clean sweep verdict. `batch_record.qa_pending()` (`:245-247`) clears on any covering verdict; only the same run's failed auto-sweep still returns 4 (`merge_cleanup.py:3680-3712`). The exit 0 table row did not say findings items may be open.
3. `--allow-unready-primary` was documented as recording blockers; the code only prints them (`merge_cleanup.py:3326-3350`, `:3573`).
4. Two `### Phase 5:` headings.

## Plan (one ordered list) — as built

Plan QA skipped as a simple change: documentation text only, local, reversible, no design decision. The findings themselves came from an Ergo QA relay (`relay-system/2026-12-04/merge-cleanup-qa-sharpen-ergo.md`).

1. `skills/2-daily/merge-cleanup/SKILL.md`: add the Phase 6 "Ignored files" bullet and scope Safety Guarantee 1 to linked worktrees; correct the exit 4 recitation and bullet and the exit 0 row; reword the `--allow-unready-primary` sentence; retitle the second Phase 5 heading and its provenance row.
2. Verification: the existing covering suite `test/gh436-merge-cleanup.sh` (no new tests, GH-831), plus read-only consult checks of every changed sentence against the cited code.

## Non-goals

- Consolidating stop conditions into one table, rewriting five dense paragraphs, de-duplicating restated rules (Ergo findings 4, 6, 7). Larger restructures of safety text, parked for a separate pass.
- Any script change.
- Widening execution authority: no sentence permits a merge, delete or bypass that was not already allowed.

## Acceptance

- Each changed sentence is true against its cited `file:line` (consult runs `mc-sharpen-safety-175943` and `mc-sharpen-safety2-190531` found no remaining inaccuracy; the final exit 0 row edit came after them and is covered by the final review below).
- `test/gh436-merge-cleanup.sh` green on the final commit; PR classified route gate green.

## Preflight bet check

Outcome: agents following the skill preserve ignored-file worktrees and read exit 4 and 0 correctly. Smallest bet: four sentence-level fixes. Alternative rejected: full restructure, too large for one safe review. Rollback: revert the PR.

## Merge evidence

Pending: PR to be linked on opening.

## Lessons Learned (For Future Agents)

A reviewer reading an older snapshot cited line numbers that had already moved; every finding was re-verified against current `origin/development` before editing. Two safety consults caught real overclaims (scope of the ignored-file rule) that the first author pass missed.

## Merge evidence

- PR #1824 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
