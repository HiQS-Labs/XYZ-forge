---
title: "GH-1848: Bounded campaign continuation with advance"
status: in-progress
created: 2026-12-05
updated: 2026-12-05
owner: Codex
goal: "Execute the next few logical campaign steps without repeated operator nudges."
gh_issue: 1848
---

## Status

| What was just completed | What's next |
|---|---|
| Baseline source published in #1850; preserved in replacement #1854 | Verify self-contained #1854; close #1850 as superseded |

## Scope and decision

The operator explicitly requested a new invocable skill. Existing workhorse owns
problem resolution and unstuck owns recovery; neither provides the requested
small, user-selected continuation batch as its primary interface. Add a thin
instruction skill, reusing existing execution owners. No new engine, hook,
scheduler, queue, or modification of the recommendation plugin.

Reversibility: Easy for the source-only instruction addition; remove the new folder
to revert. Deployment is separately verified through Skills Army HQ. Main risk:
recommendations mistaken for permission, or counting chat activity as progress.

Evidence: #1833 supplies an aggregate seven-day baseline, not a proof of stalled
sessions. A current transcript contains the concrete failure shape: identifying
an authorized read-only query and handing back its execution as a recommendation.
Raw private transcripts and SQLite data stay outside the public repository.

## Ordered work and acceptance

1. Write the compact skill -> default three verified steps, explicit count, two-step lookahead.
2. Validate format and manually review continuation scenarios -> ordinary actions continue; authority and runtime boundaries remain truthful.
3. Publish reviewable source -> independent QA and applicable checks recorded; deployment status stated separately.

## Verification

Format validator passed. Independent Codex scenario review approved the instruction-only scope; receipt: `relay-system/2026-12-05/gh1848-advance.codex.md`. Manual evidence: `TESTS-RESULTS/2026-12-05+GH-1848/`. Skill text alone is not runtime enforcement or an unattended qualification.

Local Small gate passed on `0630ef295`; clone identity remained unchanged.
Evidence is in `TESTS-RESULTS/2026-12-05+GH-1848/small-gate.log`.

## Replacement handoff

The operator authorized PR #1854 to supersede #1850. Its branch retains the
original source commits and merges current development, so it delivers the baseline
skill plus the GH-1852 completion/check-in refinements in one PR to development.
Close #1850 only after combined-diff verification; preserve feat/gh1848-advance
until the replacement lands. This changes delivery routing, not historical test
or deployment receipts. No merge or further deployment is authorized here.
