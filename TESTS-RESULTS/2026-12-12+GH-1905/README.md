# GH-1905 manual check — the landing sequence keeps hard prerequisites first

No new suite (AGENTS.md *No new tests*, GH-831). Queue from #1905: #7 "depends on #8", #8 "depends on #7"
(a cycle), #20 shares file `x` with the older #7, #10 "depends on #20".

## 1. Pure helper (`effective_sequence`, which feeds the dry-run forecast and `--plan`'s consumer check)

```bash
python3 -B - <<'PY'
import sys; sys.path.insert(0, "skills/2-daily/merge-cleanup/scripts")
import merge_cleanup as mc
rows = [{"number": 7, "body": "depends on #8", "createdAt": "2026-12-01", "files": [{"path": "x"}], "title": ""},
        {"number": 8, "body": "depends on #7", "title": ""},
        {"number": 10, "body": "depends on #20", "title": ""},
        {"number": 20, "createdAt": "2026-12-02", "files": [{"path": "x"}], "title": ""}]
print([p["number"] for p in mc.effective_sequence(rows, {10, 20}, "development")])
PY
```

| Revision | Output | Verdict |
|---|---|---|
| base `624ac40bd` (as reported in #1905) | `[10, 20]` | red: #10 ahead of its prerequisite #20 |
| this fix | `[20, 10]` | green |
| this fix, shared file removed (no cycle fallback) | `[20, 10]` | unchanged |

## 2. The landing sequence itself (`--prs 10,20 --prs-only` dry run, Phase 4 table)

Disposable fixture: a local bare origin and a primary cloned from it, the queue above served by
`TESTS-RESULTS/2026-12-12+GH-1904/gh_stub.py` through `MERGE_CLEANUP_GH_BIN`, `--standalone`.

| Revision | Sequence table | Verdict |
|---|---|---|
| base `ff8605c61` | 1 `#10`, 2 `#20` | red: the execute loop would skip #10 (prerequisite #20 still pending) |
| this fix | 1 `#20`, 2 `#10` | green |

The same `hard_ordered()` call orders both the allowlisted queue and the preview of every open PR.

## Effect on `--plan` (GH-1904)

`--plan` withholds a READY PR that the consuming run would sequence ahead of its prerequisite and names
#1905. With this fix the consuming order never has that shape, so that withholding no longer fires; the guard
stays as a cheap check. Delivery 1's receipt `TESTS-RESULTS/2026-12-12+GH-1904/` recorded the old behaviour
at its own revision (case "V4 fallback shared=True"), and is not re-run here.
