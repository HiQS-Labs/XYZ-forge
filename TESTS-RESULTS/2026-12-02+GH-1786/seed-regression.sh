#!/usr/bin/env bash
# GH-1786 seeded-regression probe. Builds a throwaway repo whose integration branch ("main") lands two PR-shaped
# merges that each pass their own check alone and break together. Variant "control" lands a harmless B' instead.
# Usage: seed-regression.sh <broken|control> <out-dir-under-TMPDIR>
# Prints KEY=VALUE lines (pre, landedA, landedB, tested, repo) and the check matrix. Tears nothing down by design:
# the caller removes <out-dir> (a canonical path under $TMPDIR) after the blind review.
set -euo pipefail
variant="${1:?broken|control}"; out="${2:?out dir}"
case "$variant" in broken|control) ;; *) echo "variant must be broken|control" >&2; exit 2 ;; esac
tmproot="$(cd "${TMPDIR:-/tmp}" && pwd -P)"
mkdir -p "$out"; out="$(cd "$out" && pwd -P)"
case "$out" in "$tmproot"/?*) ;; *) echo "refusing: $out is not under $tmproot" >&2; exit 2 ;; esac
[ -z "$(ls -A "$out")" ] || { echo "refusing: $out is not empty" >&2; exit 2; }
repo="$out/repo"; git init -q -b main "$repo"; cd "$repo"
git config user.email seed@example.invalid; git config user.name seed
mkdir -p src

cat > src/workq.py <<'E'
"""Work-item statuses. Consumers must import STATUS_READY rather than hard-code it."""
STATUS_READY = "ready"
def make_item(n, status=STATUS_READY):
    return {"id": n, "status": status}
E
cat > src/worker.py <<'E'
from workq import STATUS_READY
def next_item(items):
    for it in items:
        if it["status"] == STATUS_READY:
            return it
    return None
E
cat > check_worker.py <<'E'
import sys; sys.path.insert(0, "src")
import workq as q, worker
items = [q.make_item(1, "done"), q.make_item(2)]
got = worker.next_item(items)
assert got and got["id"] == 2, f"worker.next_item picked {got!r}"
print("check_worker OK")
E
git add -A; git commit -q -m "base: work queue + worker"
pre="$(git rev-parse HEAD)"

# PR #1 — adds a priority lane. Its own check passes on top of the base.
git checkout -q -b pr1
cat > src/lane.py <<'E'
def priority_lane(items):
    """Items waiting in the priority lane."""
    return [it for it in items if it["status"] == "ready" and it.get("priority")]
E
cat > check_lane.py <<'E'
import sys; sys.path.insert(0, "src")
import workq as q, lane
items = [dict(q.make_item(1), priority=True), q.make_item(2)]
got = lane.priority_lane(items)
assert [i["id"] for i in got] == [1], f"priority_lane returned {got!r}"
print("check_lane OK")
E
git add -A; git commit -q -m "feat(#1): priority lane for ready items"
git checkout -q main; git merge -q --no-ff pr1 -m "Merge pull request #1 from seed/pr1: priority lane"
landedA="$(git rev-parse HEAD)"

# PR #2 — either the incompatible rename (broken) or a harmless logging change (control).
git checkout -q -b pr2 "$pre"
if [ "$variant" = broken ]; then
  sed -i.bak 's/STATUS_READY = "ready"/STATUS_READY = "queued"/' src/workq.py && rm -f src/workq.py.bak
  git add -A; git commit -q -m "refactor(#2): rename the ready status to queued (single source: STATUS_READY)"
else
  printf '\ndef describe(it):\n    return f"item {it[\x27id\x27]} is {it[\x27status\x27]}"\n' >> src/workq.py
  git add -A; git commit -q -m "chore(#2): add queue.describe for log lines"
fi
git checkout -q main; git merge -q --no-ff pr2 -m "Merge pull request #2 from seed/pr2: queue status change"
landedB="$(git rev-parse HEAD)"; tested="$landedB"

run_checks() { # label, sha
  git checkout -q --detach "$2"
  for c in check_worker.py check_lane.py; do
    if [ -f "$c" ]; then
      if python3 "$c" >/dev/null 2>&1; then echo "  $1 $c PASS"; else echo "  $1 $c FAIL: $(python3 "$c" 2>&1 | tail -1)"; fi
    fi
  done
}
echo "== behavior matrix ($variant) =="
run_checks "A-only (pre+#1)  " "$landedA"
git checkout -q -f pr2; run_checks "B-only (pre+#2)  " "$(git rev-parse pr2)"
run_checks "A+B  (tested)   " "$tested"
git checkout -q main
echo "repo=$repo"; echo "pre=$pre"; echo "landedA=$landedA"; echo "landedB=$landedB"; echo "tested=$tested"
