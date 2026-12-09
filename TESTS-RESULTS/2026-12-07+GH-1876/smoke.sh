#!/usr/bin/env bash
# GH-1876 manual smoke (GH-831: a recorded manual check, not a registered suite).
# Usage: smoke.sh <old-ref> <new-ref>   (run from a full XYZ-forge clone that has both refs)
# Builds throwaway main-trunk repos under a mktemp dir, removed by the EXIT trap.
set -uo pipefail
SRC="$(git rev-parse --show-toplevel)"; OLD="$1"; NEW="$2"
WORK="$(mktemp -d "${TMPDIR:-/tmp}/gh1876-smoke.XXXXXX")" || { echo "smoke: mktemp failed" >&2; exit 1; }
[ -n "$WORK" ] && [ -d "$WORK" ] || { echo "smoke: no temp dir" >&2; exit 1; }
WORK="$(cd "$WORK" && pwd -P)" || exit 1
case "$WORK" in "$(pwd -P)"|"$SRC"|"$SRC"/*|/) echo "smoke: unsafe temp dir $WORK" >&2; exit 1 ;; esac
cleanup() { case "$WORK" in */gh1876-smoke.??????) rm -rf -- "$WORK" ;; esac; }
trap cleanup EXIT
for v in old new; do
  ref=$OLD; [ $v = new ] && ref=$NEW
  mkdir -p "$WORK/$v"
  git -C "$SRC" show "$ref:utils/py/wave_reconcile.py" > "$WORK/$v/wave_reconcile.py"
  git -C "$SRC" show "$ref:skills/2-daily/merge-cleanup/scripts/merge_cleanup.py" > "$WORK/$v/merge_cleanup.py"
done
for f in harness_paths.py; do cp "$SRC/utils/py/$f" "$WORK/old/"; cp "$SRC/utils/py/$f" "$WORK/new/"; done

mkrepo() {  # mkrepo <dir> <branch>: vendored layout with tool stubs (gh358 pattern)
  local R="$1"; mkdir -p "$R"; git -C "$R" init -q -b "$2"
  git -C "$R" config user.name smoke; git -C "$R" config user.email smoke@example.invalid
  printf '/.xyz/\n/.tick/\n' > "$R/.gitignore"
  mkdir -p "$R/PROJECT/2-WORKING" "$R/PROJECT/3-COMPLETED" "$R/PROJECT/4-MISC" "$R/utils/pdda" \
    "$R/.xyz/utils/py" "$R/.xyz/utils/timeline"
  printf '#!/usr/bin/env python3\n' > "$R/.xyz/utils/py/releases_app.py"
  printf '#!/usr/bin/env python3\n' > "$R/.xyz/utils/timeline/export_timeline.py"
  printf '#!/usr/bin/env bash\nexit 0\n' > "$R/.xyz/utils/marathon-plan.sh"
  printf '#!/usr/bin/env bash\nexit 0\n' > "$R/utils/pdda/pdda.sh"
  chmod +x "$R"/.xyz/utils/py/releases_app.py "$R"/.xyz/utils/timeline/export_timeline.py \
    "$R"/.xyz/utils/marathon-plan.sh "$R"/utils/pdda/pdda.sh
  printf '# Roadmap\n\n### In progress\n\n### Completed\n' > "$R/ROADMAP.md"
  printf '# Changelog\n\n' > "$R/CHANGELOG.md"
}
wr() { cp "$WORK/$1/wave_reconcile.py" "$WORK/$1/harness_paths.py" "$2/.xyz/utils/py/"; }  # writer inside .xyz (gh358)
commit() { git -C "$1" add -A && git -C "$1" commit -qm fixture; }
manifest() {  # manifest <file> <base>
  cat > "$1" <<EOF
{"prs": [{"number": 4876, "title": "fix: main trunk", "state": "MERGED",
  "mergedAt": "2026-12-06T12:00:00Z", "baseRefName": "$2", "headRefName": "fix/x",
  "mergeCommit": {"oid": "1111111111111111111111111111111111111111"},
  "body": "Fixes the trunk.", "url": "https://example.invalid/pr/4876"}], "issues": []}
EOF
}
run() { echo "\$ ${*//$WORK/<work>}"; out="$("$@" 2>&1)"; rc=$?; printf '%s\n' "${out//$WORK/<work>}" | tail -4 | sed 's/^/    /'; echo "    exit $rc"; return 0; }

echo "== A. caller: run_post_merge_reconcile(integration_branch='main') forwards --base =="
for v in old new; do
  R="$WORK/caller-$v"; mkrepo "$R" main
  cat > "$R/.xyz/utils/py/wave_reconcile.py" <<'EOF'
import sys
open(sys.argv[sys.argv.index("--root") + 1] + "/argv.txt", "w").write(" ".join(sys.argv[1:]))
EOF
  commit "$R"
  ( cd "$WORK/$v" && SCRIPTS="$SRC/skills/2-daily/merge-cleanup/scripts" python3 - "$R" <<'PY'
import os, sys
from pathlib import Path
from unittest import mock
sys.path[:0] = [".", os.environ["SCRIPTS"]]  # this ref's merge_cleanup first; unchanged siblings from SRC
import merge_cleanup as mc
repo = Path(sys.argv[1])
with mock.patch.object(mc, "run_jog_post_merge_land", return_value=True), mock.patch.object(mc, "log"):
    mc.run_post_merge_reconcile(7, repo, integration_branch="main", dry_run=False, merged_head="0" * 40)
PY
  ) > "$WORK/caller-$v.log" 2>&1 || tail -3 "$WORK/caller-$v.log"
  echo "  $v argv: $(cat "$R/argv.txt" 2>/dev/null | sed "s#$R#<repo>#")"
done

echo "== B. writer changelog: main PR under CHANGELOG_WRITES=landing =="
for v in old new; do
  R="$WORK/chg-$v"; mkrepo "$R" main; manifest "$R/m.json" main; wr $v "$R"; commit "$R"
  echo "  [$v]"; CHANGELOG_WRITES=landing CHANGELOG_CUTOVER=2026-12-06T00:00:00Z \
    run python3 "$R/.xyz/utils/py/wave_reconcile.py" --root "$R" --pr 4876 --base main --dry-run --offline "$R/m.json" --skip-pull
  printf '%s\n' "$out" | grep -E "Changelog|would prepend" | sed 's/^/    > /'
done

echo "== C. writer synthetic preview: gh pr view fails, issue view answers OPEN =="
STUB="$WORK/ghstub"; mkdir -p "$STUB"
cat > "$STUB/gh" <<'EOF'
#!/usr/bin/env bash
if [ "$1 $2" = "pr view" ]; then echo "stub: no network" >&2; exit 1; fi
if [ "$1 $2" = "issue view" ]; then echo '{"state":"OPEN"}'; exit 0; fi
echo "stub: unsupported $*" >&2; exit 1
EOF
chmod +x "$STUB/gh"
for v in old new; do
  R="$WORK/syn-$v"; mkrepo "$R" main; wr $v "$R"; commit "$R"
  echo "  [$v]"; PATH="$STUB:$PATH" run python3 "$R/.xyz/utils/py/wave_reconcile.py" --root "$R" --pr 7 --base main --dry-run --skip-pull
  printf '%s\n' "$out" | grep -E "synthetic preview|target base" | sed 's/^/    > /'
done
echo "  [new, offline PR base development under --base main must still refuse]"
R="$WORK/wrongbase"; mkrepo "$R" main; manifest "$R/m.json" development; wr new "$R"; commit "$R"
run python3 "$R/.xyz/utils/py/wave_reconcile.py" --root "$R" --pr 4876 --base main --dry-run --offline "$R/m.json" --skip-pull

echo "== D. adjacent: defaults unchanged =="
R="$WORK/nobase"; mkrepo "$R" main; manifest "$R/m.json" main; wr new "$R"; commit "$R"
echo "  [new, main checkout, --base omitted]"
run python3 "$R/.xyz/utils/py/wave_reconcile.py" --root "$R" --pr 4876 --dry-run --offline "$R/m.json" --skip-pull
R="$WORK/dev"; mkrepo "$R" development; manifest "$R/m.json" development; wr new "$R"; commit "$R"
echo "  [new, development checkout, --base omitted]"
run python3 "$R/.xyz/utils/py/wave_reconcile.py" --root "$R" --pr 4876 --dry-run --offline "$R/m.json" --skip-pull

echo "== E. mixed catch-up keeps the development-only changelog selector =="
for v in old new; do
  R="$WORK/catchup-$v"; mkrepo "$R" main; manifest "$R/m.json" main; wr $v "$R"; commit "$R"
  echo "  [$v]"; CHANGELOG_WRITES=landing CHANGELOG_CUTOVER=2026-12-06T00:00:00Z \
    run python3 "$R/.xyz/utils/py/wave_reconcile.py" --root "$R" --catch-up --pr 4876 --base main --dry-run --offline "$R/m.json" --skip-pull
  printf '%s\n' "$out" | grep -E "Changelog|would prepend" | sed 's/^/    > /'
done

echo "== E2. mixed catch-up synthetic preview keeps the development base =="
for v in old new; do
  R="$WORK/catchsyn-$v"; mkrepo "$R" main; wr $v "$R"; commit "$R"
  echo "  [$v]"; PATH="$STUB:$PATH" run python3 "$R/.xyz/utils/py/wave_reconcile.py" --root "$R" --catch-up --pr 7 --base main --dry-run --skip-pull
  printf '%s\n' "$out" | grep -E "target base" | sed 's/^/    > /'
done
