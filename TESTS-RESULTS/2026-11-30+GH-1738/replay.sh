#!/usr/bin/env bash
# GH-1738 Tier 2 replay: the mechanical pre-close re-check (SKILL.md Tier 2 step 3) on captured-shape,
# synthetic inputs, with the issue modelled OPEN. Read-only; prints `echo gh issue close ...` and runs nothing
# against GitHub. The judgement steps (leave-open rules, base-code reads) are recorded in README.md.
set -u
D="$(cd "$(dirname "$0")" && pwd)"; S="$PWD/skills/3-weekly/stale-issues/scripts/stale_issues.py"
LT="${LT:?set LT to a checkout whose origin is the sample repo}"; : "${RAW:?}"; FIX="$RAW/fix"; mkdir -p "$FIX" "$RAW/bin"
cp "$D/fake-gh" "$RAW/bin/gh"; chmod +x "$RAW/bin/gh"; export FIX
mk() { # title body [extra-comment] -> issue.json (OPEN), merged.json (PR 1300 "Closes #1299"), open.json (none)
  python3 -I - "$@" <<'EOF'
import json,os,sys
t,b,c=sys.argv[1],sys.argv[2],(sys.argv[3] if len(sys.argv)>3 else None)
f=os.environ["FIX"]
json.dump({"number":1299,"title":t,"body":b,"state":"OPEN","labels":[],"comments":([{"body":c}] if c else [])},open(f+"/issue.json","w"))
json.dump([{"number":1300,"title":"Show the status label","body":"Closes #1299","headRefName":"feat/status-label","mergeCommit":{"oid":"7d0ecc9c0000000000000000000000000000000"}}],open(f+"/merged.json","w"))
json.dump([],open(f+"/open.json","w"))
EOF
}
BODY=$'Show a status label.\n- [x] label is shown'
decide() { # name reviewed_content_sha -> pre-close verdict from a fresh --only run
  local out rc; out=$(PATH="$RAW/bin:$PATH" python3 -I "$S" --repo BinoidCBD/LTVera-Pandas --repo-root "$LT" --base development --only 1299 2>/dev/null); rc=$?
  python3 -I - "$1" "$2" "$rc" "$out" <<'EOF'
import json,sys
name,reviewed,rc,out=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4]
if rc: print(f"{name}: rc={rc} -> NO CLOSE (fresh run failed)"); sys.exit()
d=json.loads(out); r=next((r for r in d["issues"] if r["number"]==1299),None)
if r is None: print(f"{name}: skipped={d['skipped']} -> NO CLOSE (missing or not open)")
elif r["bucket"] not in ("T1","T2"): print(f"{name}: bucket={r['bucket']} -> NO CLOSE (protected/held)")
elif reviewed and r["content_sha"]!=reviewed: print(f"{name}: content_sha changed -> NO CLOSE (back to QA)")
else: print(f"{name}: bucket={r['bucket']} evidence={r['evidence']} sha={r['content_sha']} -> echo gh issue close 1299 -R {d['repo']} --reason completed --comment '<!-- stale-issues sweep --> ...'")
EOF
}
mk "Show the status label" "$BODY"
REVIEWED=$(PATH="$RAW/bin:$PATH" python3 -I "$S" --repo BinoidCBD/LTVera-Pandas --repo-root "$LT" --base development --only 1299 2>/dev/null | python3 -I -c 'import json,sys; print(json.load(sys.stdin)["issues"][0]["content_sha"])')
echo "reviewed content_sha=$REVIEWED"
decide "V0 positive (OPEN, closing keyword, all ticked, no open PR)" "$REVIEWED"
mk "Show the status label" "$BODY"$'\nLeave this open until rollout.'; decide "V2 leave-open edit after review" "$REVIEWED"
mk "Show the status label" "$BODY" "note from a person"; decide "V2b new comment after review" "$REVIEWED"
mk "Show the status label" "$BODY"; echo '[{"number":1301,"title":"More label work","body":"Refs #1299","headRefName":"feat/x"}]' > "$FIX/open.json"; decide "V3 HOLD (an open PR now references it)" "$REVIEWED"
mk "Status label roadmap" "$BODY"; decide "V4 newly protected (title now says roadmap)" "$REVIEWED"
mk "Show the status label" "$BODY"; echo '[{"number":1301,"title":"x","body":"","headRefName":"feat/x"}]' > "$FIX/open.json"
PATH="$RAW/bin:$PATH" STALE_ISSUES_OPEN_PR_LIMIT=1 python3 -I "$S" --repo BinoidCBD/LTVera-Pandas --repo-root "$LT" --base development --only 1299 >/dev/null 2>&1; echo "V5 capped open-PR list: rc=$? -> NO CLOSE (fresh run failed)"
mk "Show the status label" "$BODY"; python3 -I -c 'import json,os; f=os.environ["FIX"]+"/issue.json"; d=json.load(open(f)); d["state"]="CLOSED"; json.dump(d,open(f,"w"))'; decide "V6 skipped (closed meanwhile)" "$REVIEWED"
mk "Show the status label" "$BODY" $'<!-- stale-issues sweep -->\nclosed by a previous sweep'; decide "V7 swept (marker present, reopened issue)" ""
mk "Monday Merge Sequence" $'- [x] PR 1300 landed\n- [x] verify'; decide "V8 merge-sequence title, all ticked, PR landed" ""
