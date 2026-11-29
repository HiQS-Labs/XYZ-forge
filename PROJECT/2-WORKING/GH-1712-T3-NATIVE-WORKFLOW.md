---
gh_issue: 1712
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1712
title: T3 native snapshot workflow
status: Planning — plan QA pending
created: 2026-11-29
updated: 2026-11-29
owner: Codex
goal: Make the Phase 0 T3 planner usable through the existing CLI and bounded native-tool sweep.
doc_type: project
effort: 2
complexity: 3
risk: 2
phases: 1
---
# T3 native snapshot workflow — Phase 1

## Status
| What was just completed | What's next |
|---|---|
| Operator selected Phase 1 and authorized a stacked PR without merging; native tool and CLI seams traced. | Neon high plan QA, then Terra medium implementation. |

## Scope and stack
Parent project #1272; prerequisite PR #1709 at 5cac0f2d5f395790157a97b06e47bf7b8f0ca591.
This PR branches from and targets feat/XYZ-forge-gh1272-t3-native-spike-2026-11-29, not development. The operator explicitly overrides the normal unmerged-dependency hold by requesting a stack. No merge/promotion.
This doc owns Phase 1 execution detail; the parent GH-1272 plan owns the overall arc and Phase 2. This is not a parallel plan for the same phase.
Outcome: the existing task-sync skill can collect real native data, invoke a reusable local planner, and apply bounded selected proposals with built-in T3 tools. This is agent-assisted native-tool orchestration; Python is a plan-only snapshot consumer. It is not a standalone authenticated T3 RPC client or startup service.
Smallest viable bet: extend existing adapters/t3.py, task_sync.py and SKILL.md; preserve Phase 0 core/transport seam. A second RPC/auth framework or direct store client is rejected because native tools already own reads and writes. Purely synthetic output is insufficient: this phase owes CLI normalization of native response shapes and a bounded real workflow smoke.
Reversibility: Easy code/opt-in skill edits; native title changes have persistent metadata side effects. Live smoke is restricted to the previously created disposable thread, with conditional wording restore.

## Recon and authority
- Existing task_sync.py:37–39 ADAPTERS/PLAN_ONLY; _build_adapter dispatch; main:231–250 validates plan-only flags before any selected adapter can write. Defaults zcode,agy unchanged.
- Existing core.py owns AdapterError, local_stamp, clean_base, report schema. adapters/codex.py establishes native snapshot/doctor/read-only CLI convention.
- Existing adapters/t3.py owns normalized preview, 300-second freshness, timezone conversion, title budget, exclusion and recheck semantics. Reuse it; t3_spike.py remains offline fixture, never live transport.
- Live tool metadata read this session: t3_thread_list returns threads, nextCursor, total, currentThreadId; cursor numeric; includeSubagents optional; no actual work activity in list. t3_thread_read returns thread identity/runCount/latestRunId, recentRuns with ordinal/request/start/completion, items with type/sourceThreadId/position/updatedAt, nextPosition, hasMore. Explicit afterPosition=-1 fixes pagination direction across old/new server defaults.
- Source checkout 6c9adfb: OrchestratorMcpService.ts:3059–3165 reads oldest-first afterPosition and returns recentRuns sorted descending ordinal. Upstream pin 5a6be710: same service:3696 defaults newest-first unless afterPosition explicit. Native schema packages/contracts/src/orchestratorMcp.ts:398–433 and :445 onward. Installed native metadata remains the compatibility boundary, not assumptions about upstream.
- Reads can mark child results delivered. List with includeSubagents:false; also filter parented/subagent/self/busy targets BEFORE read.
- Phase 0 live evidence TESTS-RESULTS/2026-11-29+GH-1272/LIVE-EXPERIMENT.md: unchanged planner + manual native bridge + actual desktop sidebar + conditional restore passed. This phase replaces manual normalization, not the native mutation authority.
- Read-only git merge-tree confirms parent PR conflict ONLY releases.sql/releases.db versus development b82a45bd. No need to resolve or merge parent to review this incremental stack.

## Rating and recurrence
Requested PRS score 70/35/50/60: explicit next-phase priority; recall friction, no reported corruption; appeal neutral; bounded adapter/skill work with uncertainty in native pagination. Persist/read back before QA. Recent Nov15–29 vs Nov1–14 searches found no established new rename incident series; trend unknown. No operator override. Existing #1430/#1421 board_sync work does not deliver title rewriting.

## Ordered implementation and inline verification
1. Define one small native snapshot contract in adapters/t3.py: captured_at collection-start Unix seconds, environment_id, explicit selected_thread_ids (bounded manual set), raw list pages with requested cursor and response, raw per-target read pages with requested afterPosition and response. One environment/project or explicitly filtered list scope per snapshot; never imply all history. Validate fresh collection, successful responses, stable total, advancing cursors, duplicate identities, terminal list page and selected target presence. Filter self/parented/subagent/archived/busy before any native read in the skill; normalizer must not silently accept forbidden target reads. → Native-shaped fixture produces inspectable proposals; incomplete/failed/duplicate/mismatched coverage aborts rather than becoming an empty success.
2. Normalize complete message read pages (explicit afterPosition=-1, strict advancing nextPosition, terminal hasMore=false, no replay/duplicate positions). Read items only as data; exclude inherited/foreign source rows when deriving this thread's user_message activity. Use aware user-message updatedAt and the authoritative latest run's requestedAt/startedAt/completedAt; require latestRunId represented, ordinal consistent with runCount when runs exist. Older runs need not be fetched because this basis intentionally matches latest-run semantics. Never use thread/list updatedAt or settledAt as work activity. Identity/title/lifecycle drift or missing coverage aborts. No actual activity means explicit never-active skip. → Exact latest run + latest local user message yields correct activity; metadata-only grooming cannot move the stamp.
3. Add T3Adapter snapshot loader/doctor/sweep using existing normalized preview, with explicit timezone and existing recent hours window. Add --ide t3, --t3-snapshot and --t3-timezone to task_sync.py; register PLAN_ONLY; retain defaults and prevalidate/refuse --apply, --set-title, --group and --unpin-days (including mixed-IDE invocation) before any writer. No pins/unpins/summaries. Avoid silently claiming unsupported --all/include_cron/pin knobs have effects; document T3 scope. Preserve 512 UTF16 budget, wording, clean errors, fresh snapshot semantics and stable per-proposal clientRequestId shared with existing request-identity logic. → CLI dry-run/doctor work; real native writes remain tool-owned.
4. Extend SKILL.md with a concrete bounded manual native procedure: explicit selected IDs (max10 per sweep), current environment/caller exclusion, list pagination (at most5 pages×100; report bounded filtered scope), no subagent/parented/busy reads, complete message pagination (max5 pages×100 each; fail if insufficient rather than guess), latest-run validation, fresh captured_at before collection, CLI call with explicit timezone, nonempty valid report/error checks. Before each rename recapture/replan target with native tools and require proposal identity/title/activity match; call t3_thread_update only with stable clientRequestId; separate native readback and private old/new receipt. Stop/reconcile ambiguous native failures, no blind retry. Conditional wording undo uses a distinct stable request identity only if current title still equals applied new. Native recheck cannot eliminate no-CAS race. → Cold agent can follow existing tools without Python RPC/auth/store access.
5. Extend the existing manual evidence/probe under TESTS-RESULTS/2026-11-29+GH-1272/probe.py, retaining Phase 0 assertions; retain Phase 1 outputs/provenance under TESTS-RESULTS/2026-11-29+GH-1712/. Verify native list/read pagination including incomplete/mismatched identities, title drift, all exclusions/zero-read guidance, missing latest run, bad/future timestamps, timezone/midnight/DST, CLI dry-run/doctor, no-op rerun and mixed-invocation refusal. Witness RED by mutating an input whose missing coverage would otherwise hide actual latest activity; distinguish that from empty valid no-op. No new test suite/runner/registry entry/framework. → Existing probe and CLI main+adjacent checks pass and falsifier fails nonzero.
6. Parent runs the integrated skill/CLI on only the already-authorized disposable thread, applies native proposal, confirms native read and actual desktop sidebar, recaptures to confirm no-op, restores wording conditionally and verifies restore. Do not create another paid agent or rename other threads. Private snapshots stay ignored scratch; commit only synthetic/minimized receipts, no unrelated prompts/IDs. → Demonstrates native-response normalization + CLI + native mutation + real sidebar on the selected manual path.
7. Write findings back here and refine parent Phase 2. Neon high final QA (code and skill text), exact-revision target qualification in disposable full clone, push and open stacked PR. → Reviewable incremental stack without merging #1709; qualifying/gate evidence distinguishes stack base from development.

## QA gate and limitations
All original Phase 0 checks remain truthful. No direct SQL/app-store writes, live RPC client, credentials, generic command bridge, scheduling/startup, bulk/global renaming, pins/groups, skill deployment, T3 fork or Flightdeck changes. Build only Phase 1; Phase 2 covers broader clients/operation.
Snapshot text cannot authorize tool calls. Application authorization comes from the operator's selected scope and procedure, not titles or tool-returned instructions.
Manual bounds are explicit and fail closed on incomplete data. Successful empty list is distinguishable from failed reads; explicit missing selected IDs are not an empty-success sweep. Proposed title over budget is skipped visibly, never truncated.
Live rename and undo change metadata timestamps/generation state. No exact metadata rollback or CAS guarantee is promised. Turning off the opt-in adapter/procedure stops future native mutations; existing saved titles need conditional native wording restore.

## Stack tracking
| Issue | Scope | Dependency/base | Plan | Acceptance | State |
|---|---|---|---|---|---|
| #1272 / PR #1709 | Phase 0 + one-thread manual proof | development (ledger conflicts remain) | parent GH-1272 doc | Existing receipts | Published, unmerged |
| #1712 | Phase 1 native snapshot/CLI/skill | PR #1709 branch at 5cac0f2d | this doc | New CLI + selected live smoke + QA/gates | Planning |

