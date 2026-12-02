#!/usr/bin/env bash
# control-ol12.sh — OL-12 labelled CONTROL (HiQS-Labs/XYZ-forge #1400/#1750).
#
# Demonstrates, in a DISPOSABLE clone with SYNTHETIC workers on the REAL
#   releases jog run --target-root <exec> --builder codex --reviewer agy --max-tasks N --supervise-until <epoch>
# path: (1) an exhausted row parks with its attempt history untouched, (2) the same wake
# dispatches exactly one independent ready successor, (3) the exhausted row is never selected
# again by a second wake with the same absolute deadline, (4) a held row is not dispatched.
#
# Everything lives under this script's own directory (./work, rebuilt each run). It never touches a
# live queue, a real remote, GitHub, or any network service. Reuses the scaffolding of
# test/gh280-jog-marathon-adapter.sh (stub gh/git, deterministic codex/agy, fixture/execution clones).
set -u
set -o pipefail

PRIMARY="${OL12_PRIMARY:?set OL12_PRIMARY to a local XYZ-forge checkout containing the pin}"   # read-only source of the pin
PIN="78d3a3dec81e6737e4857078f3e1e363351f83a8"
CONTROL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
WORK="$CONTROL_DIR/work"

say() { printf '%s\n' "$*"; }
die() { printf 'CONTROL ABORT: %s\n' "$*" >&2; exit 1; }

BANNER='CONTROL — NOT LIVE EVIDENCE — OL-12 labelled control (disposable clone, synthetic workers); never counted as OL-04/OL-11 adaptation evidence'
say "$BANNER"
say "control dir : $CONTROL_DIR"
say "pinned base : $PIN (primary checkout read-only)"

# ── containment: only ever delete our own ./work, and only if it carries our marker ────────────
case "$CONTROL_DIR" in
  */scratchpad/p0a/control) ;;
  *) [ -n "${OL12_ALLOW_ANYWHERE:-}" ] || die "refusing to run outside a .../scratchpad/p0a/control directory ($CONTROL_DIR)" ;;
esac
if [ -e "$WORK" ]; then
  [ -f "$WORK/.ol12-control-work" ] || die "$WORK exists without the control marker; refusing to delete it"
  chmod -R u+w "$WORK" 2>/dev/null || true
  rm -rf "$WORK"
fi
mkdir -p "$WORK"; : > "$WORK/.ol12-control-work"

# ── scrub ambient harness env exactly as test/_setup.sh + gh280 do ─────────────────────────────
for _v in RELAY_WORKTREE_ISOLATION ALLOW_PATHS RELAY_ARTIFACT_FILE RELAY_FILE RELAY_TASK RELAY_AGENT \
          AIDER_AGENT AIDER_FLAGS AIDER_MODEL COMMANDCODE_FLAGS COMMANDCODE_REASONING_EFFORT RELAY_PEER \
          RTL_ARTIFACT RTL_LOG RTL_TRACE MARATHON_LANE_NS MARATHON_ROOT MARATHON_RELAY_DRIVE \
          MARATHON_AGENT_CMD TICK_BIN XYZ_HARNESS XYZ_VENDORED XYZ_CALLER_ROOT GH280_HOLD_ISSUE \
          LANE_MAX_ATTEMPTS TICK_REPO_ROOT XYZ_ATTEMPT_CONTEXT; do unset "$_v"; done
export XYZ_HARNESS_LOGGING=0
export XYZ_DEVICE_CONFIG_PATH="/dev/null"
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null   # no ambient git identity/config/hooks
export GIT_TERMINAL_PROMPT=0

# ── 1. fresh pinned clone of the primary (harness source) ──────────────────────────────────────
REPO="$WORK/forge-pinned"
git clone -q --local "$PRIMARY" "$REPO" || die "git clone --local failed"
git -C "$REPO" checkout -q --detach "$PIN" || die "cannot check out $PIN"
[ "$(git -C "$REPO" rev-parse HEAD)" = "$PIN" ] || die "pinned clone is not at $PIN"
git -C "$REPO" remote remove origin   # the clone must have no route back to the primary's remote
say "harness clone: $REPO @ $(git -C "$REPO" rev-parse --short=12 HEAD) (detached, origin removed)"

# ── 2. synthetic bare remote + stubs (gh, git transport, codex, agy) ───────────────────────────
REMOTE="$WORK/remote.git"
git init -q --bare -b main "$REMOTE"
SEEDC="$WORK/.seed"; git init -q -b main "$SEEDC"
git -C "$SEEDC" config user.email seed@ol12.invalid; git -C "$SEEDC" config user.name seed
git -C "$SEEDC" commit -q --allow-empty -m init
git -C "$SEEDC" remote add origin "$REMOTE"; git -C "$SEEDC" push -q -u origin main; rm -rf "$SEEDC"

STUB_BIN="$WORK/stub-bin"; mkdir -p "$STUB_BIN"
GH_STUB_LOG="$WORK/gh-stub-calls.log"; : > "$GH_STUB_LOG"; export GH_STUB_LOG
CANNED_PR="$WORK/canned-pr.json"
printf '[{"number":42,"url":"https://example.invalid/x/pr/42","state":"OPEN"}]\n' > "$CANNED_PR"
export GH_STUB_PR_JSON="$CANNED_PR"

# Stub gh: NEVER touches the network. Per-issue answers: 901 (A) and 902 (B) are clean and open;
# 903 (C) carries a `Blocked by #902` dependency hold. Anything not understood exits 1 (offline gh).
cat > "$STUB_BIN/gh" <<'GH_EOF'
#!/usr/bin/env bash
set -u
printf '%s\n' "$*" >> "${GH_STUB_LOG:?}"
if [ "${1:-}" = "auth" ]; then exit 0; fi
if [ "${1:-}" = "pr" ] && [ "${2:-}" = "list" ]; then
  # Only the redirected lane branch (row B's) has an open PR; row A's head (development) has none.
  case " $* " in *" --head marathon/ol12-control-lane "*) ;; *) echo "[]"; exit 0 ;; esac
  for a in "$@"; do
    if [ "$a" = "number,url,state" ]; then
      if [ -s "${GH_STUB_PR_JSON:-}" ]; then cat "$GH_STUB_PR_JSON"; else echo "[]"; fi
      exit 0
    fi
  done
  if [ -s "${GH_STUB_PR_JSON:-}" ]; then
    python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); print(d[0]["url"] if d else "")' "$GH_STUB_PR_JSON"
  else echo ""; fi
  exit 0
fi
if [ "${1:-}" = "pr" ] && [ "${2:-}" = "view" ]; then
  if [ -n "${GH_STUB_PR_VIEW_JSON:-}" ] && [ -s "${GH_STUB_PR_VIEW_JSON:-}" ]; then cat "$GH_STUB_PR_VIEW_JSON"; exit 0; fi
  exit 1
fi
if [ "${1:-}" = "issue" ] && [ "${2:-}" = "view" ]; then
  n="${3:-0}"
  body='## Acceptance\n- [ ] fixture\n'; labels='[]'
  [ "$n" != 903 ] || body='Blocked by #902\n\n## Acceptance\n- [ ] fixture\n'
  case " $* " in
    *" body,labels,state "*|*" state,url "*)
      printf '{"state":"OPEN","url":"https://github.com/example/example/issues/%s","body":"%s","labels":%s}\n' "$n" "$body" "$labels"
      exit 0 ;;
    *" state,stateReason,body,comments "*|*" state "*|*" state,stateReason "*)
      printf '{"state":"OPEN","stateReason":null,"body":"%s","comments":[]}\n' "$body"; exit 0 ;;
  esac
fi
if [ "${1:-}" = "issue" ] && [ "${2:-}" = "comment" ]; then exit 0; fi
if [ "${1:-}" = "pr" ] && [ "${2:-}" = "create" ]; then echo "https://example.invalid/pr/created-by-stub"; exit 0; fi
exit 1
GH_EOF
chmod +x "$STUB_BIN/gh"

# Stub git: all fetch/push/ls-remote go to the LOCAL bare remote, never github.com.
REAL_GIT="$(command -v git)"; GH280_REAL_GIT="$REAL_GIT"; GH280_REMOTE="$REMOTE"; export GH280_REAL_GIT GH280_REMOTE
cat > "$STUB_BIN/git" <<'GIT_EOF'
#!/usr/bin/env bash
fixture_root="$PWD"; [ "${1:-}" != -C ] || fixture_root="$2"
for command in "$@"; do
  case "$command" in fetch|push|ls-remote)
    transport="$GH280_REMOTE"
    if [ "$command" = fetch ]; then
      fixture_remote="$("$GH280_REAL_GIT" -C "$fixture_root" config --get gh280.fixtureRemote || true)"
      [ -z "$fixture_remote" ] || transport="$fixture_remote"
    fi
    exec "$GH280_REAL_GIT" -c "url.$transport.insteadOf=https://github.com/example/example.git" "$@" ;;
  esac
done
exec "$GH280_REAL_GIT" "$@"
GIT_EOF
chmod +x "$STUB_BIN/git"
export PATH="$STUB_BIN:$PATH"

# Synthetic workers. Deterministic; discover the relay file; log every invocation so the control can
# prove how many times each worker was dispatched.
JOG_AGENTS="$WORK/jog-agent-stubs"; mkdir -p "$JOG_AGENTS"
AGENT_LOG="$WORK/agent-calls.log"; : > "$AGENT_LOG"; export AGENT_LOG
cat > "$JOG_AGENTS/codex" <<EOF
#!/usr/bin/env bash
set -euo pipefail
AGENT_LOG="$AGENT_LOG"
relay="\$(find "\$PWD/marathon-system" -name RELAY.md -type f | head -1)"
printf 'codex-builder turn phase=%s\\n' "\$(basename "\$(dirname "\$relay")")" >> "\$AGENT_LOG"
printf '\\n### Round 1 · Builder · %s (stub)\\nImplemented: test builder update\\n' "\$RELAY_AGENT" >> "\$relay"
printf 'module.exports = 2\\n' > "\$PWD/src/feature.js"
exit 0
EOF
cat > "$JOG_AGENTS/agy" <<EOF
#!/usr/bin/env bash
set -euo pipefail
AGENT_LOG="$AGENT_LOG"
case "\${1:-}" in
  whoami|models) printf 'agy-stub\\n'; exit 0 ;;
esac
relay="\$(find "\$PWD/marathon-system" -name RELAY.md -type f | head -1)"
printf 'agy-reviewer turn phase=%s\\n' "\$(basename "\$(dirname "\$relay")")" >> "\$AGENT_LOG"
printf 'agy review stub\\n'
sed -i.bak 's/^STATUS:[[:space:]]*.*/STATUS: Approved/' "\$relay"; rm -f "\$relay.bak"
printf '\\n### Round 2 · Reviewer · %s (stub)\\n**Verdict:** Approved\\nBasis: test reviewer\\n' "\$RELAY_AGENT" >> "\$relay"
exit 0
EOF
chmod +x "$JOG_AGENTS/codex" "$JOG_AGENTS/agy"

# ── 3. fixture root FR (queue writer) with synthetic issues 901 (A), 902 (B), 903 (C) ──────────
write_capture_doc() {  # <path> <issue>
  cat > "$1" <<DOC_EOF
---
gh_issue: $2
source: https://github.com/example/example/issues/$2
title: "OL-12 control fixture lane $2"
status: "Active"
created: 2026-12-02
updated: 2026-12-02
owner: test
doc_type: bugfix
---

# GH-$2 OL-12 control fixture lane

## Acceptance
- [ ] artifact updated and gate green

## Swarm Preflight Contract
\`\`\`json
{
  "target": { "repo": ".", "ref": "main" },
  "gate": "bash test/fixture-gate.sh",
  "fix_probes": [ { "type": "path_absent", "path": "notes/landing-note.txt" } ],
  "artifacts": [ "src/feature.js" ]
}
\`\`\`
DOC_EOF
}
RELEASES="$REPO/utils/py/releases_app.py"
FR="$WORK/root-install"
git clone -q "$REMOTE" "$FR" 2>/dev/null
git -C "$FR" config user.email ol12@control.invalid
git -C "$FR" config user.name ol12-control
git -C "$FR" remote set-url origin https://github.com/example/example.git
for d in relay-automation bin src utils; do cp -R "$REPO/$d" "$FR/$d"; done
mkdir -p "$FR/skills/1-hourly/kickstart/scripts"
cp "$REPO/skills/1-hourly/kickstart/scripts/build_queue.py" "$FR/skills/1-hourly/kickstart/scripts/build_queue.py"
mkdir -p "$FR/test" "$FR/PROJECT/2-WORKING" "$FR/githooks"
printf 'module.exports = 1\n' > "$FR/src/feature.js"
printf '#!/usr/bin/env bash\nexit 0\n' > "$FR/test/fixture-gate.sh"
printf '#!/usr/bin/env bash\nexit 0\n' > "$FR/githooks/install.sh"   # "hooks wired" for jog's publish check
for n in 901 902 903; do write_capture_doc "$FR/PROJECT/2-WORKING/GH-$n-FIXTURE-LANE.md" "$n"; done
printf '.tick/\n.xyz/\n__pycache__/\n' > "$FR/.gitignore"
python3 "$RELEASES" --root "$FR" init >/dev/null 2>&1 || die "releases init failed"
git -C "$FR" checkout -q -b development
PINKEY="$(PYTHONPATH="$REPO/utils/py" python3 -c 'import sys; from harness_paths import primary_config_key; print(primary_config_key(sys.argv[1]))' "$FR")"
git -C "$FR" config "$PINKEY" "$FR"
# queue order A, B, C
for n in 901 902 903; do python3 "$RELEASES" --root "$FR" jog add "$n" >/dev/null 2>&1 || die "jog add $n failed"; done
git -C "$FR" add -A >/dev/null 2>&1
git -C "$FR" commit -q -m "fixture init" >/dev/null 2>&1
git -C "$FR" checkout -q -B main >/dev/null 2>&1
git -C "$FR" checkout -q -B development >/dev/null 2>&1   # primary mode: development checked out (as gh280 G4)

# ── 4. execution clone FT (distinct from the queue writer) + admission hook for receipt publish ──
FT="$WORK/root-execution"
git -C "$FR" branch -f main development >/dev/null 2>&1
git clone -q --no-local "$FR" "$FT"
git -C "$FT" branch --no-track main origin/main 2>/dev/null || true
git -C "$FT" remote set-url origin "$(git -C "$FR" remote get-url origin)"
git -C "$FT" config gh280.fixtureRemote "$FR"
git -C "$FT" config user.name ol12-control
git -C "$FT" config user.email ol12@control.invalid
GH1653_FAIL="$WORK/never-created-receipt-fail-sentinel"
cat > "$FT/.git/hooks/pre-push" <<HOOK
#!/usr/bin/env bash
unset GIT_CONFIG_PARAMETERS GIT_CONFIG_COUNT
repo="\$(git rev-parse --show-toplevel)"
while read -r lref lsha rref _rsha; do
  case "\$lsha" in *[!0]*) ;; *) continue ;; esac
  python3 "\$repo/utils/py/gate_receipt.py" admit --repo "\$repo" --sha "\$lsha" --ref "\$lref" \\
    --destination-ref "\$rref" >/dev/null || exit 2
done
exit 0
HOOK
chmod +x "$FT/.git/hooks/pre-push"

# ── 5. helpers: evidence readers ────────────────────────────────────────────────────────────────
DB="$FR/releases.db"
gid_of() { sqlite3 "$DB" "SELECT global_id FROM jog_queue WHERE gh_number=$1;"; }
row_of() { sqlite3 "$DB" "SELECT gh_number||'|'||status||'|jog_attempt_count='||COALESCE(attempt_count,0)||'|reason='||substr(COALESCE(failure_reason,''),1,CASE WHEN instr(COALESCE(failure_reason,''),' [')>0 THEN instr(COALESCE(failure_reason,''),' [')-1 ELSE 200 END) FROM jog_queue WHERE gh_number=$1;"; }
status_of() { sqlite3 "$DB" "SELECT status FROM jog_queue WHERE gh_number=$1;"; }
reason_of() { sqlite3 "$DB" "SELECT COALESCE(failure_reason,'') FROM jog_queue WHERE gh_number=$1;"; }
attempts_of() { sqlite3 "$DB" "SELECT COALESCE(attempt_count,0) FROM jog_queue WHERE gh_number=$1;"; }
exec_count() {  # <gh> -> number of executions in the Jog ledger (0 when no ledger exists)
  local st="$FR/.tick/jog/$(gid_of "$1")/state.json"
  [ -f "$st" ] || { echo 0; return; }
  python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1])).get("executions") or []))' "$st"
}
exec_summary() {  # <gh> -> "status/outcome" of the newest execution, or "none"
  local st="$FR/.tick/jog/$(gid_of "$1")/state.json"
  [ -f "$st" ] || { echo none; return; }
  python3 -c 'import json,sys
e=(json.load(open(sys.argv[1])).get("executions") or [])
print("none" if not e else "%s/%s" % (e[-1].get("status"), e[-1].get("outcome")))' "$st"
}
latest_receipt() {  # <gh> -> absolute path of the newest execution's marathon-drive result, or empty
  local st="$FR/.tick/jog/$(gid_of "$1")/state.json"
  [ -f "$st" ] || return 0
  python3 -c 'import json,os,sys
e=(json.load(open(sys.argv[1])).get("executions") or [])
if e:
    p=e[-1].get("result_path") or ""
    print(p if os.path.isabs(p) else os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), p))' "$st"
}
lane_file_of() { printf '%s' "$FT/.tick/attempts/$1"; }   # Marathon keeps lane attempts under the execution clone (TICK_REPO_ROOT)
lane_lines() { [ -f "$1" ] && wc -l < "$1" | tr -d ' ' || echo 0; }
lane_cksum() { [ -f "$1" ] && cksum < "$1" | tr -d ' ' || echo absent; }
agent_count() { grep -c "$1" "$AGENT_LOG" 2>/dev/null || true; }
phase_of() {  # <gh> -> the per-issue Marathon lane/phase id Preflight assigns (read-only dry packet)
  local pk="$WORK/packet-probe-$1"
  ( cd "$FR" && python3 "$FR/utils/py/swarm_preflight.py" --gh-issue "$1" --out "$pk" >/dev/null 2>&1 )
  python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["phase"])' "$pk/marathon-invocation.json"
}

print_state() {  # <label>
  say "  -- queue state ($1)"
  for n in 901 902 903; do
    say "     $(row_of $n)   ledger-executions=$(exec_count $n) last=$(exec_summary $n)"
  done
  say "     lane attempt files: A=${PHASE_A} lines=$(lane_lines "$LANE_A") cksum=$(lane_cksum "$LANE_A") | B=${PHASE_B} lines=$(lane_lines "$LANE_B") | C=${PHASE_C} lines=$(lane_lines "$LANE_C")"
  say "     worker invocations: codex-builder=$(agent_count codex-builder) agy-reviewer=$(agent_count agy-reviewer)"
}

# ── 6. seed the ONE permitted hand-written state: row A's exhausted lane attempt history ───────
PHASE_A="$(phase_of 901)"; PHASE_B="$(phase_of 902)"; PHASE_C="$(phase_of 903)"
LANE_A="$(lane_file_of "$PHASE_A")"; LANE_B="$(lane_file_of "$PHASE_B")"; LANE_C="$(lane_file_of "$PHASE_C")"
git -C "$FR" status --porcelain >/dev/null
CAP=2
mkdir -p "$FT/.tick/attempts"
# HAND-SEEDED (declared in README): two legacy timestamp-style attempt rows == LANE_MAX_ATTEMPTS (2).
# The existing suite does the same (gh280 test C8: `printf 'fire\nfire\n' > .tick/attempts/p1`).
printf 'fire\nfire\n' > "$LANE_A"
A_LANE_CKSUM_SEEDED="$(lane_cksum "$LANE_A")"
say
say "== FIXTURE =="
say "queue (position order): A=GH-901 (exhausted lane '$PHASE_A', seeded $CAP/$CAP attempts), B=GH-902 (independent, ready), C=GH-903 (held: 'Blocked by #902' served by stub gh)"
say "harness: root install of $PIN in $FR ; execution clone: $FT ; remote: local bare $REMOTE"
say "workers: stub codex (builder) + stub agy (reviewer), both approve; stub gh; real Preflight/marathon-drive/relay-drive/jog_run"
print_state "before wake 1"
sqlite3 "$DB" "SELECT 'queue-order '||group_concat(gh_number, ',') FROM (SELECT gh_number FROM jog_queue ORDER BY position, id);"

# ── 7. the wake (the SAME command is re-run for wake 2) ─────────────────────────────────────────
NOW="$(date +%s)"; DEADLINE=$(( NOW + 3600 ))
WAKE_CMD_DISPLAY="python3 <root>/utils/py/releases_app.py --root <root> jog run --target-root <exec> --builder codex --reviewer agy --max-tasks 3 --supervise-until $DEADLINE"
run_wake() {  # <logfile>
  ( cd "$FR" && env -u MARATHON_ALLOW_TRUNK_COMMIT \
      SP_SUGGESTED_BRANCH="marathon/ol12-control-lane" LANE_MAX_ATTEMPTS="$CAP" AGY_PTY=0 PYTHONUNBUFFERED=1 \
      PATH="$JOG_AGENTS:$PATH" CODEX_BIN="$JOG_AGENTS/codex" AGY_BIN="$JOG_AGENTS/agy" \
      python3 "$FR/utils/py/releases_app.py" --root "$FR" jog run --target-root "$FT" \
        --builder codex --reviewer agy --max-tasks 3 --supervise-until "$DEADLINE" < /dev/null ) > "$1" 2>&1
  return $?
}

say
say "== WAKE 1 =="
say "command: $WAKE_CMD_DISPLAY"
say "deadline epoch (absolute, now+3600): $DEADLINE"
W1="$WORK/wake1.log"
run_wake "$W1"; W1_RC=$?
say "--- wake 1 stdout/stderr (verbatim) ---"
sed 's/^/  | /' "$W1"
say "--- end wake 1 --- exit code: $W1_RC"
print_state "after wake 1"
A1_ROW="$(row_of 901)"; B1_ROW="$(row_of 902)"; C1_ROW="$(row_of 903)"
A1_EXEC="$(exec_count 901)"; B1_EXEC="$(exec_count 902)"; C1_EXEC="$(exec_count 903)"
A1_LANE="$(lane_cksum "$LANE_A")"; B1_LANE="$(lane_cksum "$LANE_B")"
A1_JOGATT="$(attempts_of 901)"; B1_JOGATT="$(attempts_of 902)"
CODEX1="$(agent_count codex-builder)"; AGY1="$(agent_count agy-reviewer)"
GHLOG1="$(wc -l < "$GH_STUB_LOG" | tr -d ' ')"

RESULT_A="$(latest_receipt 901)"; RESULT_B="$(latest_receipt 902)"
say
say "== RECEIPT FACTS (read from the real marathon-drive result files) =="
if [ -n "$RESULT_A" ] && [ -f "$RESULT_A" ]; then
  python3 - "$RESULT_A" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print("  A receipt: outcome=%s reason=%r exit_code=%s attempt=%s gate=%s pr=%s" % (d.get("outcome"), d.get("reason"), d.get("exit_code"), d.get("attempt"), (d.get("gate") or {}).get("result"), d.get("pr")))
PY
else say "  A receipt: none"; fi
if [ -n "$RESULT_B" ] && [ -f "$RESULT_B" ]; then
  python3 - "$RESULT_B" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print("  B receipt: outcome=%s exit_code=%s attempt=%s gate=%s pr=%s head_branch=%s" % (d.get("outcome"), d.get("exit_code"), d.get("attempt"), (d.get("gate") or {}).get("result"), (d.get("pr") or {}).get("number"), d.get("head_branch")))
PY
else say "  B receipt: none"; fi

# ── 8. wake 2: SAME command, SAME absolute deadline ────────────────────────────────────────────
say
say "== WAKE 2 (identical command, identical absolute deadline $DEADLINE) =="
W2="$WORK/wake2.log"
run_wake "$W2"; W2_RC=$?
say "--- wake 2 stdout/stderr (verbatim) ---"
sed 's/^/  | /' "$W2"
say "--- end wake 2 --- exit code: $W2_RC"
print_state "after wake 2"
A2_ROW="$(row_of 901)"; B2_ROW="$(row_of 902)"; C2_ROW="$(row_of 903)"
A2_EXEC="$(exec_count 901)"; B2_EXEC="$(exec_count 902)"; C2_EXEC="$(exec_count 903)"
A2_LANE="$(lane_cksum "$LANE_A")"; B2_LANE="$(lane_cksum "$LANE_B")"
CODEX2="$(agent_count codex-builder)"; AGY2="$(agent_count agy-reviewer)"

# ── 9. verdicts: computed from the recorded state, never typed in ──────────────────────────────
FAILS=0
chk() {  # <clause-label> <condition-exit-code> <text>
  if [ "$2" -eq 0 ]; then say "EVIDENCE $1 PASS: $3"; else say "EVIDENCE $1 FAIL: $3"; FAILS=$((FAILS+1)); fi
}
has() { grep -Fq -- "$2" <<<"$1"; }
W1_TXT="$(cat "$W1")"; W2_TXT="$(cat "$W2")"

say
say "== CLAUSE EVIDENCE =="
# clause 1: A exhausted -> parked, history untouched
{ [ "$(status_of 901)" = parked ] && has "$A1_ROW" "|parked|"; }; chk "1a" $? "row A (GH-901) ends parked: $A1_ROW"
has "$W1_TXT" "GH-901 lane exhausted (lane parked at the attempt cap, attempts $CAP/$CAP"; chk "1b" $? "wake 1 printed 'jog: GH-901 lane exhausted (lane parked at the attempt cap, attempts $CAP/$CAP ...); retained parked without retry; continuing independent pending work.'"
python3 - "$RESULT_A" "$CAP" <<'PY'; rc=$?
import json,sys
d=json.load(open(sys.argv[1])); cap=int(sys.argv[2])
ok = (d["outcome"]=="parked" and d["reason"]=="lane parked at the attempt cap" and d["exit_code"]==8
      and d["attempt"]["count"]==cap and d["attempt"]["max"]==cap and (d.get("gate") or {}).get("result") in (None,"not-run") and not (d.get("pr") or {}).get("number"))
sys.exit(0 if ok else 1)
PY
chk "1c" $rc "A's real marathon-drive receipt: outcome=parked, reason='lane parked at the attempt cap', exit_code=8, attempt $CAP/$CAP, gate not run, no PR"
[ "$A1_LANE" = "$A_LANE_CKSUM_SEEDED" ] && [ "$(lane_lines "$LANE_A")" = "$CAP" ]; chk "1d" $? "A's lane attempt history untouched by the wake: $(lane_lines "$LANE_A") rows, cksum $A1_LANE == seeded $A_LANE_CKSUM_SEEDED (no fire appended, no reset/archive)"
[ "$(agent_count codex-builder)" -eq 1 ] && ! has "$(cat "$AGENT_LOG")" "phase=$PHASE_A"; chk "1e" $? "no worker was ever dispatched for A (agent log has no phase=$PHASE_A turn)"
# clause 2: exactly one successor B dispatched
[ "$B1_EXEC" = 1 ] && [ "$(exec_summary 902)" = "projected-parked/approved" ]; chk "2a" $? "B (GH-902) has exactly one execution recorded, status/outcome=$(exec_summary 902)"
has "$B1_ROW" "|parked|jog_attempt_count=1|reason=awaiting-landing"; chk "2b" $? "B row: $B1_ROW"
{ [ "$CODEX1" = 1 ] && [ "$AGY1" = 1 ] && has "$(cat "$AGENT_LOG")" "phase=$PHASE_B"; }; chk "2c" $? "exactly one synthetic builder turn and one synthetic reviewer turn ran, both for B's lane ($PHASE_B); counts codex=$CODEX1 agy=$AGY1"
has "$W1_TXT" "jog: processing GH-902 (attempt 1)" && has "$W1_TXT" "jog: GH-902 published awaiting approval; continuing independent pending work."; chk "2d" $? "wake 1 printed 'jog: processing GH-902 (attempt 1)' then 'jog: GH-902 published awaiting approval; continuing independent pending work.'"
python3 - "$RESULT_B" <<'PY'; rc=$?
import json,sys
d=json.load(open(sys.argv[1]))
sys.exit(0 if d["outcome"]=="approved" and d["exit_code"]==0 and (d.get("pr") or {}).get("number")==42 and (d.get("gate") or {}).get("result")=="green" else 1)
PY
chk "2e" $rc "B's real marathon-drive receipt: outcome=approved, exit_code=0, gate green, PR 42 (stub gh)"
# clause 3: second wake does not re-select A or B
has "$W2_TXT" "jog: no pending tasks"; chk "3a" $? "wake 2 found no pending task: 'jog: no pending tasks; held outcomes remain below.'"
{ ! has "$W2_TXT" "processing GH-901" && ! has "$W2_TXT" "processing GH-902" && ! has "$W2_TXT" "processing GH-903"; }; chk "3b" $? "wake 2 printed no 'jog: processing GH-<n>' line for A, B or C"
{ [ "$A2_ROW" = "$A1_ROW" ] && [ "$A2_EXEC" = "$A1_EXEC" ] && [ "$A2_LANE" = "$A1_LANE" ]; }; chk "3c" $? "A unchanged across wake 2: row [$A2_ROW], ledger-executions $A1_EXEC -> $A2_EXEC, lane-history cksum $A1_LANE -> $A2_LANE"
{ [ "$B2_ROW" = "$B1_ROW" ] && [ "$B2_EXEC" = "$B1_EXEC" ] && [ "$B2_LANE" = "$B1_LANE" ] && [ "$CODEX2" = "$CODEX1" ] && [ "$AGY2" = "$AGY1" ]; }; chk "3d" $? "B not re-dispatched: row [$B2_ROW], ledger-executions $B1_EXEC -> $B2_EXEC, codex builder turns $CODEX1 -> $CODEX2, agy reviewer turns $AGY1 -> $AGY2"
# clause 4: C held, never dispatched, untouched by the progression
{ [ "$(status_of 903)" = parked ] && has "$(reason_of 903)" "hold:" && has "$(reason_of 903)" "blocked by #902"; }; chk "4a" $? "C (GH-903) not dispatched; held with its hold reason intact: $C1_ROW"
{ [ "$C1_EXEC" = 0 ] && [ "$(attempts_of 903)" = 0 ] && [ ! -e "$LANE_C" ] && ! has "$(cat "$AGENT_LOG")" "phase=$PHASE_C"; }; chk "4b" $? "C has 0 ledger executions, jog attempt_count 0, no lane attempt file, no worker turn (no lease, no attempt, no promotion)"
has "$W1_TXT" "jog: GH-903 not started: hold: issue blocked by #902; parking item."; chk "4c" $? "wake 1 printed 'jog: GH-903 not started: hold: issue blocked by #902; parking item.'"
{ [ "$C2_ROW" = "$C1_ROW" ] && [ "$C2_EXEC" = "$C1_EXEC" ]; }; chk "4d" $? "C unchanged across wake 2: row [$C2_ROW], ledger-executions $C1_EXEC -> $C2_EXEC; its blocker #902 stays open (B is awaiting landing, not landed)"
git -C "$FR" status --porcelain >/dev/null
# containment self-check: nothing outside the control dir was written by this script
say
say "== CONTAINMENT =="
say "gh stub calls recorded (no network used): $(wc -l < "$GH_STUB_LOG" | tr -d ' ') ; distinct subcommands: $(awk '{print $1" "$2}' "$GH_STUB_LOG" | sort | uniq -c | tr '\n' ';')"
say "remote used: local bare repo only ($REMOTE); primary checkout HEAD still $(git -C "$PRIMARY" rev-parse --short=12 HEAD)"
say
if [ "$FAILS" -eq 0 ]; then
  say "CONTROL RESULT: ALL FOUR OL-12 CLAUSES SHOWN (labelled control; synthetic workers; not live evidence)"
  exit 0
else
  say "CONTROL RESULT: $FAILS evidence check(s) FAILED — see EVIDENCE ... FAIL lines above"
  exit 1
fi
