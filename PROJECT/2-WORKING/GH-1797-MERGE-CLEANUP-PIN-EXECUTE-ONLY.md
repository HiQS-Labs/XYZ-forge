---
title: "GH-1797: merge-cleanup: plan-only dry run from a fresh clone is refused by the pinned-primary check and stops at the landing-clone hook check"
status: Active
created: 2026-12-04
updated: 2026-12-04
owner: operator (PR #1827)
gh_issue: 1797
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1797
doc_type: bugfix
complexity: 2
risk: 2
effort: 2
ratings_provisional: true
goal: >
  merge-cleanup's pinned-primary check refuses only runs that can write, so a plan-only dry run from a fresh
  clone (the GH-1766 daily merge plan) warns and continues.
---

# GH-1797 — merge-cleanup: plan-only dry run from a fresh clone is refused by the pinned-primary check

## Status

| What was just completed | What's next |
|---|---|
| PR #1827: the pin check is enforced only for `--execute`, `--record-sweep` and `--marker`; a plan-only dry run from a fresh clone warns once, saves no selection snapshot, prints inline `--prs N@sha` pins (including a split forecast's pass 1) and reads repair history from the pinned primary. Suites green at `a0539ce7c`. | Merge #1827; post-merge reconcile ships the manifest item and promotes this doc when #1797 closes. |

## Acceptance Criteria

- [x] A dry run with `--primary <fresh clone>` (plain, `--prs-only`, `--scan-only`) exits 0 past startup and prints
      one WARNING that a real run would refuse. Covered by `test/gh436-merge-cleanup.py`
      `TestPinnedPrimaryOnlyGuardsWrites`, and checked end-to-end against a fresh XYZ-forge clone: 7 PRs sequenced.
- [x] The same invocation with `--execute` (or `--record-sweep`, or `--marker`) is still refused with the original
      message.
- [x] The off-pin plan writes no selection snapshot, and its split-forecast pass 1 carries inline heads.
- [x] Unchanged: the GH-1576 landing-clone hook check, the Jog single-writer rule, every other guard.
- [ ] The next 8 AM merge plan posts a script-computed order for both repositories. This needs `--prs-only` in the
      scheduled task and a redeploy of the skill after merge.

## Merge evidence

- PR: https://github.com/HiQS-Labs/XYZ-forge/pull/1827 (normal PR lane; `/express` refused `too-many-commits`).
- Verification at `a0539ce7c`:
  - `test/gh436-merge-cleanup.sh`: 254 tests OK.
  - Publisher suites: gh620 28/0, gh589-xyz-mini-sync 39/0, gh589-skill-viewer 8/0.
  - Full pre-push gate: GREEN (1239 s).
- Review:
  - Codex relay rounds 1-4: `relay-system/2026-12-03/gh1797-pin-execute-only.md`. It ended Escalated at the cap,
    with one pass-1 blocker.
  - Round 5, operator-approved: a one-shot `/consult` at `a0539ce7c`. agy PASS, Codex (gpt-6.2-sol) PASS.
- Merge commit: recorded by the post-merge reconcile.

## PRS proposal

- pri 65: unblocks the GH-1766 daily merge plan, which otherwise needs a hand-computed XYZ-forge order every morning
- sev 35: fail-safe refusal; nothing was merged or damaged, and manual merges from the real primary were unaffected
- appeal 60: lets every plan-only caller use a disposable clone, the documented fresh-clone rule for merge planning
- effort 70: one guard, one helper parameter pair, focused tests; existing suite covers it

## Lessons Learned (For Future Agents)

- A startup guard that protects writes must run where the writes are decided (`--execute`), not before mode
  selection. Otherwise every read-only caller inherits a refusal it does not need.
- Loosening a refusal for previews moves the risk onto preview side effects. The reviews found three that the pin had
  been hiding:
  - a durable selection snapshot written into the clone;
  - repair history read from an empty clone;
  - a bare `--prs` handoff that later binds to another preview's snapshot.
  Sweep every preview write and every handoff line, not just the guard.
- Express allows at most two commits, and a relay review commits every turn to the target repo. A relay-reviewed
  SKILL.md change therefore cannot also land through express unless review and code share one squashed commit.
  Plan for the normal PR lane when review rounds are likely.
