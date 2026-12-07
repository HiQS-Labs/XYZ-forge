---
gh_issue: 1812
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1812
title: Radar plain-language overview
status: Complete
created: 2026-12-04
updated: 2026-12-06
owner: Codex
goal: Put an accessible evidence-grounded overview before radar technical sections
---

## Status

| What was just completed | What's next |
|---|---|
| Editorial update, final QA, independent baseline comparison and documentation qualification completed; PR #1814 opened | Await merge; deployment remains separately authorized |

## Scope and recon

Base: origin/development at provisioning. Canonical writer is skills/3-weekly/radar/SKILL.md; Step 4 supplies the in-session narrative and Step 5 reuses it in Sink A. Arc mode has its own narrative; the no-target path currently skips coaching. All must honor the new opening. Sink B remains checklist-only. Source context: issue 293 comments 7420010543 and 7419907853.

Simple local editorial change, Easy reversal by reverting the skill diff; no runtime design decision. Plan QA skipped under start-task simple-change exception; final independent QA required.

## Acceptance and execution

1. Update existing opening guidance to cover project direction, verified value, operating/reliability burden, implications and focus in plain language, including clean and arc reports; inspect from Step 4 entry point.
2. Preserve lenses and sinks; replace misleading energy/time inference with commit-activity language and distinguish unknowns/inference. No new machinery, suites, registry entries or deployment.
3. Retain manual main/adjacent-path instruction walkthrough and baseline rejection evidence under TESTS-RESULTS; independent final relay QA, exact-revision docs route in disposable clone, then PR to development. No merge.

## Rating rationale

2026-12-04: rated 55/30/50/95. Readability affects interpretation, not runtime integrity; explicit user request raises scheduling priority. Appeal neutral; cheap local prose edit. Recurrence trend unknown: context is one report and its audit, not separate incidents; no recurrence increase claimed for Nov 20–Dec 4 versus Nov 6–20.

## Bet

Outcome: a reader understands direction and practical significance before technical analysis. Smallest bet: extend existing narrative instructions. Rejected alternative: copying the supplied verdict would become stale. Rollback: revert prose. Manifest ID GH-1812, absolute paths retained in private handoff.

## Lessons Learned

NO_ENTRY: editorial walkthrough alone cannot establish downstream report quality.

## Merge evidence

- PR #1814 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
