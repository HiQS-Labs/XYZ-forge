# shellcheck shell=bash disable=SC2154,SC2034,SC2317
# ═══ GH-1727 manual-check cases (evidence, not a registered test; AGENTS.md GH-831) ════════════
# Inserted by build-overlay.py before section G11 of a COPY of the gh280 suite. Every label starts
# with "GH-1727". Run on the candidate (expect all PASS) and on origin/development (red control:
# the deferral cases FAIL there because base parks the row).
cleanup_root_fixture
prepare_execution_target "$FR" "$FT"
M_MODE() { printf '%s\n' "$1" > "${GH_STUB_LOG}.mode"; : > "$GH_STUB_LOG"; }
M_LABELS() { printf '%s\n' "$1" > "${GH_STUB_LOG}.labels"; }
M_COUNT() { grep -c -F -- "$1" "$GH_STUB_LOG" || true; }
M_CORE="$(python3 -c 'import datetime as d;print(d.datetime.fromtimestamp(1796000000,d.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))')"
M_GQL="$(python3 -c 'import datetime as d;print(d.datetime.fromtimestamp(1796003600,d.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))')"
M_ROWS() { sqlite3 "$FR/releases.db" "SELECT gh_number||'|'||status||'|'||attempt_count||'|'||COALESCE(lease_pid,'-')||'|'||COALESCE(failure_reason,'') FROM jog_queue ORDER BY gh_number;" | tr '\n' ';'; }
M_TWO() { python3 "$FR/utils/py/releases_app.py" --root "$FR" jog add 902 >/dev/null 2>&1 || fail "GH-1727 fixture could not add second pending row 902"; }
M_REST901="api repos/example/example/issues/901"; M_GQL901="issue view 901 --json body,labels,state"; M_REST42="api repos/example/example/issues/42"; M_GQL42="issue view 42 --json state,url"
rm -f "${GH_STUB_LOG}.labels"
M_TWO

# -- classifier table (real `gh` strings) and timeout, straight from the module --
M_TABLE="$(PYTHONPATH="$FR/utils/py" python3 - <<'PY' 2>&1
import subprocess, sys
import jog_run as j
rows = [("gh: API rate limit exceeded for user ID 1. (HTTP 403)", "rate_limited"),
        ("gh: HTTP 429: Too Many Requests", "rate_limited"),
        ("You have exceeded a secondary rate limit", "rate_limited"),
        ("GraphQL: API rate limit already exceeded for user ID 1.", "rate_limited"),
        ("dial tcp: lookup api.github.com: no such host", "network"),
        ("error connecting to api.github.com", "network"),
        ("tls: failed to verify certificate: x509: OSStatus -26276", "network"),
        ("gh: HTTP 401: Bad credentials", "auth"),
        ("To get started with GitHub CLI, please run:  gh auth login", "auth"),
        ("gh: HTTP 403: Resource not accessible by integration", "other"),
        ("gh: Something went wrong", "other")]
bad = [(t, want, j._gh_failure_reason(t)) for t, want in rows if j._gh_failure_reason(t) != want]
real = subprocess.run
def boom(*a, **k): raise subprocess.TimeoutExpired("gh", 45)
subprocess.run = boom
got = j._gh_run_json(["gh", "x"], ".")
subprocess.run = real
print("OK" if not bad and got == (None, "timeout") else f"BAD {bad} timeout={got}")
PY
)"
[ "$M_TABLE" = OK ] && pass "GH-1727 classifier table: real gh strings and TimeoutExpired map to the expected reasons" \
  || fail "GH-1727 classifier table: $M_TABLE"

# -- timeout reaches hold_refusal as a deferral, not only _gh_run_json (kills the "timeout not deferrable" mutant) --
M_T="$(PYTHONPATH="$FR/utils/py" python3 - "$FT" <<'PY' 2>&1
import subprocess, sys
import jog_run as j
real = subprocess.run
def hang(*a, **k): raise subprocess.TimeoutExpired("gh", 45)
subprocess.run = hang
try:
    out = j.hold_refusal(sys.argv[1], 901)
finally:
    subprocess.run = real
print("OK" if isinstance(out, j.HoldDeferred) and "timeout reading issue #901" in out else f"BAD {out!r}")
PY
)"
[ "$M_T" = OK ] && pass "GH-1727 timeout: a hung gh defers through hold_refusal (no park)" || fail "GH-1727 timeout case: $M_T"

# -- M1: both lookups rate-limited, plain `jog run`: deferred, row untouched, one attempt per endpoint --
M_MODE rl_all
M1_ROWS0="$(M_ROWS)"
M1_OUT="$(jog_run_direct)"; rc=$?
[ "$rc" -eq 2 ] && has "$M1_OUT" "jog: held: hold check deferred: rate_limited reading issue #901; GH-901 not started; no row changed; resets $M_CORE" \
  && pass "GH-1727 M1 plain run: exit 2, named stop, reset time (earliest exhausted window)" || fail "GH-1727 M1 rc=$rc: $M1_OUT"
[ "$(M_ROWS)" = "$M1_ROWS0" ] && [ "$(queue_status "$FR")" = "pending||0" ] && no_exec && [ "$(M_COUNT "issue view 902")" = 0 ] && [ "$(M_COUNT "issues/902")" = 0 ] \
  && pass "GH-1727 M1 both rows and their lease/attempt fields unchanged, no execution, zero lookups for row 902 ($M1_ROWS0)" || fail "GH-1727 M1 rows: before=$M1_ROWS0 after=$(M_ROWS)"
[ "$(M_COUNT "$M_REST901")" = 1 ] && [ "$(M_COUNT "$M_GQL901")" = 1 ] && [ "$(M_COUNT "api rate_limit")" = 1 ] \
  && pass "GH-1727 M1 exactly one REST, one GraphQL and one rate_limit call (no spin)" \
  || fail "GH-1727 M1 call counts rest=$(M_COUNT "$M_REST901") gql=$(M_COUNT "$M_GQL901") rl=$(M_COUNT "api rate_limit")"

# -- M2: spin red control: a mutation that keeps the row pending and continues repeats lookups --
python3 - "$FR/utils/py/jog_run.py" <<'PY'
import sys
p = sys.argv[1]; s = open(p).read()
a = "                deferred_stop = held\n                break\n"
assert s.count(a) == 1, "deferral break not present (base commit)"
open(p, "w").write(s.replace(a, "                deferred_stop = held\n                continue\n"))
PY
if [ $? -eq 0 ]; then
  M_MODE rl_all
  jog_run_direct > "$WORK/spin.out" 2>&1 & M_SP=$!
  sleep 8; pkill -f "jog run --target-root $FT" 2>/dev/null; wait "$M_SP" 2>/dev/null
  [ "$(M_COUNT "$M_GQL901")" -gt 1 ] \
    && [ "$(M_COUNT "issue view 902")" = 0 ] \
    && pass "GH-1727 M2 red control: the continue-mutation re-looks-up the same first row ($(M_COUNT "$M_GQL901") GraphQL calls in 8s), never row 902" \
    || fail "GH-1727 M2 red control did not spin ($(M_COUNT "$M_GQL901") calls)"
  git -C "$FR" checkout -q -- utils/py/jog_run.py
else
  fail "GH-1727 M2 red control not applicable: mutation anchor absent (base commit)"
fi

# Reset so M3's base transition is independent of M1 (on base M1 parked the row).
cleanup_root_fixture
prepare_execution_target "$FR" "$FT"
M_TWO
# -- M3: retry-build: one attempt, named message, exit 2, row untouched --
M_MODE rl_all
M3_ROWS0="$(M_ROWS)"
M3_OUT="$( cd "$FR" && PATH="$JOG_AGENTS:$PATH" CODEX_BIN="$JOG_AGENTS/codex" python3 "$FR/utils/py/releases_app.py" --root "$FR" \
  jog retry-build 901 --target-root "$FT" --builder codex --reviewer agy < /dev/null 2>&1 )"; rc=$?
[ "$rc" -eq 2 ] && has "$M3_OUT" "jog: retry-build GH-901 not started — hold-check-deferred: rate_limited" \
  && [ "$(M_ROWS)" = "$M3_ROWS0" ] && no_exec \
  && pass "GH-1727 M3 retry-build: exit 2, distinct message, row untouched" || fail "GH-1727 M3 rc=$rc rows=$(M_ROWS): $M3_OUT"
[ "$(M_COUNT "$M_REST901")" = 1 ] && [ "$(M_COUNT "$M_GQL901")" = 1 ] \
  && pass "GH-1727 M3 retry-build tried each endpoint once (its bound)" || fail "GH-1727 M3 call counts rest=$(M_COUNT "$M_REST901") gql=$(M_COUNT "$M_GQL901")"

# -- dual-failure precedence and fallback, via the target-aware dry run (read-only; prints the refusal) --
# Reset first so the row is pending again (on base M1 parked it) and the dependency cases reach #42.
cleanup_root_fixture
prepare_execution_target "$FR" "$FT"
dry() { jog_run_direct --dry-run; }
M_MODE rest_malformed_gql_rl; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold-check-deferred: rate_limited reading issue #901" && has "$D_OUT" "resets $M_GQL" && ! has "$D_OUT" "resets $M_CORE" \
  && pass "GH-1727 malformed REST + GraphQL rate limit: deferred, reset is the GraphQL window" || fail "GH-1727 malformed-REST case rc=$rc: $D_OUT"
M_MODE rest_rl_gql_other; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold-check-deferred: rate_limited reading issue #901" && has "$D_OUT" "resets $M_CORE" \
  && pass "GH-1727 REST rate limit + GraphQL generic error: deferred (not parked as other), core reset" || fail "GH-1727 mixed-failure case rc=$rc: $D_OUT"
M_MODE rest_rl_gql_ok; D_OUT="$(dry)"
! has "$D_OUT" "hold-check" && has "$D_OUT" "preflight: ready (exit 0)" \
  && pass "GH-1727 REST rate-limited but GraphQL answers: the fallback decides, no refusal" || fail "GH-1727 fallback case: $D_OUT"
M_MODE rest_rl_gql_auth; D_OUT="$(dry)"
has "$D_OUT" "hold-check-unavailable: live issue lookup failed" && ! has "$D_OUT" "deferred" \
  && pass "GH-1727 REST rate limit + GraphQL auth error: auth wins, fail-closed (not deferred)" || fail "GH-1727 mixed-auth case: $D_OUT"
M_MODE net_all; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold-check-deferred: network reading issue #901" && ! has "$D_OUT" "resets" \
  && pass "GH-1727 network failure: deferred, no reset hint" || fail "GH-1727 network case rc=$rc: $D_OUT"
M_MODE auth_all; D_OUT="$(dry)"
has "$D_OUT" "hold-check-unavailable: live issue lookup failed" && ! has "$D_OUT" "deferred" \
  && pass "GH-1727 auth failure stays fail-closed (hold-check-unavailable)" || fail "GH-1727 auth case: $D_OUT"
M_MODE other_all; D_OUT="$(dry)"
has "$D_OUT" "hold-check-unavailable: live issue lookup failed" && ! has "$D_OUT" "deferred" \
  && pass "GH-1727 unknown failure stays fail-closed (hold-check-unavailable)" || fail "GH-1727 other case: $D_OUT"

# -- REST normalisation --
M_MODE body_null; D_OUT="$(dry)"
! has "$D_OUT" "hold-check" && has "$D_OUT" "preflight: ready (exit 0)" && [ "$(M_COUNT "$M_GQL901")" = 0 ] \
  && pass "GH-1727 REST body:null is accepted (no GraphQL fallback, no 'incomplete')" || fail "GH-1727 body-null case: $D_OUT"
M_MODE body_absent; D_OUT="$(dry)"
! has "$D_OUT" "hold-check" && has "$D_OUT" "preflight: ready (exit 0)" && [ "$(M_COUNT "$M_GQL901")" = 1 ] \
  && pass "GH-1727 REST payload without a body key is malformed: GraphQL answers" || fail "GH-1727 body-absent case: $D_OUT"
M_MODE held_label; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold: issue label status:held" && [ "$(M_COUNT "$M_GQL901")" = 0 ] \
  && pass "GH-1727 dry run: a real hold read over REST prints the exact hold refusal" || fail "GH-1727 held-label case rc=$rc: $D_OUT"

# -- dependency (conditional `Notes after #42`) --
M_MODE dep_rl; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold-check-deferred: rate_limited reading dependency #42" && [ "$(M_COUNT "$M_REST42")" = 1 ] && [ "$(M_COUNT "$M_GQL42")" = 1 ] \
  && pass "GH-1727 dry run: rate-limited after-#42 lookup is reported as a deferral (not a fabricated open reference)" || fail "GH-1727 dep-rl case rc=$rc: $D_OUT"
M_LABELS '[{"name":"status:held"}]'; M_MODE dep_rl; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold: issue label status:held" && [ "$(M_COUNT "$M_REST42")" = 0 ] && [ "$(M_COUNT "$M_GQL42")" = 0 ] \
  && pass "GH-1727 dry run: known hold survives, labelled issue prints a hold refusal with zero #42 lookups" || fail "GH-1727 labelled-dep case rc=$rc: $D_OUT"
rm -f "${GH_STUB_LOG}.labels"
M_MODE dep_done; D_OUT="$(dry)"
! has "$D_OUT" "hold" && has "$D_OUT" "preflight: ready (exit 0)" && pass "GH-1727 #42 closed issue (html_url /issues/) resolves: hold check admits" || fail "GH-1727 dep-done case: $D_OUT"
M_MODE dep_pr_closed; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold: issue after #42" \
  && pass "GH-1727 #42 closed-unmerged PR (API url has /issues/, html_url /pull/) stays open: holds" || fail "GH-1727 dep-pr-closed case rc=$rc: $D_OUT"
M_MODE dep_pr_closed_issuesrepo; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold: issue after #42" \
  && pass "GH-1727 closed-unmerged PR in a repo named 'issues' (html_url .../issues/pull/42) stays open: exact route check, not a substring" || fail "GH-1727 issues-repo case rc=$rc: $D_OUT"
M_MODE dep_pr_badmerge_str; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold-check-deferred: rate_limited reading dependency #42" && [ "$(M_COUNT "$M_GQL42")" = 1 ] \
  && pass "GH-1727 malformed merged_at (\"not-a-timestamp\") is not MERGED: REST read rejected, GraphQL fallback consulted" || fail "GH-1727 bad-merge-string case rc=$rc: $D_OUT"
for M_BAD in dep_pr_baddate dep_pr_badnotz dep_pr_badcal dep_pr_badhour; do
  M_MODE $M_BAD; D_OUT="$(dry)"; rc=$?
  [ "$rc" -eq 2 ] && has "$D_OUT" "hold-check-deferred: rate_limited reading dependency #42" && [ "$(M_COUNT "$M_GQL42")" = 1 ] \
    && pass "GH-1727 malformed merged_at ($M_BAD: date-only, no timezone, impossible date or hour) is not MERGED: GraphQL fallback consulted" || fail "GH-1727 $M_BAD case rc=$rc: $D_OUT"
done
M_MODE dep_pr_badmerge; D_OUT="$(dry)"; rc=$?
[ "$rc" -eq 2 ] && has "$D_OUT" "hold-check-deferred: rate_limited reading dependency #42" && [ "$(M_COUNT "$M_GQL42")" = 1 ] \
  && pass "GH-1727 malformed merged_at (true) is not MERGED: REST read rejected, GraphQL fallback consulted" || fail "GH-1727 bad-merge case rc=$rc: $D_OUT"
M_MODE dep_pr_merged; D_OUT="$(dry)"
! has "$D_OUT" "hold" && has "$D_OUT" "preflight: ready (exit 0)" && pass "GH-1727 #42 merged PR (pull_request.merged_at) resolves" || fail "GH-1727 dep-pr-merged case: $D_OUT"

# -- live dependency cases: queue state observed (not dry-run text) --
cleanup_root_fixture; prepare_execution_target "$FR" "$FT"; M_TWO
M_MODE dep_rl; L1_ROWS0="$(M_ROWS)"
L1_OUT="$(jog_run_direct)"; rc=$?
[ "$rc" -eq 2 ] && has "$L1_OUT" "hold check deferred: rate_limited reading dependency #42" && [ "$(M_ROWS)" = "$L1_ROWS0" ] && no_exec \
  && [ "$(M_COUNT "$M_REST42")" = 1 ] && [ "$(M_COUNT "$M_GQL42")" = 1 ] && [ "$(M_COUNT "issues/902")" = 0 ] \
  && pass "GH-1727 L1 live run: rate-limited #42 defers, both rows unchanged (lease/attempts), one lookup sequence for #42" \
  || fail "GH-1727 L1 rc=$rc rows=$(M_ROWS) (before $L1_ROWS0): $L1_OUT"
cleanup_root_fixture; prepare_execution_target "$FR" "$FT"; M_TWO
M_LABELS '[{"name":"status:held"}]'; M_MODE dep_rl
L2_OUT="$(jog_run_direct)"
[ "$(queue_status "$FR")" = "parked|hold: issue label status:held|0" ] && [ "$(M_COUNT "$M_REST42")" = 0 ] && [ "$(M_COUNT "$M_GQL42")" = 0 ] \
  && pass "GH-1727 L2 live run: labelled issue parks as a hold with zero #42 lookups" \
  || fail "GH-1727 L2 row=$(queue_status "$FR") #42 lookups rest=$(M_COUNT "$M_REST42") gql=$(M_COUNT "$M_GQL42"): $L2_OUT"
rm -f "${GH_STUB_LOG}.labels"

# -- checkpoint wake: journal closes at phase `published`, nothing pushed, exit 2; a fetch failure keeps the journal --
cleanup_root_fixture
prepare_execution_target "$FR" "$FT"
git -C "$FR" push -q origin development && git -C "$FR" fetch -q origin
M_CK="$WORK/gh1727-ckpt"; git clone -q "$REMOTE" "$M_CK"
git -C "$M_CK" remote set-url origin https://github.com/example/example.git
git -C "$M_CK" config user.email gh280@test.invalid; git -C "$M_CK" config user.name gh280
git -C "$M_CK" fetch -q origin && git -C "$M_CK" checkout -q -B development origin/development
M_HEAD0="$(git -C "$FR" rev-parse HEAD)"; M_REMOTE0="$(git --git-dir="$REMOTE" rev-parse refs/heads/development)"
M_MODE rl_all
M5_OUT="$(jog_run_direct --checkpoint-root "$M_CK" --max-tasks 1)"; rc=$?
[ "$rc" -eq 2 ] && has "$M5_OUT" "jog: checkpoint held: hold check deferred: rate_limited reading issue #901" \
  && pass "GH-1727 M5 checkpoint wake: named stop, exit 2" || fail "GH-1727 M5 rc=$rc: $M5_OUT"
[ "$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["phase"])' "$FR/.tick/jog/checkpoint.json" 2>/dev/null)" = published ] \
  && [ "$(git -C "$FR" rev-parse HEAD)" = "$M_HEAD0" ] && [ "$(git --git-dir="$REMOTE" rev-parse refs/heads/development)" = "$M_REMOTE0" ] \
  && [ "$(queue_status "$FR")" = "pending||0" ] && no_exec \
  && pass "GH-1727 M5 journal phase published, primary HEAD and remote development unchanged, row pending, no execution" \
  || fail "GH-1727 M5 close-out: phase=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["phase"])' "$FR/.tick/jog/checkpoint.json" 2>&1) row=$(queue_status "$FR")"
rm -rf "$FR/.tick/jog/checkpoint.json"
M_MODE rl_all
mv "$REMOTE" "$REMOTE.off"
M6_OUT="$(jog_run_direct --checkpoint-root "$M_CK" --max-tasks 1)"; rc=$?
mv "$REMOTE.off" "$REMOTE"
[ "$rc" -eq 2 ] && has "$M6_OUT" "GH-901 not started: hold-check-deferred: rate_limited" && [[ "$M6_OUT" == *"GH-901 not started: hold-check-deferred"*"jog: checkpoint held: "* ]] \
  && ! has "$M6_OUT" "held: hold check deferred:" \
  && [ "$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["phase"])' "$FR/.tick/jog/checkpoint.json" 2>/dev/null)" = committed ] \
  && pass "GH-1727 M6 unreachable origin: deferral line printed first, publication stop wins, recovery journal retained" \
  || fail "GH-1727 M6 rc=$rc: $M6_OUT"
rm -rf "$FR/.tick/jog/checkpoint.json" "$M_CK"
git --git-dir="$REMOTE" update-ref -d refs/heads/development; git -C "$FR" update-ref -d refs/remotes/origin/development

# -- M7: an earlier owned effect of the same wake (orphan-lease reconcile at startup) still publishes; the deferral still stops --
cleanup_root_fixture; prepare_execution_target "$FR" "$FT"
sqlite3 "$FR/releases.db" "UPDATE jog_queue SET status='running', lease_pid=999999 WHERE gh_number=901;"
commit_fr "fixture: crashed lease"
git -C "$FR" push -q origin development && git -C "$FR" fetch -q origin
M_CK="$WORK/gh1727-ckpt2"; git clone -q "$REMOTE" "$M_CK"
git -C "$M_CK" remote set-url origin https://github.com/example/example.git
git -C "$M_CK" config user.email gh280@test.invalid; git -C "$M_CK" config user.name gh280
git -C "$M_CK" fetch -q origin && git -C "$M_CK" checkout -q -B development origin/development
M_REMOTE0="$(git --git-dir="$REMOTE" rev-parse refs/heads/development)"
M_MODE rl_all
M7_OUT="$(jog_run_direct --checkpoint-root "$M_CK" --max-tasks 1)"; rc=$?
M7_DB="$WORK/m7-remote-releases.db"; git --git-dir="$REMOTE" show refs/heads/development:releases.db > "$M7_DB" 2>/dev/null
M7_FILES="$(git --git-dir="$REMOTE" diff --name-only "$M_REMOTE0" refs/heads/development | tr '\n' ' ')"
[ "$rc" -eq 2 ] && has "$M7_OUT" "reconciled orphan lease(s) for: GH-901" && has "$M7_OUT" "jog: checkpoint held: hold check deferred: rate_limited reading issue #901" \
  && [ "$(git --git-dir="$REMOTE" rev-parse refs/heads/development)" != "$M_REMOTE0" ] \
  && [ "$(sqlite3 "$M7_DB" "SELECT status FROM jog_queue WHERE gh_number = 901;")" = pending ] \
  && ! printf '%s' "$M7_FILES" | tr ' ' '\n' | grep -v -E '^(releases\.db|releases\.sql|RELEASES-PREVIEW\.html|LEADERBOARD\.(html|md))$' | grep -q . \
  && pass "GH-1727 M7 earlier owned effect publishes (remote advanced, row 901 pending, ledger paths only: $M7_FILES) and the deferral still exits 2" \
  || fail "GH-1727 M7 rc=$rc files=[$M7_FILES]: $M7_OUT"
rm -rf "$FR/.tick/jog/checkpoint.json" "$M_CK"
git --git-dir="$REMOTE" update-ref -d refs/heads/development; git -C "$FR" update-ref -d refs/remotes/origin/development
rm -f "${GH_STUB_LOG}.mode" "${GH_STUB_LOG}.labels"
cleanup_root_fixture
# ═══ end GH-1727 manual-check cases ═══════════════════════════════════════════════════════════
