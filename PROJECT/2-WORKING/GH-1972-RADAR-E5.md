---
gh_issue: 1972
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1972
title: "Radar E5 evidence and targeted stabilization"
status: In progress
created: 2026-12-20
updated: 2026-12-20
owner: operator
doc_type: bugfix
effort: 1
complexity: 2
risk: 2
phases: 1
ratings_provisional: false
goal: Tie Radar recommendations to demonstrated recurrence and its actual scope.
non_goals: [deployment, new tests, policy changes, report runs]
related: [skills/3-weekly/radar/SKILL.md]
---

# Radar E5 evidence and targeted stabilization

## Status

| What was just completed | What's next |
|---|---|
| Plan approved. Steps 1–3 implemented and walked through in [manual evidence](../../TESTS-RESULTS/2026-12-20+GH-1972/SUMMARY.md). | Final QA and qualification before PR. |

## Why

At 94e0e8b3 Step 2c sets a threshold but leaves the unit of repair implicit. Even product-only
recurrence meeting the rule leads to a general pause proposal and Sink B asks for a CI declaration.
Changing only the threshold row leaves those exact instructions in force. Step 0 can also pin an
end beyond observation. The risk is disruptive advice across consumers. Only the operator can act.

2026-12-20 PRS read-back 72/55/50/85. Requested before next use, consequential but reversible
advice, neutral appeal, localized prose. Public issue and comment search for Radar E5 across
Dec 6–19 vs Nov 22–Dec 5 surfaced [the tracking board](https://github.com/HiQS-Labs/XYZ-forge/issues/293),
including a seam correctly distinguished from a class. No reliable incident or reopening series,
so trend unknown. Private checkout manifest GH-1972.

## Implementation and acceptance

1. Amend the existing Radar skill only. In Step 0 use the last complete local day or an explicit
   partial cutoff, preserving equal comparisons, historical pins and separately timed live facts.
   Walk a future midnight and an event exactly at the cutoff.
2. In Step 2c require cited, dated distinct repeat repair incidents of one demonstrated invariant.
   Collapse bursts, compare identities across overlaps, separate observations, class, suspected
   mechanism and proven cause, and ask what would disprove the hypothesis. Reject volume,
   labels and co-touches alone. Walk five repeats in fourteen days vs one burst and missing
   evidence. Preserve the independent signal 8 score route at forty and test both routes with
   one unavailable. Preserve adopted SOP precedence, recovery exits and the declaration rule.
3. Align exact wording, coaching, both sinks and fallback. With product-only E5 meeting the
   proposal rule, recommend a bounded targeted investigation with review, exit and escalation,
   keeping gates intact. Compare seven evidenced days with one snapshot and a verified policy
   override. Red control against base must expose blanket advice and forced CI declaration.
   Record synthetic manual checks with provenance under TESTS-RESULTS. No new suite or runner.

## QA gate and rollback

Require plan and final Codex relay approval, RELEASES check, PDDA and classified push gate.
Use the RELEASES CLI alone for ledger changes. No change to scoring, persistence contracts,
other skills, installed copies or CI. Revert the skill edit to withdraw guidance.
