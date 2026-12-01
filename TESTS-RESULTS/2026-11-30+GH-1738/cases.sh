#!/usr/bin/env bash
# GH-1738 manual smoke (read-only; no suite, no registry entry). Run from the task clone, unsandboxed.
# Raw responses from the private sample repo stay in $RAW (outside the repo); only a sanitised view
# (issue numbers, buckets, counts, PR/commit ids, exit codes) is printed and kept in the receipt.
set -u
S="$PWD/skills/3-weekly/stale-issues/scripts/stale_issues.py"
LT="${LT:?set LT to a checkout whose origin is the sample repo}"
R=BinoidCBD/LTVera-Pandas
RAW="${RAW:?set RAW to a scratch dir outside the repo}"
mkdir -p "$RAW"
san() { python3 -I -c '
import json,sys
d=json.load(open(sys.argv[1]))
print("  repo=%s base=%s base_sha=%s counts=%s truncated=%s skipped=%s rows=%d" % (d["repo"],d["base"],d["base_sha"][:8],d["counts"],d["truncated"],d["skipped"],len(d["issues"])))
for r in d["issues"]:
    print("  #%d %s open_pr=%s ev=%s" % (r["number"],r["bucket"],r["open_pr"],[(e["kind"],e.get("number"),(e["sha"] or "")[:8]) for e in r["evidence"][:2]]))
' "$1"; }
case_() { # name, then command...; runs it, reports rc and sanitised output
  local name=$1; shift; echo "== $name"; "$@" > "$RAW/$name.json" 2> "$RAW/$name.err"; local rc=$?
  echo "  rc=$rc stdout_bytes=$(wc -c < "$RAW/$name.json") stderr_first_line=$(head -1 "$RAW/$name.err" | sed "s#$LT#<ltvera-checkout>#; s#$PWD#<task-clone>#" | cut -c1-160)"
  return $rc; }

echo "# main path"
case_ main python3 -I "$S" --repo $R --repo-root "$LT" --base development --limit 75; [ -s "$RAW/main.json" ] && san "$RAW/main.json" | head -3
echo "# adjacent A: rerun with --only (HOLD 1334, T2 1285, closed 1299)"
case_ only python3 -I "$S" --repo $R --repo-root "$LT" --base development --only 1334,1285,1299; san "$RAW/only.json"
echo "# adjacent A2: all-closed input is a valid empty result, distinct from a failed read"
case_ allclosed python3 -I "$S" --repo $R --repo-root "$LT" --base development --only 1299,1250; san "$RAW/allclosed.json"
echo "# red: Forge checkout with the sample repo (expect rc 2, no stdout)"
case_ red_identity python3 -I "$S" --repo $R --repo-root "$PWD" --base development
echo "# red: same owner/name on another host (expect rc 2 before any log read); SCP-style github.com origin passes identity (rc 1 from the missing ref, not 2)"
mkdir -p "$RAW/hostchk" && git -C "$RAW/hostchk" init -q 2>/dev/null
git -C "$RAW/hostchk" remote remove origin 2>/dev/null; git -C "$RAW/hostchk" remote add origin https://github.example/BinoidCBD/LTVera-Pandas.git
case_ red_host python3 -I "$S" --repo $R --repo-root "$RAW/hostchk" --base development
git -C "$RAW/hostchk" remote set-url origin git@github.com:BinoidCBD/LTVera-Pandas.git
case_ ok_scp_identity python3 -I "$S" --repo $R --repo-root "$RAW/hostchk" --base development
echo "# red: wrong repo slug (expect rc!=0, no stdout)"
case_ red_slug python3 -I "$S" --repo BinoidCBD/no-such-repo-gh1738 --repo-root "$LT"
echo "# red: open-PR list capped (expect rc 3, no stdout)"
STALE_ISSUES_OPEN_PR_LIMIT=1 case_ red_cap python3 -I "$S" --repo $R --repo-root "$LT" --base development --limit 5
echo "# red: --only with a number that does not exist (expect rc!=0, not an empty success)"
case_ red_missing python3 -I "$S" --repo $R --repo-root "$LT" --base development --only 99999999
echo "# receipt: the script has no gh write verb"
python3 -I -c '
import re,sys
t=open(sys.argv[1]).read()
calls=re.findall(r"gh\((?:slug|sel), (\"[a-z]+\", \"[a-z]+\")|\[\"gh\", (\"[a-z]+\", \"[a-z]+\")",t)
print("  gh calls:", [c[0] or c[1] for c in calls])
print("  write verbs present:", bool(re.search(r"\"(close|comment|edit|create|reopen|delete|merge)\"", t)))' "$S"
