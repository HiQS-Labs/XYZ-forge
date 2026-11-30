# Independent plan QA — round 1
Model: gemini-4-neon; thinking_level: high. Reviewed preparation commit: 10b73754.
Input boundary: plan first, no author conversation history; source-backed validation followed the recorded paraphrase.

**Verdict: Changes requested**

Four concrete contract/specification gaps need tightening in [GH-1272-T3-NATIVE-SPIKE.md](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md) before Phase 0 implementation begins: T3's 512 UTF-16 code-unit + single-line title constraint vs `clean_base(max_length=None)`, the `t3_thread_read` child-delivery side effect when subagents are not filtered out, the fail-closed vs skip ambiguity for missing activity (plus unspecified `task_sync.py` / file layout), and naming the concrete acceptance falsifier + timezone injection seam.

---

## Plan-Only Comprehension (before supplementary source reads)

### What this proposes
This document proposes a three-phase plan to add T3 thread title date-prefixing to the existing `task-sync` skill using T3's built-in native rename command rather than direct SQLite writes, while scoping immediate implementation strictly to Phase 0. Phase 0 builds a reusable T3 snapshot planner alongside existing `task-sync` adapters (reusing `clean_base`, local date formatting, and report schema from `core.py`) paired with an injectable, narrow mock native transport and synthetic sidebar fixture whose rename/readback flow updates an observable sidebar label rather than merely incrementing a call counter. Phase 0 exercises dry-run, idempotence, same-operation retry, manual title drift before recheck, honest no-CAS race behavior, malformed/duplicate/truncated/empty inventory, self exclusion, long/unicode/HTML-looking titles, and local midnight/DST handling, recording manual evidence and a witnessed negative control under `TESTS-RESULTS/2026-11-29+GH-1272/` without adding a new test suite, runner, or gate. Findings from Phase 0 refine Phases 1 and 2 and land as one PR to `development`, deferring live native integration (Phase 1) and real-client conformance/scheduling (Phase 2) to separate future selection.

### How the existing system works per this document
Per this document, the existing `task-sync` skill centralizes base-title cleaning (`clean_base`), local date stamping (`local_stamp`), and report formatting in `skills/3-weekly/task-sync/scripts/core.py`, while `task_sync.py` dispatches per-IDE adapters (such as the read-only Codex snapshot planner) and refuses unsupported writes. On the T3 side (pinned to commit `5a6be7105c9981787f064b99473f13fbeb2b4e67`), `ProjectionStore.ts` canonically reads JSON and upserts title and JSON together, `Orchestrator.ts` executes native renames that set `titleRenamed`, cancel title generation, and mutate `updatedAt`, and `EventSink.ts` persists events before publishing sequence deltas consumed by `shellReducer.ts`. Meanwhile, `threadSort.ts` derives display activity from user and run timestamps rather than metadata `updatedAt`, and `threadMetadataMcp.ts` supports a stable `clientRequestId` for `t3_thread_update` without atomic expected-title compare-and-swap (CAS).

### What it's not
It is not a direct SQLite writer, a live T3 title mutator, a T3 fork feature, a real app server, a React sidebar replica, a new daemon or scheduler, a pins/groups manager, a Flightdeck change, or the standalone horizontal-history app (#1704). It is also not a new test suite, `validate.sh` registry entry, gate/runner machinery, or fuzzing framework, and Phase 0 explicitly does not prove live native-server contract conformance, T3 access checks/locking, atomic CAS race immunity, or real web/desktop/mobile UI behavior.

---

## Source, Policy & Complexity Verification

- **Pinned T3 citations verified accurate:** Checkout `T3 source checkout` `HEAD` is older (`6c9adfb273`), and all six citations in [GH-1272-T3-NATIVE-SPIKE.md](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L37-L42) match exact lines at `5a6be7105c9981787f064b99473f13fbeb2b4e67`:
  - `apps/server/src/orchestration-v2/ProjectionStore.ts:3992` (`readCanonicalProjection` reads `payload_json`) and `:2589` (`thread.metadata-updated` upserts `title` and `payload_json` at `:2599-2615`).
  - `apps/server/src/orchestration-v2/Orchestrator.ts:5338` (`titleRenamed: true`), `:5386-5387` (`titleRegeneration: null`), `:5389` (`updatedAt: now`).
  - `apps/server/src/orchestration-v2/EventSink.ts:526-539` (persist/apply then publish).
  - `packages/client-runtime/src/state/shellReducer.ts:234-270` (`event.sequence <= sequence` guard and `thread.updated`/`thread.removed` deltas).
  - `packages/client-runtime/src/state/threadSort.ts:41-59` (`resolveThreadActivityTimestamp` prefers `latestUserMessageAt` and `latestRun.{requestedAt,startedAt,completedAt}`, falling back to `updatedAt` at `:59`).
  - `packages/contracts/src/threadMetadataMcp.ts:46-57` (`ThreadMetadataMcpUpdateInput` has `clientRequestId`, no expected-title CAS).
- **Forge policy & PDDA checks:**
  - Complies with [AGENTS.md](AGENTS.md#L166-L173) (GH-831: no new `test/` suite, `validate.sh` entry, or gate/runner machinery; manual verification retained under `TESTS-RESULTS/2026-11-29+GH-1272/` with `provenance.jsonl`).
  - [utils/ci-route.sh](utils/ci-route.sh#L67-L68) routes `skills/3-weekly/task-sync/` as Tier 1 (`small`), matching proportionate qualification in [ROUTER.md](ROUTER.md#L124-L132).
  - Read-only PDDA checks (`frontmatter`, `status-table`, `hardcoded-paths`, `roadmap-coverage`) pass with `0 errors, 0 warns`; PRS `roadmap_items` row for `1272` already records `65/35/50/70` in `In progress`.
- **Commensurate complexity grade:** **Appropriate (`effort: 2 / complexity: 2 / risk: 2`)** — stdlib Python planner reusing [`core.py`](skills/3-weekly/task-sync/scripts/core.py), narrow injectable mock transport + plain rendered rows/HTML sidebar fixture (no server/React replica), manual evidence under `TESTS-RESULTS/`, and strict Phase 0 scope (no live title mutations, SQLite writes, or scheduler changes).
- **Mock conformance limit:** Correctly stated in [GH-1272-T3-NATIVE-SPIKE.md](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L31) and [L59](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L59): the Phase 0 mock verifies our planner/consumer invariants against synthetic semantics only and **cannot prove live T3 server contract conformance, access/capability enforcement, locking, or real web/desktop/mobile UI behavior**.

---

## Blocking Findings (Changes Requested)

### 1. Title length & single-line contract mismatch (`clean_base(max_length=None)` breaks native `t3_thread_update` limits)
- **Plan:** [GH-1272-T3-NATIVE-SPIKE.md:52](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L52) specifies `clean_base(max_length=None)`, and [:54](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L54) tests `"long/unicode/HTML-looking titles"`.
- **Source evidence:**
  - `packages/contracts/src/threadMetadataMcp.ts:29-31` (at `5a6be7105c9981787f064b99473f13fbeb2b4e67`) enforces `ThreadMetadataTitle = TrimmedNonEmptyString.check(Schema.isMaxLength(512))` — JS `.length` counts **UTF-16 code units** (astral emoji = 2 units).
  - `apps/server/src/mcp/ThreadMetadataMcpService.ts:74` + `apps/server/src/mcp/firstLineTitle.ts:2-6` normalizes rename input with `firstLineTitle(...)` (first non-empty line split on `[\r\n\u2028\u2029]`, trimmed), whereas [`clean_base`](skills/3-weekly/task-sync/scripts/core.py#L72-L90) collapses all `\s+` across lines and performs no length cap when `max_length=None`.
- **Required change:** Specify how the T3 planner enforces the 512 UTF-16 code-unit ceiling (e.g., pass `clean_base(title, max_length=None)` for general wording preservation, then bound/truncate or explicitly skip/reject when `f"{stamp} {base}"` exceeds 512 UTF-16 code units) and validate `TrimmedNonEmptyString` / `<= 512` UTF-16 units / `firstLineTitle` in the mock `t3_thread_update` boundary so the `"long/unicode"` check cannot pass with payloads native T3 would reject.

### 2. Missing subagent exclusion before `t3_thread_read` (non-readonly side effect) & settled native inventory answer
- **Plan:** [GH-1272-T3-NATIVE-SPIKE.md:52](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L52) lists skips (`self, archived/deleted, unsupported/missing activity`) and [:74](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L74) asks `"Can native inventory supply actual activity without extra reads?"`.
- **Source evidence (at `5a6be7105c9981787f064b99473f13fbeb2b4e67`):**
  - `packages/contracts/src/orchestratorMcp.ts:398-433` (`OrchestratorMcpThreadListItem`) exposes only `createdAt`, `updatedAt`, `settledAt`, `snoozedUntil` — **no** `latestUserMessageAt` or `latestRun`. Because `Orchestrator.ts:5389` mutates `updatedAt` on rename, `t3_thread_list` **cannot** supply actual turn/run activity; extra `t3_thread_read` calls (`orchestratorMcp.ts:542-550`, returning `recentRuns` + `items`) are required.
  - `apps/server/src/mcp/OrchestratorMcpService.ts:3608` defaults `t3_thread_list` to `includeSubagents: input.includeSubagents !== false` (subagents included by default).
  - `apps/server/src/mcp/toolkits/orchestrator/tools.ts:254, 263` marks `t3_thread_read` **`Tool.Readonly: false`** because **"Reading a child's final result marks it delivered."**
- **Required change:** Record the source-verified answer to [:74](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L74) and require the Phase 0 list/planner boundary to pass `includeSubagents: false` (and skip any row with `relationshipToParent == "subagent"` / `parentThreadId != null` **before** any `t3_thread_read`), so the reusable Phase 0→1 boundary cannot silently mark undelivered delegated child results as delivered.

### 3. Ambiguous fail-closed vs skip policy for missing activity, plus unspecified file layout & `task_sync.py` CLI scope
- **Plan:** [GH-1272-T3-NATIVE-SPIKE.md:52](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L52) says `"skip self, archived/deleted, unsupported/missing activity; reject malformed/duplicate/truncated inventory"`, while [:54](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L54) says `"unsafe preconditions make zero calls"` and [:71](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L71) says `"Disable/remove the opt-in spike/planner to undo Phase 0"`.
- **Source evidence:**
  - [`core.py:4-6`](skills/3-weekly/task-sync/scripts/core.py#L4-L6), [`CodexAdapter.sweep`](skills/3-weekly/task-sync/scripts/adapters/codex.py#L96-L98), and [`ClaudeCloudAdapter.sweep`](skills/3-weekly/task-sync/scripts/adapters/claude.py#L344-L346) raise [`AdapterError`](skills/3-weekly/task-sync/scripts/core.py#L27-L28) (fail closed, zero proposals/writes) on missing or future activity timestamps for eligible threads.
  - [`task_sync.py:37-39, 172, 227-240`](skills/3-weekly/task-sync/scripts/task_sync.py#L37-L39) registers `ADAPTERS` / `PLAN_ONLY` and keeps `skills/3-weekly/task-sync/` Skills Army HQ-deployable.
- **Required change:**
  1. Disambiguate **skip** vs **fail-closed `AdapterError`**: e.g., explicitly *skip* self, subagents, archived/deleted, bare-date-only titles, or threads with zero user messages & zero runs (never falling back to metadata `updatedAt` per `threadSort.ts:59`); *abort (`AdapterError`, zero calls)* on missing/unparseable/future activity for an eligible active thread, stale snapshot (`captured_at`), duplicate `(environmentId, threadId)`, or truncated pagination (`nextCursor != null` or row count mismatch against `total`).
  2. Name exact Phase 0 file targets and CLI scope: state clearly whether `task_sync.py` adds opt-in `--ide t3` under `PLAN_ONLY` (preserving default `--ide zcode,agy` and refusing `--apply`/`--set-title`/`--group`/`--unpin-days`) or leaves `task_sync.py`/`SKILL.md` untouched in Phase 0, and keep synthetic mock fixtures/HTML renderer cleanly separated from production adapter logic (e.g., reusable planner + transport interface in `skills/3-weekly/task-sync/scripts/adapters/t3.py`, mock fixture/probe runner under `TESTS-RESULTS/2026-11-29+GH-1272/` or a clearly isolated opt-in spike module).

### 4. Name the concrete acceptance falsifier, observable sidebar readback assertion, retry/race split, and timezone injection seam
- **Plan:** [GH-1272-T3-NATIVE-SPIKE.md:52-55](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L52-L55) says `"a controlled broken update fails observable sidebar/readback acceptance"` and `"Use explicit timezone and fixed captured_at/current clock"`.
- **Source evidence:**
  - [AGENTS.md:126-135](AGENTS.md#L126-L135) requires a concrete witnessed red control proving the acceptance check can fail, plus nonempty-evidence checks.
  - [`core.py:36-65`](skills/3-weekly/task-sync/scripts/core.py#L36-L65) (`utc_text_to_local_dt`) hardcodes host-local `.astimezone()` with **no `tz` parameter**, whereas [`local_stamp(dt)`](skills/3-weekly/task-sync/scripts/core.py#L31-L33) formats whatever timezone `dt` already carries.
  - `apps/server/src/mcp/ThreadMetadataMcpService.ts:44-61, 153-199` derives `CommandId` from `(scope.requestNamespace, threadId, action, clientRequestId)` for same-operation retry idempotency, while `packages/client-runtime/src/state/shellReducer.ts:234-248` ignores deltas with `event.sequence <= snapshot.snapshotSequence`.
- **Required change:**
  1. Name the **actual acceptance falsifier** in Step 3/4: run the exact same sidebar/readback verifier against a controlled broken transport/reducer that returns rename success and increments the call counter, but either (a) fails to publish/apply a strictly advancing `sequence` delta (`shellReducer.ts:234`) so the rendered sidebar row/HTML text still shows the old title, or (b) drops HTML escaping on an HTML-looking title — and witness a non-zero RED failure on observable sidebar readback (with nonempty diff/log retained in `TESTS-RESULTS/2026-11-29+GH-1272/`).
  2. Explicitly distinguish the three concurrency/idempotence scenarios in Step 3: (a) **same-operation retry** with identical `clientRequestId` (dedupes without incrementing sequence or double-stamping), (b) **post-apply rerun** (re-reading updated sidebar yields `0` proposals and `0` calls), and (c) **no-CAS race** (manual rename lands *between* recheck and `t3_thread_update`; update overwrites it and receipt/readback explicitly reports the concurrent title mismatch/loss rather than claiming CAS protection).
  3. Call out the timezone seam in Step 1/3: convert aware UTC ISO timestamps using explicit stdlib `zoneinfo.ZoneInfo` before calling [`core.local_stamp`](skills/3-weekly/task-sync/scripts/core.py#L31-L33) (do not call host-local `core.utc_text_to_local_dt()` unmodified), and exercise both a local midnight rollover (e.g., UTC date `D+1` vs local date `D`) and a DST transition boundary (spring-forward / fall-back).

---

## Non-Blocking Hygiene Notes

1. **[GH-1272-T3-NATIVE-SPIKE.md:47](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L47):** Still reads `"Proposed 65/35/50/70 ... to be read back from PRS before plan QA."` Since `releases.db` already stores `65/35/50/70` (`In progress`), update to record the confirmed PRS readback.
2. **[GH-1272-T3-NATIVE-SPIKE.md:43](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L43):** Phrase `"retained in TESTS-RESULTS provenance"` in future tense (`will be retained in TESTS-RESULTS/2026-11-29+GH-1272/provenance.jsonl`), since that directory does not exist yet on commit `10b73754`.
3. **[GH-1272-T3-NATIVE-SPIKE.md:38-42](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L38-L42):** Optionally include repo-relative paths (`apps/server/src/orchestration-v2/ProjectionStore.ts`, etc.) alongside the basenames for unambiguous future re-verification.
