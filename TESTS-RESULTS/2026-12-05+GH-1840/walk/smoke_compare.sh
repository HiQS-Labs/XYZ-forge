#!/usr/bin/env bash
# GH-1840 Step 9 smoke-cell comparison walk (steps 1, 3-7). Usage: smoke_compare.sh <task clone> <cell> <PR> <map.json path at H>
set -uo pipefail
T="$1"; C="$2"; N="$3"; MAP="$4"
G() { GIT_OPTIONAL_LOCKS=0 git -c core.fsmonitor=false -C "$C" "$@"; }
die() { echo "BINDING: $*"; exit 3; }
ORIGIN=$(git -C "$T" remote get-url origin)
# 1. live head
PRJ=$(cd "$T" && gh pr view "$N" --json state,isDraft,isCrossRepository,headRefName,headRefOid) || die "gh pr view failed"
read -r ST DR XR BR H < <(python3 -c 'import json,sys;d=json.loads(sys.argv[1]);print(d["state"],d["isDraft"],d["isCrossRepository"],d["headRefName"],d["headRefOid"])' "$PRJ")
[ "$ST" = OPEN ] && [ "$DR" = False ] && [ "$XR" = False ] || die "PR not open/non-draft/same-origin"
LS=$(git ls-remote "$ORIGIN" "refs/heads/$BR" | cut -f1); [ "$LS" = "$H" ] || die "ls-remote $LS != gh $H"
git -C "$T" fetch -q "$ORIGIN" "$H" && git -C "$T" cat-file -e "$H^{commit}" || die "fetch H"
echo "H $H"
# 4. hidden state
[ -d "$C/.git" ] || die ".git not a directory"
[ "$(G worktree list --porcelain | grep -c '^worktree ')" = 1 ] || die "extra worktree"
[ -z "$(G stash list)" ] || die "stash present"
# 5. ref inventory
HEADREF=$(G symbolic-ref -q HEAD) || die "detached HEAD"
TAGS=$(git -C "$T" ls-remote --refs --tags "$ORIGIN")
echo "REFS"
while read -r name oid typ; do
  rel=no
  if [ "$name" = "$HEADREF" ]; then rel="checked-out branch"
  elif [[ "$name" == refs/remotes/origin/* ]]; then
    x=${name#refs/remotes/origin/}
    if [ "$x" = HEAD ]; then x=$(G symbolic-ref -q refs/remotes/origin/HEAD | sed 's#refs/remotes/origin/##'); fi
    R=$(git -C "$T" ls-remote --refs "$ORIGIN" "refs/heads/$x" | cut -f1)
    if [ -n "$R" ] && git -C "$T" fetch -q "$ORIGIN" "$R" && git -C "$T" cat-file -e "$oid^{commit}" 2>/dev/null \
       && git -C "$T" merge-base --is-ancestor "$oid" "$R"; then rel="origin recovers ($x)"; fi
  elif [[ "$name" == refs/tags/* ]]; then
    grep -q "^$oid	$name\$" <<<"$TAGS" && rel="origin-advertised tag"
  fi
  echo "  $name $oid $typ :: $rel"
  [ "$rel" = no ] && die "unrelated ref $name $oid"
done < <(G for-each-ref --format='%(refname) %(objectname) %(objecttype)' refs/)
# 6. comparison
BASE=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["base"])' <(git -C "$T" show "$H:$MAP"))
[ -z "$(G rev-list --merges HEAD --not "$BASE")" ] || die "local merge commit"
echo "STATUS (v2)"; G status --porcelain=v2 --untracked-files=all --ignored | sed 's/^/  /'
echo "COMMITS"; G log --format='  %H %s' HEAD --not "$BASE"
echo "ITEMS"
python3 - "$T" "$C" "$H" "$MAP" <<'PY'
import json, subprocess, sys, os
T, C, H, MAP = sys.argv[1:]
env = dict(os.environ, GIT_OPTIONAL_LOCKS="0")
def g(repo, *a, check=True):
    p = subprocess.run(["git", "-c", "core.fsmonitor=false", "-C", repo, *a], capture_output=True, env=env)
    if check and p.returncode: print("BINDING: git", a, p.stderr.decode()); sys.exit(3)
    return p
m = json.loads(g(T, "show", f"{H}:{MAP}").stdout)
subs = [(s["value"].encode(), s["placeholder"].encode()) for s in m.get("placeholders", [])]
def sub(b):
    for v, ph in subs: b = b.replace(v, ph)
    return b
mapped = set()
for e in m["map"]:
    kind, ref = e["item"].split(":", 1); mapped.add(e["item"])
    if g(T, "cat-file", "-e", f"{H}:{e['receipt']}", check=False).returncode:
        print(f"  {e['item']} [{e['type']}] -> missing at H"); continue
    rec = g(T, "show", f"{H}:{e['receipt']}").stdout
    if e["type"] == "snapshot":
        work = open(os.path.join(C, ref), "rb").read()
        lab = "identical" if sub(work) == rec else "differs"
        blob = g(C, "hash-object", "--no-filters", "--", ref).stdout.decode().strip()
        st = g(C, "status", "--porcelain=v2", "--", ref).stdout.decode().split()
        modes = st[3:6] if st and st[0] == "1" else []
        if modes and len(set(modes)) > 1: lab += " + differs (mode)"
        idx = g(C, "ls-files", "-s", "--", ref).stdout.decode().strip()
        print(f"  {e['item']} [snapshot] -> {lab}; working blob {blob} mode {modes[-1] if modes else '?'}; index {idx}")
        if st and st[0] == "1" and st[1][0] != ".":
            staged = g(C, "show", f":{ref}").stdout
            if staged != work:
                print(f"  {e['item']} [staged blob] -> {'identical' if sub(staged) == rec else 'differs'} (reported separately)")
    else:
        pt = g(C, "show", "--format=", "--binary", "--no-textconv", "--no-ext-diff", ref).stdout
        lab = "identical" if sub(pt) == rec else "differs"
        print(f"  {e['item']} [patch] -> {lab}; commit {ref}")
base = m["base"]
for sha in g(C, "rev-list", "HEAD", "--not", base).stdout.decode().split():
    if f"commit:{sha}" not in mapped: print(f"  commit:{sha} -> not in receipt")
for line in g(C, "status", "--porcelain=v1", "--untracked-files=all", "--ignored").stdout.decode().splitlines():
    p = line[3:]
    if f"working:{p}" not in mapped:
        blob = g(C, "hash-object", "--no-filters", "--", p, check=False).stdout.decode().strip()
        print(f"  working:{p} ({line[:2]}) -> not in receipt; blob {blob or 'n/a'}")
PY
