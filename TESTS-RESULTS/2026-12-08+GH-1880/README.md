# GH-1880 · Ruff lint gate: spike, red control and smoke (manual checks)

Tested revision: `0f3b1f535` (feature commit) in a disposable full clone (`<task>-verify`, canonical origin, identity bracket unchanged before/after: HEAD, `core.bare=false`, origin, local email). Interpreter `G` = the GH-1627 gate venv (Python 3.12.13, `ruff 0.17.6`). No new suite or registry entry (GH-831).

| Check | Command (shape) | Exit | Decisive output | File |
|---|---|---|---|---|
| Spike (base `043b6218d`) | `ruff check . --target-version py310` + excludes, `E4,E7,E9,F` (+`B,PLE` for categories) | 1 | 640 findings classic set; 719 with B/PLE; gating set `E9,F63,F7,F82` = exactly 3, all `antigravity.py:416` | `spike-base-stats.txt`, `spike-categorized.txt` |
| Py 3.11 parse (base) | `uv run --python 3.11 … ast.parse(…, feature_version=(3,10))` | 1 | `SyntaxError: f-string expression part cannot include a backslash` | issue #1880 |
| Py 3.11 parse (fixed) | same | 0 | `py 3.11.15 parse ok` | — (session log) |
| Behaviour equivalence | old vs new strip on 8 samples incl. `None`, `42`, nested quotes | 0 | `equivalence ok on 8 samples` | — (session log) |
| **Red control** | restore base line 416, `"$G" -m pytest test/test_python_layer.py -k ruff` | 1 | AssertionError naming `antigravity.py:416` and `invalid-syntax` | `red.txt` |
| Green | restore fix, same command `-v` | 0 | `test_ruff_lint PASSED` | `green.txt` |
| Smoke main path | `validate.sh --paths-file` (only `skills-army-hq/scripts/sync.py`), booked `XYZ_ATTEMPT_CONTEXT` | 0 | `Running python3 -m pytest test/test_python_layer.py`, `test_ruff_lint PASSED`, `passed: 8 / 8`, `+ python:test_python_layer.py` | `smoke-main.txt` |
| Smoke adjacent (new probe) | empty `HOME` (no fallback venv), PATH venv with yaml/pytest/requests/mypy but no ruff, `validate.sh --print-mode` | 3 | `ENVIRONMENT FAULT … missing modules: ruff` | `smoke-adjacent-new.txt` |
| Probe red control (base probe) | same environment, base `validate.sh` | 0 | probe passes: the new probe word is what rejects the missing install | `smoke-adjacent-base.txt` |

Paths under the operator's home are written as `~`; scratch paths as `<scratch>`.
