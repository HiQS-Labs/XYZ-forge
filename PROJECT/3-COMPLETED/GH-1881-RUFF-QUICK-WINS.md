---
gh_issue: 1881
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1881
title: "Ruff quick wins: enable F401 + F541 after safe autofix"
status: Complete
created: 2026-12-08
updated: 2026-12-09
owner: start-task (Claude Opus 5.5), operator-requested 2026-12-08
doc_type: feature
non_goals:
  - Any rule family other than F401 and F541 (E722, B904, E402, F811, F841, style rules stay out)
  - Unsafe fixes (`--unsafe-fixes`) or hand refactors beyond the six withheld F401 hits named below
  - "`ruff format` or any reformatting"
  - A new test suite, validate.sh TESTS entry or registry change (GH-831)
goal: >
  The GH-1880 Ruff gate also rejects unused imports (F401) and placeholder-free f-strings (F541),
  and the tree is clean under that wider select, with every kept import justified in place.
---

# GH-1881 · Ruff quick wins: F401 + F541

## Status

| What was just completed | What's next |
|---|---|
| Plan QA approved by Codex (round 3). Implemented at `d9cffd1e2`. Scope replay exit 0 with both negative controls exit 1, red control, and main and fallback smokes recorded in `TESTS-RESULTS/2026-12-08+GH-1881/`. | Final Codex QA, then the full gate via the push hook in a disposable clone, then the PR against the GH-1880 branch. |

## Stack

Cut from `origin/feat/XYZ-forge-gh1880-ruff-lint-gate-2026-12-08` (GH-1880, PR pending). The PR bases on that
branch and is retargeted to `development` once GH-1880 merges. GH-1880 owns `ruff.toml`, the `ruff==0.17.6` pin,
the toolchain probe and `test_ruff_lint` in `test/test_python_layer.py`; this task only widens `select`.

## Acceptance

- [ ] `ruff.toml` `[lint] select = ["E9", "F63", "F7", "F82", "F401", "F541"]`; nothing else in the file changes except its comment.
- [ ] `python3 -m ruff check --no-cache --config ruff.toml .` exits 0 on the approved commit.
- [ ] Content-exact scope replay (plan QA r1). Start from a fresh checkout of base `95946ce88`. Apply the `ruff.toml` edit. Run the pinned `python3 -m ruff check --no-cache --fix .` (safe only). Then `git apply` the committed `TESTS-RESULTS/2026-12-08+GH-1881/exceptions.patch`, which holds exactly the four named edits and is readable on its own. The check is `git diff --exit-code <replay> <candidate> -- . ':(exclude)PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md' ':(exclude)TESTS-RESULTS/2026-12-08+GH-1881' ':(exclude,glob)relay-system/2026-12-08/gh1881-*.md' ':(exclude)releases.db' ':(exclude)releases.sql'` and it must exit 0. Only this task's own plan, evidence directory, relay threads and the two ledger files are excluded (plan QA r2). Any other hunk fails it, in an allowed file or anywhere else. The ledger diff is checked separately: `git diff <base> <candidate> -- releases.sql` must show only GH-1881 rows, the generation bump and op_receipts/work_events for its gid. Two negative controls, each run against a candidate snapshot that includes the edit, must exit 1: (a) `"bin/"` → `"other/"` at `swarm_preflight.py:15`, (b) a one-line edit to `PROJECT/PDDA.md`. Commands, exit codes and outputs recorded under `TESTS-RESULTS/2026-12-08+GH-1881/`.
- [ ] Red control: reintroduce one unused import in a scratch copy of the approved commit → `pytest test/test_python_layer.py::test_ruff_lint` fails and its output names the file and `F401`; restoring it → passes. Recorded under `TESTS-RESULTS/2026-12-08+GH-1881/`.
- [ ] Full gate green on the approved commit in a disposable full clone (push-hook run), receipts + `provenance.jsonl` under `TESTS-RESULTS/2026-12-08+GH-1881/`.

## Observed problem (base: GH-1880 branch tip, rehearsed on 95946ce88)

With `select` widened to add F401/F541: 84 findings, F401 54 and F541 30. `ruff check --fix` (safe only) fixes 78
across 38 files (+42/−73 lines), leaving 8:
- `utils/py/work_connectors/__init__.py:31` `from typing import Any, Dict, List, Optional, Tuple`, all unused (5).
  Ruff withholds fixes in `__init__.py` because the import could be a re-export.
- `utils/py/work_connectors/__init__.py:144` `_has_column` in a function-local `from releases_app import (...)` (1).
- `utils/py/swarm_preflight.py:19` (2). Ruff narrows the fallback import in the `except ImportError` branch (`:26`)
  to the two names in use. The `try` line then reports `harness_home` and `resolve_tool` as unused.

## Recon

- **Gate path:** GH-1880's `test_ruff_lint` runs `python -m ruff check --no-cache --config ruff.toml <repo>` inside
  `test/test_python_layer.py`, which `validate.sh` runs on tier 3 and on tier 2 when a `*.py` path is in play.
  Widening `select` is the whole gate change. No new suite or runner.
- **Consumer sweep for every removed name** (single-line and multi-line `from <mod> import ... <name>`, plus
  `<mod>.<name>` attribute and `mock.patch("<mod>.<name>")` strings, across all `.py`/`.sh`/`.md`
  outside TESTS-RESULTS and relay-system): **zero external consumers** for all 54 F401 diagnostics (52 bindings removed, 2 kept by the swarm_preflight noqa pair). This covers the re-export-looking
  ones flagged in adjudication: `merge_cleanup.DEFAULT_NEVER_DELETE` / `resolve_canonical_issue` and
  `gate_receipt` → `archive_lane_attempts`. For the six `work_connectors` bindings being removed (`Any`, `Dict`,
  `List`, `Optional`, `Tuple`, `_has_column`), nothing reaches them through the package. The package's real consumers
  (`github_labels`, `github_board`, `_ConnectorLock`, `dispatch` from `releases_app.py:1636`, `label_events_after`
  from `test/gh646_status_label.py:20`) use other symbols, which are unchanged. No package defines `__all__` over a
  removed name, and no removed import is a bare side-effect `import x`.
- **Availability-fallback import:** `swarm_preflight.py:18-26` is a `try`/`except ImportError` pair that retries
  `harness_paths` from `XYZ_HARNESS`/`SWARM_PREFLIGHT_ROOT`/`MARATHON_ROOT`. `harness_home` is only a function local
  (`:1255`) and `resolve_tool` is unused, so both names are dead. The pair is still kept textually identical so the
  two branches bind the same names.
- **F541 safety:** every fix only drops the `f` prefix from a literal with no `{}` (including one `rf'…'` → `r'…'`
  at `swarm_preflight.py:453`). Runtime value is unchanged.
- **Published-skill files** touched: kickstart, agent-chorus, merge-cleanup, weekly-planner scripts. The full gate
  includes the publisher suites (gh620/gh589), so no separate step is needed.

Triangulate card: reversible x crossing (many files, one mechanical transform) → floor: recon-lite + falsify.
Falsified: (1) "some removed import is a re-export someone uses": dead, the sweep found zero consumers.
(2) "ruff's fixes could change runtime values": dead, F401 removes unused bindings, and F541 strips `f` from
placeholder-free literals. Shape: one autofix pass + 2 noqa + 2 hand removals + one config line.

## Rating (2026-12-08): rated 35/20/50/85

- **sev 20:** dead code only. No crash, data loss or blocked work: F401/F541 have no runtime effect.
- **pri 35:** low urgency. The operator queued it right after GH-1880, and it locks in a ratchet cheaply while the cleanup is fresh.
- **appeal 50:** neutral (no operator value given).
- **effort 85:** mechanical safe autofix + one config line, rehearsed end to end.
- **Recurrence:** n/a (new lint adoption, no incident class). Trend unknown.

## Bet check

- *Outcome:* dead imports and placeholder-free f-strings stop accumulating, because the gate rejects them.
- *Smallest bet:* safe autofix + config widen. Not built: other rules, unsafe fixes, refactors.
- *Alternative rejected:* noqa all 54 / leave F401 off. That keeps the dead code and gives up the gate.
  Applying unsafe fixes as well would remove the swarm_preflight fallback names, which the operator asked to keep.
- *Rollback:* revert the commit. Pure deletions plus one config line; no behaviour or schema change.

## Implementation (ordered, verification inline)

1. Clone from origin at the GH-1880 head; branch `feat/XYZ-forge-gh1881-ruff-quick-wins-2026-12-08`.
2. Edit `ruff.toml` `select` to add `"F401", "F541"` and update its comment line.
3. `python3 -m ruff check --no-cache --fix .` (safe fixes only). Expect "78 fixed, 8 remaining".
4. `swarm_preflight.py`: restore `:26` to the full name list and add `# noqa: F401` on `:19` and `:26` with the
   reason "try/except fallback pair binds the same harness_paths names". `work_connectors/__init__.py`: delete the
   unused `typing` import line and `_has_column` from the local import.
5. `ruff check` exits 0. `python3 -m pytest test/test_python_layer.py -q` passes (focused).
6. Scope replay with its negative control (Acceptance), the red control, and two smokes, all recorded under
   `TESTS-RESULTS/2026-12-08+GH-1881/`. Main path: `python3 utils/py/swarm_preflight.py --help`, plus a direct
   package import, `PYTHONPATH=utils/py python3 -B -c "import work_connectors; from work_connectors import
   _ConnectorLock, label_events_after, dispatch; print(work_connectors.__file__)"`. Adjacent path: the
   `XYZ_HARNESS` fallback. Copy `swarm_preflight.py` alone to a temp dir with no adjacent `harness_paths`, then run
   it with `XYZ_HARNESS=<candidate clone> python3 -E <copy> --help` so the `except ImportError` branch binds.
7. Final Codex QA, then full gate via push hook from a disposable clone, then the PR (base = GH-1880 branch).
