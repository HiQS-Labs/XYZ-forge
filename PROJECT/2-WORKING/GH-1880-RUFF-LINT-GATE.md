---
gh_issue: 1880
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1880
title: "Adopt Ruff lint-only in the full gate (py310 crash found by spike)"
status: Active
created: 2026-12-08
updated: 2026-12-08
owner: start-task (Claude Opus 5.5), operator-requested 2026-12-08
doc_type: feature
non_goals:
  - "`ruff format` or any reformatting pass"
  - Cleanup of the 700+ non-gating findings (follow-up ratchet, one rule family per PR)
  - A new test suite, validate.sh TESTS entry or registry change (GH-831)
  - Changes to relay-automation/target-checks.sh or hosted workflow files
goal: >
  Ruff runs automatically wherever the full gate runs (the merge sequence's Large/promotion
  qualification, ci-local.sh, the pre-push hook on tier 3, and tier 2 on *.py changes), gating
  only on rules that catch code that cannot run, and the tree is green under it.
---

# GH-1880 · Ruff lint-only in the full gate

## Status

| What was just completed | What's next |
|---|---|
| Spike (Ruff 0.17.6), issue #1880 with plan sketch and categorized results, intake rated 55/45/50/70, recon and triangulate card. | Codex plan QA via relay-xyz, then implementation in this clone. |

## Acceptance

- [ ] Root `ruff.toml` with exactly: `target-version = "py310"`, `extend-exclude = ["TESTS-RESULTS", "relay-system", ".xyz"]`, `[lint] select = ["E9", "F63", "F7", "F82"]`.
- [ ] `requirements-dev.txt` pins `ruff==0.17.6`; the validate.sh toolchain probe lists `ruff`.
- [ ] `test/test_python_layer.py` runs `python3 -m ruff check` with the root config and fails on a seeded py310 syntax error (red control, recorded under `TESTS-RESULTS/`), passes on the fixed tree.
- [ ] `skills/3-weekly/task-sync/scripts/adapters/antigravity.py` parses on Python 3.10/3.11 (`uv run --python 3.11` probe) with unchanged output for the line's inputs.
- [ ] Full `./validate.sh` green on the approved commit.

## Observed problem

- No Python linter exists in the repo (no `ruff.toml`, `pyproject.toml`, flake8 or pylint config).
- Spike on `development` @ `043b6218d` (results: issue #1880 comment 7528148563): with the gating set `E9,F63,F7,F82` at `py310`, exactly 3 findings, all at `antigravity.py:416`: `return f"[Tool] {str(summary).strip('\'\"')}"` — a backslash inside an f-string expression, legal only from Python 3.12 (PEP 701). `uv run --python 3.11` raises `SyntaxError: f-string expression part cannot include a backslash`. The repo's floor is 3.10 (`mypy.ini` `python_version = 3.10`; `validate.sh` probe requires `>= 3.10`), but the gate runs on 3.12/3.14, so nothing caught it.
- Broader read (`E4,E7,E9,F,B,PLE`): 719 findings — Critical 3 (+1 intentional bidi fuzz payload at `utils/py/fuzz_engine.py:70`), High 99, Medium 155, Low 461, safe-autofix quick wins 89.

## Recon (base `043b6218d`)

- **Gate python layer:** `validate.sh:1470-1485` runs `python3 -m pytest test/test_python_layer.py` on tier 3 and on tier 2 when `T2_PYTEST=1` (a `*.py` path in play, `validate.sh:839`).
- **Precedent (GH-1519):** mypy was wired exactly this way — `test/test_python_layer.py:46-50` runs `python3 -m mypy --config-file mypy.ini`; `validate.sh:1040` adds `mypy` to `_xyz_python_probe`'s module list; `requirements-dev.txt` pins `mypy==1.14.1`.
- **Merge sequence:** merge-cleanup → `wave_reconcile.py --qualify` picks Small/Medium/Large; Large and `--promotion` run the full registry (`ROUTER.md` §gate, lines 118-131), which includes the python layer. `ci-local.sh` (qualifying run) is tier 3.
- **Hosted:** `.github/workflows/ci.yml:184,402` and `wave-reconcile.yml:52` already `pip install -r requirements-dev.txt`, so the pin reaches hosted runs with no workflow edit.
- **Interpreter:** machine `python3` (3.14) lacks mypy; the gate uses the GH-1627 venv fallback `~/.cache/xyz-forge-test-venv` (3.12), which currently lacks `ruff`.
- **target-checks.sh:126** auto-adds `ruff check .` when a `ruff.toml` exists, but it is only consulted for a `--target-root` with no `validate.sh` (`utils/py/marathon_drive.py:1511`). XYZ-forge has `validate.sh`, so this seam does not fire here; consumer repos are unaffected because `ruff.toml` is not published downstream unless listed in the child manifest.
- **Ruff packaging:** the PyPI `ruff` wheel ships the binary and `ruff/__main__.py`, so `python3 -m ruff` and `import ruff` both work — same probe shape as mypy.

Triangulate card: reversible x crossing → floor recon-lite + falsify. Falsified: (1) "relays on forge will run ruff" — dead, target-checks never runs on a root with `validate.sh`; (2) "gate machines already have ruff" — dead, the gate venv lacks it, so the probe would ENV-FAULT every push until installed. Shape kept small: one assertion, one pin, one probe word, one config file; rollout installs ruff into the gate venv.

## Parameters (operator-requested; reviewer to validate fit)

| Parameter | Value | Why it fits this repo |
|---|---|---|
| Mode | lint only, no `ruff format` | Formatting 362 files would conflict with every parallel session/clone. |
| `target-version` | `py310` | Matches `mypy.ini` and the gate's `>= 3.10` floor; it is what surfaced the 3.11 crash. |
| `extend-exclude` | `TESTS-RESULTS`, `relay-system`, `.xyz` | Archived evidence (221 of 362 `.py` files), relay transcripts, vendored copies — not live code. |
| `select` | `E9`, `F63`, `F7`, `F82` | Syntax errors, invalid comparisons, misplaced control flow, undefined names: code that cannot run. Green after one fix. This narrows the earlier "E4,E7,E9,F" recommendation on spike evidence: that set has 640 findings at base. |
| Permanently off | `E701`, `E702`, `E731`, `E741`, `E402` | Encode the repo's deliberate compact style and `sys.path` bootstrapping. |
| Version | `ruff==0.17.6` pinned | Pinning keeps local and hosted results identical. |

## Preflight bet check

- **Outcome sought:** code that cannot run on the supported Python never lands again, checked automatically at the end of the merge sequence.
- **Smallest viable bet:** the four-family gating set in the existing python layer. Not built: rule ratchet, formatter, new suite, workflow edits.
- **Alternative rejected:** `python3 -m compileall` under a 3.10 interpreter — needs a second interpreter on every gate host and catches syntax only, not undefined names. A separate validate.sh step — new gate machinery (GH-831).
- **Rollback:** revert the PR; the pin and probe word go with it. Gate venvs keep an unused ruff install, harmless.

## Operator tradeoff (GH-831)

AGENTS.md *No new tests* forbids new gate machinery. The operator explicitly asked (2026-12-08) for Ruff to run automatically in the full suite. This extends the existing `test_python_layer.py` with one assertion following the GH-1519 mypy precedent; it adds no suite, no TESTS entry and no registry change. Recorded per AGENTS.md "honor and record explicit scoped operator tradeoffs".

## Implementation (ordered, verification inline)

1. Add root `ruff.toml` (parameters above). Verify: `ruff check .` from the clone root reports exactly the 3 `antigravity.py:416` findings.
2. Fix `antigravity.py:416`: hoist the quote set to a module constant or local (e.g. `_QUOTES = "'\""`) and use `str(summary).strip(_QUOTES)`. Verify: `ruff check .` exits 0; `uv run --python 3.11 --no-project python -c "import ast; ast.parse(...)"` exits 0; a one-line before/after equivalence on sample inputs (`"'x'"`, `'"y"'`, `"z"`).
3. `requirements-dev.txt`: add `ruff==0.17.6`. Install into the gate venv: `~/.cache/xyz-forge-test-venv/bin/python3 -m pip install -r requirements-dev.txt`.
4. `validate.sh:1040`: add `ruff` to the probe module list and to the ENVIRONMENT FAULT message's module list (`:1064`). Verify: `./validate.sh --print-mode` still passes the probe with the venv.
5. `test/test_python_layer.py`: add `test_ruff_lint` running `[sys.executable, "-m", "ruff", "check", "--config", ruff.toml, REPO_ROOT]` with `--no-cache`, asserting returncode 0. Verify: `python3 -m pytest test/test_python_layer.py -k ruff` passes; **red control**: revert step 2 in a disposable copy → the test fails naming `antigravity.py:416`. Record under `TESTS-RESULTS/2026-12-08+GH-1880/`.
6. Docs: one line in `ROUTER.md` step 6 naming ruff beside mypy; a CHANGELOG entry.
7. Final gate: full `./validate.sh` (python change → classified route) from a disposable full clone; push from that clone.

## Smoke (GH-1088)

- Main path: `./validate.sh --tier 2` on this diff runs the python layer including ruff → green.
- Adjacent path: a second run (cache-free, `--no-cache`) gives the same result; and a fresh clone whose venv lacks ruff gets the ENVIRONMENT FAULT naming `ruff` (exit 3), not a late pytest failure.

## Risks

- Every gate host must reinstall `requirements-dev.txt` once; until then pushes ENV-FAULT with the fix named in the message (same as GH-1519). Mitigation: install in this machine's gate venv as part of step 3; note it in the PR.
- Ruff upgrades can add syntax checks; the exact pin prevents silent drift.

## Rating rationale (2026-12-08)

`rated 55/45/50/70`. Severity 45: one confirmed crash-on-import for Python 3.10/3.11 in an occasional skill (task-sync's Antigravity adapter); the gate hosts run 3.12+, so it is latent rather than observed by users. Priority 55: operator asked for it now. Appeal 50 (neutral; no explicit score given). Effort 70: four small edits plus one-line fix. Recurrence: unknown trend — no prior lint or py-version-syntax issues found in the last 28 days (prior-art recon: zero matching issues; six substring hits were "truffle"/review-text mentions).

## Follow-up (separate issues)

Rule ratchet, one family per PR after its cleanup: F401+F541 (safe autofix, 78 hits) → F811/F841 → E722/B023/B006.
