---
title: T3 task-sync across all projects
gh_issue: 1778
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1778
status: In Progress
created: 2026-12-02
updated: 2026-12-02
owner: Codex
goal: Make T3 title sweeps cover every project by default.
doc_type: bugfix
---

## Status

| What was just completed | What's next |
|---|---|
| Skill updated; native discovery, two-project doctor and 10+1 actual planner acceptance passed; reviewer evidence finding addressed. | Final Codex QA Approved after the authorized retry; PR #1781 open. Ledger-only development conflict resolved; run updated push gate and await merge. |

## Scope and recon

The operator's all-title sweep missed a normal thread outside the current project. Native
`t3_thread_list` supports `allProjects=true`; the initial sweep omitted it. The skill's
T3 step 1 assumes a nonempty response project. `scripts/adapters/t3.py:normalize_snapshot`
requires exactly one project per snapshot and at most ten selected targets; `recheck`
binds caller, project, environment and current title/activity. Global list responses have
null projectId and cannot be passed directly to that planner. Instruction-only change:
discover globally, then collect fresh per-project snapshots and apply existing checks.
Base: 79fa052a1b0e9bb5f757842b39f3bff06b3a6232.

## Bet and boundaries

Outcome: unqualified T3 title updates reach eligible sessions across all repositories.
Smallest bet: change only the native T3 instructions, preserving the planner and native
writer. A one-line allProjects flag alone fails the single-project snapshot contract.
Default all-title sweeps must also explicitly extend the planner's 24-hour window for
older candidates. Explicit project or recency requests remain filters. Linked machines,
archived/deleted/parented/subagent threads, pins, wording inference and scheduler changes
are outside scope. Easy rollback: revert the instruction change. No deployment before merge.

## Ordered work and acceptance

1. Document global discovery on the verified environment, complete pagination, per-row project IDs, and coverage counts; cap five pages per discovery and report incomplete inventory without claiming all sessions.
2. Partition eligible targets by project, process successive batches of ten with fresh complete project inventories and timestamps, and preserve caller/project/environment checks and per-target rechecks. An explicit project request skips global discovery.
3. Document an explicit all-age window for unqualified all-title work, preserving task-derived dates. Existing --hours can cover the oldest eligible thread; default CLI behavior for other uses stays unchanged.
4. Verify old instructions fail scope acceptance and new instructions pass; use native global and two-project collection plus offline planner/doctor on complete private snapshots. Verify explicit project-only path. Retain only sanitized evidence and provenance in TESTS-RESULTS; no private snapshots or new test suites.
5. Run final Codex relay QA, push through installed gates from a disposable full clone, and open PR to development. Review receipts and qualifying gate evidence must be truthful; landing/deployment are separate.

## Rating and recurrence

2026-12-02: rated 65/35/50/90. Visible incomplete grooming, no data loss; cheap localized
instruction change. Appeal neutral 50. One observed incident in this conversation;
recent issue search finds earlier T3 activity work (#1724/#1712), not evidence of a
second global-scope failure. Prior 14-day comparison unavailable; trend unknown.

## Lessons Learned (For Future Agents)

Pending verification; no general lesson claimed from implementation alone.

## Handoff

No PR or deployment yet. Final relay round 1 requested stronger acceptance evidence;
that evidence is now retained. Driver retry failed due to producer token not claimed;
token corrected, but the two-attempt lane cap now parks the same task RELAY-GH1778.
Operator asked for one explicit --force retry; no override used. Preserve task and
disposable gate checkout until review/publication finishes. Checkout manifest is private
in temp/gh1778-handoff.json. Plan review omitted under the simple-change exception.
Lesson admission: NO_ENTRY (no generalizable observed outcome beyond bounded verification).

## Publication update

The operator authorized one forced retry. Final Codex QA is Approved in the retained
relay receipt. PR #1781 targets development. The first push passed the documentation
gate in 94 seconds at 2f4ea7f76; a later development merge required only ledger
conflict resolution through utils/releases-merge-resolve.sh (check: clean, zero failures).
The reviewed task-sync instructions are unchanged by that merge. Deployment is still
separate from this PR. The preceding blocked handoff describes historical state.
