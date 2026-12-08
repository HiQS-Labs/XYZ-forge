#!/usr/bin/env bash
# GH-1881 red control + smokes. Run inside the disposable -verify clone at the candidate commit.
set -u
C="$1"; PY="$2"
unset XYZ_HARNESS TICK_REPO_ROOT
git switch -q -f --detach "$C"
echo "## Red control: candidate + 'import fractions' in utils/py/fuzz_inputs.py"
sed -i.bak '1a\
import fractions
' utils/py/fuzz_inputs.py && rm -f utils/py/fuzz_inputs.py.bak
git diff --stat
"$PY" -m pytest test/test_python_layer.py::test_ruff_lint -q 2>&1 | grep -E "F401|fuzz_inputs|passed|failed" | head -6
echo "pytest-exit=${PIPESTATUS[0]}"
git checkout -q -- utils/py/fuzz_inputs.py
echo "## Restored (candidate as committed)"
"$PY" -m pytest test/test_python_layer.py::test_ruff_lint -q 2>&1 | tail -1
echo "pytest-exit=${PIPESTATUS[0]}"
echo "## Smoke main path 1: swarm_preflight --help"
"$PY" -B utils/py/swarm_preflight.py --help >/dev/null 2>&1; echo "exit=$?"
echo "## Smoke main path 2: direct work_connectors package import"
PYTHONPATH=utils/py "$PY" -B -c "import work_connectors; from work_connectors import _ConnectorLock, label_events_after, dispatch; print('loaded', work_connectors.__name__, _ConnectorLock.__module__)"; echo "exit=$?"
echo "## Smoke adjacent path: XYZ_HARNESS fallback (copied script, no adjacent harness_paths, python -E)"
T=$(mktemp -d "${TMPDIR:-/tmp}/gh1881-fallback.XXXXXX") && cp utils/py/swarm_preflight.py "$T/"
ls "$T"
XYZ_HARNESS="$PWD" "$PY" -B -E "$T/swarm_preflight.py" --help >/dev/null 2>&1; echo "exit=$?"
echo "## Negative for the adjacent path: same copy without XYZ_HARNESS must fail to import"
"$PY" -B -E "$T/swarm_preflight.py" --help 2>&1 | tail -1; echo "exit=${PIPESTATUS[0]}"
rm -f "$T/swarm_preflight.py" && rmdir "$T"
