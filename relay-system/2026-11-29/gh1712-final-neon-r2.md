# Independent Final QA Receipt — GH-1712 (Round 2 of 3)

**Verdict:** **Approved**

---

## 1. Paraphrase-First Summary

Commit `106a4bd1` (`feat/XYZ-forge-gh1712-t3-native-workflow-2026-11-29`, stacked on `5cac0f2d` / PR `#1709`) resolves all three blocking findings (`#1`–`#3`) and all five fold-in hardening findings (`#4a`–`#4e`) from Round 1 QA (`4d4b4bc8`) cleanly, minimally, and without scope expansion or new live mutations:

- **Validated busy/excluded early exit:** [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L133-L208) now validates request/response envelopes, run counts/ordinals/timestamps, timeline items, `hasMore`, and `nextPosition` before returning early on `_excluded(thread) or _busy(thread)`, requires `len(pages) == 1` (waiving only terminal `hasMore == False` on a valid single busy/excluded page), and preserves baseline-drift skipping when a target becomes busy/excluded after listing.
- **Environment binding across all pages:** Explicit `request.environmentId` is bound to snapshot `environment_id` across [`normalize_snapshot`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L222-L268) list/read pages and to `proposal['environmentId']` in [`recheck`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L271-L278), with cross-page consistency enforced.
- **Per-page run timestamps, required item type, strict list/int types, CLI prefix refusal, and clean imports:** Multi-page `recentRuns[0]` timestamps are validated and checked for equality on every page, non-empty string `item['type']` is required, `res['threads']` must be a `list`, `bool` cursors/counts/positions are rejected via `type(...) is not int`, abbreviated unsupported CLI flags (e.g., `--al`, `--pin-h`, `--no-p`) are rejected before any writer runs, and unused `import time` is removed.
- **Cold-agent `SKILL.md` procedure:** [SKILL.md](../../skills/3-weekly/task-sync/SKILL.md#L78-L148) documents the nonempty `reads[thread_id]` request/response page-envelope list inline, removes reliance on repo-only `TESTS-RESULTS/.../probe.py`, specifies `<fresh-read-pages>` format and `skipped` vs `AdapterError` abort semantics, and specifies `t3_thread_update(action="rename", ...)`.

No remaining blocking or material correctness defects were found. The branch is ready for disposable full-clone qualification and a stacked PR without merging.

---

## 2. Round 1 Finding Adjudication (at `106a4bd1`)

| R1 ID | Severity | Status | Verified Implementation (Path & Lines) |
| --- | --- | --- | --- |
| **#1** | HIGH | **Resolved** | [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L161-L205): Baseline-drift check at `:165` skips only when `not (_excluded(thread) or _busy(thread))`; full `runCount`/`recentRuns`/timestamp/item/`hasMore`/`nextPosition` validation runs at `:167-199`; busy/excluded early return runs at `:200-203` only after validation and only if `len(pages) == 1` (allowing valid `hasMore=True`, rejecting ignored extra pages, and aborting if page 1+ turns busy at `:163`). |
| **#2** | HIGH | **Resolved** | [SKILL.md](../../skills/3-weekly/task-sync/SKILL.md#L105-L147): Inline `snapshot['reads'][thread_id] = [{'request': ..., 'response': ...}]` envelope shape and `afterPosition` note (`:106-114`), environment-matching rule (`:117-119`), `<fresh-read-pages>` format (`:119-120`), `recheck` snippet + `skipped` vs `AdapterError`/nonzero abort rule (`:126-139`), `t3_thread_update(action="rename", ...)` for apply and undo (`:140-144`), zero dependency on repo-only `probe.py`. |
| **#3** | MEDIUM | **Resolved** | [`normalize_snapshot`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L236-L241), [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L149-L150), [`recheck`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L271-L272): Rejects `req.get('environmentId') not in (None, env)` on list/read/recheck pages and enforces identical `environmentId` across multi-page list (`query != scope`) and read (`i and req.get('environmentId') != pages[0]['request'].get('environmentId')`) requests. |
| **#4a** | MEDIUM | **Resolved** | [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L179-L186): Computes and validates `run_dates` and `page_run_activity` on every page; requires `page_run_activity == run_activity` for `i > 0`. |
| **#4b** | MEDIUM | **Resolved** | [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L189): Requires `isinstance(item.get('type'), str) and item['type']` on every timeline item. |
| **#4c** | LOW | **Resolved** | [`normalize_snapshot`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L234-L256), [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L148-L197): Enforces `isinstance(res['threads'], list)` and `type(...) is not int` (rejecting `bool`) for `cursor`, `total`, `nextCursor`, `afterPosition`, `runCount`, `ordinal`, `position`, and `nextPosition`. |
| **#4d** | LOW | **Resolved** | [`main`](../../skills/3-weekly/task-sync/scripts/task_sync.py#L239-L244): Rejects parsed unsupported flags (`args.all`, `args.include_cron`, `args.auto_pin`, `not args.pin`) plus any `--<prefix>` matching `unsupported` before any writer executes (including mixed `--ide zcode,t3`). |
| **#4e** | LOW | **Resolved** | [adapters/t3.py](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L8-L14): Unused `import time` removed. |

---

## 3. Live Read-Only Replay & Evidence Verification

All replays were executed read-only with `python3 -B` against `/Users/noelsaw/Documents/GitHub/XYZ-forge-gh1712-t3-native-workflow-2026-11-29` at `106a4bd1` (`validate.sh` and `test/*.sh` were not run; working tree remained clean throughout):

1. **Phase 0 regression (`GH-1272`, unchanged vs `5cac0f2d`):**
   - `python3 -B TESTS-RESULTS/2026-11-29+GH-1272/probe.py` → **exit `0`** (all 4 `PASS` lines; `git diff 5cac0f2d..HEAD -- TESTS-RESULTS/2026-11-29+GH-1272/` empty).
2. **Phase 1 manual probe + 12 R1 raw repros + CLI abbreviation refusals:**
   - `python3 -B TESTS-RESULTS/2026-11-29+GH-1712/probe.py` → **exit `0`** (all 4 `PASS` lines, covering all 12 R1 raw acceptance repros at [probe.py:88-132](../../TESTS-RESULTS/2026-11-29+GH-1712/probe.py#L88-L132) plus `--al` and `--pin-h 24` refusals at [probe.py:142-144](../../TESTS-RESULTS/2026-11-29+GH-1712/probe.py#L142-L144)).
3. **Phase 1 red falsifier:**
   - `python3 -B TESTS-RESULTS/2026-11-29+GH-1712/probe.py --red` → **exit `1`** (expected), with CLI JSON `"error": "invalid or incomplete read pages"`.
4. **Before/after witness & provenance integrity:**
   - [qa-r1-before.txt](../../TESTS-RESULTS/2026-11-29+GH-1712/qa-r1-before.txt) records all 12 exact repros failing before the fix at `4d4b4bc8`.
   - SHA-256 digests of [qa-r2-phase0.txt](../../TESTS-RESULTS/2026-11-29+GH-1712/qa-r2-phase0.txt), [qa-r2-pass.txt](../../TESTS-RESULTS/2026-11-29+GH-1712/qa-r2-pass.txt), and [qa-r2-red.txt](../../TESTS-RESULTS/2026-11-29+GH-1712/qa-r2-red.txt) match [provenance.jsonl](../../TESTS-RESULTS/2026-11-29+GH-1712/provenance.jsonl) bit-for-bit.
5. **Adversarial Round 2 in-memory check battery (21/21 passed):**
   - Verified valid newly busy single-page with new run (`latestRunId` drift) and `hasMore=True` skips cleanly in both `preview()` and `recheck()`.
   - Verified malformed busy single-page (`hasMore=True` + empty items, bad `nextPosition`, empty `recentRuns` with `runCount=2`, bad run timestamp, wrong `environmentId`, or 2nd valid page appended) all abort with `AdapterError`.
   - Verified mixed omitted/explicit `environmentId` across multi-page reads and list pages aborts, consistent explicit `environmentId` across pages passes, page 1 becoming busy aborts, empty-string `environmentId` in `recheck` aborts, and boolean `nextPosition`/`nextCursor`/`total` abort.
   - Verified CLI abbreviation refusals (`--al`, `--ide zcode,t3 --al`, `--no-p`, `--pin-h 24`, `--pin-h=24`, `--in`, `--au`, `--pin`, `--no-pin`) all exit `2` with no stdout.
   - Executed the verbatim [SKILL.md](../../skills/3-weekly/task-sync/SKILL.md#L126-L136) Step 4 snippet end-to-end against snapshot/proposal/fresh-pages JSON; returned valid JSON `{"status": "ready", ...}`.

---

## 4. Factual Revision Reviewed & Remaining Limitations

- **Clone reviewed (read-only):** `/Users/noelsaw/Documents/GitHub/XYZ-forge-gh1712-t3-native-workflow-2026-11-29`
- **HEAD reviewed:** `106a4bd1385df9da081d6afecdea508dc810d923` (`feat/XYZ-forge-gh1712-t3-native-workflow-2026-11-29`), clean working tree
- **Stacked base:** `5cac0f2d` (PR `#1709`, unmerged per operator stacked-PR instruction)
- **Plan reviewed:** [GH-1712-T3-NATIVE-WORKFLOW.md](../../PROJECT/2-WORKING/GH-1712-T3-NATIVE-WORKFLOW.md)
- **Remaining limitations (unchanged & within Phase 1 bounds):**
  - Disposable full-clone qualification (`validate.sh` / repo gates) follows this approval.
  - The single-thread native snapshot/CLI/recheck/rename/macOS sidebar/rerun/restore live smoke receipt ([findings.md](../../TESTS-RESULTS/2026-11-29+GH-1712/findings.md), [live-result.json](../../TESTS-RESULTS/2026-11-29+GH-1712/live-result.json)) remains historical at `4d4b4bc8`; Round 2 corrections added no live mutations.
  - Native rename has no expected-title CAS, `clientRequestId` idempotency is caller-scoped, conditional wording undo does not roll back metadata timestamps/generation state, and startup/RPC/scheduler and Phase 2 multi-target/newer-cursor qualification remain out of scope.
