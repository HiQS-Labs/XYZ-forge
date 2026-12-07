---
gh_issue: 1843
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1843
title: "Merge-cleanup combined PR compatibility spike"
status: Complete
created: 2026-12-05
updated: 2026-12-06
owner: Codex
goal: "Make the existing pre-landing review assess combined behavior and dogfood it on every open Forge PR"
---

## Status

| What was just completed | What's next |
|---|---|
| Codex plan relay Approved round 2; guidance and 11-PR spike/control evidence complete | Final Codex relay QA and exact-revision qualification |

## Objective and solution-fit bet

Implement #1843 as edits to existing merge-cleanup grouping step 2 and independent review step 5. Dogfood the branch guidance against all open Forge PRs, including drafts, frozen at collection. This is an assessment, not authorization to land, repair, close, retarget or comment on the reviewed PRs. Publication is one task PR to development.

Outcome: identify concrete strategic, contract, sequencing, supersession and recovery incompatibilities before landing. Smallest bet: guidance plus retained bounded review evidence. Existing text forecast alone is insufficient for disjoint-file contracts; a new analyzer or dependency store is unnecessary. Easy rollback: revert the guidance and retain the spike as historical evidence. No deployment or global skill refresh.

## Recon and scope

Base: development@81667da66747a830a2cecae231a21dc67c9ca61d. Read SKILL.md steps 2/5, toposort_prs hard/soft edges, and build_landing_forecast. Existing forecast PR #1456 explicitly limits itself to text-level simulation; it does not implement this request. Initial list contains 11 PRs; collection will pin complete API pagination, heads, base and timestamp. Primary has unrelated untracked relay files and remains untouched except task-owned attempt accounting when admitted.

Instruction consumer path: merge-cleanup Phase 4 / Drive loop selects PRs -> existing grouping screen -> existing 3+ strategy relay -> caller disposition and --prs pins -> deterministic landing controls. No runtime source changes. Separate doc fixes in #1824 must be preserved; do not merge it into this branch.

## Rating and recurrence

2026-12-05: rated 70/55/50/65, persisted through roadmap pickup. Priority reflects explicit operator spike request; severity reflects credible incompatible landing risk, not an observed new data-loss incident; appeal neutral; cheapness includes 11-PR source assessment and protected-doc qualification. Recent windows 2026-11-22..12-05 versus 11-08..11-21: distinct same-class incidents unknown; issue #1843 is a design improvement, #1383/#1475 are related landing-cost/recovery context rather than counted recurrences. No invented trend or override.

## Ordered plan and verification

1. Commit this plan and rated intake; run Codex plan relay with EGM paraphrase before supplementary source -> Approved within three rounds before guidance implementation.
2. Admit exact owned roadmap row and book existing attempt context; edit existing grouping/reviewer guidance only -> 2+ scope, caller pairs / independent 3+ threshold, concrete findings, intermediate states, --prs holds and existing invalidation/authority are explicit without a new stage.
3. Freeze all open PR metadata, originating requirements and actual diffs. Fetch heads in task clone; review material shared contracts and consumers, distinguish text conflict from semantic incompatibility and evidence gaps -> every pinned PR has intent, source evidence, interaction disposition and limits. Requery membership/heads at closeout and label drift.
4. Retain three manual controls: (a) clean-text/incompatible final producer-consumer pair; (b) safe final tree but unsafe intermediate state (base producer and existing consumer use old_key; A renames producer to new_key; B updates existing consumer to new_key; A-only and B-only fail while A+B passes, so hold both absent an authorized safe path); (c) compatible unrelated pair; execute no reviewed PR code, no remote server writes -> nonempty inputs, observed failure/pass, dispositions and provenance. Read changed guidance from consumer entry once and apply it to pinned PR snapshot as main smoke, unrelated pair as adjacent smoke.
5. Commit implementation and spike evidence; Codex final relay QA with source/evidence and acceptance map -> Approved within three rounds, no new tests or driver machinery. Incorporate supported findings only.
6. Classify actual paths and qualify approved commit in separate disposable full clone; verify clone identity before/after, check hooks and push exact revision -> required local gate passes; publish PR and verify base/head/checks. Preserve required receipts and issue closeout. Audit only manifest checkouts for safe retirement.

## Acceptance and non-goals

- Disjoint-file incompatibility and unsafe intermediate-state control caught despite clean text merge; unrelated compatible pair proceeds without extra relay.
- Concrete strategic contradiction needs operator choice; duplicated-looking behavior needs source/requirement evidence; uncertainty stays unresolved.
- Actual --prs selection excludes held members/actual dependents; refreshed dry run/pins and affected review required.
- Existing 3+ independent relay requirement/budget retained; candidate/strategy invalidation rules referenced, not copied.
- Every open PR at snapshot accounted for; recommendation is advisory and does not claim merge readiness, exhaustive security audit or per-PR QA.
- Existing gates/manual evidence with committed provenance only; no new test files, suites, flags, analyzers, state stores or global deployment. No merging/repairing reviewed PRs or rewriting their descriptions.

## Checkout Manifest

Task ID GH-1843. Live absolute paths and helper status reside in private task handoff outside checkouts; task-owned clone names use XYZ-forge-gh1843-pr-compatibility-2026-12-05 and -gate/-verify suffixes. No helpers created yet.

## Spike findings

Screen completed on 11 pinned open PRs at base 81667da66. Findings and per-PR intent/dispositions: [spike report](../../TESTS-RESULTS/2026-12-05+GH-1843/SUMMARY.md). #1802 historical QA/gate scope changed afterward, including inputs beyond the later visual review; #1809 is API non-draft but author-declared unapproved with open capped QA and code conflicts; #1824 discloses no independent final-fix pass and local-only consult receipts. Hold their readiness pending owner evidence; missing review is not a graded code defect. #1829 is a policy checkpoint, not a demonstrated contradiction. #1783/#1830/#1839 ownership and lifecycle guidance are complementary in inspected seams. 8/11 base merges and 53/55 pair merges conflict mechanically, predominantly ledger; no B1 disjointness certified. No reviewed PR was changed or executed.

Three manual controls observed clean text merges with incompatible final behavior, safe-final/unsafe-intermediate behavior, and compatible unrelated additions. Source, outputs, metadata and provenance retained with report. These checks demonstrate the caller distinctions, not measured future model compliance. No live landing sequence or all-PR runtime qualification was performed.

## QA receipts

Plan and final receipts: relay-system/2026-12-05/gh1843-plan-qa.codex.md and gh1843-final-qa.codex.md. Plan Approved round 2; final pending.

## Merge evidence

- PR #1844 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
