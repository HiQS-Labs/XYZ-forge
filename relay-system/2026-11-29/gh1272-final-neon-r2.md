# Independent final QA round 2
Model gemini-4-neon; thinking_level high. Approved code/evidence commit 175d7053aab56b25cf457f17d799f547c520dd08.

**Verdict: Approved** (Independent Final QA — Round 2 of 3)

Reviewed commit `175d7053aab56b25cf457f17d799f547c520dd08` (`feat/XYZ-forge-gh1272-t3-native-spike-2026-11-29`, read-only inspection + focused `python3 -B` probe replay; valued clone working tree untouched and clean).

### Verification of Round 1 Blockers (All Resolved)

1. **Lifecycle recheck & incomplete-activity consistency ([`adapters/t3.py`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L25-L96))** — **Resolved.**
   - Shared [`_excluded(row)`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L25-L28) now governs pre-read inventory filtering ([`adapters/t3.py:49`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L49)), post-read `preview()` drift ([`adapters/t3.py:57-59`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L57-L59)), and `apply()` recheck ([`adapters/t3.py:90-92`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L90-L92)).
   - Missing `'userActivity'` or `'runActivity'` keys in `apply()` now raise `core.AdapterError('recheck failed')` ([`adapters/t3.py:86-89`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L86-L89)), consistent with `preview()`.
   - Pre-fix RED control (`calls=1` on archived target at `7cd54f8d`) is preserved in [`lifecycle-before.txt`](TESTS-RESULTS/2026-11-29+GH-1272/lifecycle-before.txt); [`probe.py:113-119`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L113-L119) verifies `archived`, `deleted`, `relationshipToParent='subagent'`, and `parentThreadId='parent'` all skip with `calls == 0`.
2. **Isolated activity error & never-active probes ([`probe.py:25-38, 94-103`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L25-L38))** — **Resolved.**
   - Removed the hardcoded `runActivity='bad'` mask; each invalid case runs with `runActivity=None` and asserts the exact error message (`'invalid aware timestamp'` for `'bad'` and naive `'2026-11-29T07:30:00'`; `'future activity'` for `'2027-01-01T00:00:00Z'`).
   - Explicitly checks never-active skip (`userActivity=None, runActivity=None, updatedAt=now.isoformat()`) and missing-key `AdapterError` on both `preview()` and `apply()`.
3. **Offset-sensitive DST date probes ([`probe.py:20-21`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L20-L21))** — **Resolved.**
   - Transitions `2026-03-08T07:30:00Z -> 03-07`, `2026-03-09T07:30:00Z -> 03-09`, `2026-11-01T07:30:00Z -> 11-01`, `2026-11-02T07:30:00Z -> 11-01`, and `2026-11-29T07:30:00Z -> 11-28` genuinely discriminate `ZoneInfo('America/Los_Angeles')` from UTC, fixed PST (`-08:00`), and fixed PDT (`-07:00`).
4. **Promised Phase 0 boundary coverage & refreshed evidence ([`probe.py:65-111`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L65-L111))** — **Resolved.**
   - Covers emoji 512/514 UTF-16 unit boundaries (`'😀' * 253` accepted at 512 units; `'😀' * 254` skipped at 514 units), zero-read exclusions (`self_id`, `parentThreadId`, `relationshipToParent='subagent'` even under `Unfiltered` list, `archived`, `deleted`), bare-date-only title (`'09-29'`), and `read_thread` failure/incomplete/title-drift aborts.
   - [`revision2-pass.txt`](TESTS-RESULTS/2026-11-29+GH-1272/revision2-pass.txt) (`exit 0`), [`revision2-red.txt`](TESTS-RESULTS/2026-11-29+GH-1272/revision2-red.txt) (`exit 1` at [`t3_spike.py:54`](skills/3-weekly/task-sync/scripts/t3_spike.py#L54)), and [`provenance.jsonl`](TESTS-RESULTS/2026-11-29+GH-1272/provenance.jsonl) are retained with honest pre-commit capture provenance; [`GH-1272-T3-NATIVE-SPIKE.md:102-105`](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L102-L105) accurately marks earlier logs as historical.

### Verification of Round 1 Non-Blocking Notes (All Resolved)

1. **Oversize counter separation:** [`adapters/t3.py:73-76`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L73-L76) now checks `units(desired) > 512` before `report['swept'] += 1`, verified by [`probe.py:69`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L69).
2. **Keyed HTML sidebar verification:** [`t3_spike.py:45-54`](skills/3-weekly/task-sync/scripts/t3_spike.py#L45-L54) keys rendered rows with escaped `data-key`, and [`probe.py:121-129`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L121-L129) proves a same-title sibling cannot mask a missing target event.
3. **HTML escape negative assertion:** [`probe.py:15`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L15) asserts both `'&lt;hello&gt;' in m.render()` and `'<hello>' not in m.render()`.

### Direct Replay & Scope Check at `175d7053`
- `python3 -B TESTS-RESULTS/2026-11-29+GH-1272/probe.py` → exit `0` (all 4 `PASS` lines match `revision2-pass.txt`).
- `python3 -B TESTS-RESULTS/2026-11-29+GH-1272/probe.py --red` → exit `1` (`AssertionError: sidebar event missing` at `t3_spike.py:54`, matching `revision2-red.txt`).
- Phase 0 boundaries remain intact (`core.py`, `task_sync.py`, existing adapters, and `SKILL.md` untouched; no new framework/suite/gate; synthetic normalized transport scope only, with real server/UI/paging/access explicitly deferred to Phases 1–2).

Remaining findings: **None.** Ready for exact-revision disposable qualification on `175d7053`.
