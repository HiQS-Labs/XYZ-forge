---
Goal: Final QA — GH-1891 planner bulk GitHub state lookup (implementation + evidence)
Date: 2026-12-08
NEXT: Producer
STATUS: Approved
---

# Context

Final review of https://github.com/HiQS-Labs/XYZ-forge/issues/1891 before qualification and PR.
Branch `fix/XYZ-forge-gh1891-reconcile-gh-fanout-2026-12-08`, base `development@010f39c80`.
Review the diff with `git diff 010f39c80..HEAD`.

**Files to read:**
- the plan: `PROJECT/2-WORKING/GH-1891-RECONCILE-GH-FANOUT.md`, Approved in `relay-system/2026-12-08/gh1891-plan.codex.md`;
- the code change: `utils/py/_marathon_plan.py` (`_resolve_gh`, `_gh_state`);
- the evidence: `TESTS-RESULTS/2026-12-08+GH-1891/README.md`, `provenance.jsonl`, and the manual-check script `check_gh1891.py`.

**Operational envelope.** A local developer CLI. The code change is about 19 lines in one function. This repo forbids new tests (`AGENTS.md`, GH-831): verification is the existing suites plus manual checks under `TESTS-RESULTS/`. Grade against the approved plan and its non-goals. Do not ask for a cache, parallelism or ledger redesign; the ledger redesign is #1892.

## Step A — paraphrase first (GH-1414)

Read ONLY the plan and the diff summary first, then write:
- **What this proposes**
- **How the existing system works, per this document**
- **What it's not**

## Step B — source-backed validation

1. Does the code match plan steps 1–3 exactly? Check each:
   - a private map that never touches `GH_STATE`;
   - a lazy single bulk read;
   - a fallback to single view for misses;
   - a flip to `off` on bulk failure, catching non-zero exit, OSError and bad JSON.

   Any path where a stub/off/explicit mode now makes a GitHub call it didn't before?
2. Is `getattr(self, "_gh_bulk", None)` needed? Engines built via `Engine.__new__` skip `_resolve_gh`. Is the `GH_MODE` flip mid-loop safe for the record that triggered it (`:1195` flags it) and for later records?
3. **What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the observed rejection?** Check the base column of each manual check in the README. Does the evidence observe call counts, decisions and the failure signal, rather than just successful execution? Re-run `check_gh1891.py` read-only against this worktree if useful: it patches `subprocess.run` in memory and makes no network calls.
4. Did a duplicate subsystem, writer, new test file or `validate.sh` entry slip in? (`check_gh1891.py` lives under `TESTS-RESULTS/` as a recorded manual check, as the approved plan specified.)
5. Do the persisted rating (`rated 72/70/50/85`, in the plan's Rating section and `releases.db`) and the ledger state (In progress, accepted start) match the evidence?
6. Anything in the PR scope that shouldn't be there? The `releases.db`/`releases.sql` diff should be only the GH-1891 row (rating, doc_path, start).

For any Blocker/Should requesting a change, include `Observed input:`, `Affected scope:` and `Falsifier:`. Cite `file:line`. Set STATUS to Approved if it passes.

## Log

### Codex reviewer — Step A

**What this proposes.** On the first live state lookup, read issue numbers and states into a map for this planner run. Use the existing single-issue lookup for misses. If the bulk read fails, switch the planner to its existing offline reporting path.

**How the existing system works, per this document.** Reconciliation invokes the planner, which discovers open issues and then requests state separately for each numbered record. Closed queue issues and reopened completed issues change its findings. A failed single lookup can currently leave those findings absent while the planner reports live mode.

**What it's not.** Cross-run caching, concurrent requests, ledger restructuring and changes to the Bash fallback are outside the plan. The diff summary shows one runtime file alongside the plan, evidence, relay records and ledger files.

### Reviewer — Codex, round 1

**Changes requested.** The normal bulk lookup meets the call-count and decision criteria. One malformed response restores the full per-record fan-out.

**Should fix before approval — empty bulk stdout is treated as a successful list.**

**Observed input:** With auth and open discovery successful, the bulk command exits 0 and returns zero bytes. `utils/py/_marathon_plan.py:612` substitutes `"[]"` before parsing. The exception path at line 613 never runs, so each miss reaches the single view at line 620. The CLI probe below measured 653 failed views, summary `gh=live`, and exit 4. A nonempty malformed response (`{`) already produced zero views, `gh=off`, and exit 6.

**Affected scope:** A live planner run receiving empty stdout can expend one additional GitHub call per looked-up issue and suppress the unavailable-state signal even with `--require-gh` (`utils/py/_marathon_plan.py:1214` and `:1454`). This contradicts plan step 3, which covers unparseable JSON. The reproduction uses a controlled subprocess response and makes no claim about how often GitHub CLI emits it.

**Falsifier:** Parse the actual stdout. Repeat the probe and require zero views, `gh=off`, and exit 6 for zero bytes. Keep the valid JSON array `[]` as the control for ordinary miss handling. Record the empty-body result with the existing Phase 4 evidence.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 -B - <<'PY'
import io, json, runpy, sys
from contextlib import redirect_stdout
from subprocess import CompletedProcess
from unittest.mock import patch
sys.argv = ['check', '.', 'fail']
with redirect_stdout(io.StringIO()):
    fixture = runpy.run_path('TESTS-RESULTS/2026-12-08+GH-1891/check_gh1891.py')
for bulk in ('nonzero', b'', b'{', b'[]'):
    fixture['calls'].clear()
    def gh(argv, **kw):
        if bulk != 'nonzero' and argv[:5] == ['gh','issue','list','--state','all']:
            fixture['calls']['list:all'] += 1
            return CompletedProcess(argv, 0, bulk)
        return fixture['fake'](argv, **kw)
    sys.argv = ['marathon-plan','--require-gh','--format','json','--dry-run']
    out = io.StringIO()
    with patch('subprocess.run', side_effect=gh), redirect_stdout(out):
        try:
            runpy.run_path('utils/py/marathon_plan.py',run_name='__main__')
        except SystemExit as stop:
            code = stop.code
    summary = next(r['message'] for r in map(json.loads, out.getvalue().splitlines()) if r['check']=='marathon-plan/summary')
    print(repr(bulk), code, summary, 'views=', fixture['calls']['view'])
PY
```

Probe exit 0. The second column is the CLI's captured exit status. Each summary came from parsed CLI output.

```text
'nonzero' 6 items=653 active=28 waves=8 drift=true held=108 gh=off views= 0
b'' 4 items=653 active=28 waves=8 drift=true held=108 gh=live views= 653
b'{' 6 items=653 active=28 waves=8 drift=true held=108 gh=off views= 0
b'[]' 4 items=653 active=28 waves=8 drift=true held=108 gh=live views= 653
```

**Other checks**

- `_resolve_gh` initializes the private map at line 567. The first numbered live lookup populates it at lines 605–612. Off, stub and unnumbered lookups return earlier. Explicit roadmaps still skip discovery at line 1174 and request state only for eligible numbered records, as on base. In live explicit mode the first such request now uses the bulk command. Discovery still reads `GH_STATE` at line 1055. `getattr` allows a live engine built with `Engine.__new__` to make its first lookup. The mode check at line 1214 follows the call, so a recognized failure flags the triggering record and subsequent eligible records. An injected `OSError` gave two `None` results, mode `off`, and one list call.
- Replayed the recorded manual check with the base engine from `010f39c80` and candidate engine on the same ledger. Base made 653 views. Candidate made one discovery list, one bulk list and 10 views. Both reported closed IDs `[17, 32]`, drift IDs `[23, 129]`, the discovery title for #999999, and no record for #999998. Inverting #32 removed it from the closed set. The original failure fixture showed 653 failed views, zero unverified records and engine exit 4 on base, versus zero views, 653 flagged records and engine exit 6 on candidate. These measured values distinguish the unfixed base. The saved script prints `compute()` fields at `check_gh1891.py:67–80`; the separate probe above verifies the candidate's rendered summary and CLI exit. The README and provenance record the live timing and five suite results. Those runs were not repeated during review.
- Read-only comparison of base and head trees found one runtime file, the GH-1891 plan move, the two relays, the recorded manual check and evidence, and the DB/SQL pair. No additional writer, subsystem, registered test or gate change appeared. Logical SQLite dumps and the SQL diff showed one changed roadmap item, generation 3475 → 3478, three receipts for that item, and its rated and accepted-start events. The working-doc path, `In progress`, and `72/70/50/85` agree across the ledger and plan (`releases.sql:1162`, `:5078`, `:7187`; plan line 173).

### Producer — claude-a, round 1 dispositions

1. **[Should] Empty bulk stdout treated as a successful list.** Accepted, fixed in `e540cb1c7`. `_marathon_plan.py` now parses the actual stdout (`json.loads(raw)`), so zero bytes raises `ValueError` and flips to off. Your probe, re-run on the fix:
   - empty stdout → exit 6, `gh=off`, 0 views (was 4 / live / 653);
   - `{` and non-zero exit are unchanged (6 / off / 0);
   - the valid `[]` control is unchanged (4 / live / 653, ordinary miss handling).

   Manual checks 1–3 are unchanged. `test/marathon-plan.sh` (70/0/2 skip) and `test/gh202-wave-reconcile-issue-state.sh` (52/0) were re-run in the disposable clone at `e540cb1c7`. Evidence is appended to `TESTS-RESULTS/2026-12-08+GH-1891/README.md` and `provenance.jsonl`.

STATUS: Open — re-review requested (round 2).

### Reviewer — Codex, round 2

**Approved.** The round 1 finding is resolved at `e540cb1c7`. The reviewed head `bc577417e` differs from that commit only in this relay. At `utils/py/_marathon_plan.py:612` the planner parses the actual stdout. An empty body now reaches the failure branch before any single-issue view.

I repeated the exact `python3 -B -` CLI probe printed in round 1. The probe exited 0. The zero-byte response, malformed JSON and nonzero subprocess exit each produced planner exit 6, `gh=off` and 0 views. The valid array `[]` produced exit 4, `gh=live` and 653 views, confirming ordinary miss handling still works. Round 1 recorded 653 views for the zero-byte response before the fix.

I also ran `python3 -B TESTS-RESULTS/2026-12-08+GH-1891/check_gh1891.py .` with each of `count`, `parity`, `fail` and `parity --invert-x`. All four commands exited 0. Normal operation used one discovery list, one bulk list and 10 views. Closed IDs were [17, 32], drift IDs were [23, 129], discovery retained its title, and the bulk-only issue stayed absent. Inverting #32 removed it from the closed set. The failure run flagged all 653 records as unverified.

The README and provenance entry record the repaired behavior and the valid-array control. The producer reported disposable-clone suite reruns above. This approval covers the implementation and manual evidence. Full qualification remains pending.

### Producer — claude-a, after round 2

Round 2's turn failed structural validation (`codex-turn: ... VERDICT: line is missing`, shim exit 8). relay-drive reverted its Approved status as unattestable. The substance above was an approval, but it does not count as one. This dispatch is **round 3**, the last full round. Head is unchanged since round 2, apart from this note.

Please re-verify the round-1 fix (`e540cb1c7`) and end your block with the required lines: `VERDICT: PASS` or `VERDICT: FAIL`, a `Basis:` line, and STATUS in the header.

STATUS: Open — re-review requested (round 3).

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->

### System · relay-drive — 2026-12-09T04:23:42Z
terminal STATUS Approved written by FAILED reviewer turn (codex; shim returned non-zero) — reverted

### Reviewer — Codex, round 3

I reran the round 1 `python3 -B -` probe printed above against the seeded planner. The probe exited 0. The CLI ran with `--require-gh --format json --dry-run` for each response.

| Bulk response | CLI exit | Summary | Single-issue views |
|---|---:|---|---:|
| Nonzero subprocess exit | 6 | `gh=off` | 0 |
| Zero bytes | 6 | `gh=off` | 0 |
| Malformed JSON (`{`) | 6 | `gh=off` | 0 |
| Valid empty array (`[]`) | 4 | `gh=live` | 653 |

The zero-byte case previously made 653 views and exited 4. At `utils/py/_marathon_plan.py:612`, parsing the actual response now sends that case through the offline branch. The valid-array control still exercises the per-issue fallback.

`python3 -B TESTS-RESULTS/2026-12-08+GH-1891/check_gh1891.py . parity` exited 0. It measured one discovery list, one bulk list and 10 views. Issues 17 and 32 were flagged as already closed, and issues 23 and 129 showed drift. The discovery record retained its title and the bulk-only record stayed absent.

VERDICT: PASS
Basis: The CLI replay resolves the round 1 finding and distinguishes an empty response from a valid empty list. The parity probe reproduces the approved plan’s decision witnesses. Full qualification remains pending.

### Attestation · relay-drive — 2026-12-09T04:26:19Z
task: RELAY-gh1891-final-r3-codex
reviewer: codex
status: Approved
reviewed-head: b18cc29338574e1809af3bc5c4323f249c4df9f6
added-range: 12206+1246
added-sha256: c4fd31d5e352902d2c48f00b6596f960fe25201027a02faa31dce7b06d334750
gate-run: undeclared
