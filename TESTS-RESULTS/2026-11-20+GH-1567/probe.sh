#!/usr/bin/env bash
# GH-1567 manual red-control + smoke probe (not a test suite; GH-831). Usage: probe.sh <task-clone> <base-sha>
# Builds a BASE clone (origin/development) and a FIXED clone (task HEAD) as canonical-looking XYZ-forge clones in a
# temp dir, then drives the scanner (copied OUTSIDE harness ancestry) and find-harness.sh --check from a vendored repo.
set -u
TASK="$1"; BASE="$2"
T="$(mktemp -d "${TMPDIR:-/tmp}/gh1567-probe.XXXXXX")"; [ -d "$T" ] || exit 1
echo "probe dir: $T"
CANON=https://github.com/HiQS-Labs/XYZ-forge.git
for v in base fixed; do
  mkdir -p "$T/$v"; git clone -q --no-local "$TASK" "$T/$v/XYZ-forge" && git -C "$T/$v/XYZ-forge" remote set-url origin "$CANON"
done
git -C "$T/base/XYZ-forge" checkout -q "$BASE"
git -C "$T/fixed/XYZ-forge" checkout -q "$(git -C "$TASK" rev-parse HEAD)"
echo "base=$(git -C "$T/base/XYZ-forge" rev-parse --short HEAD) fixed=$(git -C "$T/fixed/XYZ-forge" rev-parse --short HEAD)"
# scanner copies live outside any harness ancestry (so the own-ancestor bin/tick lookup finds nothing)
for v in base fixed; do mkdir -p "$T/scan-$v"; cp "$T/$v/XYZ-forge"/skills/2-daily/merge-cleanup/scripts/*.py "$T/scan-$v/"; done
# audited repo: a .tick/ dir, no locks
A="$T/audited"; mkdir -p "$A/.tick/events"; git -C "$A" init -q
mkdir -p "$T/home" "$T/cfg" "$T/emptybin" "$T/nodebin"
ln -s "$(command -v node)" "$T/nodebin/node"   # tick is a node script; PATH still has no `tick`
scan() { # <variant> <label>
  env -i HOME="$T/home" XDG_CONFIG_HOME="$T/cfg" PATH="$T/emptybin:/usr/bin:/bin" "$(command -v python3)" -I - "$T/scan-$1" "$A" "$1" <<'PY'
import sys, pathlib
sys.path.insert(0, sys.argv[1])
import scan_clones as sc
print("  _tick_binary():", sc._tick_binary())
r = sc.inspect_tick_claims(pathlib.Path(sys.argv[2]))
print("  inspect_tick_claims:", r)
d = r["details"]
named = (str(pathlib.Path(sys.argv[2]).parent / "cfg" / "xyz" / "harness") in d) and "XYZ_HARNESS" in d
print("  names remedy (effective config path + XYZ_HARNESS):", named, "| verified:", r["verified"])
# assertions: red baseline must NOT name the remedy, fixed MUST; both must stay unverified
want = (sys.argv[3] == "fixed")
sys.exit(0 if (named == want and r["verified"] is False) else 1)
PY
}
echo "== A. scanner, no config (RED control on base; fixed must name the remedy and stay verified=False) =="
echo "-- base"; scan base || { echo "ASSERT FAIL: base scanner result unexpected"; exit 1; }
echo "-- fixed"; scan fixed || { echo "ASSERT FAIL: fixed scanner did not name the effective config path + XYZ_HARNESS and stay verified=False"; exit 1; }
# vendored consumer repo
V="$T/vrepo"; mkdir -p "$V/.xyz/relay-automation" "$V/.xyz/bin"; git -C "$V" init -q
printf '#!/bin/sh\n' > "$V/.xyz/relay-automation/relay-drive.sh"; chmod +x "$V/.xyz/relay-automation/relay-drive.sh"
printf '#!/bin/sh\nexit 0\n' > "$V/.xyz/bin/tick"; chmod +x "$V/.xyz/bin/tick"
check() {
  local output rc
  output="$(cd "$V" && env -i HOME="$T/home" XDG_CONFIG_HOME="$T/cfg" PATH=/usr/bin:/bin bash "$1" --check 2>&1)"
  rc=$?
  printf '%s\n' "$output" | grep -v 'CLI\|case-collision'
  echo "  exit=$rc"
  return "$rc"
}
check_variant() { check "$T/$1/XYZ-forge/skills/1-hourly/relay-xyz/find-harness.sh" || exit 1; }
echo "== B. find-harness --check from a vendored repo, no config =="
echo "-- base"; check_variant base; echo "-- fixed"; out="$(check_variant fixed)" || exit 1; echo "$out"
hint="$(printf '%s\n' "$out" | sed -n 's/^  save this harness on this Mac: //p')"
echo "== C. run the printed save command under the isolated config; assert saved bytes; config supplies scanner resolution =="
echo "  hint: $hint"
[ -n "$hint" ] || { echo "Missing save hint"; exit 1; }
env HOME="$T/home" XDG_CONFIG_HOME="$T/cfg" bash -c "$hint" || exit 1
expected="$(cd -P "$T/fixed/XYZ-forge" && pwd)"
printf '%s\n' "$expected" | cmp -s - "$T/cfg/xyz/harness" || { echo "Saved config bytes differ from $expected"; exit 1; }
echo "  saved config bytes match: $expected"
echo "  --check after save:"; check_variant fixed
echo "  fixed scanner after save (bin/tick resolved via config; fixed clone has bin/tick):"
env -i HOME="$T/home" XDG_CONFIG_HOME="$T/cfg" PATH="$T/nodebin:/usr/bin:/bin" "$(command -v python3)" -I - "$T/scan-fixed" "$A" "$(cd -P "$T/fixed/XYZ-forge" && pwd)/bin/tick" <<'PY'
import sys, pathlib
sys.path.insert(0, sys.argv[1]); import scan_clones as sc
t = sc._tick_binary(); print("  _tick_binary():", t, "| equals saved harness tick:", t == sys.argv[3])
r = sc.inspect_tick_claims(pathlib.Path(sys.argv[2])); print("  inspect_tick_claims:", r)
sys.exit(0 if (t == sys.argv[3] and r["verified"] is True) else 1)
PY
[ $? -eq 0 ] || { echo "ASSERT FAIL: configured tick path mismatch or claims not verified"; exit 1; }
echo "== D. adjacent: invalid config content, then no canonical live harness (copied script outside any clone) =="
printf '/missing/XYZ-forge\n' > "$T/cfg/xyz/harness"; echo "-- invalid config"; check_variant fixed
rm -f "$T/cfg/xyz/harness"
mkdir -p "$T/copied"; cp "$T/fixed/XYZ-forge/skills/1-hourly/relay-xyz/find-harness.sh" "$T/copied/"
echo "-- copied script, no live harness reachable"
check "$T/copied/find-harness.sh" || exit 1
echo "probe dir kept: $T"
