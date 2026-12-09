# GH-1891 manual checks — 2026-12-08

These are manual checks recorded under `TESTS-RESULTS/`. No test or `validate.sh` entry was added (GH-831).

- **Fix:** `ef4e6c999`
- **Base:** `010f39c80` (`utils/py/_marathon_plan.py` only, applied to the same tree, so ledger and docs are identical)
- **Disposable clone:** `XYZ-forge-gh1891-reconcile-gh-fanout-2026-12-08-verify`; the base was a detached linked worktree of it

## Checks 1–3: in-memory fake (`check_gh1891.py`)

The script patches `subprocess.run` in memory, so no GitHub or git call leaves the process. It runs `Engine(cfg).compute()` with `require_gh=True` on the real ledger (646 rows). Witnesses:
- X=32: a Queue row whose issue is CLOSED;
- Y=23: an OPEN issue on a Completed row;
- M=17: deliberately absent from the bulk list; its single lookup answers CLOSED;
- D=999999: discovered through the open list, with title "Discovery witness GH-1891";
- B=999998: OPEN, present only in the bulk list.

| Check | Base | Fix | Verdict |
|---|---|---|---|
| 1. Call count | `list:open` 1, `view` **653** | `list:open` 1, `list:all` **1**, `view` **10** (M + D + 8 capture-doc discoveries missing from the bulk list) | PASS |
| 1. Deliberate miss M | already-closed | already-closed (resolved by single view) | PASS |
| 2. X in `already-closed` | yes | yes | PASS |
| 2. Y in Completed+OPEN `drift` | yes | yes | PASS |
| 2. `already-closed` / `drift` ID sets | 2 / 2 | identical (same hash) | PASS |
| 2. D discovered with title | yes | yes | PASS |
| 2. B (bulk-only OPEN) absent | absent | absent | PASS |
| 2. Rejection control: X inverted to OPEN | — | X not in `already-closed` | control fires |
| 3. Failure after auth (fix: bulk list fails; base: every view fails), `--require-gh` | `gh=live`, 653 failed views, 0 `gh-unverified`, exit **4** | `gh=off`, **0** views, 653 `gh-unverified`, exit **6** | PASS; base reproduces the silent degradation |

Command: `python3 -B TESTS-RESULTS/2026-12-08+GH-1891/check_gh1891.py <checkout> count|parity|fail [--invert-x]`

## Check 4: live GitHub, same rate-limit window

`env -u QUEUE_PLAN_GH -u QUEUE_PLAN_GH_STATE_FILE python3 utils/py/marathon_plan.py --format json --dry-run`. The planner was called directly to avoid the reconcile fingerprint skip. `gh api rate_limit` (GraphQL) was read before and after each run.

| Head | Wall clock | GraphQL points used | Summary |
|---|---|---|---|
| Fix | **12 s** | **3** (286→289) | `items=783 active=28 waves=8 drift=true held=228 gh=live` |
| Base | **346 s** | **211** (289→500) | identical |

With the per-finding `timestamp` field stripped, all 192 JSON findings are identical between base and fix.

Point counts may be confounded by other sessions sharing the budget in the same window. The base figure (211) is below the ~650 row count, so not every `gh issue view` cost one GraphQL point in this window. The wall-clock gap is the direct measure.

## Existing suites (disposable clone, fix head)

| Suite | Result |
|---|---|
| `test/marathon-plan.sh` | 70 passed, 0 failed, 2 skipped |
| `test/gh418-planner-ledger-source.sh` | PASS |
| `test/gh698-planner-db-ratings.sh` | 16 pass, 0 fail |
| `test/gh202-wave-reconcile-issue-state.sh` | 52 pass, 0 fail |
| `test/gh168-wave-reconcile-scope.sh` | 7 pass, 0 fail |

## Final-QA round 1 fix: empty bulk stdout

Final QA found that an empty bulk response (exit 0, zero bytes) was parsed as `[]`, which brought back the per-row fan-out with `gh=live`. The fix parses the actual stdout, so empty input raises `ValueError` and flips to off. Reviewer probe, re-run on the fix through the CLI (`--require-gh --format json --dry-run`):

| Bulk response | Exit | Mode | Views |
|---|---|---|---|
| non-zero exit | 6 | off | 0 |
| empty stdout | **6** (was 4) | **off** (was live) | **0** (was 653) |
| `{` (malformed) | 6 | off | 0 |
| `[]` (valid empty list; control) | 4 | live | 653 (ordinary miss handling) |

Manual checks 1–3 re-run on the fix: unchanged (`list:all` 1, `list:open` 1, `view` 10; X/Y witnesses hold; B absent; failure → off, exit 6, 653 unverified).
