#!/usr/bin/env bash
# GH-1726 manual evidence: gh388-run-log-durability.sh must leave its OUTER $TMPDIR empty.
# usage: gh388_leak_check.sh <repo-root-to-test>   (prints LEAKCHECK lines; exit 0 = suite green AND outer dir empty)
set -u
ROOT="$1"
leak_check() { [ -z "$(ls -A "$1")" ]; }   # the assertion under test: no entry of any leak family remains
# 1. the assertion itself rejects a planted entry of each family, and accepts an empty dir
for entry in rtl-wt.AAAAAA rtl-wt.AAAAAA.seedsig claude-turn-shadow.AAAAAA marathon-adjudicated.AAAAAA; do
  d=$(mktemp -d); mkdir "$d/$entry"
  leak_check "$d" && echo "LEAKCHECK planted-$entry FAIL (not detected)" || echo "LEAKCHECK planted-$entry PASS (detected)"
  rm -rf "$d"
done
d=$(mktemp -d); leak_check "$d" && echo "LEAKCHECK empty-dir PASS (accepted)" || echo "LEAKCHECK empty-dir FAIL"; rm -rf "$d"
# 2. the real suite with a dedicated empty outer TMPDIR
OUT=$(mktemp -d)
( cd "$ROOT" && env TMPDIR="$OUT" bash test/gh388-run-log-durability.sh >"$OUT.log" 2>&1 ); rc=$?
echo "LEAKCHECK suite-exit=$rc ($(tail -1 "$OUT.log" | sed 's/^ *//'))"
echo "LEAKCHECK outer-dir-contents: [$(ls -A "$OUT" | tr '\n' ' ')]"
leak_check "$OUT"; lc=$?
echo "LEAKCHECK outer-dir-empty exit=$lc"
rm -rf "$OUT" "$OUT.log"
[ "$rc" -eq 0 ] && [ "$lc" -eq 0 ]
