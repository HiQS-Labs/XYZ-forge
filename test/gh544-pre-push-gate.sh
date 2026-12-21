#!/usr/bin/env bash
set -uo pipefail
#
# gh544-pre-push-gate.sh — GH-544 local push boundary + XYZ-forge #16 hosted re-arm.
#
# Three things ship together and each can fail independently:
#   1. githooks/pre-push  — refuses a push when the gate is red, and announces every bypass
#   2. .github/workflows/ci.yml — no longer fires automatically, WITHOUT losing its reasoning
#   3. marathon-closeout.sh — can tell "no checks configured" from "checks failed"
#
# (3) is the one that would have bitten silently. With CI off every PR has zero checks, `gh pr checks`
# exits non-zero, and the pre-fix code took its `exit 4` "refusing to merge" path — so an automated
# closeout could never merge again. It is tested here against a STUB gh, because the real
# distinguishing input (a PR with no checks at all) cannot be conjured from a test.
#
# The pre-push hook is driven with a STUB validate.sh in a throwaway repo. Running the real gate from
# inside a suite that is part of that gate would recurse and cost ~4 minutes per case.

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "$HERE/.." && pwd)"
HOOK="$REPO/githooks/pre-push"
INSTALL="$REPO/githooks/install.sh"
CLOSEOUT="$REPO/relay-automation/marathon-closeout.sh"
ROUTER="$REPO/utils/ci-route.sh"

pass=0; fail=0
ok(){ if eval "$2"; then echo "  PASS: $1"; pass=$((pass+1)); else echo "  FAIL: $1"; fail=$((fail+1)); fi; }

echo "== test: gh544-pre-push-gate =="

WORK="$(mktemp -d "${TMPDIR:-/tmp}/gh544-prepush.XXXXXX")"
[ -n "$WORK" ] && [ -d "$WORK" ] || { echo "mktemp failed" >&2; exit 1; }
cleanup(){ [ -n "${WORK:-}" ] && [ -d "$WORK" ] && rm -rf "$WORK"; }
trap cleanup EXIT

# GH-177 family — every fixture path this file hands to git must be PROVEN to be a fixture.
#
# Reported 2026-08-15 by a peer session, which found the SHARED clone's origin rewritten to
# `$TMPDIR/gh544-prepush.XXXXXX/bare.XXXXXX` — so its every push/fetch/ls-remote silently addressed a
# throwaway bare repo. Its pushes failed loudly; a fetch would have succeeded against the wrong repo.
#
# The mechanism is not a missing `-C`. Every call here already passes `-C "$r"`. It is that BOTH
# escapes are silent no-ops on an EMPTY string, and this file runs without `set -e`:
#
#   git -C "" remote set-url origin "$b"   # documented: "if <path> is present but empty ... the
#                                          # current working directory is left unchanged"
#   ( cd "" && git push ... )              # cd "" is a bash no-op; the subshell stays in the caller
#
# So one unguarded `r="$(mktemp -d ...)"` that returns empty — disk full, TMPDIR reaped mid-run,
# sandbox refusal — turns every fixture operation below into an operation on the REAL clone the
# suite was invoked from. `$WORK` was guarded on the line above since day one; the per-repo mktemps
# were not, which is the whole gap.
#
# The guard is deliberately stronger than "non-empty": a path must exist AND live under $WORK. That
# makes the entire class unreachable rather than just the empty case, because a merely wrong path
# cannot satisfy it either.
#
# GH-1: the private copy above moved to the shared test/lib/fixture-guard.sh and gained the
# resolved-containment check (the lexical prefix test alone accepts `$WORK/../../<real repo>` —
# the GH-567 residual). Same refusal contract: exit 2 with the reason on stderr.
. "$HERE/lib/fixture-guard.sh"
require_forge_root githooks/pre-push .github/workflows   # GH-708: forge-root only — witnessed skip in a vendored .xyz/
fixture_guard_init "$WORK"

# A throwaway repo carrying the real hook and a STUB validate.sh whose verdict we control.
mkrepo() {  # <validate-exit-code> -> prints repo path
  local rc="$1" r
  r="$(mktemp -d "$WORK/repo.XXXXXX")"
  require_fixture "$r" "mkrepo repo"
  git -C "$r" init -q
  git -C "$r" config user.email t@t
  git -C "$r" config user.name t
  mkdir -p "$r/githooks" "$r/utils/pdda" "$r/utils/py"
  cp "$REPO/utils/py/gate_receipt.py" "$r/utils/py/gate_receipt_impl.py"
  cp "$REPO/utils/py/rtl.py" "$r/utils/py/"
  # Existing routing cases use synthetic refs/SHAs. Isolate admission here; GH-1399's
  # real guard is exercised by retained manual actual-push controls, not this stub.
  cat > "$r/utils/py/gate_receipt.py" <<'ADMISSION_STUB'
import gate_receipt_impl as impl
def attempt_admission(*args, **kwargs):
    return {"kind": "fixture-admitted"}
impl.attempt_admission = attempt_admission
if __name__ == "__main__":
    impl.main()
ADMISSION_STUB
  cp "$HOOK" "$r/githooks/pre-push"; chmod +x "$r/githooks/pre-push"
  cp "$ROUTER" "$r/utils/ci-route.sh"; chmod +x "$r/utils/ci-route.sh"
  cat > "$r/validate.sh" <<STUB
#!/usr/bin/env bash
if [ "\${1:-}" = "--print-mode" ]; then echo "validate.sh: PARALLEL mode 4-wide — stub"; exit 0; fi
# GH-35: record the invocation shape so a case can assert WHAT the hook asked validate.sh to run.
[ -n "\${STUB_ARGS:-}" ] && printf '%s\n' "\$*" >> "\$STUB_ARGS"
echo "stub gate ran"
exit $rc
STUB
  chmod +x "$r/validate.sh"
  cat > "$r/utils/pdda/pdda.sh" <<'STUB'
#!/usr/bin/env bash
echo "stub documentation gate ran"
exit "${PDDA_EXIT:-0}"
STUB
  chmod +x "$r/utils/pdda/pdda.sh"
  printf 'x\n' > "$r/a.txt"
  git -C "$r" add -A >/dev/null 2>&1
  git -C "$r" commit -qm seed >/dev/null 2>&1
  printf '%s' "$r"
}

# Drive the hook the way git does: stdin carries "<lref> <lsha> <rref> <rsha>".
drive() {  # <repo> <stdin-line> [env...]
  local r="$1" line="$2"; shift 2
  require_fixture "$r" "drive repo"             # `cd ""` would run the hook against the real clone
  ( cd "$r" && printf '%s\n' "$line" | env "$@" bash githooks/pre-push 2>&1 )
}
NORMAL="refs/heads/main abc123 refs/heads/main def456"
DELETE="refs/heads/gone 0000000000000000000000000000000000000000 refs/heads/gone def456"

# --- (1) a red gate REFUSES the push ---------------------------------------------------------------
R_RED="$(mkrepo 1)"; require_fixture "$R_RED" "R_RED repo"   # mkrepo exits only its subshell
out="$(drive "$R_RED" "$NORMAL")"; rc=$?
ok "a red gate refuses the push (exit 1)" "[ $rc -eq 1 ]"
ok "  and says the push was REFUSED" "printf '%s' \"\$out\" | grep 'push REFUSED' >/dev/null"
ok "  and names the escape hatch rather than leaving you stuck" \
   "printf '%s' \"\$out\" | grep -- '--no-verify' >/dev/null"
ok "  and does not excuse the red merely because hosted CI exists" \
   "printf '%s' \"\$out\" | grep 'Do not use downstream CI' >/dev/null"

# --- (2) a green gate ALLOWS the push --------------------------------------------------------------
R_OK="$(mkrepo 0)"; require_fixture "$R_OK" "R_OK repo"   # mkrepo exits only its subshell
out="$(drive "$R_OK" "$NORMAL")"; rc=$?
ok "a green gate allows the push (exit 0)" "[ $rc -eq 0 ]"
ok "  and reports the wall-clock it cost" "printf '%s' \"\$out\" | grep -E 'GREEN in [0-9]+s' >/dev/null"
ok "  and announced the mode before running" "printf '%s' \"\$out\" | grep 'PARALLEL mode' >/dev/null"

# --- (2b) docs-only pushes run PDDA, not the runtime suite ---------------------------------------
# Use a real commit range. A fake remote SHA must fail closed to full (the normal cases above), while
# a real ancestor lets the hook hand the changed paths to the shared ci-route classifier.
R_DOC="$(mkrepo 1)"; require_fixture "$R_DOC" "R_DOC repo"   # mkrepo exits only its subshell   # a red validate.sh proves it did NOT run on the docs route
DOC_BASE="$(git -C "$R_DOC" rev-parse HEAD)"
printf '# docs-only\n' > "$R_DOC/README.md"
git -C "$R_DOC" add README.md >/dev/null 2>&1
git -C "$R_DOC" commit -qm docs-only
DOC_HEAD="$(git -C "$R_DOC" rev-parse HEAD)"
DOC_LINE="refs/heads/main $DOC_HEAD refs/heads/main $DOC_BASE"
out="$(drive "$R_DOC" "$DOC_LINE")"; rc=$?
ok "a docs-only push is allowed even when validate.sh is red" "[ $rc -eq 0 ]"
ok "  and runs the deterministic documentation gate" "printf '%s' \"\$out\" | grep 'stub documentation gate ran' >/dev/null"
ok "  and does NOT run validate.sh" "! printf '%s' \"\$out\" | grep 'stub gate ran' >/dev/null"

out="$(drive "$R_DOC" "$DOC_LINE" PDDA_EXIT=1)"; rc=$?
ok "a red documentation gate still refuses the docs-only push" "[ $rc -eq 1 ]"
ok "  and names the documentation gate failure" "printf '%s' \"\$out\" | grep 'documentation gate RED' >/dev/null"

R_CODE="$(mkrepo 0)"; require_fixture "$R_CODE" "R_CODE repo"   # mkrepo exits only its subshell
CODE_BASE="$(git -C "$R_CODE" rev-parse HEAD)"
printf 'console.log("code")\n' > "$R_CODE/tool.js"
git -C "$R_CODE" add tool.js >/dev/null 2>&1
git -C "$R_CODE" commit -qm code-only
CODE_HEAD="$(git -C "$R_CODE" rev-parse HEAD)"
CODE_LINE="refs/heads/main $CODE_HEAD refs/heads/main $CODE_BASE"
out="$(drive "$R_CODE" "$CODE_LINE")"; rc=$?
ok "a code change remains on the full gate" "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'stub gate ran' >/dev/null"
ok "  and does NOT take the documentation route" "! printf '%s' \"\$out\" | grep 'stub documentation gate ran' >/dev/null"

# --- (2c) GH-35: a utility-only push runs the TIER 2 gate; a registry gap fails closed to full --
# The classifier must say tier=2 AND name runnable suites. With test/hq.sh present BEFORE the
# range's base (seeding it inside the range would make the push a test change — tier 3), an
# hq-only push dispatches validate.sh --paths-file (the narrow gate). Without the suite, the
# SAME path change must fall back to the full gate — a registry entry whose suite is missing
# must never become a zero-test green.
R_T2="$(mkrepo 0)"; require_fixture "$R_T2" "R_T2 repo"   # mkrepo exits only its subshell
T2_BASE="$(git -C "$R_T2" rev-parse HEAD)"   # mkrepo's seed commit — the range base
mkdir -p "$R_T2/utils/hq"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_T2/utils/hq/hq.sh"
git -C "$R_T2" add -A >/dev/null 2>&1
git -C "$R_T2" commit -qm hq-only >/dev/null 2>&1
T2_HEAD="$(git -C "$R_T2" rev-parse HEAD)"
T2_LINE="refs/heads/main $T2_HEAD refs/heads/main $T2_BASE"

# No test/hq.sh in the fixture → no runnable suite → the narrow gate must be REFUSED by the hook.
ARGS_NONE="$WORK/t2-args-none.txt"; : > "$ARGS_NONE"
out="$(drive "$R_T2" "$T2_LINE" STUB_ARGS="$ARGS_NONE")"; rc=$?
ok "an hq push with NO runnable suite falls back to the FULL gate" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate' >/dev/null"
ok "  and validate.sh was NOT asked for a narrow --paths-file run" \
   "! grep -q -- '--paths-file' '$ARGS_NONE'"

# The suite only needs to EXIST on disk (the classifier's -f check reads the working tree);
# putting it in the range would make this a test change — tier 3 — which is a different case.
mkdir -p "$R_T2/test"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_T2/test/hq.sh"
ARGS_T2="$WORK/t2-args.txt"; : > "$ARGS_T2"
out="$(drive "$R_T2" "$T2_LINE" STUB_ARGS="$ARGS_T2")"; rc=$?
ok "an hq push with its suite present runs the tier 2 gate" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'tier 2' >/dev/null"
ok "  and validate.sh received the paths file (the hook's only narrow invocation)" \
   "grep -q -- '--paths-file' '$ARGS_T2'"
ok "  and the gate really ran" "printf '%s' \"\$out\" | grep 'stub gate ran' >/dev/null"

R_T2R="$(mkrepo 1)"; require_fixture "$R_T2R" "R_T2R repo"   # mkrepo exits only its subshell   # a RED validate.sh proves the tier-2 route still gates
T2R_BASE="$(git -C "$R_T2R" rev-parse HEAD)"
mkdir -p "$R_T2R/utils/hq" "$R_T2R/test"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_T2R/utils/hq/hq.sh"
git -C "$R_T2R" add utils/hq >/dev/null 2>&1
git -C "$R_T2R" commit -qm hq >/dev/null 2>&1
T2R_HEAD="$(git -C "$R_T2R" rev-parse HEAD)"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_T2R/test/hq.sh"   # on disk, outside the range
out="$(drive "$R_T2R" "refs/heads/main $T2R_HEAD refs/heads/main $T2R_BASE")"; rc=$?
ok "a RED tier 2 gate still refuses the utility push (exit 1)" "[ $rc -eq 1 ]"
ok "  and names the tier 2 gate in the refusal" \
   "printf '%s' \"\$out\" | grep 'tier 2 subsystem gate.*RED' >/dev/null"

# --- (2d) GH-487: the FIRST push of a new branch classifies against its integration base ---------
# A first push arrives with an all-zero remote SHA — there is no update range to diff. The hook
# resolves the push's own remote's integration branch (refs/remotes/<remote>/development, then
# main), verifies a merge-base, and classifies that range; anything missing, ambiguous, or empty
# falls back to the full gate. git passes the remote's NAME as $1, so these cases drive the hook
# the way git does — with the argument, not just the stdin pairs.
drive_as() {  # <repo> <remote-name-arg> <stdin-line> [env...] — git passes the remote as $1
  local r="$1" rn="$2" line="$3"; shift 3
  require_fixture "$r" "drive_as repo"
  ( cd "$r" && printf '%s\n' "$line" | env "$@" bash githooks/pre-push "$rn" 2>&1 )
}
mkorigin() {  # <repo> <branch> -> bare origin carrying <branch> (the repo's current HEAD), fetched
  local r="$1" br="$2" b
  require_fixture "$r" "mkorigin repo"
  b="$(mktemp -d "$WORK/bare.XXXXXX")"
  require_fixture "$b" "mkorigin bare"
  git init -q --bare "$b"
  git -C "$r" remote add origin "$b"
  git -C "$r" push -q origin "HEAD:refs/heads/$br" 2>/dev/null
  git -C "$r" fetch -q origin 2>/dev/null
}
ZEROS="0000000000000000000000000000000000000000"

# The positive case: a feature branch off development, first push, utility-only change.
R_NB="$(mkrepo 0)"; require_fixture "$R_NB" "R_NB repo"   # mkrepo exits only its subshell
git -C "$R_NB" branch development
mkorigin "$R_NB" development
git -C "$R_NB" checkout -q -b feature
mkdir -p "$R_NB/utils/hq" "$R_NB/test"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_NB/utils/hq/hq.sh"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_NB/test/hq.sh"   # on disk, outside the range (the 2c pattern)
git -C "$R_NB" add utils/hq >/dev/null 2>&1
git -C "$R_NB" commit -qm hq-feature >/dev/null 2>&1
NB_HEAD="$(git -C "$R_NB" rev-parse HEAD)"
NB_LINE="refs/heads/feature $NB_HEAD refs/heads/feature $ZEROS"
ARGS_NB="$WORK/nb-args.txt"; : > "$ARGS_NB"
out="$(drive_as "$R_NB" origin "$NB_LINE" STUB_ARGS="$ARGS_NB")"; rc=$?
ok "the FIRST push of a new branch with a verifiable base runs the tier 2 gate (GH-487)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'tier 2' >/dev/null"
ok "  and validate.sh received the paths file (the shared narrow invocation)" \
   "grep -q -- '--paths-file' '$ARGS_NB'"
ok "  and the narrow gate really ran" "printf '%s' \"\$out\" | grep 'stub gate ran' >/dev/null"

# Fail-closed fallbacks. Each must stay on the full gate — a bad base must cost time, never coverage.
R_NOREMOTE="$(mkrepo 0)"; require_fixture "$R_NOREMOTE" "R_NOREMOTE repo"   # mkrepo exits only its subshell
git -C "$R_NOREMOTE" checkout -q -b feature
mkdir -p "$R_NOREMOTE/utils/hq"; printf '#!/usr/bin/env bash\nx\n' > "$R_NOREMOTE/utils/hq/hq.sh"
git -C "$R_NOREMOTE" add -A >/dev/null 2>&1; git -C "$R_NOREMOTE" commit -qm work >/dev/null 2>&1
NR_HEAD="$(git -C "$R_NOREMOTE" rev-parse HEAD)"
out="$(drive_as "$R_NOREMOTE" origin "refs/heads/feature $NR_HEAD refs/heads/feature $ZEROS")"; rc=$?
ok "a new branch with NO origin/development base evidence falls back to the full gate (GH-487)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate' >/dev/null"

R_ORPH="$(mkrepo 0)"; require_fixture "$R_ORPH" "R_ORPH repo"   # mkrepo exits only its subshell
ORB_B="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$ORB_B" "orphan bare"
git init -q --bare "$ORB_B"
git -C "$R_ORPH" remote add origin "$ORB_B"
ORB_SEED="$(mktemp -d "$WORK/orphan.XXXXXX")"; require_fixture "$ORB_SEED" "orphan seed"
git -C "$ORB_SEED" init -q; git -C "$ORB_SEED" config user.email t@t; git -C "$ORB_SEED" config user.name t
printf 'orphan\n' > "$ORB_SEED/o.txt"
git -C "$ORB_SEED" add -A >/dev/null 2>&1; git -C "$ORB_SEED" commit -qm orphan-root >/dev/null 2>&1
git -C "$ORB_SEED" push -q "$ORB_B" HEAD:refs/heads/development 2>/dev/null
git -C "$R_ORPH" fetch -q origin 2>/dev/null   # origin/development is a DIFFERENT root: no common ancestor
git -C "$R_ORPH" checkout -q -b feature
mkdir -p "$R_ORPH/utils/hq"; printf '#!/usr/bin/env bash\nx\n' > "$R_ORPH/utils/hq/hq.sh"
git -C "$R_ORPH" add -A >/dev/null 2>&1; git -C "$R_ORPH" commit -qm work >/dev/null 2>&1
ORPH_HEAD="$(git -C "$R_ORPH" rev-parse HEAD)"
out="$(drive_as "$R_ORPH" origin "refs/heads/feature $ORPH_HEAD refs/heads/feature $ZEROS")"; rc=$?
ok "a new branch with NO common ancestor to the integration branch fails closed to full (GH-487)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate' >/dev/null"

SAME_TIP="$(git -C "$R_NB" merge-base origin/development HEAD)"
out="$(drive_as "$R_NB" origin "refs/heads/same $SAME_TIP refs/heads/same $ZEROS")"; rc=$?
ok "a base equal to the pushed SHA (empty range) fails closed to full (GH-487)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate' >/dev/null"

out="$(drive_as "$R_NB" "https://example.invalid/example/repo.git" "$NB_LINE")"; rc=$?
ok "a push by URL has no configured remote name and takes the full gate (GH-487)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate' >/dev/null"
ok "  and says WHY instead of leaving the slowness unexplained" \
   "printf '%s' \"\$out\" | grep 'URL' >/dev/null"

# A mixed push (new branch + an up-to-date development ref) classifies every pair; the union of
# ranges — not just the first — is what reaches the classifier.
DEV_TIP="$(git -C "$R_NB" rev-parse origin/development)"
MX_LINE="$(printf '%s\n%s' "refs/heads/feature $NB_HEAD refs/heads/feature $ZEROS" \
                        "refs/heads/development $DEV_TIP refs/heads/development $DEV_TIP")"
ARGS_MX="$WORK/mx-args.txt"; : > "$ARGS_MX"
out="$(drive_as "$R_NB" origin "$MX_LINE" STUB_ARGS="$ARGS_MX")"; rc=$?
ok "a MIXED new-branch + integration-ref push still selects the narrow gate (GH-487)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'tier 2' >/dev/null" \
   && ok "  and validate.sh received the paths file" "grep -q -- '--paths-file' '$ARGS_MX'"

out="$( cd "$R_NB" && printf '' | bash githooks/pre-push origin 2>&1 )"; rc=$?
ok "an EMPTY stdin still announces the full gate (nothing narrow can run on no input, GH-487)" \
   "printf '%s' \"\$out\" | grep 'full gate' >/dev/null"

# --- (2e) GH-487 review round 1: freshness of the base evidence is verified, not assumed ---------
# The original implementation trusted the local remote-tracking ref; a force-push that REWROTE the
# integration branch backward leaves the tracking ref NEWER than the true tip, and the classified
# range becomes a SUBSET of the true integration diff. The hook therefore verifies the tracking ref
# EQUALS the tip the remote currently advertises (git ls-remote) and fails closed on any mismatch,
# ambiguity, or verification failure — "missing, ambiguous or stale base evidence must fall back"
# is the issue's own contract.
bare_dev_tip() {  # <bare> -> sha the bare's development points at
  git -C "$1" rev-parse refs/heads/development
}

# (a) integration branch rewritten BACKWARD: tracking ref newer than the advertised tip.
R_RW="$(mkrepo 0)"; require_fixture "$R_RW" "R_RW repo"   # mkrepo exits only its subshell
RW_B="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$RW_B" "rewrite bare"
git init -q --bare "$RW_B"
git -C "$R_RW" remote add origin "$RW_B"
git -C "$R_RW" branch development
git -C "$R_RW" push -q origin development 2>/dev/null
git -C "$R_RW" fetch -q origin 2>/dev/null            # tracking = advertised = seed
git -C "$R_RW" checkout -q development
printf 'dev work\n' > "$R_RW/dev.txt"
git -C "$R_RW" add -A >/dev/null 2>&1; git -C "$R_RW" commit -qm dev-work >/dev/null 2>&1
RW_TIP="$(git -C "$R_RW" rev-parse HEAD)"              # pre-rewrite tip X
git -C "$R_RW" push -q origin development 2>/dev/null
git -C "$R_RW" fetch -q origin 2>/dev/null
RW_SEED="$(git -C "$RW_B" rev-parse refs/heads/development^)"   # an OLDER commit = rollback target
git -C "$RW_B" update-ref refs/heads/development "$RW_SEED"      # THE BACKWARD REWRITE
git -C "$R_RW" checkout -q -b feature
mkdir -p "$R_RW/utils/hq" "$R_RW/test"
printf '#!/usr/bin/env bash\nx\n' > "$R_RW/utils/hq/hq.sh"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_RW/test/hq.sh"   # suite on disk: without it the tier-2 refusal is trivially full
git -C "$R_RW" add utils/hq >/dev/null 2>&1; git -C "$R_RW" commit -qm work >/dev/null 2>&1
RW_HEAD="$(git -C "$R_RW" rev-parse HEAD)"
[ "$(bare_dev_tip "$RW_B")" != "$(git -C "$R_RW" rev-parse refs/remotes/origin/development)" ] \
  || { echo "  FAIL: rewrite fixture is degenerate: advertised tip equals the stale tracking ref" >&2; exit 1; }
out="$(drive_as "$R_RW" origin "refs/heads/feature $RW_HEAD refs/heads/feature $ZEROS")"; rc=$?
ok "a BACKWARD-rewritten integration branch fails closed to full (GH-487 round 1)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate' >/dev/null"
ok "  and GH-1910's refresh names the rewrite instead of routing by it" \
   "printf '%s' \"\$out\" | grep 'was rewritten (not a fast-forward' >/dev/null && ! printf '%s' \"\$out\" | grep 'tier 2' >/dev/null"

# (b) stale-behind: the remote moved on after our last fetch — evidence is stale either way.
R_SB="$(mkrepo 0)"; require_fixture "$R_SB" "R_SB repo"   # mkrepo exits only its subshell
SB_B="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$SB_B" "stale-behind bare"
git init -q --bare "$SB_B"
git -C "$R_SB" remote add origin "$SB_B"
git -C "$R_SB" branch development
git -C "$R_SB" push -q origin development 2>/dev/null
git -C "$R_SB" fetch -q origin 2>/dev/null             # tracking = A
SB_MOVE="$(mktemp -d "$WORK/sbmove.XXXXXX")"; require_fixture "$SB_MOVE" "stale-behind mover"
git -C "$SB_MOVE" init -q; git -C "$SB_MOVE" config user.email t@t; git -C "$SB_MOVE" config user.name t
git -C "$SB_MOVE" pull -q "$SB_B" development 2>/dev/null
printf 'moved on\n' > "$SB_MOVE/moved.txt"
git -C "$SB_MOVE" add -A >/dev/null 2>&1; git -C "$SB_MOVE" commit -qm moved-on >/dev/null 2>&1
git -C "$SB_MOVE" push -q "$SB_B" HEAD:refs/heads/development 2>/dev/null   # advertised = T, tracking still A
git -C "$R_SB" checkout -q -b feature
mkdir -p "$R_SB/utils/hq" "$R_SB/test"
printf '#!/usr/bin/env bash\nx\n' > "$R_SB/utils/hq/hq.sh"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_SB/test/hq.sh"   # suite on disk: without it the tier-2 refusal is trivially full
git -C "$R_SB" add utils/hq >/dev/null 2>&1; git -C "$R_SB" commit -qm work >/dev/null 2>&1
SB_HEAD="$(git -C "$R_SB" rev-parse HEAD)"
[ "$(bare_dev_tip "$SB_B")" != "$(git -C "$R_SB" rev-parse refs/remotes/origin/development)" ] \
  || { echo "  FAIL: stale-behind fixture is degenerate: advertised tip equals the tracking ref" >&2; exit 1; }
out="$(drive_as "$R_SB" origin "refs/heads/feature $SB_HEAD refs/heads/feature $ZEROS")"; rc=$?
# GH-1910 inverts the GH-487 round 1 expectation on purpose: "behind" is the safe direction, so the hook now fetches the
# one stale branch, proves it moved forward to the advertised tip, and routes by that fresh base instead of the full gate.
ok "a STALE-BEHIND integration branch is refreshed once and routed narrow (GH-1910; was full under GH-487)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'tier 2 gate GREEN' >/dev/null && ! printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null"
ok "  and names the refresh" "printf '%s' \"\$out\" | grep 'refreshed origin/development to' >/dev/null"
ok "  and the tracking ref now equals the advertised tip" \
   "[ \"\$(git -C '$R_SB' rev-parse refs/remotes/origin/development)\" = \"\$(bare_dev_tip '$SB_B')\" ]"

# --- GH-1910: the refresh's own boundaries. A shim records every git argv containing `fetch` (after any -c options)
# and can fail it, hang it, or fail one merge-base; everything else is the real git.
REAL_GIT="${REAL_GIT:-$(command -v git)}"
SHIMBIN="$WORK/gh1910-bin"; mkdir -p "$SHIMBIN"
cat > "$SHIMBIN/git" <<FAKE
#!/usr/bin/env bash
for a in "\$@"; do
  if [ "\$a" = fetch ]; then
    printf 'fetch\n' >> "\${FETCH_MARK:?}"
    case "\${FETCH_MODE:-real}" in fail) exit 1 ;; hang) exec sleep 20 ;; esac
    break
  fi
done
if [ -n "\${DIFF_FAIL_N:-}" ] && [ "\${1:-} \${2:-} \${3:-}" = "diff --no-renames --name-only" ]; then
  printf 'd\n' >> "\${FETCH_MARK:?}.diffs"
  [ "\$(grep -c . "\${FETCH_MARK}.diffs")" -ne "\$DIFF_FAIL_N" ] || exit 1
fi
if [ -n "\${MB_FAIL_SHA:-}" ] && [ "\${1:-}" = merge-base ] && [ "\${2:-}" = --all ] && [ "\${3:-}" = "\$MB_FAIL_SHA" ] \
   && { [ -z "\${MB_FAIL_LOCAL:-}" ] || [ "\${4:-}" = "\$MB_FAIL_LOCAL" ]; }; then exit 128; fi
exec "$REAL_GIT" "\$@"
FAKE
chmod +x "$SHIMBIN/git"
fetches() { [ -f "$1" ] && grep -c . "$1" || echo 0; }
# A stale-behind fixture: globals ST_R (repo), ST_B (bare), ST_HEAD (feature with a tier-2 change), ST_TIP (advertised dev).
# With `main`, the bare and the tracking ref also carry a FRESH main at the seed, so the unchanged hook falls through to it.
mkstale() {  # [main]
  ST_R="$(mkrepo 0)"; require_fixture "$ST_R" "gh1910 stale repo"   # mkrepo's own guard exits only its subshell
  ST_B="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$ST_B" "gh1910 stale bare"
  git init -q --bare "$ST_B"; git -C "$ST_R" remote add origin "$ST_B"
  git -C "$ST_R" branch development
  git -C "$ST_R" push -q origin development 2>/dev/null
  [ "${1:-}" = main ] && git -C "$ST_R" push -q origin HEAD:refs/heads/main 2>/dev/null
  git -C "$ST_R" fetch -q origin 2>/dev/null
  local mv; mv="$(mktemp -d "$WORK/stmove.XXXXXX")"; require_fixture "$mv" "gh1910 mover"
  git -C "$mv" init -q; git -C "$mv" config user.email t@t; git -C "$mv" config user.name t
  git -C "$mv" pull -q "$ST_B" development 2>/dev/null
  printf 'moved on\n' > "$mv/moved.txt"; git -C "$mv" add -A >/dev/null 2>&1; git -C "$mv" commit -qm moved-on >/dev/null 2>&1
  git -C "$mv" push -q "$ST_B" HEAD:refs/heads/development 2>/dev/null
  ST_TIP="$(git -C "$ST_B" rev-parse refs/heads/development)"
  git -C "$ST_R" checkout -q -b feature
  mkdir -p "$ST_R/utils/hq" "$ST_R/test"
  printf '#!/usr/bin/env bash\nx\n' > "$ST_R/utils/hq/hq.sh"; printf '#!/usr/bin/env bash\nexit 0\n' > "$ST_R/test/hq.sh"
  git -C "$ST_R" add utils/hq >/dev/null 2>&1; git -C "$ST_R" commit -qm work >/dev/null 2>&1
  ST_HEAD="$(git -C "$ST_R" rev-parse HEAD)"
  [ "$ST_TIP" != "$(git -C "$ST_R" rev-parse refs/remotes/origin/development)" ] \
    || { echo "  FAIL: gh1910 stale fixture is degenerate" >&2; exit 1; }
}

# (A2) tracking ref ABSENT (the start-task helper-clone shape): refreshed, routed narrow, says "was absent".
mkstale; git -C "$ST_R" update-ref -d refs/remotes/origin/development
M="$WORK/a2.mark"; out="$(drive_as "$ST_R" origin "refs/heads/feature $ST_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M")"; rc=$?
ok "an ABSENT integration tracking ref is fetched once and routed narrow (GH-1910)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'tier 2 gate GREEN' >/dev/null && printf '%s' \"\$out\" | grep 'was absent' >/dev/null && [ \$(fetches '$M') -eq 1 ]"

# (A2b) the tracking ref EXISTS but names a commit this clone cannot read: not "absent", so no narrow route.
mkstale; printf '1111111111111111111111111111111111111111\n' > "$ST_R/.git/refs/remotes/origin/development"
git -C "$ST_R" pack-refs --all 2>/dev/null; printf '1111111111111111111111111111111111111111\n' > "$ST_R/.git/refs/remotes/origin/development"
M="$WORK/a2b.mark"; out="$(drive_as "$ST_R" origin "refs/heads/feature $ST_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M")"; rc=$?
ok "an UNREADABLE tracking ref is not treated as absent: full gate, no fetch (GH-1910)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && printf '%s' \"\$out\" | grep 'cannot read' >/dev/null && [ \$(fetches '$M') -eq 0 ]"

# (A3b) the refresh succeeds but its base is unusable (merge-base forced to fail for the refreshed tip): full, no
# fallthrough to the fresh main the unchanged hook would have used.
mkstale main
M="$WORK/a3b.mark"; out="$(drive_as "$ST_R" origin "refs/heads/feature $ST_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M" MB_FAIL_SHA="$ST_TIP")"; rc=$?
ok "an unusable base after a successful refresh takes the full gate, never main (GH-1910)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && ! printf '%s' \"\$out\" | grep 'tier 2' >/dev/null && [ \$(fetches '$M') -eq 1 ]"

# (A4) the fetch FAILS: full gate, one fetch attempted, reason named.
mkstale main
M="$WORK/a4.mark"; out="$(drive_as "$ST_R" origin "refs/heads/feature $ST_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M" FETCH_MODE=fail)"; rc=$?
ok "a FAILED refresh fetch takes the full gate with its reason (GH-1910)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && printf '%s' \"\$out\" | grep 'could not refresh origin/development' >/dev/null && [ \$(fetches '$M') -eq 1 ]"

# (A5) the fetch HANGS: the alarm bounds it, then the full gate.
mkstale
M="$WORK/a5.mark"; _t0=$SECONDS
out="$(drive_as "$ST_R" origin "refs/heads/feature $ST_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M" FETCH_MODE=hang XYZ_PREPUSH_PROBE_TIMEOUT_S=2)"; rc=$?
_dt=$((SECONDS - _t0))
ok "a HUNG refresh fetch is bounded and takes the full gate (GH-1910)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && [ \$(fetches '$M') -eq 1 ] && [ $_dt -lt 15 ]"

# (A3) two tips: tracking main FRESH at X, tracking development stale at X, remote development REWOUND to the seed. The
# unchanged hook falls through to main and routes narrow; the refresh sees the rewrite and takes the full gate.
R_TT="$(mkrepo 0)"; require_fixture "$R_TT" "gh1910 two-tip repo"; TT_B="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$TT_B" "gh1910 two-tip bare"
git init -q --bare "$TT_B"; git -C "$R_TT" remote add origin "$TT_B"
TT_SEED="$(git -C "$R_TT" rev-parse HEAD)"
printf 'dev work\n' > "$R_TT/dev.txt"; git -C "$R_TT" add -A >/dev/null 2>&1; git -C "$R_TT" commit -qm dev-work >/dev/null 2>&1
git -C "$R_TT" push -q origin HEAD:refs/heads/development HEAD:refs/heads/main 2>/dev/null
git -C "$R_TT" fetch -q origin 2>/dev/null
git -C "$TT_B" update-ref refs/heads/development "$TT_SEED"          # THE BACKWARD REWRITE (main stays at X)
git -C "$R_TT" checkout -q -b feature
mkdir -p "$R_TT/utils/hq" "$R_TT/test"
printf '#!/usr/bin/env bash\nx\n' > "$R_TT/utils/hq/hq.sh"; printf '#!/usr/bin/env bash\nexit 0\n' > "$R_TT/test/hq.sh"
git -C "$R_TT" add utils/hq >/dev/null 2>&1; git -C "$R_TT" commit -qm work >/dev/null 2>&1
TT_HEAD="$(git -C "$R_TT" rev-parse HEAD)"
M="$WORK/a3.mark"; out="$(drive_as "$R_TT" origin "refs/heads/feature $TT_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M")"; rc=$?
ok "a REWOUND development with a fresh main takes the full gate, not main's narrow route (GH-1910)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && ! printf '%s' \"\$out\" | grep 'tier 2' >/dev/null && printf '%s' \"\$out\" | grep 'was rewritten' >/dev/null && [ \$(fetches '$M') -eq 1 ]"

# (A7) a MIXED push (new branch + an existing-branch update) is not eligible: no fetch, today's full gate.
mkstale
git -C "$ST_R" push -q origin "$ST_HEAD:refs/heads/older" 2>/dev/null
M="$WORK/a7.mark"; out="$(drive_as "$ST_R" origin "refs/heads/feature $ST_HEAD refs/heads/feature $ZEROS
refs/heads/older $ST_HEAD refs/heads/older $ST_HEAD" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M")"; rc=$?
ok "a MIXED new + existing push is not refreshed and keeps the full gate (GH-1910)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && [ \$(fetches '$M') -eq 0 ]"

# (A1c) the stale-behind refresh fetches exactly once (counted through the shim).
mkstale
M="$WORK/a1c.mark"; out="$(drive_as "$ST_R" origin "refs/heads/feature $ST_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M")"; rc=$?
ok "the stale-behind refresh fetches exactly once (GH-1910)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'tier 2 gate GREEN' >/dev/null && [ \$(fetches '$M') -eq 1 ]"

# (A8) CREATING refs/heads/development itself (remote has only a STALE main) is not eligible: no fetch, full gate.
R_CD="$(mkrepo 0)"; require_fixture "$R_CD" "gh1910 create-dev repo"
CD_B="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$CD_B" "gh1910 create-dev bare"
git init -q --bare "$CD_B"; git -C "$R_CD" remote add origin "$CD_B"
git -C "$R_CD" push -q origin HEAD:refs/heads/main 2>/dev/null; git -C "$R_CD" fetch -q origin 2>/dev/null
CD_MV="$(mktemp -d "$WORK/cdmove.XXXXXX")"; require_fixture "$CD_MV" "gh1910 create-dev mover"
git -C "$CD_MV" init -q; git -C "$CD_MV" config user.email t@t; git -C "$CD_MV" config user.name t
git -C "$CD_MV" pull -q "$CD_B" main 2>/dev/null; printf 'm\n' > "$CD_MV/m.txt"
git -C "$CD_MV" add -A >/dev/null 2>&1; git -C "$CD_MV" commit -qm main-moved >/dev/null 2>&1
git -C "$CD_MV" push -q "$CD_B" HEAD:refs/heads/main 2>/dev/null                    # remote main moved; tracking stale
mkdir -p "$R_CD/utils/hq" "$R_CD/test"; printf '#!/usr/bin/env bash\nx\n' > "$R_CD/utils/hq/hq.sh"; printf '#!/usr/bin/env bash\nexit 0\n' > "$R_CD/test/hq.sh"
git -C "$R_CD" add utils/hq >/dev/null 2>&1; git -C "$R_CD" commit -qm work >/dev/null 2>&1
M="$WORK/a8.mark"; out="$(drive_as "$R_CD" origin "refs/heads/development $(git -C "$R_CD" rev-parse HEAD) refs/heads/development $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M")"; rc=$?
ok "creating refs/heads/development is not refreshed and keeps the full gate (GH-1910)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && [ \$(fetches '$M') -eq 0 ]"

# (A10) a remote with SEVERAL push URLs: the probe checked only one, so never refresh.
mkstale
AB2="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$AB2" "gh1910 second push bare"; git init -q --bare "$AB2"
git -C "$ST_R" remote set-url --add --push origin "$ST_B"; git -C "$ST_R" remote set-url --add --push origin "$AB2"
M="$WORK/a10.mark"; out="$(drive_as "$ST_R" origin "refs/heads/feature $ST_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M")"; rc=$?
ok "a remote with several push URLs is not refreshed (GH-1910 final review)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && [ \$(fetches '$M') -eq 0 ]"

# (A10b) several push URLs with a FRESH tracking ref: the probe certified only the first URL, so no narrowing at all
# (before the final review this routed a docs-only change to the documentation gate for every destination).
R_MP="$(mkrepo 0)"; require_fixture "$R_MP" "gh1910 multi-push repo"
git -C "$R_MP" branch development; mkorigin "$R_MP" development
MP_B2="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$MP_B2" "gh1910 multi-push bare"; git init -q --bare "$MP_B2"
git -C "$R_MP" remote set-url --add --push origin "$(git -C "$R_MP" remote get-url origin)"
git -C "$R_MP" remote set-url --add --push origin "$MP_B2"
git -C "$R_MP" checkout -q -b feature; printf '# r\n' > "$R_MP/README.md"
git -C "$R_MP" add README.md >/dev/null 2>&1; git -C "$R_MP" commit -qm readme >/dev/null 2>&1
M="$WORK/a10b.mark"; out="$(drive_as "$R_MP" origin "refs/heads/feature $(git -C "$R_MP" rev-parse HEAD) refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M")"; rc=$?
ok "a remote with several push URLs never narrows, even with fresh tracking (GH-1910 final review r2)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'several push URLs' >/dev/null && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null"

# (A13) TWO new branches: the first refreshes development; the second's base against that refreshed tip fails. That
# failure is final too — no fallthrough to a fresh main (where ref two alone would read docs).
R_2B="$(mkrepo 0)"; require_fixture "$R_2B" "gh1910 two-branch repo"
B2B="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$B2B" "gh1910 two-branch bare"
git init -q --bare "$B2B"; git -C "$R_2B" remote add origin "$B2B"
git -C "$R_2B" push -q origin HEAD:refs/heads/development 2>/dev/null; git -C "$R_2B" fetch -q origin 2>/dev/null   # tracking dev = S
MV2="$(mktemp -d "$WORK/mv2.XXXXXX")"; require_fixture "$MV2" "gh1910 two-branch mover"
git -C "$MV2" init -q; git -C "$MV2" config user.email t@t; git -C "$MV2" config user.name t
git -C "$MV2" pull -q "$B2B" development 2>/dev/null; printf 'd\n' > "$MV2/d.txt"
git -C "$MV2" add -A >/dev/null 2>&1; git -C "$MV2" commit -qm D >/dev/null 2>&1
git -C "$MV2" push -q "$B2B" HEAD:refs/heads/development 2>/dev/null; D2="$(git -C "$MV2" rev-parse HEAD)"   # remote dev = D
mkdir -p "$MV2/tools"; printf 'x\n' > "$MV2/tools/tool.js"
git -C "$MV2" add -A >/dev/null 2>&1; git -C "$MV2" commit -qm tool >/dev/null 2>&1
git -C "$MV2" push -q "$B2B" HEAD:refs/heads/main 2>/dev/null                                                     # main = D + tool.js
git -C "$R_2B" fetch -q origin main 2>/dev/null                                                                     # tracking main fresh, dev still S
git -C "$R_2B" checkout -q -b r1 "$D2"; printf '# d\n' > "$R_2B/docs.md"
git -C "$R_2B" add docs.md >/dev/null 2>&1; git -C "$R_2B" commit -qm r1 >/dev/null 2>&1; R1="$(git -C "$R_2B" rev-parse HEAD)"
git -C "$R_2B" checkout -q -b r2 origin/main; printf '# r\n' > "$R_2B/README.md"
git -C "$R_2B" add README.md >/dev/null 2>&1; git -C "$R_2B" commit -qm r2 >/dev/null 2>&1; R2="$(git -C "$R_2B" rev-parse HEAD)"
M="$WORK/a13.mark"; out="$(drive_as "$R_2B" origin "refs/heads/r1 $R1 refs/heads/r1 $ZEROS
refs/heads/r2 $R2 refs/heads/r2 $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M" MB_FAIL_SHA="$D2" MB_FAIL_LOCAL="$R2")"; rc=$?
ok "a later branch's failed base against the refreshed tip takes the full gate, not main (GH-1910 final review r2)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && ! printf '%s' \"\$out\" | grep 'documentation gate GREEN' >/dev/null && [ \$(fetches '$M') -eq 1 ]"

# (A11) a zero timeout spelled '00' is not a deadline: no fetch, full gate.
mkstale
M="$WORK/a11.mark"; out="$(drive_as "$ST_R" origin "refs/heads/feature $ST_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M" XYZ_PREPUSH_PROBE_TIMEOUT_S=00)"; rc=$?
ok "XYZ_PREPUSH_PROBE_TIMEOUT_S=00 refuses the refresh (GH-1910 final review)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null && [ \$(fetches '$M') -eq 0 ]"

# (A12) pre-existing tier 2 handoff: if rebuilding the path list fails for any pushed ref, refuse — never gate a
# partial list (classification already ran one diff per ref, so the 4th diff call is the 2nd ref's rebuild).
R_T2="$(mkrepo 0)"; require_fixture "$R_T2" "gh1910 tier2 repo"
git -C "$R_T2" branch development; mkorigin "$R_T2" development
git -C "$R_T2" checkout -q -b f1; mkdir -p "$R_T2/utils/hq" "$R_T2/test"
printf '#!/usr/bin/env bash\nx\n' > "$R_T2/utils/hq/hq.sh"; printf '#!/usr/bin/env bash\nexit 0\n' > "$R_T2/test/hq.sh"
git -C "$R_T2" add utils/hq >/dev/null 2>&1; git -C "$R_T2" commit -qm f1 >/dev/null 2>&1; T2_A="$(git -C "$R_T2" rev-parse HEAD)"
printf 'y\n' >> "$R_T2/utils/hq/hq.sh"; git -C "$R_T2" add utils/hq >/dev/null 2>&1; git -C "$R_T2" commit -qm f2 >/dev/null 2>&1; T2_B="$(git -C "$R_T2" rev-parse HEAD)"
M="$WORK/a12.mark"; out="$(drive_as "$R_T2" origin "refs/heads/f1 $T2_A refs/heads/f1 $ZEROS
refs/heads/f2 $T2_B refs/heads/f2 $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M" DIFF_FAIL_N=4)"; rc=$?
ok "a failed tier 2 path-list rebuild refuses the push (GH-1910 final review)" \
   "[ $rc -eq 1 ] && printf '%s' \"\$out\" | grep 'could not rebuild the tier 2 path list' >/dev/null && ! printf '%s' \"\$out\" | grep 'tier 2 gate GREEN' >/dev/null"

# (b2) a FAILING ls-remote probe must fail closed EVEN IF it emitted a partial ref first: the
# probe's exit status is authoritative, because partial output (one ref advertised, then the
# connection died) is indistinguishable from a complete answer unless the status is checked.
R_LSFAIL="$(mkrepo 0)"; require_fixture "$R_LSFAIL" "R_LSFAIL repo"   # mkrepo exits only its subshell
git -C "$R_LSFAIL" branch development
mkorigin "$R_LSFAIL" development
git -C "$R_LSFAIL" checkout -q -b feature
mkdir -p "$R_LSFAIL/utils/hq" "$R_LSFAIL/test"
printf '#!/usr/bin/env bash\nx\n' > "$R_LSFAIL/utils/hq/hq.sh"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_LSFAIL/test/hq.sh"
git -C "$R_LSFAIL" add utils/hq >/dev/null 2>&1; git -C "$R_LSFAIL" commit -qm work >/dev/null 2>&1
LSF_HEAD="$(git -C "$R_LSFAIL" rev-parse HEAD)"
# A git shim that answers `ls-remote` with the development ref and then FAILS, delegating
# everything else to the real git — the partial-answer shape of a dropped connection.
FAKEBIN="$WORK/lsfail-bin"; mkdir -p "$FAKEBIN"
REAL_GIT="$(command -v git)"
cat > "$FAKEBIN/git" <<FAKE
#!/usr/bin/env bash
if [ "\$1" = "ls-remote" ]; then
  printf '%s\t%s\n' "$(git -C "$R_LSFAIL" rev-parse refs/remotes/origin/development)" refs/heads/development
  exit 1
fi
exec "$REAL_GIT" "\$@"
FAKE
chmod +x "$FAKEBIN/git"
out="$( ( cd "$R_LSFAIL" && printf '%s\n' "refs/heads/feature $LSF_HEAD refs/heads/feature $ZEROS" | PATH="$FAKEBIN:$PATH" bash githooks/pre-push origin 2>&1 ) )"; rc=$?
ok "a FAILED ls-remote (partial ref emitted) fails closed to full (GH-487 round 3)" \
   "[ \$rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate' >/dev/null"
ok "  and names the offline bypass levers (GH-496)" \
   "printf '%s' \"\$out\" | grep 'XYZ_SKIP_PREPUSH=1 git push' >/dev/null"

# (b3) a separate pushurl: the freshness probe must address the PUSH destination, not the fetch
# URL. `git ls-remote <name>` resolves the FETCH url, so a remote whose pushurl disagrees would
# have its freshness "proven" against a server the push never touches (CodeRabbit #2 on PR #488).
R_PU="$(mkrepo 0)"; require_fixture "$R_PU" "R_PU repo"   # mkrepo exits only its subshell
PU_F="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$PU_F" "pushurl fetch bare"
git init -q --bare "$PU_F"
git -C "$R_PU" remote add origin "$PU_F"
git -C "$R_PU" branch development
git -C "$R_PU" push -q origin development 2>/dev/null           # fetch bare development = seed
git -C "$R_PU" fetch -q origin 2>/dev/null                      # tracking = seed
PU_S="$(mktemp -d "$WORK/bare.XXXXXX")"; require_fixture "$PU_S" "pushurl push bare"
git init -q --bare "$PU_S"
git -C "$R_PU" push -q "$PU_S" development 2>/dev/null          # push bare seeded at the same tip
git -C "$R_PU" checkout -q development
printf 'ahead\n' > "$R_PU/ahead.txt"
git -C "$R_PU" add -A >/dev/null 2>&1; git -C "$R_PU" commit -qm pushurl-ahead >/dev/null 2>&1
git -C "$R_PU" push -q origin development 2>/dev/null           # FETCH world moves ahead: tip = X'
git -C "$R_PU" fetch -q origin 2>/dev/null                      # tracking = X'
git -C "$R_PU" push -q "$PU_S" "development~1:refs/heads/development" 2>/dev/null   # PUSH world stays one behind
git -C "$R_PU" remote set-url --push origin "$PU_S"             # the disagreement under test
git -C "$R_PU" checkout -q -b feature
mkdir -p "$R_PU/utils/hq" "$R_PU/test"
printf '#!/usr/bin/env bash\nx\n' > "$R_PU/utils/hq/hq.sh"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_PU/test/hq.sh"
git -C "$R_PU" add utils/hq >/dev/null 2>&1; git -C "$R_PU" commit -qm work >/dev/null 2>&1
PU_HEAD="$(git -C "$R_PU" rev-parse HEAD)"
[ "$(git -C "$R_PU" ls-remote origin refs/heads/development | cut -f1)" != "$(git -C "$R_PU" ls-remote --push origin refs/heads/development | cut -f1)" ] \
  || { echo "  FAIL: pushurl fixture is degenerate: both urls advertise the same tip" >&2; exit 1; }
M="$WORK/a6.mark"; out="$(drive_as "$R_PU" origin "refs/heads/feature $PU_HEAD refs/heads/feature $ZEROS" PATH="$SHIMBIN:$PATH" FETCH_MARK="$M")"; rc=$?
ok "a pushurl that disagrees with the fetch url fails closed to full (GH-487 CodeRabbit #2)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate GREEN' >/dev/null"
ok "  even after GH-1910's one refresh from the fetch url" "[ \$(fetches '$M') -eq 1 ]"

# (b4) pinned contract: in a mixed push, a NO-OP integration ref (development == local) transfers
# nothing, contributes no paths, and does NOT force the full gate; the other ref's changes still
# gate against their own verified base. The empty-range fail-closed rule belongs to the NEW-branch
# arm (a range too small to classify with), not to a ref that carries no delta at all. CodeRabbit
# round 5 asked this scenario be pinned or the contract revised — this is the pin.
R_NOOP="$(mkrepo 0)"; require_fixture "$R_NOOP" "R_NOOP repo"   # mkrepo exits only its subshell
git -C "$R_NOOP" branch development
mkorigin "$R_NOOP" development
git -C "$R_NOOP" checkout -q -b feature
mkdir -p "$R_NOOP/utils/hq" "$R_NOOP/test"
printf '#!/usr/bin/env bash\nx\n' > "$R_NOOP/utils/hq/hq.sh"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_NOOP/test/hq.sh"
git -C "$R_NOOP" add utils/hq >/dev/null 2>&1; git -C "$R_NOOP" commit -qm work >/dev/null 2>&1
NOOP_HEAD="$(git -C "$R_NOOP" rev-parse HEAD)"
DEV_TIP="$(git -C "$R_NOOP" rev-parse development)"
NOOP_LINE="$(printf '%s\n%s' "refs/heads/development $DEV_TIP refs/heads/development $DEV_TIP" "refs/heads/feature $NOOP_HEAD refs/heads/feature $ZEROS")"
out="$(drive_as "$R_NOOP" origin "$NOOP_LINE")"; rc=$?
ok "a NO-OP integration ref in a mixed push contributes no paths and keeps the narrow gate (GH-487 pin)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'tier 2' >/dev/null"

# (c) ambiguous base: criss-cross history gives merge-base --all two equally-best answers.
R_CC="$(mkrepo 0)"; require_fixture "$R_CC" "R_CC repo"   # mkrepo exits only its subshell
git -C "$R_CC" checkout -q -b P
printf 'p\n' > "$R_CC/p.txt"; git -C "$R_CC" add -A >/dev/null 2>&1; git -C "$R_CC" commit -qm P1 >/dev/null 2>&1
P1="$(git -C "$R_CC" rev-parse HEAD)"
git -C "$R_CC" checkout -q -b Q main
printf 'q\n' > "$R_CC/q.txt"; git -C "$R_CC" add -A >/dev/null 2>&1; git -C "$R_CC" commit -qm Q1 >/dev/null 2>&1
Q1="$(git -C "$R_CC" rev-parse HEAD)"
git -C "$R_CC" checkout -q P
git -C "$R_CC" merge -q --no-edit "$Q1" >/dev/null 2>&1          # M1 on P
M1="$(git -C "$R_CC" rev-parse HEAD)"
git -C "$R_CC" branch -f development "$M1"
mkorigin "$R_CC" development                                       # HEAD is P=M1: bare development=M1, fetched fresh
git -C "$R_CC" checkout -q Q
git -C "$R_CC" merge -q --no-edit "$P1" >/dev/null 2>&1          # M2 on Q — criss-cross complete
git -C "$R_CC" checkout -q Q
mkdir -p "$R_CC/utils/hq" "$R_CC/test"
printf '#!/usr/bin/env bash\nx\n' > "$R_CC/utils/hq/hq.sh"
printf '#!/usr/bin/env bash\nexit 0\n' > "$R_CC/test/hq.sh"   # suite on disk: without it the tier-2 refusal is trivially full
git -C "$R_CC" add utils/hq >/dev/null 2>&1; git -C "$R_CC" commit -qm work >/dev/null 2>&1
CC_HEAD="$(git -C "$R_CC" rev-parse HEAD)"
[ "$(git -C "$R_CC" merge-base --all origin/development HEAD | wc -l | tr -d ' ')" -ge 2 ] \
  || { echo "  FAIL: criss-cross fixture is degenerate: fewer than two best common ancestors" >&2; exit 1; }
out="$(drive_as "$R_CC" origin "refs/heads/feature $CC_HEAD refs/heads/feature $ZEROS")"; rc=$?
ok "an AMBIGUOUS base (multiple best common ancestors) fails closed to full (GH-487 round 1)" \
   "[ $rc -eq 0 ] && printf '%s' \"\$out\" | grep 'full gate' >/dev/null"

# --- (3) bypasses work AND announce themselves -----------------------------------------------------
# A silent bypass is the failure mode: a skipped gate that says nothing looks exactly like a passing one.
out="$(drive "$R_RED" "$NORMAL" XYZ_SKIP_PREPUSH=1)"; rc=$?
ok "XYZ_SKIP_PREPUSH=1 lets a RED tree through (exit 0)" "[ $rc -eq 0 ]"
ok "  and says loudly that nothing was verified" \
   "printf '%s' \"\$out\" | grep 'nothing was verified' >/dev/null"

# --- (4) a delete-only push is not gated -----------------------------------------------------------
out="$(drive "$R_RED" "$DELETE")"; rc=$?
ok "a delete-only push skips the gate even when it is red (exit 0)" "[ $rc -eq 0 ]"
ok "  and says why" "printf '%s' \"\$out\" | grep 'delete-only' >/dev/null"
ok "  and did NOT run the gate" "! printf '%s' \"\$out\" | grep 'stub gate ran' >/dev/null"

# A mixed push (one delete + one real ref) must still gate — otherwise appending a delete is a bypass.
MIXED="$(printf 'refs/heads/gone 0000000000000000000000000000000000000000 refs/heads/gone def456\nrefs/heads/main abc123 refs/heads/main def456')"
out="$( cd "$R_RED" && printf '%s\n' "$MIXED" | bash githooks/pre-push 2>&1 )"; rc=$?
ok "a MIXED delete+real push is still gated (exit 1)" "[ $rc -eq 1 ]"

# --- (5) the installer is honest about a clone it has not wired ------------------------------------
R_I="$(mkrepo 0)"; require_fixture "$R_I" "R_I repo"   # mkrepo exits only its subshell
cp "$INSTALL" "$R_I/githooks/install.sh"
out="$( cd "$R_I" && bash githooks/install.sh --check 2>&1 )"; rc=$?
ok "--check reports NOT INSTALLED on a fresh clone (exit 1)" "[ $rc -eq 1 ]"
ok "  and warns the clone will push WITHOUT the gate" \
   "printf '%s' \"\$out\" | grep 'WITHOUT running the gate' >/dev/null"
out="$( cd "$R_I" && bash githooks/install.sh 2>&1 )"; rc=$?
ok "install succeeds (exit 0)" "[ $rc -eq 0 ]"
# GH-549: the entrypoint lives in git METADATA, not the working tree — that is the whole fix. An
# in-tree hook wired through core.hooksPath vanished on any branch that predated it, and git skips a
# missing hook in total silence.
ok "  and writes the stub into the git hooks dir, not the tree" "[ -x '$R_I/.git/hooks/pre-push' ]"
ok "  and the stub is identifiable as ours" \
   "grep -q 'XYZ-GH549-PREPUSH-STUB' '$R_I/.git/hooks/pre-push'"
ok "  and core.hooksPath is left UNSET (it would override the stub)" \
   "[ -z \"\$(git -C '$R_I' config --get core.hooksPath || true)\" ]"
out="$( cd "$R_I" && bash githooks/install.sh --check 2>&1 )"; rc=$?
ok "--check now reports INSTALLED (exit 0)" "[ $rc -eq 0 ]"
out="$( cd "$R_I" && bash githooks/install.sh 2>&1 )"; rc=$?
ok "install is idempotent (exit 0 on a second run)" "[ $rc -eq 0 ]"

# The legacy wiring is MIGRATED, not tolerated — leaving it set would keep the silent-skip bug alive.
git -C "$R_I" config core.hooksPath githooks
out="$( cd "$R_I" && bash githooks/install.sh 2>&1 )"; rc=$?
ok "install CLEARS a legacy core.hooksPath=githooks (exit 0)" "[ $rc -eq 0 ]"
ok "  and says why it cleared it (GH-549)" "printf '%s' \"\$out\" | grep 'GH-549' >/dev/null"
ok "  leaving core.hooksPath unset" \
   "[ -z \"\$(git -C '$R_I' config --get core.hooksPath || true)\" ]"
# The stub location must NOT be read through `git rev-parse --git-path hooks`: that call OBEYS
# core.hooksPath, so with the legacy value still set it resolves to the in-tree githooks/ and the
# installer targets the very hook it delegates to. Found by this suite, not by review.
ok "  and did NOT overwrite the in-tree hook it delegates to" \
   "grep -q 'run the gate before anything reaches the remote' '$R_I/githooks/pre-push'"

# A stale core.hooksPath silently overrides the stub, so --check must FAIL on it even though the
# stub itself is present and perfect. Reporting only on the stub would report a gate that never runs.
git -C "$R_I" config core.hooksPath .other-hooks
out="$( cd "$R_I" && bash githooks/install.sh --check 2>&1 )"; rc=$?
ok "--check FAILS when a foreign core.hooksPath overrides the stub (exit 1)" "[ $rc -eq 1 ]"
ok "  and says the stub will not run" "printf '%s' \"\$out\" | grep 'will NOT run' >/dev/null"
out="$( cd "$R_I" && bash githooks/install.sh 2>&1 )"; rc=$?
ok "install REFUSES to clobber a different core.hooksPath (exit 4)" "[ $rc -eq 4 ]"
ok "  and names the path it refused to overwrite" "printf '%s' \"\$out\" | grep '.other-hooks' >/dev/null"
git -C "$R_I" config --unset core.hooksPath

# --uninstall removes only OUR stub. A pre-push hook some other tool installed is not ours to delete.
printf '#!/bin/sh\nexit 0\n' > "$WORK/foreign-hook"
cp "$R_I/.git/hooks/pre-push" "$WORK/our-stub"
cp "$WORK/foreign-hook" "$R_I/.git/hooks/pre-push"
out="$( cd "$R_I" && bash githooks/install.sh --uninstall 2>&1 )"; rc=$?
ok "--uninstall leaves a foreign pre-push hook alone" "[ -f '$R_I/.git/hooks/pre-push' ]"
ok "  and says so" "printf '%s' \"\$out\" | grep 'not this installer' >/dev/null"
out="$( cd "$R_I" && bash githooks/install.sh 2>&1 )"; rc=$?
ok "install REFUSES to overwrite a foreign pre-push hook (exit 4)" "[ $rc -eq 4 ]"
cp "$WORK/our-stub" "$R_I/.git/hooks/pre-push"; chmod +x "$R_I/.git/hooks/pre-push"
out="$( cd "$R_I" && bash githooks/install.sh --uninstall 2>&1 )"; rc=$?
ok "--uninstall removes OUR stub (exit 0)" "[ $rc -eq 0 ] && [ ! -f '$R_I/.git/hooks/pre-push' ]"

# --- (5b) THE PIN: a REAL `git push`, from a branch with no githooks/ ------------------------------
# Everything above drives the hook by invoking it directly, which is exactly what the ORIGINAL bug
# was invisible to: the defect was never in the hook's logic, it was that git never DISPATCHED to it.
# Only a real push through a real remote exercises that. This is the negative control for GH-549.
mkremote() {  # <repo> -> adds an 'origin' bare remote it can actually push to
  local r="$1" b
  require_fixture "$r" "mkremote repo"          # <- the call that rewrote a real clone's origin
  b="$(mktemp -d "$WORK/bare.XXXXXX")"
  require_fixture "$b" "mkremote bare"
  git init -q --bare "$b"
  git -C "$r" remote add origin "$b" 2>/dev/null || git -C "$r" remote set-url origin "$b"
}
# A branch that predates the hook: githooks/ simply does not exist on it.
strip_githooks() {  # <repo> <branch>
  local r="$1" br="$2"
  require_fixture "$r" "strip_githooks repo"
  git -C "$r" checkout -q -b "$br"
  git -C "$r" rm -rq githooks
  git -C "$r" commit -qm "branch predating the in-tree hook"
}
realpush() {  # <repo> [env...] -> pushes the current branch; prints output + trailing RC=
  local r="$1"; shift
  local _o _r
  require_fixture "$r" "realpush repo"          # `cd ""` would push the CALLER's repo to the bare
  _o="$( cd "$r" && env "$@" git push -q origin HEAD:refs/heads/probe 2>&1 )"; _r=$?
  printf '%s\nRC=%s\n' "$_o" "$_r"
}

R_P="$(mkrepo 1)"; require_fixture "$R_P" "R_P repo"   # mkrepo exits only its subshell   # RED gate
cp "$INSTALL" "$R_P/githooks/install.sh"
git -C "$R_P" add -A >/dev/null 2>&1; git -C "$R_P" commit -qm installer >/dev/null 2>&1
( cd "$R_P" && bash githooks/install.sh >/dev/null 2>&1 )
mkremote "$R_P"

out="$(realpush "$R_P")"
ok "REAL push on a branch WITH githooks/ is refused by the red gate" \
   "! printf '%s' \"\$out\" | grep 'RC=0' >/dev/null"
ok "  and it was the IN-TREE hook that ran (not the fallback)" \
   "! printf '%s' \"\$out\" | grep 'falling back' >/dev/null"

strip_githooks "$R_P" nohooks
out="$(realpush "$R_P")"
ok "THE PIN: REAL push on a branch with NO githooks/ still runs the gate" \
   "printf '%s' \"\$out\" | grep 'stub gate ran' >/dev/null"
ok "  and is REFUSED, not silently allowed" "! printf '%s' \"\$out\" | grep 'RC=0' >/dev/null"
ok "  and announces that it fell back rather than looking normal" \
   "printf '%s' \"\$out\" | grep 'falling back' >/dev/null"

# The pre-fix wiring, reproduced exactly: core.hooksPath=githooks on a branch without githooks/.
# It must SAIL THROUGH — that is the bug, and this control is what proves the fix is load-bearing
# rather than incidental.
git -C "$R_P" config core.hooksPath githooks
out="$(realpush "$R_P")"
ok "NEGATIVE CONTROL: the pre-fix core.hooksPath wiring pushes UNGATED and silent" \
   "printf '%s' \"\$out\" | grep 'RC=0' >/dev/null && ! printf '%s' \"\$out\" | grep 'stub gate ran' >/dev/null"
git -C "$R_P" config --unset core.hooksPath

# The two short-circuits have to hold on the FALLBACK path too, or an old branch would block
# `git push --delete` and ignore the automation bypass that every driven lane relies on.
out="$(realpush "$R_P" XYZ_SKIP_PREPUSH=1)"
ok "XYZ_SKIP_PREPUSH=1 works on the fallback path too" "printf '%s' \"\$out\" | grep 'RC=0' >/dev/null"
ok "  and still announces that nothing was verified" \
   "printf '%s' \"\$out\" | grep 'nothing was verified' >/dev/null"
out="$( cd "$R_P" && git push -q origin --delete probe 2>&1; printf '\nRC=%s\n' "$?" )"
ok "a delete-only push is not gated on the fallback path" "printf '%s' \"\$out\" | grep 'RC=0' >/dev/null"

# One install covers every LINKED WORKTREE of the clone — asserted because the header comment claims
# it. Git looks for hooks under the common dir, which a worktree shares with its parent, so a
# worktree cut from an old ref inherits the gate instead of being a fresh hole.
git -C "$R_P" worktree add -q "$WORK/wt-probe" -b wtprobe >/dev/null 2>&1
ok "a linked worktree resolves to the SAME hooks dir as its parent clone" \
   "[ \"\$(git -C '$WORK/wt-probe' rev-parse --git-common-dir)/hooks\" -ef '$R_P/.git/hooks' ]"
out="$( cd "$WORK/wt-probe" && git push -q origin HEAD:refs/heads/wtprobe 2>&1; printf '\nRC=%s\n' "$?" )"
ok "  and a push FROM that worktree is gated too" "printf '%s' \"\$out\" | grep 'stub gate ran' >/dev/null"
git -C "$R_P" worktree remove --force "$WORK/wt-probe" >/dev/null 2>&1

# Neither gate on the branch at all -> REFUSE. "Cannot run" must never resolve to "push anyway".
git -C "$R_P" rm -q validate.sh; git -C "$R_P" commit -qm "no gate at all" >/dev/null 2>&1
out="$(realpush "$R_P")"
ok "a branch with NEITHER gate refuses the push" "! printf '%s' \"\$out\" | grep 'RC=0' >/dev/null"
ok "  and says a gate that cannot run is not one that passed" \
   "printf '%s' \"\$out\" | grep 'not one that passed' >/dev/null"

# --- (6) the public-repo re-arm restores hosted triggers and keeps the private-phase reasoning -----
CI="$REPO/.github/workflows/ci.yml"
ok "ci.yml has the restored push: trigger" "grep -qE '^  push:' '$CI'"
ok "ci.yml has the restored pull_request: trigger" "grep -qE '^  pull_request:' '$CI'"
ok "ci.yml still exists with its jobs intact" "grep -q '^jobs:' '$CI'"
ok "the GH-509 Phase 4 cost reasoning is PRESERVED for re-arm" \
   "grep -q 'THE PROMOTION BOUNDARY' '$CI'"
ok "the file states that the public-repo bridge has ended" \
   "grep -q 'THE BRIDGE HAS ENDED' '$CI'"
ok "the macOS job still has NO workflow_dispatch of its own" \
   "! grep -qE '^      workflow_dispatch' '$CI'"

# --- (7) marathon-closeout distinguishes no-checks from checks-failed ------------------------------
# The real input (a PR with zero checks) cannot be conjured, so gh is stubbed. Both branches matter:
# treating "failed" as "none" would silently discard a real gate when CI returns.
mkgh() {  # <exit> <human-stdout> <json-stdout> -> dir to prepend to PATH
  # The --json call is answered separately from the prose call: the production block consults both,
  # and a stub that returned the same text for each could not tell them apart.
  local rc="$1" msg="$2" json="${3:-}" d
  d="$(mktemp -d "$WORK/bin.XXXXXX")"
  require_fixture "$d" "mkgh bin dir"
  cat > "$d/gh" <<GHSTUB
#!/usr/bin/env bash
case "\$*" in
  *--json*) $( [ -n "$json" ] && printf 'echo %q; exit 0' "$json" || printf 'exit 1' ) ;;
  "pr checks"*) echo "$msg"; exit $rc ;;
  *) echo "stub-gh: \$*" ; exit 0 ;;
esac
GHSTUB
  chmod +x "$d/gh"; printf '%s' "$d"
}
extract_block() {  # isolate the checks block so the whole closeout need not run
  sed -n '/# >>> GH-544 checks-gate BEGIN/,/# <<< GH-544 checks-gate END/p' "$CLOSEOUT"
}
run_block() {  # <ghdir> -> runs just the checks block; prints its output plus a trailing RC=<code>
  # TWO THINGS HERE ARE LOAD-BEARING, and each was got wrong once before this shape:
  #
  # 1. `set -euo pipefail` — the PRODUCTION options (marathon-closeout.sh:12). Without them this
  #    harness green-lit a version of the block that was DEAD CODE in production: under `set -e` a
  #    failing `var="$(cmd)"` exits before the next line, so `_checks_rc=$?` never ran and the entire
  #    no-checks branch was unreachable. A test that runs code under gentler options than production
  #    is not testing production. Caught by a cross-model review, not by this suite.
  #
  # 2. The block `exit 4`s on a real failure, which kills the subshell — so the exit code must be
  #    taken FROM the subshell, not echoed inside it. An earlier version echoed after the eval and
  #    never reached that line on the one branch that mattered.
  local d="$1" _o _r
  _o="$( set -euo pipefail; PATH="$d:$PATH"; PR_URL="https://example/pr/1"
         eval "$(extract_block)" 2>&1 )"; _r=$?
  printf '%s\nRC=%s\n' "$_o" "$_r"
}

# (a) --json unavailable, prose says none  -> the fallback signal carries it
GH_NONE="$(mkgh 1 'no checks reported on the {branch} branch')"
out="$(run_block "$GH_NONE")"
ok "zero configured checks does NOT refuse the merge (prose fallback)" "printf '%s' \"\$out\" | grep 'RC=0' >/dev/null"
ok "  and says it is merging WITHOUT CI rather than staying silent" \
   "printf '%s' \"\$out\" | grep 'WITHOUT CI' >/dev/null"
ok "  and names GH-544 so the reason is findable" "printf '%s' \"\$out\" | grep 'GH-544' >/dev/null"

# (b) --json returns an empty list -> structured signal carries it, wording-independent
GH_JSON_EMPTY="$(mkgh 1 'some other wording entirely' '[]')"
out="$(run_block "$GH_JSON_EMPTY")"
ok "an empty --json bucket is accepted as no-checks even if the PROSE changes" \
   "printf '%s' \"\$out\" | grep 'RC=0' >/dev/null"
ok "  and says which signal it used" "printf '%s' \"\$out\" | grep 'json bucket' >/dev/null"

# (c) --json returns a NON-empty list while exiting non-zero -> that is a real failure, refuse
GH_JSON_FAIL="$(mkgh 1 'tier1  fail' '[{"bucket":"fail"}]')"
out="$(run_block "$GH_JSON_FAIL")"
ok "a NON-empty --json bucket with a failure still refuses (exit 4)" \
   "printf '%s' \"\$out\" | grep 'RC=4' >/dev/null"

GH_FAIL="$(mkgh 1 'tier1  fail  2m  https://example/run/1')"
out="$(run_block "$GH_FAIL")"
ok "a genuine check FAILURE still refuses the merge (exit 4)" \
   "printf '%s' \"\$out\" | grep 'RC=4' >/dev/null"
ok "  and says checks are not green" "printf '%s' \"\$out\" | grep 'not green' >/dev/null"
ok "  and echoes gh's own output so the failure is visible" \
   "printf '%s' \"\$out\" | grep 'tier1' >/dev/null"

GH_OK="$(mkgh 0 'all checks passed')"
out="$(run_block "$GH_OK")"
ok "passing checks proceed silently (exit 0)" "printf '%s' \"\$out\" | grep 'RC=0' >/dev/null"
ok "  and do NOT claim CI was absent" "! printf '%s' \"\$out\" | grep 'WITHOUT CI' >/dev/null"

# --- (7) THE FIXTURE-CONTAINMENT PIN — this suite must never reach a real repository -------------
# Reported live 2026-08-15: the SHARED clone's origin was found rewritten to this suite's throwaway
# bare repo, so every push/fetch/ls-remote there addressed a fixture. The pushes failed loudly; a
# fetch would have SUCCEEDED against the wrong repo, which is the shape that does real damage.
#
# The two assertions below are the ones that matter, and they are asserted against a REAL git repo
# standing in for the caller's clone — because proving `require_fixture` exits is not the same as
# proving the victim was left alone. Pre-fix, the first one rewrites VICTIM's origin and passes.
# VICTIM lives OUTSIDE $WORK on purpose. Placed inside it, the guard correctly ADMITS it (it is a
# legitimate fixture path), and the containment assertion below would fail for the wrong reason —
# which is exactly what the first draft of this block did.
VICTIM_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/gh544-victim.XXXXXX")"
[ -n "$VICTIM_ROOT" ] && [ -d "$VICTIM_ROOT" ] || { echo "victim mktemp failed" >&2; exit 1; }
cleanup_victim(){ [ -n "${VICTIM_ROOT:-}" ] && [ -d "$VICTIM_ROOT" ] && rm -rf "$VICTIM_ROOT"; }
trap 'cleanup; cleanup_victim' EXIT
VICTIM="$VICTIM_ROOT/victim"; mkdir -p "$VICTIM"
git -C "$VICTIM" init -q
git -C "$VICTIM" remote add origin https://example.invalid/real.git
VICTIM_BEFORE="$(git -C "$VICTIM" remote get-url origin)"

# An empty repo path is the exact value a failed `mktemp -d` produces, and this file has no `set -e`.
( cd "$VICTIM" && mkremote "" ) >/dev/null 2>&1; rc=$?
ok "empty repo path is REFUSED by mkremote (exit 2), not silently applied to \$PWD" "[ $rc -eq 2 ]"
ok "  and the caller's real clone keeps its origin" \
   "[ \"\$(git -C '$VICTIM' remote get-url origin)\" = '$VICTIM_BEFORE' ]"

( cd "$VICTIM" && realpush "" ) >/dev/null 2>&1; rc=$?
ok "empty repo path is REFUSED by realpush (exit 2) — \`cd \"\"\` would push the caller's repo" "[ $rc -eq 2 ]"
( cd "$VICTIM" && drive "" "$NORMAL" ) >/dev/null 2>&1; rc=$?
ok "empty repo path is REFUSED by drive (exit 2)" "[ $rc -eq 2 ]"

# Non-empty but OUTSIDE the fixture root: the guard is containment, not just a null check. Without
# this, a future edit could satisfy every assertion above with `[ -n "$r" ]` and still let a real
# path through.
( cd "$VICTIM" && mkremote "$VICTIM" ) >/dev/null 2>&1; rc=$?
ok "a REAL repo path outside \$WORK is REFUSED (exit 2) — the guard is containment, not a null check" "[ $rc -eq 2 ]"
ok "  and that real repo's origin is still untouched" \
   "[ \"\$(git -C '$VICTIM' remote get-url origin)\" = '$VICTIM_BEFORE' ]"

# The positive control: the guard must still ADMIT a legitimate fixture, or it would pass by
# refusing everything and this whole file would be dead.
R_G="$(mkrepo 0)"; require_fixture "$R_G" "R_G repo"   # mkrepo exits only its subshell
( mkremote "$R_G" ) >/dev/null 2>&1; rc=$?
ok "CONTROL: a legitimate fixture under \$WORK is still admitted (exit 0)" "[ $rc -eq 0 ]"
ok "  and it really did get its bare origin" \
   "case \"\$(git -C '$R_G' remote get-url origin)\" in '$WORK'/bare.*) true ;; *) false ;; esac"

echo "  gh544-pre-push-gate: $pass pass, $fail fail"
[ "$fail" -eq 0 ]
