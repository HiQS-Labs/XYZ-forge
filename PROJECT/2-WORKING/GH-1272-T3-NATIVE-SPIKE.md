---
gh_issue: 1272
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1272
title: T3 native rename spike
status: Phase 0 — QA and qualification passed; publication pending
created: 2026-11-29
updated: 2026-11-29
owner: Codex
goal: Prove a reusable Task Sync planner against synthetic T3 sidebar and native rename semantics.
doc_type: project
effort: 2
complexity: 2
risk: 2
phases: 3
---
# T3 native rename spike

## Status

| What was just completed | What's next |
|---|---|
| Phase 0 built by Terra medium; Neon high final QA r2 Approved 175d7053; PASS and RED evidence retained; Phase 1/2 refined. | Open reviewed Phase 0 PR to development after checked pre-push documentation gate. Phase 1/2 remain deferred. |

## Table of contents
1. [Phase 0 — reusable technical spike](#phase-0--reusable-technical-spike)
2. [Phase 1 — native integration refinement](#phase-1--native-integration-refinement)
3. [Phase 2 — dogfood and conformance](#phase-2--dogfood-and-conformance)

## Requirement and smallest viable bet
Outcome: safely preview and verify date-prefixed existing T3 thread titles using T3's built-in rename command, without direct SQLite writes.
The operator explicitly requested a mock sidebar harness. Build a small synthetic native-tool fixture and reuse the existing task-sync core, rather than reproducing T3's orchestrator or starting a real server. Phase 0 proves our consumer's assumptions against the mock; it does not establish real UI or native-server conformance.
Reversibility: Easy for fixture/planner code; live renames have persistent timestamp/generation effects and are excluded from Phase 0. No new source of truth.

## Recon
Forge base: dffac3893fdd5d2c13b0c40800cfeb0292e5fbe0.
Existing core owns clean_base/local_stamp/report shape in skills/3-weekly/task-sync/scripts/core.py. Existing Codex adapter is a read-only snapshot planner; task_sync.py dispatches adapters and refuses unsupported writes. Extend this pattern, preserve existing adapters.
T3 source pin 5a6be7105c9981787f064b99473f13fbeb2b4e67:
- ProjectionStore.ts:3992 canonical reads JSON; :2589 upserts title and JSON together.
- Orchestrator.ts:5338 native rename sets titleRenamed; :5386 cancels generation; :5389 changes updatedAt.
- EventSink.ts:526–539 persists then publishes; shellReducer.ts:234–270 consumes sequence deltas.
- threadSort.ts:41–59 display activity includes user and run timestamps. Do not use metadata updatedAt to manufacture fresh work.
- threadMetadataMcp.ts:46–57 has stable clientRequestId, no atomic expected-title CAS.
Full prior research is attached in the issue and will be retained in TESTS-RESULTS/2026-11-29+GH-1272/provenance.jsonl before citing it as implementation evidence.
Prior-art scan returned unrelated merged fixes #1318/#1430/#1421; inspected scopes concern due probes and board_sync, not title rewriting. No delivered T3 rewriter found. No matching task-sync lesson cue found.

## Rating and recurrence
PRS readback confirmed 65/35/50/70 (priority/severity/appeal/cheapness), no override; owned row rmi-01M8K5N3RF3799VWCJZQFNE2XN.
Priority reflects explicit requested spike; severity is historical recall friction, not crash/corruption; appeal neutral. Cheapness assumes a bounded stdlib prototype and shared core reuse. Search window Nov 15–29 versus Nov 1–14 returned no established recurring rename defect; unrelated board_sync/factory issues do not count as incidents. Trend unknown. No operator score override.

## Phase 0 — reusable technical spike
Implementation target: existing task-sync skill, not t3code-fork. Terra medium builds after Agy Neon 4 high approves the plan.
1. Add a small reusable T3 snapshot planner beside the existing adapters, sharing clean_base(max_length=None), local date formatting and report schema. Use explicit timezone and fixed captured_at/current clock for deterministic preview. Include environment + thread identity, original title and actual activity in each proposal. Preserve base wording; skip self, subagents/parented threads, archived/deleted, bare-date-only titles and positively known never-active threads. Missing, unparseable or future actual activity on an eligible thread aborts the whole preview with AdapterError and zero proposals; do not hide malformed/duplicate/truncated inventory as success. Successful empty inventory is explicit no-op, failed inventory is error. → expect proposals are inspectable and no write occurs.
2. Add a narrow mock native transport/sidebar-state fixture, with synthetic rows and read/list/rename operations shaped after built-in tool inputs; include stable request identities, sequenced sidebar updates and a minimal visible sidebar representation (plain rendered rows/HTML fixture is sufficient; no React replica). Inject transport so Phase 1 can reuse planner/application orchestration without replacing business logic. Do not pretend mock validation implements actual T3 access checks or locking. → expect rename/readback through mock changes the mock sidebar label, not just a call counter.
3. Exercise dry-run, successful rename/readback, rerun idempotence, same-operation retry, a manual title change before recheck, stale activity/date selection, self exclusion, missing/malformed inventory, empty success, long/unicode/HTML-looking titles, and local midnight/DST date handling. Model the no-CAS race honestly: a change between recheck and mutation can still lose; do not report atomic protection. Retain old/new receipts privately for real data later; fixtures are synthetic. → expect repeat run makes zero proposals, unsafe preconditions make zero calls, a controlled broken update fails observable sidebar/readback acceptance.
4. Record commands, nonempty outputs, falsifier/red results and limits as manual checks under TESTS-RESULTS/2026-11-29+GH-1272/ with provenance.jsonl. Reuse existing functional battery format; no new test suite, validate registry entry, gate/runner machinery, fuzzing or framework. → expect main path and adjacent rerun pass with witnessed negative control.
5. Write spike findings back here, refine Phase 1/2 and identify reusable code. Run Agy Neon 4 high final QA, fix bounded findings, qualify final revision under Forge policy, publish one PR to development. → expect reviewed Phase 0 plus explicit later-phase handoff.

### Phase 0 QA gate
Native-only mutation design; real core reused; mock sidebar consumer actually changes; repeated preview/application stable; malformed/stale input cannot create calls; no live I/O/scheduler/SQL; Phase 1/2 updated from findings. Source contract conformance and actual UI effects remain unverified until Phase 1/2. Independent plan and final QA required; deterministic checks do not replace them.

## Phase 1 — native integration refinement
Execution now selected in #1712, with canonical Phase 1 detail in [GH-1712-T3-NATIVE-WORKFLOW.md](GH-1712-T3-NATIVE-WORKFLOW.md); stacked on PR #1709 without merge.
After Phase 0 findings and separate selection: confirm deployed T3 version and native list/read pagination/activity contract; refine reusable snapshot adapter/application boundary for bounded manual use of t3_thread_update. Re-read title/activity before each rename; stable per-operation clientRequestId. Do not claim no-CAS race solved. If strict protection is required, propose native contract precondition separately. No bulk rename or scheduler authorized by Phase 0.
QA gate: one explicitly selected disposable native thread rename/readback and conditional wording undo, with version-specific semantics and main/adjacent evidence. Undo cannot restore updatedAt/titleRenamed/generation state.

## Phase 2 — dogfood and conformance
After Phase 1 qualification: bounded real-client web/desktop/mobile checks, source contract conformance and scoped review/dogfood findings. Validate last-activity semantics, retention/pagination limits and manual title coexistence. Reuse existing native scheduler only after verified manual operation and explicit operational selection.
QA gate: distinguish synthetic, source-backed and real-client evidence; no invented coverage. The current spike is not long-horizon marathon proof.

## Non-goals and rollback
No direct SQLite writer, live title mutation, app server, new daemon/scheduler, pins/groups, T3 fork feature, provider implementation, Flightdeck changes or horizontal app build.
Disable/remove the opt-in spike/planner to undo Phase 0; synthetic artifacts affect no app state. Phase 1 conditional native undo restores wording only.

## Open technical decisions for QA
Source confirms native list rows lack latestUserMessageAt/latestRun (packages/contracts/src/orchestratorMcp.ts:398–433); bounded native reads are required for actual activity. Phase 0 uses normalized synthetic input and must not call it exact native output. Is a second live read enough for the operator's eventual concurrency envelope? No-CAS remains explicit. Does the mock exercise observable labels rather than validating itself? Check input/output separately.

## Related intake
Standalone horizontal-history companion: https://github.com/HiQS-Labs/XYZ-forge/issues/1704
Flightdeck prior art: https://github.com/HiQS-Labs/XYZ-forge/issues/494


## Plan QA round 1 dispositions and implementation precision
All four findings are accepted at their original blocking scope; no new policy or framework is introduced. Round 1 receipt: relay-system/2026-11-29/gh1272-plan-neon-r1.md. Revised plan requires fresh independent approval before code.

- Title contract: use core.clean_base(max_length=None) for existing title semantics. Skip any proposed prefixed title exceeding 512 UTF-16 code units; do not truncate the descriptive text. Mock rename validates nonempty trimmed input, paired Unicode surrogates and 512 UTF-16 units, then normalizes the first nonempty line split on CR/LF/U+2028/U+2029, matching the source. Add boundary/emoji and multiline probes. Renderer must HTML-escape titles.
- Inventory/read semantics: request includeSubagents:false and additionally filter relationshipToParent=subagent or parentThreadId non-null before any read. Child-result delivery is an actual read side effect, not speculative risk. Model includeSubagents:false in the mock and assert no excluded-row read occurs. Never-active means explicit empty user/run activity; missing coverage is an error. Native exact pagination/read extraction remains Phase 1, not invented as Phase 0 conformance.
- Files/CLI: reusable normalized snapshot planner/application orchestration goes in skills/3-weekly/task-sync/scripts/adapters/t3.py; no live transport implementation. Synthetic transport/sidebar fixture is an isolated opt-in scripts/t3_spike.py module within that skill. Leave task_sync.py, its ADAPTERS/PLAN_ONLY, existing adapters and SKILL.md unchanged in Phase 0. Manual probe commands/source and output belong under TESTS-RESULTS/2026-11-29+GH-1272/, without a new suite/runner/registry entry. Input explicitly distinguishes successful empty inventory from failed read; fail on duplicate (environmentId,threadId), stale captured_at (>300 seconds), incomplete/truncated coverage. Use injected now and ZoneInfo(timezone) to convert aware activity timestamps before core.local_stamp; do not change core.utc_text_to_local_dt.
- Observable falsifier: run the same readback/sidebar-label verifier on a controlled mock that returns rename success but omits advancing/applying its sidebar event. It must fail nonzero because visible text stays old, with nonempty RED output retained. Normal path must pass the exact verifier. HTML-looking title stays escaped in the rendered fixture.
- Retry/rerun/race distinction: identical clientRequestId retry returns the same operation outcome with one mutation/sequence; new preview after successful application emits zero proposals and zero further rename calls. A manual title change before recheck skips the target. A deliberately interleaved manual change after recheck can be overwritten because no CAS exists. The probe knows this interleaving and records the loss; the application must NOT claim it can detect a hidden race solely from its readback. Keep runtime receipts honest about that limitation.
- Dates: inject fixed now and explicit America/Los_Angeles ZoneInfo; verify UTC-vs-local midnight plus spring-forward/fall-back timestamps. Work activity comes from actual user/run evidence, never rename-updated metadata.

## Plan QA approval
Neon high round 2 Approved dd0cb55d with zero remaining blockers. Receipt: relay-system/2026-11-29/gh1272-plan-neon-r2.md. ClientRequestId paired-surrogate validation applies at its native 256 UTF-16-unit boundary; title encoding rejects lone surrogates cleanly without claiming an extra native title schema check.

## Phase 0 findings (memory injection before final QA)
Builder commit 1014f11284e3f3f298fa53159d785a516b553a0c integrated as 223d3e52. Reusable code: adapters/t3.py preview + apply with injected transport; t3_spike.py synthetic mock/escaped sidebar verifier. Existing core, CLI, adapters and SKILL.md are unchanged.
Parent smoke: python3 TESTS-RESULTS/2026-11-29+GH-1272/probe.py exited 0; identical invocation with --red exited 1 at sidebar-event assertion. The mock returns success and changes its source row even in RED, so the separate rendered-sidebar assertion detects absent consumer delivery. Evidence is synthetic and source-backed only; real transport, paging, authority/access and UI remain unverified.
Retry uses stable operation identities; rerun gives zero proposals. Pre-recheck manual drift skips; deliberately injected post-recheck manual drift loses and cannot be detected by ordinary readback. Dates use actual activity and explicit ZoneInfo; no metadata updatedAt fallback. Native title budget requires skipping oversize prefixed titles rather than truncating wording.
Phase 1 refinement: keep reusable preview/application functions but implement a native inventory/read adapter separately. Native list lacks activity, and reads can deliver child results: request includeSubagents:false, filter parented rows before reads, confirm pagination/coverage/deployed contract and preserve no-CAS limitation. Scope an explicitly selected disposable native thread before any real bulk operation. Application readback/receipt and access behavior must be qualified against the real transport, not inferred from this mock.
Phase 2 refinement: dogfood native event delivery/refetch and real web/desktop/mobile sidebar labels. Distinguish metadata recency from work dates and test manual-title coexistence. Keep scheduler installation separate from synthetic acceptance; retain conditional wording-only undo limits.
Lesson verdict: NO_ENTRY. One synthetic run supports this spike's acceptance, not a generalized operational lesson; no production behavior has been observed.

## Final QA round 1 dispositions
Accepted all four original findings: lifecycle drift recheck now skips newly archived/deleted/parented/subagent rows in preview read and apply; incomplete activity coverage raises AdapterError consistently. Parent first witnessed old code rename an archived target (calls=1); lifecycle-before.txt retains RED. Same manual probe now asserts zero rename calls after correction.
False-positive activity controls were replaced with isolated invalid/naive/future cases asserting the specific error, explicit missing keys and never-active metadata exclusion. DST examples now distinguish UTC/fixed PST/fixed PDT from ZoneInfo. Emoji 512/514-unit boundaries, all zero-read exclusions, read failure/drift and lifecycle changes are checked. Keyed rendered rows prevent a same-title sibling masking lost target events, and HTML positive/negative assertions verify escaping. Counters no longer count oversize skipped rows as swept.
Evidence revision2-pass.txt and revision2-red.txt replace the earlier outputs as current acceptance evidence; earlier artifacts remain historical, with the limits identified by QA. One shared exclusion predicate is used; no new runner/suite/framework was added. Receipt: relay-system/2026-11-29/gh1272-final-neon-r1.md. Pending fresh final QA approval.

## Final QA approval
Neon high round 2 Approved code/evidence commit 175d7053aab56b25cf457f17d799f547c520dd08, no remaining findings. Receipt: relay-system/2026-11-29/gh1272-final-neon-r2.md. This receipt/status-only tail does not change reviewed implementation. Qualification remains pending at preparation time.

## Qualification
Disposable full-clone Small gate passed 75/75 (Python layer 21/21), exit 0 at d378a99d; PDDA passed with no errors and 55 existing warnings. HEAD/core.bare/remotes/local user.email unchanged before/after. Retained qualification-small.txt, qualification-pdda.txt and qualification-identity.json under TESTS-RESULTS/2026-11-29+GH-1272/. This documentation/evidence-only tail leaves approved code unchanged; final push must pass the repository docs gate on its exact commit. No merge or promotion is authorized or claimed.

## Follow-up live experiment — 2026-11-29
At the operator's request, one disposable top-level T3 thread was exercised with the unchanged Phase 0 planner and a manually normalized real native-read snapshot. Native rename returned sequence 350462; separate native read and the running desktop app's actual sidebar accessibility tree showed the proposed stamped title. Native restore returned sequence 350487; both native read and the actual sidebar confirmed original wording. No direct SQL, bulk rename or scheduler was used. Evidence: TESTS-RESULTS/2026-11-29+GH-1272/LIVE-EXPERIMENT.md and live-result.json, with provenance.
This establishes a bounded real desktop rename/propagation/wording-restore path beyond synthetic acceptance. Phase 1 still needs automated native inventory/pagination/activity extraction and application/receipt integration; Phase 2 still needs broader real-client, concurrency and operational qualification. Startup/recurring operation remains absent. Metadata timestamps were advanced by undo, not restored.

## Phase 1 bounded native smoke update
GH-1712 now normalizes raw native list/read snapshots through the existing CLI. The one-thread installed-server smoke verified native rename and actual desktop sidebar, a zero-proposal rerun and conditional wording restore; evidence is TESTS-RESULTS/2026-11-29+GH-1712/findings.md with provenance.jsonl. Phase 1 final QA/qualification are pending. Phase 2 should reuse this planner for bounded multi-target/client/compatibility and recovery qualification. A standalone authenticated client or startup scheduler remains a separate product choice, not an implicit part of the native-tool workflow.

## Merge evidence

- PR #1709 merged 2026-11-30 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
