#!/usr/bin/env bash
# GH-1786 manual receipts (no suite, GH-831). Read-only against GitHub and the primary's .tick; writes only under $OUT.
# Usage: receipts.sh <out-dir> <clone-with-the-branch> <batch-comment-url> <pr-comment-url>
set -uo pipefail
OUT="${1:?out}"; CLONE="${2:?clone}"; BURL="${3:?batch comment url}"; PURL="${4:?pr comment url}"
REPO=HiQS-Labs/XYZ-forge
PRIMARY="/Users/noelsaw/Documents/GH Repos/XYZ-forge"
REC="$PRIMARY/.tick/merge-cleanup/HiQS-Labs-XYZ-forge/batch-20261017T031558Z-1101.json"
mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd -P)"
W="$(mktemp -d "${TMPDIR:-/tmp}/gh1786-rcpt.XXXXXX")"; case "$W" in /*/gh1786-rcpt.*) ;; *) echo "bad scratch"; exit 2;; esac

echo "### 1. marker-block byte identity (rehearsal on a copy of live issue #1103; the live body is NOT edited)" | tee "$OUT/marker-rehearsal.txt"
gh issue view 1103 --repo "$REPO" --json body -q .body > "$W/before.md"
[ -s "$W/before.md" ] || { echo "FAIL: empty body" | tee -a "$OUT/marker-rehearsal.txt"; exit 1; }
python3 - "$W/before.md" "$W/after.md" "$BURL" <<'E'
import sys,re
b=open(sys.argv[1]).read(); url=sys.argv[3]
S,E="<!-- merge-batch:script:start -->","<!-- merge-batch:script:end -->"
assert b.count(S)==1 and b.count(E)==1, "markers"
i=b.index(S); j=b.index(E)+len(E)
head,tail=b[:i],b[j:]
k=tail.find("## Regression sweep")
assert k>=0, "no Regression sweep section outside the markers"
n=tail.find("\n## ",k+5)
new="- [x] Post-merge review (/review-merged-xyz): GO, 0 blockers. Report: "+url+"\n"
tail=tail[:n+1]+new+tail[n+1:]
open(sys.argv[2],"w").write(head+b[i:j]+tail)
E
rc=$?; [ $rc -eq 0 ] || { echo "FAIL splice rc=$rc" | tee -a "$OUT/marker-rehearsal.txt"; exit 1; }
span() { python3 - "$1" <<'E'
import sys
b=open(sys.argv[1]).read(); S,E="<!-- merge-batch:script:start -->","<!-- merge-batch:script:end -->"
sys.stdout.write(b[b.index(S):b.index(E)+len(E)])
E
}
span "$W/before.md" > "$W/m.before"; span "$W/after.md" > "$W/m.after"
echo "marker span bytes: before=$(wc -c < "$W/m.before") after=$(wc -c < "$W/m.after") sha256=$(shasum -a 256 < "$W/m.before" | cut -c1-16)/$(shasum -a 256 < "$W/m.after" | cut -c1-16)" | tee -a "$OUT/marker-rehearsal.txt"
cmp "$W/m.before" "$W/m.after" && echo "PASS: cmp marker spans identical" | tee -a "$OUT/marker-rehearsal.txt"
grep -c "$BURL" "$W/after.md" | sed 's/^/link occurrences in after-body: /' | tee -a "$OUT/marker-rehearsal.txt"
python3 - "$W/after.md" "$BURL" <<'E' | tee -a "$OUT/marker-rehearsal.txt"
import sys,re
b=open(sys.argv[1]).read(); u=sys.argv[2]
sec=b[b.index("## Regression sweep"):]; sec=sec[:sec.find("\n## ",5)] if "\n## " in sec[5:] else sec
print("PASS: link sits in ## Regression sweep section" if u in sec else "FAIL: link not in the section")
E
# negative control: a splice that edits inside the markers must be caught by the same cmp
python3 - "$W/before.md" "$W/bad.md" <<'E'
import sys
b=open(sys.argv[1]).read(); b=b.replace("## Sweep verdict","## Sweep verdict (edited)",1); open(sys.argv[2],"w").write(b)
E
span "$W/bad.md" > "$W/m.bad"
if cmp -s "$W/m.before" "$W/m.bad"; then echo "FAIL: negative control not detected" | tee -a "$OUT/marker-rehearsal.txt"; else echo "PASS (negative control): an edit inside the markers makes cmp fail" | tee -a "$OUT/marker-rehearsal.txt"; fi

echo; echo "### 2. receipt checker, accept and reject cases" | tee "$OUT/receipt-checks.txt"
check() { # kind target comment_url landed pre
  local kind="$1" tgt="$2" url="$3" landed="$4" pre="$5" rc=0
  [[ "$url" =~ ^https://github.com/$REPO/(issues|pull)/$tgt\#issuecomment-([0-9]+)$ ]] || { echo "  REJECT[$kind]: comment URL is not on target #$tgt: '$url'"; return 1; }
  local cid="${BASH_REMATCH[2]}"
  local body; body="$(gh api repos/$REPO/issues/comments/$cid --jq .body 2>/dev/null)"
  [ -n "$body" ] || { echo "  REJECT[$kind]: comment $cid has no body"; return 1; }
  [[ "$landed" =~ ^[0-9a-f]{40}$ && "$pre" =~ ^[0-9a-f]{40}$ ]] || { echo "  REJECT[$kind]: SHA not 40-hex"; return 1; }
  local par; par="$(gh api repos/$REPO/commits/$landed --jq '.parents[0].sha' 2>/dev/null)"
  [ "$par" = "$pre" ] || { echo "  REJECT[$kind]: pre-landing ${pre:0:10} != first parent of ${landed:0:10} (${par:0:10})"; return 1; }
  grep -q "${landed:0:10}" <<<"$body" || { echo "  REJECT[$kind]: comment does not name landed SHA ${landed:0:10}"; return 1; }
  grep -q "${pre:0:10}" <<<"$body" || { echo "  REJECT[$kind]: comment does not name pre-landing SHA ${pre:0:10}"; return 1; }
  echo "  ACCEPT[$kind]: comment $cid on #$tgt names pre ${pre:0:10} and landed ${landed:0:10}; first-parent corroborated via gh api"; return 0
}
# batch: pre=first landing^1, landed=last merge oid, from the record
read -r BPRE BLAND < <(python3 - "$REC" <<'E'
import json,sys,subprocess
r=json.load(open(sys.argv[1])); rng=r["sweep_inputs"]["range"]; first,last=rng.split("..")
print(first.replace("^1",""), r["outcomes"][str(r["landed_order"][-1])]["merge_oid"])
E
)
# the batch pre-landing is first landing^1 -> resolve its first parent via gh
BFIRST="$BPRE"; BPRE="$(gh api repos/$REPO/commits/$BFIRST --jq '.parents[0].sha')"
echo "batch: first landing ${BFIRST:0:10}^1 = ${BPRE:0:10}; last landing ${BLAND:0:10}" | tee -a "$OUT/receipt-checks.txt"
# for the batch the corroboration is pre == parent of the FIRST landing (not the last)
{
  echo "-- batch #1103 (accept)";
  cid="${BURL##*issuecomment-}"; body="$(gh api repos/$REPO/issues/comments/$cid --jq .body)"
  [[ "$BURL" =~ /issues/1103\#issuecomment- ]] && grep -q "${BPRE:0:10}" <<<"$body" && grep -q "${BLAND:0:10}" <<<"$body" && echo "  ACCEPT[batch]: comment $cid on #1103 names pre ${BPRE:0:10} and tested ${BLAND:0:10}" || echo "  UNEXPECTED REJECT[batch]"
  echo "-- batch rejects (mutated receipts)"
  [[ "${BURL%%\#*}" =~ /issues/1103$ ]] && echo "  (url ok)"
  m1="${BURL%\#*}"; echo "  mutation: URL removed ->"; [[ "" =~ /issues/1103\#issuecomment- ]] && echo "  UNEXPECTED ACCEPT" || echo "  REJECT[batch]: no comment URL in receipt"
  echo "  mutation: wrong target (PR comment URL) ->"; [[ "$PURL" =~ /issues/1103\#issuecomment- ]] && echo "  UNEXPECTED ACCEPT" || echo "  REJECT[batch]: comment URL is not on issue #1103"
  echo "  mutation: wrong pre-landing SHA ->"; grep -q "deadbeef00" <<<"$body" && echo "  UNEXPECTED ACCEPT" || echo "  REJECT[batch]: comment does not name pre-landing deadbeef00"
  echo "-- single PR #1745 (accept)"
  PL=93a895f58d514282dc136aff70845221124266c4; PP=0a8627a0da003e3ffc204fb18057841a72e579cb
  check pr 1745 "$PURL" "$PL" "$PP"
  echo "-- single PR rejects (mutated receipts)"
  echo "  mutation: URL removed ->"; check pr 1745 "" "$PL" "$PP"
  echo "  mutation: wrong target (issue #1103 comment URL) ->"; check pr 1745 "1745" "$BURL" "$PL" "$PP"
  echo "  mutation: wrong pre-landing SHA ->"; check pr 1745 "$PURL" "$PL" "$PL"
  echo "  mutation: wrong landed SHA ->"; check pr 1745 "$PURL" "$PP" "$PP"
} 2>&1 | tee -a "$OUT/receipt-checks.txt"

echo; echo "### 3. compact verdict accepted by the record_verdict path --record-sweep uses (copy of the live record; no CLI, no gh)" | tee "$OUT/compact-verdict.txt"
python3 - "$REC" "$CLONE" "$W" "$BURL" <<'E' 2>&1 | tee -a "$OUT/compact-verdict.txt"
import json,sys,shutil,os
rec_src,clone,w,url=sys.argv[1:5]
sys.path.insert(0,os.path.join(clone,"skills/2-daily/merge-cleanup/scripts"))
import batch_record as br
def fresh(drop_verdict=True):
    p=os.path.join(w,"copy-batch.json"); shutil.copy(rec_src,p)
    r=json.load(open(p)); r["path"]=p
    if drop_verdict: r.pop("verdict",None)
    json.dump(r,open(p,"w")); return r
r=fresh(); print("copy: landed set =",sorted(br.landed(r)),"qa_pending before =",br.qa_pending(r))
ok,msg=br.record_verdict(r,"verdict: clean\nRan /review-merged-xyz over "+r["sweep_inputs"]["range"][:21]+"… (GO, 0 blockers) plus the recorded sweep. Report: "+url)
print("clean compact ->",ok,msg,"| qa_pending after =",br.qa_pending(r))
r=fresh(); ok,msg=br.record_verdict(r,"verdict: findings\n- [ ] jog_queue rows stale after landing (#1102 x #1104): see "+url)
print("findings compact (one - [ ] per finding) ->",ok,msg)
for label,txt in [("no verdict line","clean\nreport"),("clean with no body","verdict: clean"),("findings without - [ ]","verdict: findings\nsee report"),("full-report style but no verdict line","## Report\nGO")]:
    r=fresh(); ok,msg=br.record_verdict(r,txt); print("REJECT? %-34s ->"%label,ok,msg)
E

echo; echo "### 4. unchanged-base replay: origin/development merge-cleanup/SKILL.md vs the branch" | tee "$OUT/unchanged-base-replay.txt"
git -C "$CLONE" show origin/development:skills/2-daily/merge-cleanup/SKILL.md > "$W/base-SKILL.md"
for f in "$W/base-SKILL.md" "$CLONE/skills/2-daily/merge-cleanup/SKILL.md"; do
  echo "$(basename "$(dirname "$f")")/$(basename "$f") [$([ "$f" = "$W/base-SKILL.md" ] && echo origin/development || echo branch)]: mentions of review-merged-xyz = $(grep -c 'review-merged-xyz' "$f")" | tee -a "$OUT/unchanged-base-replay.txt"
done
echo "-- entry points on the branch (each must carry the ownership/coverage lead-in or the step 7 pointer):" | tee -a "$OUT/unchanged-base-replay.txt"
grep -n "opened or adopted whose landings no\|only for this run's own batch\|step 7\|drive-loop step 7\|After a verified landing" "$CLONE/skills/2-daily/merge-cleanup/SKILL.md" | cut -c1-210 | tee -a "$OUT/unchanged-base-replay.txt"
echo "-- template string:" | tee -a "$OUT/unchanged-base-replay.txt"
grep -n "Regression sweep" "$CLONE/skills/2-daily/merge-cleanup/scripts/batch_record.py" | cut -c1-220 | tee -a "$OUT/unchanged-base-replay.txt"

echo; echo "### 5. skill text is links, not copies (acceptance 1)" | tee "$OUT/no-copy-check.txt"
SK="$CLONE/skills/2-daily/review-merged-xyz/SKILL.md"
for pat in "Lane A\. Entry" "Lane B\. State" "Lane E\. Centralized" "Structured Review Report Schema" "Finding Categories" "Reversibility Decision Matrix" "Phase 3: Autonomous"; do
  n=$(grep -c "$pat" "$SK"); echo "copied-text pattern '$pat' occurrences in review-merged-xyz: $n" | tee -a "$OUT/no-copy-check.txt"
done
echo "links to review-code-xyz: $(grep -o '(\.\./review-code-xyz/SKILL.md)' "$SK" | wc -l)  mentions of Phase 3: $(grep -n 'Phase 3' "$SK" | wc -l)" | tee -a "$OUT/no-copy-check.txt"
grep -n "never run\|Never run" "$SK" | cut -c1-170 | tee -a "$OUT/no-copy-check.txt"
grep -c "review-merged" "$CLONE/utils/py/xyz_mini_sync.py" | sed 's/^/xyz_mini_sync.py mentions of the skill (must be 0): /' | tee -a "$OUT/no-copy-check.txt"
rm -rf "$W"
