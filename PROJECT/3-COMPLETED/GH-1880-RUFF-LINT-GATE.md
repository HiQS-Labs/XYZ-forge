---
gh_issue: 1880
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1880
title: "Adopt Ruff lint-only in the full gate (py310 crash found by spike)"
status: Complete
created: 2026-12-08
updated: 2026-12-09
owner: start-task (Claude Opus 5.5), operator-requested 2026-12-08
doc_type: feature
non_goals:
  - "`ruff format` or any reformatting pass"
  - Cleanup of the 700+ non-gating findings (follow-up ratchet, one rule family per PR)
  - A new test suite, validate.sh TESTS entry or registry change (GH-831)
  - Changes to relay-automation/target-checks.sh or hosted workflow files
goal: >
  Ruff runs automatically wherever the existing Python layer runs (every full-suite execution,
  the local Small batch sweep, and tier 2 on *.py changes), gating only on rules that catch
  code that cannot run, and the tree is green under it. The merge-sequence cadence itself is
  unchanged (see "Merge-sequence cadence").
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
- [ ] The merge-sequence cadence table below states where Ruff runs and where it does not; no cadence change is made.

## Observed problem

- No Python linter exists in the repo (no `ruff.toml`, `pyproject.toml`, flake8 or pylint config).
- Spike on `development` @ `043b6218d` (results: issue #1880 comment 7528148563): with the gating set `E9,F63,F7,F82` at `py310`, exactly 3 findings, all at `antigravity.py:416`: `return f"[Tool] {str(summary).strip('\'\"')}"` — a backslash inside an f-string expression, legal only from Python 3.12 (PEP 701). `uv run --python 3.11` raises `SyntaxError: f-string expression part cannot include a backslash`. The repo's floor is 3.10 (`mypy.ini` `python_version = 3.10`; `validate.sh` probe requires `>= 3.10`), but the gate runs on 3.12/3.14, so nothing caught it.
- Broader read (`E4,E7,E9,F,B,PLE`): 719 findings — Critical 3 (+1 intentional bidi fuzz payload at `utils/py/fuzz_engine.py:70`), High 99, Medium 155, Low 461, safe-autofix quick wins 89.

## Recon (base `043b6218d`)

- **Gate python layer:** `validate.sh:1470-1485` runs `python3 -m pytest test/test_python_layer.py` on tier 3 and on tier 2 when `T2_PYTEST=1` (a `*.py` path in play, `validate.sh:839`).
- **Precedent (GH-1519):** mypy was wired exactly this way — `test/test_python_layer.py:46-50` runs `python3 -m mypy --config-file mypy.ini`; `validate.sh:1040` adds `mypy` to `_xyz_python_probe`'s module list; `requirements-dev.txt` pins `mypy==1.14.1`.
- **Merge sequence (corrected in plan QA round 1):** see "Merge-sequence cadence" below. `ci-local.sh` (qualifying run) is tier 3.
- **Hosted:** `.github/workflows/ci.yml:184,402` and `wave-reconcile.yml:52` already `pip install -r requirements-dev.txt`, so the pin reaches hosted runs with no workflow edit.
- **Interpreter:** machine `python3` (3.14) lacks mypy; the gate uses the GH-1627 venv fallback `~/.cache/xyz-forge-test-venv` (3.12), which currently lacks `ruff`.
- **target-checks.sh:126** auto-adds `ruff check .` when a `ruff.toml` exists. The marathon gate dispatch consults it only for a `--target-root` with no `validate.sh` (`utils/py/marathon_drive.py:1504-1524`), so the normal path never reaches it on Forge; invoking the detector on Forge by hand would select Ruff and validate, which both pass. Consumers: the mini publisher allowlists exclude the root config (`utils/py/xyz_mini_sync.py:61-121,173-179`) and `xyz-vendor.sh` omits it (`:435-451`). The vendored `test/test_python_layer.py` would lack the config if run by hand under `.xyz/`, exactly as its existing mypy call already lacks `mypy.ini`; the normal consumer gate never runs it.
- **Ruff packaging:** the PyPI `ruff` wheel ships the binary and `ruff/__main__.py`, so `python3 -m ruff` and `import ruff` both work — same probe shape as mypy.

Triangulate card: reversible x crossing → floor recon-lite + falsify. Falsified: (1) "relays on forge will run ruff" — dead, target-checks never runs on a root with `validate.sh`; (2) "gate machines already have ruff" — dead, the gate venv lacks it, so the probe would ENV-FAULT every push until installed. Shape kept small: one assertion, one pin, one probe word, one config file; rollout installs ruff into the gate venv.

## Merge-sequence cadence (where Ruff runs after this change)

Ruff rides the Python layer, so it runs exactly where that layer runs today:

| Route | Runs Ruff? | Source |
|---|---|---|
| Local Small batch sweep at the end of a merge batch (`validate.sh --sequential --subsystem small`) | yes | `validate.sh:922-930` sets `T2_PYTEST=1` for `small` |
| Explicit non-promotion `wave_reconcile.py --qualify` | yes (Small or full) | `utils/py/wave_reconcile.py:674-699,770-774` |
| Promotion dispatch (`wave-reconcile.yml --promotion`, full registry) | yes | `.github/workflows/wave-reconcile.yml:63-71`, `wave_reconcile.py:702-714` |
| `ci-local.sh`, any full `./validate.sh`, pre-push hook when it routes full | yes | `validate.sh:1470` (tier 3) |
| Tier 2 push touching a `*.py` path | yes | `validate.sh:839` |
| Default local merge writer (`merge_cleanup.py:1817-1823`, `--root`/`--pr` only) | no (runs no suite) | — |
| Medium/Large batch sweeps deferred to hosted promotion | not locally; yes at promotion | `.merge-cleanup.json:3-5`, `batch_record.py:550-565`, `merge_cleanup.py:3969-3999` |
| Docs-only push / narrow tier 2 with no Python trigger | no | `githooks/pre-push:341-359`, `validate.sh:905-930` |

The operator's premise that a full suite runs locally at the end of every merge sequence does not hold as stated: the local Small batch sweep is a tier-2 run that includes the Python layer (so Ruff runs), and explicit non-promotion qualification runs only when landings are pending (`wave_reconcile.py:702-714`). Medium/Large full runs happen at hosted promotion by design (GH-1127, decision #1131). Adding a local full rerun per batch is a separate cadence decision and is **not** in this PR. It is raised in the PR for the operator to decide.

## Parameters (operator-requested; reviewer to validate fit)

| Parameter | Value | Why it fits this repo |
|---|---|---|
| Mode | lint only, no `ruff format` | Formatting 362 files would conflict with every parallel session/clone. |
| `target-version` | `py310` | Matches `mypy.ini` and the gate's `>= 3.10` floor; it is what surfaced the 3.11 crash. |
| `extend-exclude` | `TESTS-RESULTS`, `relay-system`, `.xyz` | Archived evidence (221 of 362 `.py` files), relay transcripts, vendored copies — not live code. |
| `select` | `E9`, `F63`, `F7`, `F82` | Invalid comparisons, misplaced control flow, undefined names and (E9) I/O errors; Ruff's parser reports `invalid-syntax` independently of `select`. Selected correctness errors plus syntax, not a general runtime guarantee. Green after one fix. This narrows the earlier "E4,E7,E9,F" recommendation on spike evidence: that set has 640 findings at base. |
| Permanently off | `E701`, `E702`, `E731`, `E741`, `E402` | Encode the repo's deliberate compact style and `sys.path` bootstrapping. |
| Version | `ruff==0.17.6` pinned | Pinning keeps local and hosted results identical. |

## Preflight bet check

- **Outcome sought:** the selected syntax and correctness errors on the supported Python are caught automatically wherever the Python layer runs (routes in "Merge-sequence cadence").
- **Smallest viable bet:** the four-family gating set in the existing python layer. Not built: rule ratchet, formatter, new suite, workflow edits.
- **Alternative rejected:** `python3 -m compileall` under a 3.10 interpreter — needs a second interpreter on every gate host and catches syntax only, not undefined names. A separate validate.sh step — new gate machinery (GH-831).
- **Rollback:** revert the PR; the pin and probe word go with it. Gate venvs keep an unused ruff install, harmless.

## Operator tradeoff (GH-831)

AGENTS.md *No new tests* forbids new gate machinery. The operator explicitly asked (2026-12-08) for Ruff to run automatically in the full suite. This extends the existing `test_python_layer.py` with one assertion following the GH-1519 mypy precedent; it adds no suite, no TESTS entry and no registry change. Recorded per AGENTS.md "honor and record explicit scoped operator tradeoffs".

## Implementation (ordered, verification inline)

`G` below is the interpreter `validate.sh:1047-1065` selects on this machine: PATH `python3` (3.14) lacks mypy, so it is the GH-1627 fallback `G=~/.cache/xyz-forge-test-venv/bin/python3`. Every Ruff and pytest command uses `"$G" -m ...`; `ci-local.sh` runs with `PATH="$(dirname "$G"):$PATH"` because it calls pytest directly (`ci-local.sh:317-333,399-406`).

1. `requirements-dev.txt`: add `ruff==0.17.6`. Install first: `"$G" -m pip install -r requirements-dev.txt`. Verify: `"$G" -m ruff --version` prints `ruff 0.17.6`.
2. Add root `ruff.toml` (parameters above). Verify: `"$G" -m ruff check --no-cache .` from the clone root reports exactly the 3 `antigravity.py:416` findings.
3. Fix `antigravity.py:416`: hoist the quote set to a local (e.g. `quotes = "'\""`) and use `str(summary).strip(quotes)`. Verify: `"$G" -m ruff check --no-cache .` exits 0; with `p=skills/3-weekly/task-sync/scripts/adapters/antigravity.py`, `uv run --python 3.11 --no-project python -c 'import ast,pathlib,sys; p=pathlib.Path(sys.argv[1]); ast.parse(p.read_bytes(),filename=p.name,feature_version=(3,10))' "$p"` exits 0 (a real 3.11 interpreter; 3.14's `feature_version` accepts the original source); a before/after equivalence on sample inputs (`"'x'"`, `'"y"'`, `"z"`, `"'\"q\"'"`).
4. `validate.sh:1040`: add `ruff` to the probe module list and to the ENVIRONMENT FAULT message's module list (`:1064`). Verify: `bash validate.sh --print-mode` passes the probe (exits after it, `validate.sh:1063-1081`).
5. `test/test_python_layer.py`: add `test_ruff_lint` running `[sys.executable, "-m", "ruff", "check", "--no-cache", "--config", os.path.join(REPO_ROOT, "ruff.toml"), REPO_ROOT]` with `cwd=REPO_ROOT`, `capture_output=True`, asserting returncode 0 and showing stdout+stderr on failure (mirrors the mypy call at `:46-50`). Verify green: `"$G" -m pytest test/test_python_layer.py -k ruff` passes. **Red control** in a disposable full clone: restore the original line 416 → the same command fails and its output names `antigravity.py:416` and the invalid-syntax diagnostic. That rejection proves the adapter is scanned and the invalid syntax fails the assertion (a zero-file lint would stay green and fail the control); config selection is fixed by construction through the explicit `--config` argument.
6. Docs: one line in `ROUTER.md` step 6 naming `ruff` beside mypy. No CHANGELOG edit: `CHANGELOG_WRITES` is unset (default off), so PR branches do not write it (`PROJECT/PDDA.md:1063-1068`, `ROUTER.md:56`).
7. Evidence: commands, exit codes, decisive output and tested revision for steps 1-5 and the smoke runs go in `TESTS-RESULTS/2026-12-08+GH-1880/` with `provenance.jsonl` (AGENTS.md *No new tests* and evidence rules).
8. Final gate: this diff routes full (validate.sh edited outside its registry, `utils/ci-route.sh:324-328,468-483`). Run `ci-local.sh --fast`, then push from a disposable full clone so the hook runs the full `./validate.sh` once, with the booked attempt context (`utils/py/gate_receipt.py`).

## Smoke (GH-1088)

Both in a disposable full clone of the candidate, with the task's booked `XYZ_ATTEMPT_CONTEXT` (from `gate_receipt.py attempt-start`, step 8) exported explicitly into that shell: a task branch without it is refused at admission (`validate.sh:1084-1089`, `gate_receipt.py:93-130`).

- Main path: the existing focused witness (`test/gh251-validate-pytest-skip.sh:19-38`): a paths file holding only `skills/3-weekly/skills-army-hq/scripts/sync.py`, then `bash validate.sh --paths-file "$paths_file"`. Expect "Running python3 -m pytest test/test_python_layer.py", the existing `+ python:test_python_layer.py` pass marker, and overall green; a separate `"$G" -m pytest -v test/test_python_layer.py -k ruff` shows `test_ruff_lint PASSED`.
- Adjacent path (fresh machine without Ruff): `HOME=<empty dir>` (no fallback venv, the gh251 no-venv pattern at `:15-18,46-69`) and a PATH `python3` without ruff, then `bash validate.sh --print-mode`. Expect exit 3 with ENVIRONMENT FAULT listing `ruff` among missing modules, not a late pytest failure.

## Risks

- Every gate host must reinstall `requirements-dev.txt` once; until then pushes ENV-FAULT with the fix named in the message (same as GH-1519). Mitigation: install in this machine's gate venv as part of step 1; note it in the PR.
- Ruff upgrades can add syntax checks; the exact pin prevents silent drift.

## Rating rationale (2026-12-08)

`rated 55/45/50/70`. Severity 45: one confirmed crash-on-import for Python 3.10/3.11 in an occasional skill (task-sync's Antigravity adapter); the gate hosts run 3.12+, so it is latent rather than observed by users. Priority 55: operator asked for it now. Appeal 50 (neutral; no explicit score given). Effort 70: four small edits plus one-line fix. Recurrence: unknown trend — no prior lint or py-version-syntax issues found in the last 28 days (prior-art recon: zero matching issues; six substring hits were "truffle"/review-text mentions).

## Follow-up (separate issues)

Rule ratchet, one family per PR after its cleanup: F401+F541 (safe autofix, 78 hits) → F811/F841 → E722/B023/B006.
