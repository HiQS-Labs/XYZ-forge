#!/usr/bin/env bash
set -eu
REPO="$PWD"; HERE="$REPO/test"; HOOK="$REPO/githooks/pre-push"; ROUTER="$REPO/utils/ci-route.sh"
SEED="$1"
mkdir -p temp
WORK=$(mktemp -d "$REPO/temp/race.XXXXXX"); export TMPDIR="$WORK"
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 GIT_ALLOW_PROTOCOL=file
ZEROS=0000000000000000000000000000000000000000
sed -n '61p;63,107p;219,234p;317,319p;350,370p' "$SEED" > "$WORK/src.sh"; source "$WORK/src.sh"
echo "guard SB_B=${SB_B:-unset}"; a=$(bare_dev_tip "$SB_B"); echo "a=$a"; b=$(git -C "$R_SB" rev-parse refs/remotes/origin/development); echo "b=$b"; test -n "$a" && test -n "$b" && test "$a" != "$b" || exit 2
require_fixture "$R_SB" race
export REAL=$(command -v git) X="$SB_HEAD" HIT="$WORK/hit"
cd "$R_SB"
echo docs >> README.md
git add README.md
git commit -qm docs
mkdir "$WORK/bin"
cat >"$WORK/bin/git" <<'SH'
#!/bin/bash
if [[ "$1 $2" == "merge-base --all" ]]; then
  "$REAL" update-ref refs/remotes/origin/development "$X" || exit 2
  echo moved >"$HIT"
fi
exec "$REAL" "$@"
SH
chmod +x "$WORK/bin/git"
drive_as "$R_SB" origin "refs/heads/feature $(git rev-parse HEAD) refs/heads/feature $ZEROS" PATH="$WORK/bin:$PATH"
test -s "$HIT"
echo "marker: $(cat "$HIT")"
