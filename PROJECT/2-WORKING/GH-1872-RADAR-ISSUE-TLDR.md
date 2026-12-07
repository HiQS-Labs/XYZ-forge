---
gh_issue: 1872
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1872
title: Radar issue TL;DR and closing checklists
status: In progress
created: 2026-12-07
updated: 2026-12-07
owner: Claude
doc_type: feature
goal: Open the radar GitHub issue with a plain-English TL;DR and close it with Quick wins and Top 3 checklists
---

# GH-1872 · Radar issue TL;DR and closing checklists

## Status

| What was just completed | What's next |
|---|---|
| Skill text updated; Codex final review Approved in round 3; docs gate green; PR #1873 opened against development; PR review comments addressed | Await merge; redeploy the installed skill after landing |

## Scope and recon

Base: origin/development `30a2db350`. Canonical writer is `skills/3-weekly/radar/SKILL.md`; Step 5 "Sink B" defines the live `radar`-labelled issue as "the checklist only, plus a link to the newest report doc". The live board (#293) opens with window metadata and target headings. GH-1812 added the plain-language overview to the in-session reply (Step 4.1) and the report file (Sink A) and left Sink B checklist-only; this task changes that by operator request (2026-12-07).

Consumers traced: Step 4.1 (overview the TL;DR condenses), Step 4.2 (recommendations the Top 3 reuses), Step 5 Sink A (records the checklist as it stands, so it carries the new sections with no extra rule), Step 5 Confirmation (previews both artifacts). `test/gh779-radar-ci-health.sh` pins none of the changed strings. No open PR touches the radar skill.

Simple local editorial change, Easy reversal by reverting the skill diff; no design decision beyond the operator's stated layout. Plan QA skipped under the start-task simple-change exception (same disposition as GH-1812); final independent QA required.

## Acceptance and execution

1. Sink B body layout names the TL;DR first and the two checklist sections last, with content rules for each -> expect the three headings and their order in Step 5.
2. TL;DR rules ban jargon, target IDs and new figures and tie it to the Step 4.1 overview -> expect no second verdict.
3. Quick wins and Top 3 items are cited checklist items with a done condition; an empty list says so instead of padding -> expect an explicit empty-state line.
4. Existing guardrails unchanged: no write on a clean run, one confirmation, radar never executes -> expect changes only in the recital line, Step 4.2's count and cross-reference, Step 5, and the one-sentence Lens 2 yield fix raised in review.
5. Manual walkthrough from the Step 4 entry point retained under `TESTS-RESULTS/2026-12-07+GH-1872/`; docs route (`utils/pdda/pdda.sh run`) on the final commit; PR to development. No new suite, script or registry entry.

## Rating rationale

2026-12-07: rated 55/25/50/95. Readability of one issue body; no runtime effect. Explicit operator request sets the priority. Appeal neutral. Cheap local prose edit. Recurrence: one earlier ask in the same class (GH-1812, 2026-12-04) covered the report and reply, not the issue; no trend claimed.

## Bet

Outcome: someone opening the radar issue learns the state and the first things to do without knowing radar's vocabulary. Smallest bet: extend Sink B's layout rules and reuse the existing overview and recommendations. Not built: a new lens, sink, write trigger, script or test. Rejected alternative: linking to the report's overview, which leaves the issue unreadable on its own. Rollback: revert the prose.

## Lessons Learned

NO_ENTRY: an editorial walkthrough cannot establish the quality of future issue bodies.
