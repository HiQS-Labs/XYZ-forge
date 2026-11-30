# Independent Final QA Receipt — GH-1712 Phase 1 (Round 1 of 3)

## 1. Document Summary (Canonical Plan & Plan QA r2)

- **Canonical plan:** [GH-1712-T3-NATIVE-WORKFLOW.md](../../PROJECT/2-WORKING/GH-1712-T3-NATIVE-WORKFLOW.md) (stacked on PR `#1709` at `5cac0f2d`, without merging `#1709`, targeting `feat/XYZ-forge-gh1272-t3-native-spike-2026-11-29`).
- **Plan QA r2:** [gh1712-plan-neon-r2.md](../../relay-system/2026-11-29/gh1712-plan-neon-r2.md) approved `a3789a31` with three non-blocking watch-items (numeric Unix `captured_at` → aware UTC ISO bridge, `ZoneInfo` error wrapping in `adapters/t3.py`, and rejecting unselected/unknown `reads` keys).
- **Required Phase 1 architecture:** Extend existing [adapters/t3.py](../../skills/3-weekly/task-sync/scripts/adapters/t3.py), [task_sync.py](../../skills/3-weekly/task-sync/scripts/task_sync.py), and [SKILL.md](../../skills/3-weekly/task-sync/SKILL.md) so an agent using built-in T3 MCP tools (`t3_environment_read`, `t3_thread_list`, `t3_thread_read`, `t3_thread_update`) can capture raw bounded snapshots, run the read-only local CLI planner (`--ide t3 --t3-snapshot ... --t3-timezone ... --exclude-thread ...`), run a read-only pre-rename `recheck` helper (skip on valid drift, abort on malformed/incomplete fresh data), apply native renames with domain-separated `clientRequestId` / `undoClientRequestId`, verify readback/sidebar, and conditionally restore wording.
- **Explicit non-goals:** No standalone authenticated RPC client, credentials, direct SQLite/store writer, scheduler/startup service, bulk/global renamer, pins/groups/summaries, Skills Army HQ deployment, T3 fork/Flightdeck edits, new registered test suite/runner, CAS/metadata-rollback guarantee, or merge of PR `#1709`.

---

## 2. Verdict: **Changes requested**

Phase 1 implementation is well-scoped and already passes the Phase 0 regression probe, the Phase 1 synthetic/CLI probe (including `--red`), and the one-thread live desktop sidebar smoke. However, independent line-by-line review against the canonical plan and installed `t3code-fork` (`6c9adfb`) contracts reproduced **three blocking defects** and **four small fail-closed/CLI hardening gaps** that can be fixed surgically in `adapters/t3.py`, `task_sync.py`, and `SKILL.md` without scope expansion or new frameworks.

---

## 3. Adjudication Against Requirements

| Review Area | Status | Evidence & Notes |
|---|---|---|
| **Exact installed raw contracts (`t3code-fork 6c9adfb` & MCP schemas)** | **Pass (with gap in #3, #4a–c)** | List item/result (`OrchestratorMcpThreadListItem`, `OrchestratorMcpThreadListResult`), detail/run/item/read result (`OrchestratorMcpThreadDetail`, `OrchestratorMcpThreadRun`, `OrchestratorMcpThreadTimelineItem`, `OrchestratorMcpThreadReadResult`), `t3_environment_read`, and `t3_thread_update` match installed schemas. Omitted first-page `afterPosition` (`-1` only if supported; `>= 0` rejected), `earlierPosition` null/absent check, `archived` not fabricated on list rows, and skipped-ordinal-aware `ordinals[0] >= count` match `6c9adfb`. |
| **CLI prevalidation before mixed writers** | **Partial (gap #4d)** | Defaults (`zcode,agy`) unchanged. `task_sync.py:232–258` validates `--t3-timezone` (`ZoneInfo`), `--t3-snapshot`, `--exclude-thread`, positive finite `--hours`, and refuses `--apply`/`--set-title`/`--unpin-days`/`--group` and full-name unsupported flags before any writer runs (including `--ide zcode,t3`). Abbreviated flags (e.g. `--al` → `--all`) bypass raw-argv string matching (`Repro 7`). |
| **Exclusions before reads & forbidden reads** | **Pass** | `normalize_snapshot` (`adapters/t3.py:246–252`) excludes `self_id`, `parentThreadId`, `relationshipToParent=='subagent'`, busy statuses/fields, `archived`, `deleted` before reads, rejects supplied reads for forbidden targets and unknown/unselected keys, allows `selected_thread_ids: []` with `reads: {}`, and rejects missing selected IDs. |
| **List / read completeness & environment scoping** | **Fail (#3, #4a–c)** | `total`, `projectId`, `currentThreadId == --exclude-thread`, advancing cursors, terminal `nextCursor=None` with `len(rows) == total`, `hasMore=False`, ascending positions, and `nextPosition` checks work on normal paths, **but** `request.environmentId` mismatches are never checked across list/read/recheck pages (`#3`), multi-page `runs[0]` timestamps on page 1+ are unvalidated (`#4a`), missing item `type` silently drops messages (`#4b`), `threads={}` non-list passes on `total=0` and `bool` cursors bypass `!=` (`#4c`). |
| **Native latest-run & local user activity semantics** | **Pass (with #4a–b)** | `runCount==0` enforces `latestRunId=None`, `activeRunId=None`, `recentRuns=[]`; `runCount>0` enforces non-empty `latestRunId` matching list, descending positive int ordinals, `ordinals[0] >= count`, `runs[0].runId == latestRunId`, aware `requestedAt`/`startedAt`/`completedAt`. Local user activity enforces `type=='user_message' and visibility=='local' and sourceThreadId==threadId`. Thread/list `updatedAt` and `settledAt` are never used. |
| **Recheck skip vs malformed abort** | **Fail (#1)** | Valid title/activity drift skips cleanly on `recheck`, and non-busy malformed fresh data aborts. **However**, `_read()` returns early on page 0 whenever `_excluded(thread)` or `_busy(thread)` is true (`adapters/t3.py:160–162`), skipping ALL validation of page 0 (`runCount`, `recentRuns`, `items`, `hasMore`, `nextPosition`) and ignoring corrupt extra pages (`Repro 1a–1c`). |
| **Cold-agent skill procedure (`SKILL.md`)** | **Fail (#2)** | Names `t3_environment_read`, `includeSubagents=false`, `view=messages`, `limit=100`, `maxCharsPerItem=1`, `runLimit=5`, omitted first-page cursor, canonical CLI command, and `recheck` snippet. **However**, `SKILL.md` never specifies the `[{"request": ..., "response": ...}]` page-list schema for `reads[<id>]` or `<fresh-read-pages>`, misleads with *"complete read responses keyed by selected ID"*, points to repo-only `TESTS-RESULTS/2026-11-29+GH-1712/probe.py`, and omits `action="rename"` and `recheck` skip-vs-abort behavior. |
| **Focused probe replays (live in review)** | **Pass** | Replayed in target clone at `4d4b4bc8` with `python3 -B`: `GH-1272/probe.py` exit `0` (unchanged from `5cac0f2d`); `GH-1712/probe.py` exit `0`; `GH-1712/probe.py --red` exit `1` with CLI `"error": "invalid or incomplete read pages"`. Working tree remained clean. |
| **Live smoke evidence & provenance** | **Pass** | [findings.md](../../TESTS-RESULTS/2026-11-29+GH-1712/findings.md), [live-result.json](../../TESTS-RESULTS/2026-11-29+GH-1712/live-result.json), and [provenance.jsonl](../../TESTS-RESULTS/2026-11-29+GH-1712/provenance.jsonl) confirm single authorized disposable thread (`environmentVersion: 0.1.7`), raw snapshot → CLI proposal → `recheck` ready → distinct apply/undo `commandId` keys (`sequence: 352211` / `352241`), readback + actual macOS AX sidebar rename/restore, `rerunProposals: 0`, `metadataRollback: false`, and bit-for-bit matching SHA-256 digests for `phase0-regression.txt`, `phase1-pass.txt`, and `phase1-red.txt`. |

---

## 4. Concrete Findings

### Blocking Findings

#### 1. [HIGH] `_read()` early-return on busy/excluded page 0 bypasses page-0 validation and ignores corrupt extra pages
- **Path / lines:** [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L159-L162)
- **Plan violation:** [GH-1712-T3-NATIVE-WORKFLOW.md:81](../../PROJECT/2-WORKING/GH-1712-T3-NATIVE-WORKFLOW.md#L81) (*"Lifecycle/busy drift first discovered in an **otherwise valid** read skips that target cleanly and does not require further history pages"*) and [:86](../../PROJECT/2-WORKING/GH-1712-T3-NATIVE-WORKFLOW.md#L86) (*"If the current title/activity/lifecycle differs, skip; **malformed/incomplete fresh data aborts**"*).
- **Repro (verified):**
  - **1a (`preview`):** On a snapshot whose target read page 0 sets `thread.update(archived=True, runCount="not-an-int")` and `response.update(recentRuns=[], items=[{"position": -99}], hasMore="garbage", nextPosition="bad")`, `preview(normalize_snapshot(s, "self"), ...)` returns `{'swept': 0, 'skipped': 1, 'error': None}` (exit 0) instead of raising `core.AdapterError`.
  - **1b (`recheck`):** Passing that same malformed page 0 to `recheck(row, [bad_read], proposal)` returns `{'status': 'skipped', ...}` instead of raising `core.AdapterError`.
  - **1c (`recheck` multi-page):** Passing `[valid_busy_page0, {"request": None, "response": None}]` returns `{'status': 'skipped', ...}` without inspecting page 1.
- **Minimal fix:** Do not return before validating page 0. Validate `runCount`, `recentRuns`, `items`, `type(more) is bool`, `nextPosition == (last if last >= 0 else None)`, and `not (more and not items)` on page 0 even when `_excluded(thread) or _busy(thread)` is true, and require `len(pages) == 1` (or validate remaining pages) before returning early — only waiving the `more == False` terminal requirement on a valid single-page busy/excluded read (and continuing to waive `baseline` drift check for newly busy/excluded threads so a newly started run skips rather than aborts).

#### 2. [HIGH] `SKILL.md` cold-agent procedure omits the `reads[<id>]` and `<fresh-read-pages>` envelope schema and depends on a repo-only probe file
- **Path / lines:** [SKILL.md:97–134](../../skills/3-weekly/task-sync/SKILL.md#L97-L134)
- **Plan violation:** [GH-1712-T3-NATIVE-WORKFLOW.md:48](../../PROJECT/2-WORKING/GH-1712-T3-NATIVE-WORKFLOW.md#L48), [:86](../../PROJECT/2-WORKING/GH-1712-T3-NATIVE-WORKFLOW.md#L86) (cold-agent usability from `SKILL.md` alone).
- **Defect:**
  - Step 2 (`:100–102`) shows only `"reads": {}`, then says (*":106–109"*) *"retain the actual list rows and complete read responses keyed by selected ID ... The recorded manual example in `TESTS-RESULTS/2026-11-29+GH-1712/probe.py` demonstrates a complete synthetic nonempty envelope."* A cold agent using a deployed `task-sync` skill folder does not have `TESTS-RESULTS/`, and the wording *"complete read responses keyed by selected ID"* points an agent to `{"<id>": <response>}` or `{"<id>": [<response>]}` instead of the required `{"<id>": [{"request": {...}, "response": {...}}]}` (which fails with `AdapterError`).
  - Step 4 (`:123`) loads `<fresh-read-pages>` without stating it must be that same list of `{"request": {...}, "response": {...}}` page envelopes, and never states that `recheck` returning `skipped` skips the target while raising `AdapterError` / nonzero exit aborts.
  - Step 5 (`:127–128`) omits required parameter `action="rename"` on `t3_thread_update`.
- **Minimal fix:** Show the concise nonempty `reads` page-envelope shape inline in Step 2 (noting page 2+ sets `"afterPosition"` to the prior `nextPosition`), remove cold-agent reliance on `TESTS-RESULTS/.../probe.py`, state `<fresh-read-pages>` uses the same page-envelope list, state `skipped` skips vs `AdapterError` aborts, and specify `action="rename"` in Step 5.

#### 3. [MEDIUM] Cross-environment `request.environmentId` mismatches are silently accepted across list, read, and recheck pages
- **Path / lines:** [`normalize_snapshot`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L222-L238), [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L142-L158), [`recheck`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L258-L265)
- **Plan violation:** [GH-1712-T3-NATIVE-WORKFLOW.md:45](../../PROJECT/2-WORKING/GH-1712-T3-NATIVE-WORKFLOW.md#L45), [:71](../../PROJECT/2-WORKING/GH-1712-T3-NATIVE-WORKFLOW.md#L71) (*"all pages use one recorded query scope and environment"*).
- **Repro (verified):**
  - **2a:** Setting `list_pages[0]["request"]["environmentId"] = "env-OTHER"` while `snapshot["environment_id"] = "env-A"` is accepted and rows are stamped `'environmentId': 'env-A'`.
  - **2b:** Setting `reads["target"][0]["request"]["environmentId"] = "env-OTHER"` is accepted in `normalize_snapshot()`.
  - **2c:** Setting `fresh_pages[0]["request"]["environmentId"] = "env-OTHER"` while `proposal["environmentId"] = "env-A"` returns `{'status': 'ready', ...}` in `recheck()`.
- **Minimal fix:** Enforce `req.get('environmentId') in (None, env)` on every list page and read page (and in `recheck`, against `proposal['environmentId']`), plus consistent `req.get('environmentId')` across multi-page read requests.

---

### Non-blocking / Fold-in Hardening Findings (fix in same small pass)

#### 4a. [MEDIUM] Multi-page reads (`i > 0`) skip `recentRuns[0]` timestamp validation and consistency
- **Path / lines:** [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L179-L183)
- **Repro (verified, `Repro 3`):** On a 2-page read, setting `pages[1]["response"]["recentRuns"][0]["completedAt"] = "NOT-A-DATE"` is silently accepted because `if i == 0:` guards `run_dates`.
- **Minimal fix:** Compute `run_dates` and `page_run_activity` on every page and require `page_run_activity == run_activity` when `i > 0`.

#### 4b. [MEDIUM] Missing/non-string timeline item `type` silently drops `user_message` rows
- **Path / lines:** [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L186-L190)
- **Repro (verified, `Repro 4`):** Popping `'type'` from the only `user_message` item in a read page is silently accepted (`item.get('type') == 'user_message'` evaluates `False`). In `6c9adfb:orchestratorMcp.ts:491`, `type: Schema.String` is required.
- **Minimal fix:** Require `isinstance(item.get('type'), str) and item['type']` in the per-item guard at `:186`.

#### 4c. [LOW] Non-list `res['threads']` on `total=0` and `bool` cursor values bypass type checks
- **Path / lines:** [`normalize_snapshot`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L224-L231), [`_read`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L149)
- **Repro (verified, `Repro 5 & 6`):** `res['threads'] = {}` with `total = 0` is accepted; `list_pages[0]['request']['cursor'] = False` is accepted (`False == 0`), and `afterPosition = True` on page 1 when `last == 1` is accepted (`True == 1`).
- **Minimal fix:** Require `isinstance(res['threads'], list)` and reject `type(cursor) is bool` in both `normalize_snapshot` and `_read`.

#### 4d. [LOW] `argparse` prefix abbreviation (`--al`) bypasses T3 unsupported-flag prevalidation and disables `--hours`
- **Path / lines:** [`main`](../../skills/3-weekly/task-sync/scripts/task_sync.py#L239-L242), [`T3Adapter.sweep`](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L285-L288)
- **Repro (verified, `Repro 7`):** Running `task_sync.py --ide t3 --t3-snapshot ... --t3-timezone UTC --exclude-thread self --al` exits `0` and sweeps a 48h-old thread (`swept: 1`) because `argparse` expands `--al` to `args.all=True` while `a.split('=', 1)[0] in unsupported` only checks full flag strings, and `T3Adapter.sweep` honors `include_all=True`.
- **Minimal fix:** Also check parsed flags (`args.all or args.include_cron or args.auto_pin or not args.pin`) alongside raw `--pin`/`--pin-hours` prefix checks (and reject `include_all` in `T3Adapter.sweep` or guard `args.all` directly).

#### 4e. [LOW] Unused `import time` in `adapters/t3.py`
- **Path / lines:** [adapters/t3.py:11](../../skills/3-weekly/task-sync/scripts/adapters/t3.py#L11) — remove unused import.

*(Note: After fixing #1, #3, #4a–d, add focused manual checks for those exact cases in [TESTS-RESULTS/2026-11-29+GH-1712/probe.py](../../TESTS-RESULTS/2026-11-29+GH-1712/probe.py) — no new suite/runner/framework — and re-run round 2 QA.)*

---

## 5. Factual Revision Reviewed & Remaining Limitations

- **Clone reviewed (read-only):** `/Users/noelsaw/Documents/GitHub/XYZ-forge-gh1712-t3-native-workflow-2026-11-29`
- **HEAD commit reviewed:** `4d4b4bc8af90f44c0fe2f31eefd54da740d65231` (`feat/XYZ-forge-gh1712-t3-native-workflow-2026-11-29`), clean working tree
- **Stack base:** `5cac0f2d` (PR `#1709` / `feat/XYZ-forge-gh1272-t3-native-spike-2026-11-29`, unmerged per operator stacked-PR instruction)
- **Installed T3 source/schema baseline verified against:** `t3code-fork` commit `6c9adfb` and live MCP schemas (`t3_environment_read`, `t3_thread_list`, `t3_thread_read`, `t3_thread_update`)
- **Remaining limitations (honestly bounded by Phase 1 scope):**
  - Target qualification (`validate.sh` / repo gates) in a disposable full clone has not yet run (explicitly deferred until after final QA approval).
  - Live smoke covers one previously authorized disposable top-level thread on installed server `0.1.7`; multi-target/multi-client concurrency, newer upstream `afterPosition=-1` / newest-first server behavior, and ambiguous-result recovery remain Phase 2 qualification work.
  - Native rename has no expected-title CAS (a manual edit racing after `recheck` can still be overwritten), `clientRequestId` idempotency is scoped to the native caller namespace, and conditional wording undo advances metadata timestamps/generation state rather than performing exact metadata rollback.
  - No standalone authenticated RPC client, scheduler, or startup service is built or claimed.
