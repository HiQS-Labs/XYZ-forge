---
gh_issue: 1712
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1712
title: T3 native snapshot workflow
status: Phase 1 — implemented; final QA pending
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
| Operator selected Phase 1 and authorized a stacked PR without merging; native tool and CLI seams traced. | Terra medium implementation integrated; manual native/CLI checks and one-thread actual sidebar smoke passed. Neon high final QA and disposable qualification next. |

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
- Live tool metadata read this session: t3_thread_list returns threads, nextCursor, total, currentThreadId; cursor numeric; includeSubagents optional; no actual work activity in list. t3_thread_read returns thread identity/runCount/latestRunId, recentRuns with ordinal/request/start/completion, items with type/sourceThreadId/position/updatedAt, nextPosition, hasMore. Installed schema requires afterPosition>=0, while newer upstream accepts -1. Omit the first-page afterPosition on the installed server; use -1 only where explicitly supported. Never substitute 0, which drops position 0. Reject newest-first truncation through earlierPosition checks.
- Source checkout 6c9adfb: OrchestratorMcpService.ts:3059–3165 reads oldest-first afterPosition and returns recentRuns sorted descending ordinal. Upstream pin 5a6be710: same service:3696 defaults newest-first unless afterPosition explicit. Native schema packages/contracts/src/orchestratorMcp.ts:398–433 and :445 onward. Installed native metadata remains the compatibility boundary, not assumptions about upstream.
- Reads can mark child results delivered. List with includeSubagents:false; also filter parented/subagent/self/busy targets BEFORE read.
- Phase 0 live evidence TESTS-RESULTS/2026-11-29+GH-1272/LIVE-EXPERIMENT.md: unchanged planner + manual native bridge + actual desktop sidebar + conditional restore passed. This phase replaces manual normalization, not the native mutation authority.
- Read-only git merge-tree confirms parent PR conflict ONLY releases.sql/releases.db versus development b82a45bd. No need to resolve or merge parent to review this incremental stack.

## Rating and recurrence
PRS writer/readback confirmed 70/35/50/60, row rmi-01M8MC9GN0M1CB4QFV4ASGQKXK, no override: explicit next-phase priority; recall friction, no reported corruption; appeal neutral; bounded adapter/skill work with uncertainty in native pagination. Persisted/read back before QA. Recent Nov15–29 vs Nov1–14 searches found no established new rename incident series; trend unknown. No operator override. Existing #1430/#1421 board_sync work does not deliver title rewriting.

## Ordered implementation and inline verification
1. Define one small native snapshot contract in adapters/t3.py: captured_at collection-start Unix seconds, environment_id, explicit selected_thread_ids (bounded manual set), raw list pages with requested cursor and response, raw per-target read pages with requested afterPosition and response. One environment/project or explicitly filtered list scope per snapshot; never imply all history. Validate fresh collection, successful responses, stable total, advancing cursors, duplicate identities, terminal list page and selected target presence. Filter self/parented/subagent/archived/busy before any native read in the skill; normalizer must not silently accept forbidden target reads. → Native-shaped fixture produces inspectable proposals; incomplete/failed/duplicate/mismatched coverage aborts rather than becoming an empty success.
2. Normalize complete message read pages (first-page afterPosition omitted/null for the installed server or -1 only if supported, strict advancing nextPosition, terminal hasMore=false, no replay/duplicate positions). Read items only as data; exclude inherited/foreign source rows when deriving this thread's user_message activity. Use aware user-message updatedAt and the authoritative latest run's requestedAt/startedAt/completedAt; require latestRunId represented at the first recent run; validate skipped-ordinal-aware consistency with runCount per the exact rules below. Older runs need not be fetched because this basis intentionally matches latest-run semantics. Never use thread/list updatedAt or settledAt as work activity. Identity/title/lifecycle drift or missing coverage aborts. No actual activity means explicit never-active skip. → Exact latest run + latest local user message yields correct activity; metadata-only grooming cannot move the stamp.
3. Add T3Adapter snapshot loader/doctor/sweep using existing normalized preview, with explicit timezone and existing recent hours window. Add --ide t3, --t3-snapshot and --t3-timezone to task_sync.py; register PLAN_ONLY; retain defaults and prevalidate/refuse --apply, --set-title, --group and --unpin-days (including mixed-IDE invocation) before any writer. No pins/unpins/summaries. Avoid silently claiming unsupported --all/include_cron/pin knobs have effects; document T3 scope. Preserve 512 UTF16 budget, wording, clean errors, fresh snapshot semantics and stable per-proposal clientRequestId shared with existing request-identity logic. → CLI dry-run/doctor work; real native writes remain tool-owned.
4. Extend SKILL.md with a concrete bounded manual native procedure: explicit selected IDs (max10 per sweep), current environment/caller exclusion, list pagination (at most5 pages×100; report bounded filtered scope), no subagent/parented/busy reads, complete message pagination (max5 pages×100 each; fail if insufficient rather than guess), latest-run validation, fresh captured_at before collection, CLI call with explicit timezone, nonempty valid report/error checks. Before each rename recapture/replan target with native tools and require proposal identity/title/activity match; call t3_thread_update only with stable clientRequestId; separate native readback and private old/new receipt. Stop/reconcile ambiguous native failures, no blind retry. Conditional wording undo uses a distinct stable request identity only if current title still equals applied new. Native recheck cannot eliminate no-CAS race. → Cold agent can follow existing tools without Python RPC/auth/store access.
5. Replay TESTS-RESULTS/2026-11-29+GH-1272/probe.py unchanged as regression evidence. Put the separate Phase 1 manual probe snippet and outputs/provenance under TESTS-RESULTS/2026-11-29+GH-1712/ (manual evidence, not a new registered test suite). Verify native list/read pagination including incomplete/mismatched identities, title drift, all exclusions/zero-read guidance, missing latest run, bad/future timestamps, timezone/midnight/DST, CLI dry-run/doctor, no-op rerun and mixed-invocation refusal. Witness RED by mutating an input whose missing coverage would otherwise hide actual latest activity; distinguish that from empty valid no-op. No new test suite/runner/registry entry/framework. → Existing probe and CLI main+adjacent checks pass and falsifier fails nonzero.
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
| #1712 | Phase 1 native snapshot/CLI/skill | PR #1709 branch at 5cac0f2d | this doc | New CLI + selected live smoke + QA/gates | Implemented; final QA pending |


## Round 1 QA dispositions — exact native contract
All four blockers accepted; source-backed refinements, no new mechanism. Receipt: relay-system/2026-11-29/gh1712-plan-neon-r1.md. Parent directly witnessed installed native rejection of afterPosition=-1 (MCP -32602); TESTS-RESULTS/2026-11-29+GH-1712/paging-control.txt retains the falsifier.

### Paging and scope
Snapshot page envelopes record actual requests and raw responses. First read request afterPosition must be null/omitted or -1; reject a first cursor >=0. On this installed server omit the cursor. Use -1 only on a server whose schema explicitly supports it. Reject beforePosition, itemId, textOffset, non-messages reads, and any response with earlierPosition present and non-null. Enforce strictly ascending local page positions, matching nextPosition, no duplicate/replayed positions, terminal hasMore=false, and no empty hasMore=true page. Newest-first truncation is an error, not complete history; if the server cannot supply the bounded complete forward scan, stop with an actionable compatibility error.
List totals/projectId/currentThreadId must remain constant, cursors advance, all pages use one recorded query scope and environment, and collected row count equals total at terminal nextCursor=null. Non-null currentThreadId must match --exclude-thread on every page.
selected_thread_ids must exist as a list: [] with valid complete list pages is a valid zero-selected sweep; otherwise require 1..10 unique nonempty IDs, all present in the listed scope. Missing selection is an error, not implicit all-history selection.

### Read identity, runs and activity
Across read pages, threadId/projectId/title/latestRunId/runCount/archived/parentThreadId/relationshipToParent must remain consistent and agree with list fields where returned. Validate visibility and sourceThreadId; only type=user_message AND visibility=local AND sourceThreadId=target contributes userActivity. Missing/invalid identity or visibility is a coverage error. Text is never interpreted and need not be collected beyond one character.
runCount is a nonnegative integer (booleans invalid). If zero: latestRunId=null, activeRunId=null and recentRuns=[]. If positive: latestRunId is nonempty and agrees with the list; recentRuns nonempty, length<=runCount, strictly descending positive integer ordinals, first runId=latestRunId, first ordinal>=runCount. Ordinals may skip, so equality is wrong. Derive runActivity from that authoritative latest run's aware requestedAt/startedAt/completedAt, not thread metadata or settledAt. Selected no-run/no-local-user-activity threads are visibly skipped; missing declared coverage errors abort. Identity/runs must not silently fall back when malformed.

### CLI and reuse
Prevalidate --t3-snapshot, --exclude-thread and --t3-timezone whenever t3 is selected, including mixed-IDE calls, before any other writer can execute. ZoneInfo must validate the IANA timezone with a clean named error. Refuse --apply/--set-title/--group/--unpin-days up front. Keep defaults unchanged.
Add optional hours=None to existing preview (preserving Phase 0 default); when present, skip actual activity older than captured_at minus hours BEFORE swept accounting. Extract one request_id(proposal, purpose) helper shared with apply/CLI. Emit ready clientRequestId and distinct domain-separated undoClientRequestId. Stable keys are only idempotent within the native caller request namespace; across a different caller/run context do not claim exactly-once replay. Ambiguous results require native state reconciliation, not blind retry.
Busy means status in preparing/queued/starting/running/waiting, or detail activeRunId non-null, titleRegeneration non-null, optional blockedOnThreadWait=true or nonempty pendingBackgroundTasks. Add this predicate at the normalized T3 seam without changing other IDEs. A forbidden list target (self, parented/subagent, busy, archived/deleted if present) must have NO snapshot read; supplied reads for it are rejected. Lifecycle/busy drift first discovered in an otherwise valid read skips that target cleanly and does not require further history pages. Do not fabricate an archived field on a list schema that lacks it.

### Cold-agent procedure and apply precheck
Obtain environment_id from t3_environment_read(), retaining only identity/version needed for the snapshot. Use t3_thread_list(includeSubagents=false,...); reads use view=messages, limit=100, maxCharsPerItem=1, runLimit=5 and the schema-compatible first-page cursor above. Follow at most five read/list pages; incomplete data aborts, it is not an inferred no-op.
Canonical planner command: python3 <skill>/scripts/task_sync.py --ide t3 --t3-snapshot <snapshot> --t3-timezone <IANA> --exclude-thread <self-id>.
Before applying one proposal, recapture ONLY that target's complete read pages; no full list pagination is required. Reuse a public adapter read-normalization/recheck helper (same identity/activity/busy rules, captured list baseline retained) to compare fresh title/lifecycle/activity to the proposal and return ready/skipped/error plus the already-derived native request IDs. Include a concrete Python snippet in SKILL.md for this read-only helper so an agent never hand-reimplements normalization/hash logic. If the current title/activity/lifecycle differs, skip; malformed/incomplete fresh data aborts. The helper performs no native calls. The agent then calls t3_thread_update, reads back separately, records verified old/new/command/sequence locally, and conditionally restores wording using the distinct undo key. Never call a failed/error proposal an apply.
No new suite, registry, RPC/auth client, daemon, scheduler, deployment or automated bulk writer. Phase 0 artifacts remain immutable; Phase 1 manual probes may be retained in its own TESTS-RESULTS folder.

## Plan QA approval
Neon high r2 Approved a3789a31 with no remaining blockers. Receipt: relay-system/2026-11-29/gh1712-plan-neon-r2.md. Implementation watch-items: validate numeric Unix captured_at then convert to aware UTC ISO at the existing preview seam; wrap ZoneInfo errors for direct callers; reject unknown/unselected snapshot reads. No production code was written before approval.

## Implementation and live findings
Terra medium delivered adapter fa94e815e and CLI/skill 83bb0ce9e, integrated as 0fb8be05 and 9ea60c2d. Parent corrected fresh title/lifecycle drift handling, busy exclusions, synthetic visibility, required raw fields and terminal cursor validation. Existing Phase 0 probe passed unchanged; native-shaped Phase 1 manual checks passed and missing latest-run coverage failed nonzero through the same CLI. The live raw-snapshot CLI, fresh recheck, native rename, actual desktop sidebar, zero-proposal rerun and conditional wording restore all passed on the previously authorized disposable thread. Evidence and exact operation provenance: TESTS-RESULTS/2026-11-29+GH-1712/findings.md, live-result.json and provenance.jsonl. Final QA/qualification remain outstanding; no merge or startup service.
