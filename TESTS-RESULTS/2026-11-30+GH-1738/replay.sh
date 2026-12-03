#!/usr/bin/env bash
# GH-1738 Tier 2 replay: the mechanical pre-close re-check (SKILL.md Tier 2 step 3) on synthetic inputs
# shaped like a real issue, with the issue modelled OPEN. Read-only; prints `echo gh issue close ...` and
# runs nothing against GitHub. The judgement steps (leave-open rules, base-code reads) are in SUMMARY.md.
# Needs LT (a checkout whose origin is the sample repo) and RAW (scratch dir outside the repo).
set -u
D="$(cd "$(dirname "$0")" && pwd)"; S="$PWD/skills/3-weekly/stale-issues/scripts/stale_issues.py"
LT="${LT:?set LT to a checkout whose origin is the sample repo}"; : "${RAW:?}"; FIX="$RAW/fix"; mkdir -p "$FIX" "$RAW/bin"
cp "$D/fake-gh" "$RAW/bin/gh"; chmod +x "$RAW/bin/gh"; export FIX
unset ILABELS  # GH-1793: only an explicit per-call ILABELS=... may label an issue; never an inherited one
OID=7d0ecc9c54b15139a1504f5b5c50fe970dcc078f          # synthetic 40-char merge commit for PR 1300
CITE="app/campaigns/status_label.py:47"               # base-branch line read by hand (SUMMARY.md)
mk() { # title body [comment] [merge-oid] [pr-body] -> issue.json (OPEN), merged.json (PR 1300 "Closes #1299"), open.json (none)
  python3 -I - "$1" "$2" "${3:-}" "${4:-$OID}" "${5:-Closes #1299}" <<'EOF'
import json,os,sys
t,b,c,oid,pb=sys.argv[1:6]; f=os.environ["FIX"]
json.dump({"number":1299,"title":t,"body":b,"state":"OPEN","labels":json.loads(os.environ.get("ILABELS","[]")),"comments":([{"body":c}] if c else [])},open(f+"/issue.json","w"))
json.dump([{"number":1300,"title":"Show the status label","body":pb,"headRefName":"feat/status-label","mergeCommit":{"oid":oid}}],open(f+"/merged.json","w"))
json.dump([],open(f+"/open.json","w"))
EOF
}
fresh() { PATH="$RAW/bin:$PATH" python3 -I "$S" --repo BinoidCBD/LTVera-Pandas --repo-root "$LT" --base development --only 1299 2>/dev/null; }
decide() { # name reviewed_content_sha reviewed_evidence_json -> pre-close verdict from a fresh --only run
  local out rc; out=$(fresh); rc=$?
  python3 -I - "$1" "$2" "$3" "$rc" "$out" "$CITE" "${4-$BASE}" <<'EOF'
import json,sys
name,rsha,rev,rc,out,cite,rbase=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),sys.argv[5],sys.argv[6],sys.argv[7]
if rc: print(f"{name}: rc={rc} -> NO CLOSE (fresh run failed)"); sys.exit()
d=json.loads(out); r=next((r for r in d["issues"] if r["number"]==1299),None)
if r is None: print(f"{name}: skipped={d['skipped']} -> NO CLOSE (missing or not open)")
elif r["bucket"] not in ("T1","T2"): print(f"{name}: bucket={r['bucket']} open_pr={r['open_pr']} -> NO CLOSE (protected/held)")
elif rsha and r["content_sha"]!=rsha: print(f"{name}: content_sha changed -> NO CLOSE (back to QA)")
elif rev and json.dumps(r["evidence"])!=rev: print(f"{name}: evidence changed (same content_sha) -> NO CLOSE (back to QA)")
elif rbase and d["base_sha"]!=rbase: print(f"{name}: base_sha {rbase[:8]} -> {d['base_sha'][:8]} (advance or rollback, row otherwise equal) -> NO CLOSE (acceptance re-read at the fresh base first)")
else:
    pr=r["evidence"][0]; print(f"{name}: bucket={r['bucket']} reviewed content_sha={r['content_sha']} evidence PR {pr['number']} @ {pr['sha']} -> echo gh issue close 1299 -R {d['repo']} --reason completed --comment '<!-- stale-issues sweep --> PR {pr['number']} ({pr['sha'][:8]}); {cite}'")
EOF
}
mk "Show the status label" $'Show a status label.\n- [x] label is shown'; BODY=$'Show a status label.\n- [x] label is shown'
J=$(fresh | python3 -I -c 'import json,sys; d=json.load(sys.stdin); r=d["issues"][0]; print(r["content_sha"]); print(json.dumps(r["evidence"])); print(d["base_sha"])')
SHA=$(echo "$J" | sed -n 1p); EV=$(echo "$J" | sed -n 2p); BASE=$(echo "$J" | sed -n 3p); echo "reviewed content_sha=$SHA evidence_entries=$(echo "$EV" | python3 -I -c 'import json,sys; print(len(json.load(sys.stdin)))')"
decide "V0 positive (OPEN, closing keyword, all ticked, no open PR)" "$SHA" "$EV"
mk "Show the status label" "$BODY"$'\nLeave this open until rollout.'; decide "V2 leave-open edit after review" "$SHA" "$EV"
mk "Show the status label" "$BODY" "note from a person"; decide "V2b new comment after review" "$SHA" "$EV"
mk "Show the status label" "$BODY" "" "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"; decide "V9 evidence changed, content unchanged (merge commit differs)" "$SHA" "$EV"
mk "Show the status label" "$BODY" "" "$OID" $'Closes #1299\nKeep #1299 open until deploy.'; decide "V9b merged PR body edited after review (same merge commit, same issue content)" "$SHA" "$EV"
mk "Show the status label" "$BODY"; decide "V11 base moved since review (rollback or advance), PR/issue metadata equal" "$SHA" "$EV" "0000000000000000000000000000000000000000"
FAKE_URL=https://github.example/BinoidCBD/LTVera-Pandas PATH="$RAW/bin:$PATH" python3 -I "$S" --repo BinoidCBD/LTVera-Pandas --repo-root "$LT" --base development --only 1299 >/dev/null 2>"$RAW/hosterr.txt"; echo "V10 repo resolved on another host: rc=$? $(head -c 120 "$RAW/hosterr.txt") -> NO CLOSE (scan refused)"
mk "Show the status label" "$BODY"; echo '[{"number":1301,"title":"More label work","body":"Refs #1299","headRefName":"feat/x"}]' > "$FIX/open.json"; decide "V3 HOLD (an open PR now references it by #)" "$SHA" "$EV"
echo '[{"number":1301,"title":"More label work","body":"Refs https://github.com/BinoidCBD/LTVera-Pandas/issues/1299","headRefName":"feat/x"}]' > "$FIX/open.json"; decide "V3b HOLD (open PR references it by same-repo issue URL)" "$SHA" "$EV"
echo '[{"number":1301,"title":"More label work","body":"Refs https://github.com/other/repo/issues/1299","headRefName":"feat/x"}]' > "$FIX/open.json"; decide "V3c other-repo issue URL does not hold it (still eligible)" "$SHA" "$EV"
echo '[{"number":1301,"title":"More label work","body":"Refs https://github.example/BinoidCBD/LTVera-Pandas/issues/1299","headRefName":"feat/x"}]' > "$FIX/open.json"; decide "V3d same owner/name on another host does not hold it (still eligible)" "$SHA" "$EV"
mk "Status label roadmap" "$BODY"; decide "V4 newly protected (title now says roadmap)" "$SHA" "$EV"
mk "Show the status label" "$BODY"; echo '[{"number":1301,"title":"x","body":"","headRefName":"feat/x"}]' > "$FIX/open.json"
PATH="$RAW/bin:$PATH" STALE_ISSUES_OPEN_PR_LIMIT=1 python3 -I "$S" --repo BinoidCBD/LTVera-Pandas --repo-root "$LT" --base development --only 1299 >/dev/null 2>&1; echo "V5 capped open-PR list: rc=$? -> NO CLOSE (fresh run failed)"
mk "Show the status label" "$BODY"; python3 -I -c 'import json,os; f=os.environ["FIX"]+"/issue.json"; d=json.load(open(f)); d["state"]="CLOSED"; json.dump(d,open(f,"w"))'; decide "V6 skipped (closed meanwhile)" "$SHA" "$EV"
mk "Show the status label" "$BODY" $'<!-- stale-issues sweep -->\nclosed by a previous sweep'; decide "V7 swept (marker present, reopened issue)" "" ""
mk "Monday Merge Sequence" $'- [x] PR 1300 landed\n- [x] verify'; decide "V8 merge-sequence title, all ticked, PR landed" "" ""
echo "base re-read itself (SKILL.md step 1 at the fresh base) is a model step; V11 shows the mechanical predicate that sends the row back to it."
# GH-1793: tracker-shape cases with exact bucket assertions (red against a script whose SHAPE lacks `batch`).
# `ILABELS` is the issue's label JSON for `mk` (default none). `expect` runs the real script through the fake gh.
FAILS=0
expect() { # name, expected bucket: needs rc 0, non-empty JSON and the #1299 row
  local out rc got; out=$(fresh); rc=$?
  got=$(python3 -I -c 'import json,sys; print(next(r["bucket"] for r in json.loads(sys.argv[1])["issues"] if r["number"]==1299))' "$out" 2>/dev/null) || got="<none>"
  if [ "$rc" -eq 0 ] && [ "$got" = "$2" ]; then echo "$1: bucket=$got -> ok"; else echo "$1: rc=$rc bucket=$got expected=$2 -> FAIL"; FAILS=$((FAILS+1)); fi; }
mk "Merge batch 2026-12-03 — HiQS-Labs/XYZ-forge — #1300" "$BODY"; expect "V12 merge-batch title only" UMBRELLA
ILABELS='[{"name":"merge-batch"}]' mk "Ship the status label" "$BODY"; expect "V13 merge-batch label only" UMBRELLA
mk "Monday Merge Sequence" "$BODY"; expect "V14 merge-sequence title (adjacent)" UMBRELLA
mk "Show the status label" "$BODY"; expect "V15 ordinary issue (adjacent)" T1
mk "Merge batch 2026-12-03 — HiQS-Labs/XYZ-forge — #1300" "$BODY"; echo '[{"number":1301,"title":"More label work","body":"Refs #1299","headRefName":"feat/x"}]' > "$FIX/open.json"; expect "V16 merge-batch title with an open PR still HOLD" HOLD
[ "$FAILS" -eq 0 ] || { echo "replay: $FAILS expectation(s) FAILED"; exit 1; }
