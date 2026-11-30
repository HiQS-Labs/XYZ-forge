# Final QA round 1
Model gemini-4-neon, thinking_level high; reviewed 7cd54f8d. Independent source/probe review.

**Verdict: Changes requested** (Independent Final QA — Round 1 of 3)

### Scope & What Already Passes
- **Phase 0 boundaries held:** Diff `origin/development..HEAD` (`7cd54f8d`) leaves `core.py`, `task_sync.py`, existing adapters, and `SKILL.md` untouched; adds no live I/O, SQL writes, network/credential calls, or new test suite/runner/gate.
- **Core reuse & honest limits:** [`adapters/t3.py`](skills/3-weekly/task-sync/scripts/adapters/t3.py) reuses [`core.clean_base(max_length=None)`](skills/3-weekly/task-sync/scripts/core.py#L72-L90), [`core.local_stamp`](skills/3-weekly/task-sync/scripts/core.py#L31-L33), [`core.new_ide_report`](skills/3-weekly/task-sync/scripts/core.py#L93-L103), and [`core.AdapterError`](skills/3-weekly/task-sync/scripts/core.py#L27-L28). `apply()` reports `'status': 'requested'` without claiming CAS protection, and [`GH-1272-T3-NATIVE-SPIKE.md:94-100`](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L94-L100) accurately refines Phases 1 & 2 (real list/read/pagination/access/UI deferred; `NO_ENTRY` lesson verdict).
- **Observable RED falsifier verified:** Replaying [`probe.py --red`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L10-L14) exits `1` at [`t3_spike.py:51`](skills/3-weekly/task-sync/scripts/t3_spike.py#L51) (`AssertionError: sidebar event missing`) even though `Mock.rename_thread` returned `ok: True` and updated `self.rows`.

---

### Blocking Code Finding

#### 1. `apply()` recheck mutates newly archived/deleted/parented threads and silently skips incomplete read payloads
- **Location:** [`skills/3-weekly/task-sync/scripts/adapters/t3.py:72-81`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L72-L81) (also lifecycle check on read at [`adapters/t3.py:49-50`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L49-L50))
- **Contract defect:**
  1. [`preview()`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L43) excludes `archived`, `deleted`, `relationshipToParent == 'subagent'`, and `parentThreadId is not None`, but [`apply()`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L72-L84) does not re-check those fields on the re-read `current` record. If a thread is archived or deleted between `preview()` and `apply()`, `apply()` still calls `transport.rename_thread()`.
  2. Missing `'userActivity'` or `'runActivity'` keys on `read_thread` abort with `AdapterError` in [`preview()`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L49-L50) (matching Plan line 85: *"missing coverage is an error"*), whereas [`apply():75-77`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L75-L77) lumps missing activity keys with title drift and returns `'status': 'skipped'` instead of raising `core.AdapterError('recheck failed')`.
- **Minimal reproducible probe:**
  ```python
  import sys
  from datetime import datetime, timezone
  sys.path.insert(0, "skills/3-weekly/task-sync/scripts")
  from adapters.t3 import preview, apply
  from t3_spike import Mock

  now = datetime(2026, 11, 29, 12, tzinfo=timezone.utc)
  row = dict(environmentId="e", threadId="t", title="<hello>", userActivity="2026-11-29T07:30:00Z", runActivity=None)
  p = preview(Mock([row], now.isoformat()), now=now, timezone="America/Los_Angeles", self_id="self")["renamed"][0]

  # 1) Thread archived before apply() -> still renamed (calls == 1 instead of 0 / skipped)
  m_arch = Mock([{**row, "archived": True}], now.isoformat())
  res = apply(m_arch, [p])
  assert res[0]["status"] == "requested" and m_arch.calls == 1

  # 2) Incomplete recheck payload missing 'runActivity' -> silently skipped instead of AdapterError
  class MissingActivity(Mock):
      def read_thread(self, e, t):
          d = super().read_thread(e, t); del d["runActivity"]; return d
  assert apply(MissingActivity([row], now.isoformat()), [p])[0]["status"] == "skipped"
  ```
- **Required fix:** In `apply()`, raise `core.AdapterError('recheck failed')` if `'userActivity' not in current or 'runActivity' not in current`, and skip (`status: 'skipped'`, zero rename calls) if `current.get('archived') or current.get('deleted') or current.get('relationshipToParent') == 'subagent' or current.get('parentThreadId') is not None` (and abort/skip consistently if `data` in `preview()` reports `archived`/`deleted` on read).

---

### Blocking Evidence Gaps (False-Positive Probes)

#### 2. Invalid/future activity probe always fails on hardcoded `runActivity='bad'` (false positive)
- **Location:** [`TESTS-RESULTS/2026-11-29+GH-1272/probe.py:25-28`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L25-L28)
- **Evidence gap:**
  ```python
  for bad in [None, 'bad', '2027-01-01T00:00:00Z']:
      try: plan(Mock([{**row,'userActivity':bad,'runActivity':'bad'}],now.isoformat()))
      except core.AdapterError: pass
  ```
  Because `'runActivity': 'bad'` is hardcoded in every iteration:
  - `'2027-01-01T00:00:00Z'` raises `AdapterError('invalid aware timestamp')` on `'bad'` inside [`adapters/t3.py:52`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L52) and **never executes** the `future activity` guard at [`adapters/t3.py:53-54`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L53-L54).
  - `bad=None` only throws because of `runActivity='bad'`, leaving both **never-active skip** (`userActivity=None, runActivity=None`, ignoring metadata `updatedAt`) and **missing activity coverage** (omitted `'userActivity'`/`'runActivity'` key) plus **naive timestamps** (`'2026-11-29T07:30:00'`) untested.
- **Minimal reproducible probe:**
  ```python
  # Demonstrates probe.py:26 hits 'invalid aware timestamp', NOT 'future activity':
  try:
      preview(Mock([{**row, "userActivity": "2027-01-01T00:00:00Z", "runActivity": "bad"}], now.isoformat()),
              now=now, timezone="America/Los_Angeles", self_id="self")
  except core.AdapterError as exc:
      assert str(exc) == "invalid aware timestamp"  # never reached 'future activity'
  ```
- **Required fix:** Test each activity case with `runActivity=None` (asserting `'future activity'` on `'2027-01-01T00:00:00Z'`, `'invalid aware timestamp'` on `'bad'` and naive `'2026-11-29T07:30:00'`, missing-key `AdapterError` when `runActivity` is omitted, and explicit skip with zero proposals when `userActivity=None, runActivity=None, updatedAt=now.isoformat()`).

#### 3. DST date probes cannot distinguish `ZoneInfo` DST shifts from a fixed offset or UTC (false positive)
- **Location:** [`TESTS-RESULTS/2026-11-29+GH-1272/probe.py:20-21`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L20-L21)
- **Evidence gap:** The two DST inputs (`'2026-03-08T09:59:00Z' -> '03-08'` and `'2026-11-01T08:30:00Z' -> '11-01'`) produce `'03-08'` and `'11-01'` in UTC, in fixed PST (`-08:00`), and in fixed PDT (`-07:00`). They would still pass even if DST handling were absent. (Note: `adapters/t3.py:28,60` itself is correct — verified directly against offset-sensitive timestamps.)
- **Required fix:** Use offset-sensitive timestamps around `America/Los_Angeles` transitions where `-08:00` vs `-07:00` changes the `mm-dd` date — e.g. `('2026-03-08T07:30:00Z', '03-07')` (PST) vs `('2026-03-09T07:30:00Z', '03-09')` (PDT) and `('2026-11-01T07:30:00Z', '11-01')` (PDT) vs `('2026-11-02T07:30:00Z', '11-01')` (PST, would be `11-02` under fixed `-07:00`), alongside the existing UTC-vs-local midnight rollover `('2026-11-29T07:30:00Z', '11-28')`.

#### 4. Missing Phase 0 manual-probe coverage for explicitly promised boundaries
- **Location:** [`TESTS-RESULTS/2026-11-29+GH-1272/probe.py`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py) vs [`GH-1272-T3-NATIVE-SPIKE.md:52-55, 84-86`](PROJECT/2-WORKING/GH-1272-T3-NATIVE-SPIKE.md#L52-L55)
- **Evidence gap** (implementation in `adapters/t3.py` works on these, verified by direct probe, but `probe.py` never exercises them):
  - **Emoji 512 UTF-16 boundary:** [`probe.py:22-23`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L22-L23) only tests ASCII `'x' * 510` (where Python `len()` and UTF-16 units coincide). Add an emoji boundary check (e.g., `'😀' * 253` -> 512 UTF-16 units accepted; `'😀' * 254` -> 514 UTF-16 units skipped even though Python `len() == 260 < 512`).
  - **Exclusions & zero-read guarantee:** [`probe.py:33`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L33) only tests `parentThreadId='t'`. Also exercise `self_id`, `relationshipToParent='subagent'`, `archived=True`, `deleted=True` (asserting none appear in `x.reads`), bare-date-only title (`'09-29'`), and `read_thread` failure/drift abort.
  - Refresh the captured outputs (`pass.txt`/`red.txt` or `parent-pass.txt`/`parent-red.txt`) and `provenance.jsonl` after updating `probe.py`.

---

### Non-Blocking Notes (Code)
1. **Report counter double-count on oversize titles ([`adapters/t3.py:61-63`](skills/3-weekly/task-sync/scripts/adapters/t3.py#L61-L63)):** `report['swept'] += 1` executes before `if units(desired) > 512: report['skipped'] += 1`, incrementing both `swept` and `skipped` for the same oversize thread. Checking `units(desired) > 512` before `report['swept'] += 1` keeps the counters disjoint.
2. **Multi-row sidebar verification keying ([`t3_spike.py:44-51`](skills/3-weekly/task-sync/scripts/t3_spike.py#L44-L51)):** `verify()` checks `'<div>' + html.escape(proposal['new']) + '</div>' in mock.render()`. Safe on the single-row probe, but in a multi-row mock another thread with the same title would mask a missing sidebar update on the target row; adding a `data-key` attribute on each rendered row closes that false-positive vector in one line.
3. **HTML escape negative assertion ([`probe.py:15`](TESTS-RESULTS/2026-11-29+GH-1272/probe.py#L15)):** Pair `assert '&lt;hello&gt;' in m.render()` with `assert '<hello>' not in m.render()`.
