---
title: Document existing Skills Army receipt-only repair
status: working
created: 2026-11-29
updated: 2026-11-29
owner: Codex
goal: Correct stale guidance without changing deployment behavior
gh_issue: 1705
---

## Status

| What was just completed | What's next |
|---|---|
| Verified existing receipt-only implementation and permission-sensitive digest | Correct guidance, smoke existing paths, final independent review and publish PR |

## Recon and decision

Base: dffac3893. GH-1306 / PR #1307 already implements receipt-only update in
`skills/3-weekly/skills-army-hq/scripts/intake.py`: update compares deployed and
source snapshot digests; matching payloads with stale receipts transact without
payload actions; a matching receipt returns Unchanged. `snapshot` includes full
permission modes, file bytes and links. Git carries only executable mode bits.
`SKILL.md` Definition of done still claims no supported refresh exists.

Outcome: agents can use the existing supported update and distinguish receipt
repair from a payload replacement. Bet: documentation is the remaining defect;
no runtime writer or digest change is needed. Easy to reverse by reverting docs.
Blast radius: agents reading Skills Army repair guidance only.

Rating: rated 55/30/50/95; operator requests hotfix, misleading guidance with no
observed data loss, neutral appeal, bounded docs. Recent 14-day versus preceding
14-day recurrence trend unknown; one observed report, #1157 and #1306 describe
related but distinct cases. No recurrence multiplier.

## Plan and acceptance

1. Correct Definition of done and add a recovery recipe using existing update preview/apply; require verified source and matching snapshots for receipt-only claims.
2. Smoke stale-receipt repair and idempotent rerun in disposable fixtures; prove mode mismatch still proposes copying and compare payload before/after. Existing behavior only; no new tests or runners.
3. Run final Codex relay QA, applicable doc gates, and publish a PR to development with evidence.

Simple-change plan QA skipped: local, reversible documentation correction to an
already implemented branch with no design or authority change. Final QA required.
Alternative: adding a new repair verb duplicates the existing canonical writer.
Non-goals: runtime edits, digest normalization, device deployment, receipt edits,
new tests, broad collection refresh. Rollback: revert documentation only.

## Lessons Learned (For Future Agents)

NO_ENTRY pending verification; existing implementation must be checked before
claiming a missing repair feature.
