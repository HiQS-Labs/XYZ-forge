---
gh_issue: 1945
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1945
title: "GH-1945 · Prune long lists in sanity-check"
created: 2026-12-16
status: In progress
updated: 2026-12-16
owner: XYZ Forge
goal: Identify the minimum necessary work while preserving every original recommendation and required safeguard.
doc_type: feedback
effort: 1
complexity: 2
risk: 2
phases: 1
---

# GH-1945 · Prune long lists in sanity-check

[Issue #1945](https://github.com/HiQS-Labs/XYZ-forge/issues/1945) tracks the request to turn long recommendations into decisions and a short sequence of work.

## Status

| What was just completed | What's next |
|---|---|
| Plan approved, build complete and walkthroughs recorded | Independent final review, qualification, landing and deployment |

## Ground truth

Development base `fbb24f7eeda82d2513a41a68d86f2bef6dd05430`. Private checkout manifest GH-1945. The operator requested the complete workflow through deployment. The exact “sanity-check prune” prior-art search returned no PR, issue or roadmap match. #1299 established Plan mode and #1861 covers Reframe. Triangulate routes this to instruction design. The repeated need to reduce long lists warrants an option within the existing audit. The routing overlap lesson in LESSONS-LEARNED.md applies to safety and unclear evidence.

2026-12-16 PRS read-back **rated 55/30/50/88**. Immediate pickup for a repeated request, modest consequence from obscured decisions, neutral appeal, low-cost text edits. Issue title search for sanity-check updated Dec 3–16 surfaced #1861, a different request. No matching example surfaced Nov 19–Dec 2. Comments and reopens are incomplete, so trend is unknown.

## Scope

Extend Plan mode in `skills/1-hourly/sanity-check/SKILL.md` with an opt-in, advisory Prune option for long plans, recommendations, checklists and tasks, and refresh its `ARCHITECTURE.md` row. Keep ordinary Reframe, Decision ladder and Plan behavior intact with no new mode, skill or scripts. Prune retains underlying `progress`, `proof`, `safety` and `ceremony` labels and safeguards while presenting `Critical`, `Keep`, `Simplify`, `Debatable`, `Defer` and `Cut` with concrete rationale separating uncertainty from ceremony and timing from redundancy. It retains source IDs, assigns stable missing IDs, groups compactly and accounts for every item exactly once. Output leads with decisions and a compact minimum execution order respecting dependencies. On explicit request only, Prune hands `Debatable` and proposed `Cut` items with dependencies and evidence to `consult`, with outer evidence adjudication preserving unknowns. Cross-link `sanity-check`, `skills/1-hourly/sharpen/SKILL.md` and `consult` via repo-relative paths plus skill names for flat deployments.

## Non-goals, Alternatives, Risks and Rollback

Out of scope are new skills, modes, scoring, scripts, test suites, auto-execution and unrequested consults. Alternatives (standalone skill, fourth mode or pruning inside `sharpen`) risk trigger overlap and split ceremony auditing. Risks (Plan-mode bloat, silent ID drops, broken flat links) are mitigated by compact grouping, exact-once accounting and dual links. Rollback restores the earlier skill text and index through a revert and refreshes the deployed copies. Retain the audit history.

## Implementation Plan

1. Confirm a red baseline where grep exits non-zero for Prune wording in `sanity-check/SKILL.md` and the `sanity-check` link in `sharpen/SKILL.md`.
2. Add Prune under Plan mode with tiered/flat cross-links, refresh `ARCHITECTURE.md` and pass `utils/pdda/pdda.sh run`.
3. Run walkthroughs failing if a 20+ mixed list drops IDs, omits any disposition or skips compact minimum execution order, if a count-preserving dropped-ID probe passes undetected, if safeguards fail (`safety` cut, uncertainty or timing conflated, or base labels lost), if adjacent Reframe, Ladder, Plan or `sharpen` routes drift, or if manual consult triggers unasked, omits dependencies/evidence or averages splits instead of outer adjudication preserving unknowns.
4. Post-merge, update `sanity-check` and add `sharpen` if still absent in Git Pulse Sync via `skills-army-hq` (`intake.py` preview/apply from the verified merged revision, then `sync.py`) and verify status, whole-folder parity, receipts and links.

## Evidence and handoff

Gemini 4 Neon authored the plan and patch. GLM 5.3 Max approved the plan in one round. Codex refined safety precedence, compact grouping, repeated IDs and consult boundaries. See `relay-system/2026-12-16/gh1945-{plan,final}.codex.md` for GLM reviews hosted by Codex. The [walkthroughs](../../TESTS-RESULTS/2026-12-16+GH-1945/SUMMARY.md) cover items 1–3 through the 22-item example and red control, item 4 by tracing the optional consult packet, and item 5 through adjacent routes and cross-links. Git Pulse publication requires the merged revision and is tracked on the issue.

## Lessons Learned

A count-preserving substitution illustrates why totals alone cannot establish coverage. No longitudinal evidence of operator outcomes yet.
