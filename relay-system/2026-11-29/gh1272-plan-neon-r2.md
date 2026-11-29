# Independent plan QA — round 2
Model: gemini-4-neon; thinking_level: high. Reviewed commit: dd0cb55d.

**Verdict: Approved** — all four Round 1 blockers in [gh1272-plan-neon-r1.md](relay-system/2026-11-29/gh1272-plan-neon-r1.md) are resolved in [GH-1272-T3-NATIVE-SPIKE.md](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md) (`dd0cb55d`). Zero remaining blockers; Phase 0 is ready for Terra medium implementation.

---

### Document Summary (Read Before Supplementary Source)

- **What this proposes:** Build a Phase 0 offline technical spike inside `skills/3-weekly/task-sync/` consisting of a reusable normalized T3 snapshot planner and application orchestrator (`scripts/adapters/t3.py`) paired with an isolated opt-in synthetic native transport and minimal rendered sidebar fixture (`scripts/t3_spike.py`). Exercise preview, rename/readback, idempotence, retry, error/malformed-inventory aborts, Unicode/multiline/HTML title handling, local midnight/DST stamping, honest no-CAS race interleaving, and a witnessed RED falsifier, capturing manual verification commands, nonempty outputs, and `provenance.jsonl` under `TESTS-RESULTS/2026-11-29+GH-1272/`, then write findings back to refine Phase 1/2 before publishing one PR to `development`.
- **How the existing system works per document:** In `XYZ-forge`, `skills/3-weekly/task-sync/scripts/core.py` owns `clean_base`, `local_stamp`, `utc_text_to_local_dt`, and the report schema, while `task_sync.py` dispatches adapters (with `ADAPTERS`/`PLAN_ONLY`) and refuses unsupported writes; the Codex adapter is a read-only snapshot planner. In T3 (pinned `5a6be7105c9981787f064b99473f13fbeb2b4e67`), `ProjectionStore.ts` canonically reads JSON and upserts title + JSON together; `Orchestrator.ts` native rename sets `titleRenamed`, cancels title generation, and updates `updatedAt`; `EventSink.ts` persists then publishes sequenced deltas consumed by `shellReducer.ts`; `threadSort.ts` derives display activity from user/run timestamps (not metadata `updatedAt`); `threadMetadataMcp.ts` supports stable `clientRequestId` without expected-title CAS; and `packages/contracts/src/orchestratorMcp.ts` list rows lack `latestUserMessageAt`/`latestRun`, requiring bounded reads (where reading subagents has a real child-result delivery side effect).
- **What it's not:** Not a direct SQLite writer, live T3 rename/network client, app server, React sidebar replica, `task_sync.py` / `SKILL.md` / existing-adapter edit, new test suite/runner/`validate.sh` registry entry, daemon/scheduler, bulk renamer, CAS-protected update, Flightdeck/T3-fork change, horizontal-history app (#1704), or Phase 1/2 live-server/UI conformance proof.

---

### Round 2 Adjudication of the Four Original Blockers

1. **Title length & single-line contract — Resolved**
   - [GH-1272-T3-NATIVE-SPIKE.md](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L84) locks `core.clean_base(max_length=None)` ([`clean_base`](skills/3-weekly/task-sync/scripts/core.py#L72-L90)), skips any proposed prefixed title exceeding 512 UTF-16 code units without truncating descriptive text, validates nonempty trimmed input + 512 UTF-16 code units and applies `firstLineTitle` (`CR/LF/U+2028/U+2029`) in the mock rename boundary, adds boundary/emoji + multiline probes, and requires HTML-escaping in the rendered sidebar fixture.
   - Matches pinned T3 source `5a6be7105c9981787f064b99473f13fbeb2b4e67` (`packages/contracts/src/threadMetadataMcp.ts:29-31`, `apps/server/src/mcp/firstLineTitle.ts:2-6`, `apps/server/src/mcp/ThreadMetadataMcpService.ts:74`).

2. **Subagent exclusion before `t3_thread_read` & settled native inventory answer — Resolved**
   - [GH-1272-T3-NATIVE-SPIKE.md](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L52), [L74](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L74), and [L85](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L85) record the source-backed answer (`OrchestratorMcpThreadListItem` at `packages/contracts/src/orchestratorMcp.ts:398-433` omits `latestUserMessageAt`/`latestRun`), require `includeSubagents:false` plus pre-read filtering on `relationshipToParent=subagent` or non-null `parentThreadId` (matching `orchestratorMcp.ts:426-427`), and assert in the mock that no excluded-row read occurs (avoiding the `Tool.Readonly: false` child-result delivery side effect).

3. **Fail-closed vs skip policy, exact file layout, and `task_sync.py` CLI scope — Resolved**
   - [GH-1272-T3-NATIVE-SPIKE.md](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L52) and [L85-L86](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L85-L86) cleanly separate:
     - **Skip:** self, subagents/parented threads, archived/deleted, bare-date-only titles, positively known never-active threads (explicit empty user/run activity), and proposed titles >512 UTF-16 code units.
     - **Explicit no-op:** successful empty inventory (distinct from failed read).
     - **Abort (`AdapterError`, zero proposals/calls):** failed inventory/read, missing/unparseable/future actual activity on an eligible thread, missing activity coverage, duplicate `(environmentId, threadId)`, stale `captured_at` (>300s), and incomplete/truncated coverage — matching [`core.AdapterError`](skills/3-weekly/task-sync/scripts/core.py#L27-L28) and [`CodexAdapter`](skills/3-weekly/task-sync/scripts/adapters/codex.py#L30-L98).
   - File layout and CLI boundaries are unambiguous: reusable planner/orchestration in `skills/3-weekly/task-sync/scripts/adapters/t3.py`, isolated synthetic transport/sidebar fixture in `skills/3-weekly/task-sync/scripts/t3_spike.py`, manual evidence under `TESTS-RESULTS/2026-11-29+GH-1272/`, and [task_sync.py](skills/3-weekly/task-sync/scripts/task_sync.py#L37-L39), existing adapters, [core.py](skills/3-weekly/task-sync/scripts/core.py), and `SKILL.md` untouched in Phase 0.

4. **Concrete observable falsifier, retry/rerun/race split, and timezone injection seam — Resolved**
   - **Observable falsifier ([L87](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L87)):** Runs the exact same sidebar/readback verifier against a controlled broken mock that returns rename success without advancing/applying its sidebar event, requiring a nonzero RED failure with nonempty output retained while the normal path passes the same verifier and keeps HTML-looking titles escaped.
   - **Honest no-CAS race & idempotence split ([L88](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L88)):** Clearly separates identical-`clientRequestId` retry (one mutation/sequence), post-apply rerun (0 proposals, 0 calls), pre-recheck manual edit (skip), and post-recheck interleaved manual edit (overwritten because no CAS exists; only the test probe knows the interleaving and records the loss, while the application and its runtime receipts explicitly do not claim readback can detect a hidden race).
   - **Timezone seam ([L86](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L86), [L89](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L89)):** Injects fixed `now` and explicit `ZoneInfo("America/Los_Angeles")` before calling [`core.local_stamp`](skills/3-weekly/task-sync/scripts/core.py#L31-L33) without altering [`core.utc_text_to_local_dt`](skills/3-weekly/task-sync/scripts/core.py#L36-L65), covering UTC-vs-local midnight and spring-forward/fall-back transitions.

---

### Complexity, Scope & Minor Non-Blocking Note

- **Complexity & scope:** Commensurate (`effort: 2 / complexity: 2 / risk: 2`), stdlib-only, no live I/O or CLI churn, no speculative gates or real-client tests added, and R1 hygiene notes ([L43](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L43), [L47](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L47)) were cleaned up.
- **Non-blocking precision note for implementation (no re-review needed):** In pinned `packages/contracts/src/threadMetadataMcp.ts:29-41`, `hasOnlyPairedSurrogates` is attached to `ThreadMetadataClientRequestId` (max 256 UTF-16 units) rather than `ThreadMetadataTitle` (max 512 UTF-16 units). Validating paired surrogates on `clientRequestId` (and rejecting lone surrogates cleanly when encoding UTF-16 in Python for `title`) is conservative and aligns with native contracts.
