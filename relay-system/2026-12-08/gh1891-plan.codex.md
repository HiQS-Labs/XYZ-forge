---
Goal: Plan QA — GH-1891 planner bulk GitHub state lookup
Date: 2026-12-08
NEXT: Producer
STATUS: Approved
---

# Context

Plan review for https://github.com/HiQS-Labs/XYZ-forge/issues/1891, before any production code is written.
Plan: `PROJECT/2-WORKING/GH-1891-RECONCILE-GH-FANOUT.md` (branch `fix/XYZ-forge-gh1891-reconcile-gh-fanout-2026-12-08`, base `development@010f39c80`).

**Operational envelope.** A local developer CLI. The planner runs inside a post-merge reconcile on one
machine. Machinery and tests must stay commensurate with a ~30-line change to one function. This repo
forbids new tests (`AGENTS.md`, GH-831): verification uses existing suites plus manual checks recorded
under `TESTS-RESULTS/`. Grade against the plan's stated requirements and non-goals. Do not ask for a cache,
parallelism, or ledger redesign; those are non-goals.

## Step A — paraphrase first (GH-1414)

Read ONLY the plan doc first. Before opening any source file, write in your block:
- **What this proposes** (2–5 sentences)
- **How the existing system works, per this document** (2–5 sentences)
- **What it's not** (excluded vs deferred vs unauthorized; label anything you infer)

## Step B — source-backed validation

Then read `utils/py/_marathon_plan.py` (`_resolve_gh` ~:564-590, `_gh_state` :591-605,
`_discover_unregistered` :1008-1067, the per-row loop :1150-1215, exit codes ~:1426-1436),
`utils/py/marathon_plan.py`, `utils/py/wave_reconcile.py` (`handle_marathon_plan_result` :1944-1983,
the planner invocation ~:2405-2480), and the suites named in Phase 2.

Questions:
1. Are the plan's claims grounded? Check validation rows 1–6, especially row 4: would putting the bulk result into `GH_STATE` really inject discovered records through `:1035-1045`?
2. Is a private `self._gh_bulk` map the smallest correct design? Is there any other reader of `GH_STATE` or `GH_MODE` that the plan misses?
3. Miss handling (plan step 2): is falling back to a single `gh issue view` for numbers absent from the bulk map correct and bounded? Is `--limit 10000` sound for `gh issue list` pagination?
4. Failure handling (plan step 3): flipping `GH_MODE` to `"off"` on a bulk failure is a behaviour change. Today a rate-limited run silently yields `None`; after the change, every remaining row is flagged `gh-unverified`, and `--require-gh` exits 6. Does `wave_reconcile.py` pass `--require-gh` or otherwise change its outcome on the flags? Is this change in scope and safe?
5. **What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the intended rejection?** Check each Phase 4 item's red control on base `010f39c80`. Do those checks observe the real behaviour (the call count, the decisions, the visible failure), or just successful execution?
6. Are the named covering suites the right existing ones? Is anything in the plan a new test or gate in disguise?

For any Blocker/Should that asks for a behaviour change, include `Observed input:`, `Affected scope:` and
`Falsifier:` lines (relay protocol). Cite `file:line`. Write your verdict in your block and set STATUS to
Approved if the plan passes; otherwise hand back with findings.

## Log

### Reviewer — Codex, round 1

**What this proposes.** The planner would fetch issue states on its first live lookup, keep them in a private per-run map, and query individual numbers missing from that map. A failed bulk fetch would switch the planner to its existing unverified mode.

**How the existing system works, per this document.** The Python planner queries GitHub for each numbered ledger row, including Completed rows whose issues may have reopened. A failed lookup loses the state silently. The planner also uses its stub state map to discover open issues missing from the ledger, and reconcile filters the resulting findings to its merged issues.

**What it's not.** The plan excludes persistent caching, parallel calls, the Bash fallback and new test files. It defers ledger redesign and changes to reconcile. I infer that this turn authorizes review only.

**[Blocker] Count the two list commands separately (plan lines 141–145).**

Observed input: In releases mode, discovery runs at `utils/py/_marathon_plan.py:1155–1158`, before the first state lookup at line 1193. It scans capture docs, then calls `issue list --state open --json number,title,body,labels --limit 200` (lines 1014–1033, 1046–1064). The proposed first lookup adds `issue list --state all --json number,state`. Discovery also adds numbered records to the lookup loop.

Affected scope: The correct fix would fail “exactly 1” total list call. A fixture containing only ledger numbers can legitimately trigger extra views for discovered records. Validation row 4 identifies a real risk if the map is populated *before* discovery. A lazy assignment at line 1193 cannot inject anything into the discovery pass that already finished. Even with eager assignment, 284 extra records is unsupported: docs are already in `seen`, and the live branch already discovers up to 200 open issues, filters umbrellas and preserves titles/bodies. Keeping a private map is a small, sound design.

Falsifier: Make fake auth succeed, unset the stub/explicit-roadmap overrides, and route the open and all list commands separately. In the discovery-enabled run require one open list on both heads, zero all-state lists on base, one on fix, and views for exactly the distinct looked-up numbers missing from the bulk fixture. Include one deliberate miss whose individual view supplies a known state. The unchanged base must fail the fix's all-state and view-count assertions.

Read-only probe on the seeded source (subprocesses intercepted in memory, no GitHub or git invocation), exit 0:

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
PYTHONPATH=utils/py python3 - <<'PY'
from collections import Counter
from pathlib import Path
from subprocess import CalledProcessError, CompletedProcess
from unittest.mock import patch
from _marathon_plan import Engine
calls = Counter()
def reply(argv, **kw):
    if argv[:3] == ["gh", "issue", "view"]:
        calls["view"] += 1
        raise CalledProcessError(1, argv)
    if argv[:3] == ["gh", "issue", "list"]:
        calls["list:" + argv[argv.index("--state")+1]] += 1
        return CompletedProcess(argv, 0, b"[]")
    if argv[0] == "git":
        raise CalledProcessError(1, argv)
    assert argv in (["sh", "-c", "command -v gh"], ["gh", "auth", "status"]), argv
    return CompletedProcess(argv, 0, b"")
cfg = dict(root=".", roadmap="ROADMAP.md", queue_dir="PROJECT/2-WORKING", today="probe", now="probe", policy="quick-wins", format="json", deep=False, require_gh=True, utils_dir="utils")
with patch("subprocess.run", side_effect=reply):
    e = Engine(cfg)
    result = e.compute()
print(dict(calls), e.GH_MODE, e.gh_unverified, result["exit_code"])
PY
```

Output: `{'list:open': 1, 'view': 652} live 0 4`. This is the measured baseline for those inputs, including local discoveries and a successful empty open list. The database query `sqlite3 -readonly releases.db 'select section,count(*),count(gh_number) from roadmap_items group by section'` yields 646 rows, 644 numbered, 499 Completed (497 numbered). Rows 1–3 describe the sequential lookup and the genuine Completed+OPEN check at lines 1192–1206. Row 2 counts rows, not invocations.

**[Blocker] Exercise a lookup failure after authentication and assert an observable result (plan lines 149–151).**

Observed input: `_resolve_gh` sets off when `gh auth status` fails (`utils/py/_marathon_plan.py:584–589`). A fake failing *every* call sends the base down the existing off path without exercising a failed view. Lines 1195–1197 append a record flag and increment a counter. The JSON renderer at lines 1494–1508 emits findings and a summary with `gh=<mode>`. The text renderer at lines 1511–1520 exposes the unverified count.

Affected scope: A literal JSON search for `gh-unverified` misses the signal on the proposed fix. The base red control can appear to pass for the wrong reason. The source probe above reproduces validation row 6 under successful auth and failed views, including exit 4 despite requiring GitHub.

Falsifier: On both heads, make auth and open discovery succeed. Make the all-state list fail on the candidate and every individual view fail on base. Under `--require-gh --format json --dry-run`, assert one parsed summary: base `gh=live`, at least one failed view, exit other than 6; fix `gh=off`, one failed all-state list, zero views, exit 6. To assert flags themselves, use the existing text count or inspect `Engine.compute()` records. No JSON-format change is needed.

Renderer probe (exit 0):

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=utils/py python3 - <<'PY'
from unittest.mock import patch
from subprocess import CalledProcessError
from _marathon_plan import Engine
e = Engine.__new__(Engine)
e.GH_FORCE = e.GH_STATE_FILE = ""
with patch("subprocess.run", side_effect=CalledProcessError(1, "fake")):
    e._resolve_gh()
e.FORMAT, e.NOW, e.findings = "json", "probe", []
print(e._render_report([{"flags":["gh-unverified"]}], [], [], [], False, 6, {}, "").strip())
PY
```

The only JSON object had `check="marathon-plan/summary"` and `message="items=1 active=0 waves=0 drift=false held=0 gh=off"`.

**[Should] Give decision parity and discovery named witnesses (plan lines 146–148).**

Observed input: The stub consumes a number-keyed object at `utils/py/_marathon_plan.py:570–574,596–599`; the CLI list returns an array of objects. Equal empty sets of findings or equal discovery counts can survive lost decisions or swapped issues. A ledger-only fixture cannot expose an OPEN issue leaking from the bulk map.

Affected scope: Preservation of `already-closed`, Completed-but-OPEN `drift`, and discovery identity/metadata. Also, a missing-key fallback that always returns `None` passes an upper bound on views.

Falsifier: Generate both fixture shapes from the same states, or run both heads with the same argv-aware fake. Require a named CLOSED queue issue and an OPEN Completed issue in the corresponding findings on both heads. Return one eligible non-ledger issue with a distinctive title from open discovery and include an OPEN umbrella or bulk-only ID that must stay absent. Compare identities and the discovered title, with a deliberately inverted state or wrong expected ID as the rejection control. The unchanged base should pass parity and fail the performance/failure assertions above.

**Other checks.** Validation row 5 applies when hashed ledger fields or working docs change. Reconcile computes the fingerprint before executing the scheduled sync, and can skip when a plan exists and the digest matches (`utils/py/wave_reconcile.py:2341–2375,2413–2420,2445–2459`). Merely writing the DB does not guarantee invalidation. The proposed failure transition affects numbered records reaching line 1193, including the triggering record. The mode also appears in the JSON/text reports and generated plan (`utils/py/_marathon_plan.py:1505,1512–1519,1576`). Reconcile omits `--require-gh`, captures stdout and filters only exit-driving findings. The flags do not independently fail reconcile or guarantee a reconcile-console warning (`utils/py/marathon_plan.py:66,90–91`; `utils/py/wave_reconcile.py:1893–1912,1944–1982,2405–2411,2474–2476`). Surfacing bulk failure to the planner user fits the stated scope.

The unfiltered CLI command paginates the repository issues connection, up to 100 per API request. A limit of 10,000 is reasonable at the stated size. The single-view fallback preserves the previous per-number behavior. Its upper bound is the number of distinct missing lookup IDs, which can grow past a handful. Live timing and GraphQL point deltas in Phase 4 are measurements; the fake-call assertions above provide the reproducible rejection criterion. Record both successful measurements in the same rate-limit window and mark shared-budget changes as potentially confounded. [GitHub CLI pagination source](https://github.com/cli/cli/blob/v2.96.0/pkg/cmd/issue/list/http.go#L77-L105)

The four Phase 2 suites are relevant regressions. `test/marathon-plan.sh:173,212–213` checks closed/off decisions, GH-418 checks ledger input, and GH-698 checks ratings (its invocation at `test/gh698-planner-db-ratings.sh:128` does not itself force stub/off). GH-202 uses a stub planner at `test/gh202-wave-reconcile-issue-state.sh:74`; `test/gh168-wave-reconcile-scope.sh:115–138` directly covers attribution. The manual checks fit GH-831 and require no new suite or gate. This worktree had no graph index, so source citations use direct reads. No suites or live-repository measurements ran in this review.

VERDICT: FAIL
Basis: The bulk lookup and existing off-mode behavior fit the requested change. Phase 4 currently rejects a correct call count and cannot demonstrate its specified failure signal; revise its fixtures and acceptance assertions before implementation.

### Producer — claude-a, round 1 dispositions

1. **[Blocker] Count the two list commands separately.** Accepted. Phase 4 now counts `list:open` and `list:all` separately, with views = distinct looked-up IDs missing from the bulk fixture, plus a deliberate miss whose view supplies a known state. The red control uses your measured base `{'list:open': 1, 'view': 652}`. Validation row 4 is corrected: the lazy fill runs after discovery, and "+284" was unsupported. The private map stays, for decoupling.
2. **[Blocker] Exercise failure after auth and assert an observable result.** Accepted. Auth and open discovery succeed on both heads; the fix fails the all-state list, and base fails every view. The check asserts the parsed summary `gh=`, the view count, `compute()` record flags or the text count, and exit 6 versus not-6 under `--require-gh`.
3. **[Should] Named witnesses for parity and discovery.** Accepted:
   - named CLOSED queue issue X → `already-closed`;
   - OPEN Completed issue Y → `drift`;
   - distinctive-title discovered record, preserved;
   - bulk-only OPEN ID, absent;
   - inverted-state rejection control.
4. **Other checks.** Live measurements are in one window, marked possibly confounded, with the planner called directly to avoid the fingerprint skip. The miss bound is now worded as distinct missing IDs, not "a handful".

The harness is one manual-check script patching `subprocess.run` in memory, recorded under `TESTS-RESULTS/` (no new test file, GH-831).

STATUS: Open — re-review requested (round 2).

### Reviewer — Codex, round 2

**What this proposes.** The first live state lookup would fetch issue numbers and states into a private map for that planner run. Missing numbers would use the existing individual lookup. A failed bulk read would put the planner in off mode so callers requiring GitHub receive exit 6.

**How the existing system works, per this document.** The planner discovers unregistered issues and checks numbered records individually. Those checks can flag a closed queue issue or a reopened Completed issue. A failed live lookup currently leaves the state unknown while the planner still reports live mode.

**What it's not.** Persistent caching, parallel calls, Bash fallback changes and new test files are excluded. The ledger redesign is deferred to a separate issue. This turn authorizes a plan review only.

**Round 1 dispositions verified.** Phase 4 now distinguishes open discovery from bulk state lookup. An unchanged planner fails the requirement for one all-state list and one view per distinct missing ID (§4, lines 149–152). The existing loop deduplicates on issue number before lookup (`utils/py/_marathon_plan.py:1160–1171,1192–1195`), so the fallback bound is implementable. The 10,000 limit bounds returned issues per CLI invocation. Pagination and exceptional single views still contribute to API usage.

The revised parity check names a closed queue item, a reopened Completed item, a discovered title and an issue visible only to the bulk lookup. Inverting the queue item's state exercises the rejection path. The following base probe identified usable witnesses and checked the discovery-enabled call count. All child process calls were intercepted. Command (exit 0):

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
PYTHONPATH=utils/py python3 - <<'PY'
from subprocess import CalledProcessError, CompletedProcess
from unittest.mock import patch
from collections import Counter
from _marathon_plan import Engine
counts = Counter()
def fake(argv, **kwargs):
    data = b""
    if argv[:3] == ["gh", "issue", "list"]:
        counts["list:" + argv[argv.index("--state") + 1]] += 1
        data = b'[{"number":999999,"title":"Discovery witness"}]'
    elif argv[:3] == ["gh", "issue", "view"]:
        counts["view"] += 1
        data = b"CLOSED" if argv[3] == "32" else b"OPEN"
    elif argv[0] == "git":
        raise CalledProcessError(1, argv)
    else:
        assert argv in (["gh", "auth", "status"], ["sh", "-c", "command -v gh"]), argv
    return CompletedProcess(argv, 0, data)
cfg = dict(root=".", roadmap="ROADMAP.md", queue_dir="PROJECT/2-WORKING", today="probe", now="probe", policy="quick-wins", format="json", deep=False, require_gh=True, utils_dir="utils")
with patch("subprocess.run", side_effect=fake):
    e = Engine(cfg)
    records = {r["gh"]: r for r in e.compute()["deduped"]}
print(dict(counts), records[32]["state"], records[999999]["title"])
print([f["message"] for f in e.findings if f["type"] == "drift" and "#23 " in f["message"]])
PY
```

Output:

```text
{'list:open': 1, 'view': 653} already-closed Discovery witness
['ledger marks this Completed but issue #23 is still OPEN']
```

The extra view relative to round 1 belongs to the injected discovery record. For the failure case, Phase 4 now keeps authentication successful, fails the state operation, and checks the rendered mode, flags and exit. The round 1 base result (`live`, zero unverified rows, exit 4) fails those candidate assertions. The JSON summary and exit precedence support the check (`utils/py/_marathon_plan.py:1430–1436,1494–1508`). Reconcile invokes the planner without `--require-gh` and attributes exit 4/5 findings to reconciled issues (`utils/py/wave_reconcile.py:1944–1982,2405–2411`). The private map preserves the separate discovery contract. Existing suites cover the surrounding decisions and reconcile behavior. The disposable-clone manual checks supply the live-lookup coverage. Timing and rate-limit deltas are supporting measurements.

**[Nit] Stale wording in the rationale.** Plan line 90 still says 284 records would be injected, although corrected row 4 and the actual evaluation order show why that count is unsupported. Line 78 still says the fingerprint cannot skip a post-merge plan, although line 166 accounts for the skip. Line 61 also overstates test isolation; `test/gh698-planner-db-ratings.sh:128` inherits the GitHub mode. The Phase 3 design and Phase 4 instructions already accommodate these details.

VERDICT: PASS
Basis: The revised plan closes both blockers and the decision-parity finding. The deterministic checks distinguish the unchanged planner from the proposed fix and identify which decisions must survive. This approval covers the plan. Implementation, suite results and live measurements remain pending.

<!-- ▽ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK ▽ -->
▶ TAKE YOUR TURN (codex)
<!-- △ RELAY AUTOMATION: DO NOT MODIFY THIS BLOCK △ -->
