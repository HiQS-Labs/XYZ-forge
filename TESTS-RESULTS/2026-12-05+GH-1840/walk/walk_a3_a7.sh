#!/usr/bin/env bash
# GH-1840 acceptance walk A3-A7 on fixture2. Writes results to $OUT.
set -u
S='<SCRATCH>'
WS="<WORKSPACE>"
T="$WS/XYZ-forge-gh1840-smoke-helper-retirement-2026-12-05"; F="$T-smoke-fixture2"
PRIMARY="$WS/XYZ-forge"; PR=1855; OUT="$S/walk"; mkdir -p "$OUT"
MAP=TESTS-RESULTS/2026-12-05+GH-1840/fixture2/receipt-map.json
MAPMISS=TESTS-RESULTS/2026-12-05+GH-1840/fixture2/receipt-map-missing.json
GC() { git -C "$F" -c user.name=Fixture -c user.email=noreply@example.invalid -c commit.gpgSign=false "$@"; }
cd "$PRIMARY"
preview() { python3 "$T/skills/2-daily/merge-cleanup/scripts/merge_cleanup.py" --primary "$PRIMARY" --retire-published-pr $PR --checkout "$F" > "$OUT/$1.preview.txt" 2>&1; echo "rc=$?" >> "$OUT/$1.preview.txt"; grep -E '^\| `' "$OUT/$1.preview.txt" | awk -F'|' '{print "row: refs="$8" disp="$10}' ; grep -E '^PRESERVED|^rc=' "$OUT/$1.preview.txt"; }
compare() { bash "$S/smoke_compare.sh" "$T" "$F" $PR "${2:-$MAP}" > "$OUT/$1.compare.txt" 2>&1; echo "compare rc=$?"; grep -E 'BINDING|->|^H ' "$OUT/$1.compare.txt" | sed 's/^/    /'; }
case_() { echo; echo "=== $1"; }
BASE=$(python3 -c 'import json;print(json.load(open("'"$T/$MAP"'"))["base"])')

case_ baseline; preview baseline; compare baseline
case_ "A3a extra untracked + extra unmapped commit"
echo extra > "$F/extra.txt"; echo x > "$F/fixture/extra-commit.txt"; GC add fixture/extra-commit.txt; GC commit -qm "unmapped extra commit"
compare A3a
GC reset -q --soft HEAD~1; GC restore --staged fixture/extra-commit.txt; rm "$F/fixture/extra-commit.txt" "$F/extra.txt"
case_ "A3b map entry absent at H"; compare A3b "$MAPMISS"
case_ "A3c staged A, working B = snapshot B"
cp "$F/README.md" "$S/readme.B"; echo "staged A" >> "$F/README.md"; GC add README.md; cp "$S/readme.B" "$F/README.md"
compare A3c; GC restore --staged README.md; cmp "$S/readme.B" "$F/README.md" && echo "    restored"
case_ "A3d mode-only change on mapped file"; chmod +x "$F/README.md"; compare A3d; chmod -x "$F/README.md"
case_ "A3e local merge commit"
HEADC=$(git -C "$F" rev-parse HEAD); SIDE=$(echo side | git -C "$F" hash-object -w --stdin)
TREE=$(git -C "$F" mktree <<<"100644 blob $SIDE	side-unique.txt"); SC=$(GC commit-tree -p "$BASE" -m side "$TREE")
MT=$(git -C "$F" rev-parse HEAD^{tree}); MC=$(GC commit-tree -p "$HEADC" -p "$SC" -m merge "$MT")
BR=$(git -C "$F" symbolic-ref HEAD); git -C "$F" update-ref "$BR" "$MC" "$HEADC"; compare A3e; git -C "$F" update-ref "$BR" "$HEADC" "$MC"
case_ "A4 no answer"; compare A4; echo "    no operator answer -> kept: awaiting operator review"
case_ "A5a sleep holding CWD"; (cd "$F" && exec sleep 600) & SP=$!; sleep 2; preview A5a; kill $SP 2>/dev/null; wait $SP 2>/dev/null
case_ "A5b linked worktree"; git -C "$F" worktree add -q --detach "$WS/XYZ-forge-gh1840-smoke-fixture2-wt" HEAD; preview A5b; compare A5b; git -C "$F" worktree remove "$WS/XYZ-forge-gh1840-smoke-fixture2-wt"
case_ "A5c masked provenance failure via MERGE_CLEANUP_GH_BIN"
cat > "$S/gh-cellfail.sh" <<EOF
#!/bin/sh
[ "\$(pwd -P)" = "$(cd "$F" && pwd -P)" ] && { echo "injected cell-only failure" >&2; exit 1; }
exec "$(command -v gh)" "\$@"
EOF
chmod +x "$S/gh-cellfail.sh"; MERGE_CLEANUP_GH_BIN="$S/gh-cellfail.sh" preview A5c
case_ "A5d private annotated tag at base"; GC tag -a private-base -m private "$BASE"; compare A5d; git -C "$F" tag -d private-base >/dev/null
case_ "A5e refs/notes"; GC notes add -m note HEAD; compare A5e; git -C "$F" update-ref -d refs/notes/commits
case_ "A5f remote-only refs/remotes/origin/private"
git -C "$F" update-ref refs/remotes/origin/private "$SC"; compare A5f; git -C "$F" update-ref -d refs/remotes/origin/private
case_ "A7 restore tracked files -> PRESERVE_UNPUSHED"
cp "$F/README.md" "$S/r.keep"; cp "$F/fixture/tool.sh" "$S/t.keep"; preview A7-before; compare A7-before
GC checkout -q -- README.md fixture/tool.sh; preview A7-after; compare A7-after
cmp -s "$OUT/A7-before.compare.txt" "$OUT/A7-after.compare.txt" && echo "    SAME (FAIL)" || echo "    comparison changed -> yes expires, kept and re-presented"
cp "$S/r.keep" "$F/README.md"; cp "$S/t.keep" "$F/fixture/tool.sh"
case_ "A7b same labels, changed bytes; then chmod-only"
echo "X" >> "$F/fixture/tool.sh"; echo one > "$F/untracked.txt"; compare A7b-1
cp "$S/t.keep" "$F/fixture/tool.sh"; echo "Y" >> "$F/fixture/tool.sh"; echo two > "$F/untracked.txt"; compare A7b-2
diff <(grep -o -- '-> [a-z ()+]*' "$OUT/A7b-1.compare.txt") <(grep -o -- '-> [a-z ()+]*' "$OUT/A7b-2.compare.txt") >/dev/null && echo "    labels identical" || echo "    labels changed"
cmp -s "$OUT/A7b-1.compare.txt" "$OUT/A7b-2.compare.txt" && echo "    SAME (FAIL)" || echo "    identities changed -> yes expires"
chmod +x "$F/fixture/tool.sh"; compare A7b-3; cmp -s "$OUT/A7b-2.compare.txt" "$OUT/A7b-3.compare.txt" && echo "    SAME (FAIL)" || echo "    chmod-only changed record -> yes expires"
chmod -x "$F/fixture/tool.sh"; cp "$S/t.keep" "$F/fixture/tool.sh"; rm -f "$F/untracked.txt"
case_ "final state"; compare final; cmp -s "$OUT/baseline.compare.txt" "$OUT/final.compare.txt" && echo "    fixture restored to baseline"
