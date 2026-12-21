#!/usr/bin/env bash
# GH-1966 manual check: drive the REAL pre-push hook through real `git push`es to a throwaway bare remote.
# Usage: bash hook-probe.sh <source clone> <candidate sha> <old-hook sha>
#   candidate: the commit carrying the new githooks/pre-push; old-hook: a commit whose hook predates GH-1966.
# Everything happens under one mktemp directory that the EXIT trap removes. The source clone is only read (cloned).
# The probe repo keeps the canonical origin URL (gate admission reads it) and pushes to a second remote, `probe`,
# on `development`, an administrative branch the hook admits as non-task work, so no stub is needed.
set -u
SRC="$1"; CAND="$2"; OLD="$3"
W="$(mktemp -d "${TMPDIR:-/tmp}/gh1966-probe.XXXXXX")" || exit 2
W="$(cd "$W" && pwd -P)" || exit 2
case "$W" in */gh1966-probe.*) ;; *) echo "refusing: unexpected scratch path" >&2; exit 2 ;; esac
trap 'rm -rf -- "$W"' EXIT

git clone -q --no-local "$SRC" "$W/work" || exit 2
cd "$W/work" || exit 2
git checkout -q --detach "$CAND" || exit 2
git remote set-url origin https://github.com/HiQS-Labs/XYZ-forge.git
git config user.email probe@example.invalid; git config user.name probe
git init -q --bare "$W/remote.git"
git -C "$W/remote.git" fetch -q "$W/work" "$CAND:refs/heads/development" || exit 2
git remote add probe "$W/remote.git"
git fetch -q probe
git switch -q -c development
bash githooks/install.sh >/dev/null || exit 2

D="TESTS-RESULTS/2026-12-19+GH-1966-probe"
mkdir -p "$D"
printf '# probe\n' > "$D/README.md"
printf '{"probe": true}\n' > "$D/provenance.jsonl"

push() {  # <label> -> prints hook output, exit status and the remote tip
  local label="$1" out rc
  out="$(git push probe development 2>&1)"; rc=$?
  printf '\n===== %s =====\n%s\n----- push exit: %s; remote development: %s; local: %s\n' \
    "$label" "$out" "$rc" "$(git -C "$W/remote.git" rev-parse --short development)" "$(git rev-parse --short HEAD)"
}

# A. shebang-less script, new hook -> refused
printf 'set -eu\necho probe\n' > "$D/probe.sh"
git add "$D"; git commit -qm "probe A: shebang-less script"
A="$(git rev-parse HEAD)"
push "A: shebang-less .sh, new hook (expect REFUSED, remote stays at candidate)"

# E. red control: the same commit through the OLD hook -> accepted (the old hook does not lint)
git show "$OLD:githooks/pre-push" > githooks/pre-push
push "E: same commit, old hook from $OLD (expect accepted)"
git checkout -q -- githooks/pre-push

# B. add the shebang -> the new hook lints the modified file clean and the push goes through
printf '#!/usr/bin/env bash\nset -eu\necho probe\n' > "$D/probe.sh"
git add "$D"; git commit -qm "probe B: add the shebang"
push "B: shebang added, new hook (expect shellcheck clean, accepted)"

# C. no .sh change -> no shellcheck output, same route as before
printf '# probe\nmore text\n' > "$D/README.md"
git add "$D"; git commit -qm "probe C: docs-only change"
push "C: no .sh change, new hook (expect no shellcheck lines, accepted)"

# D. no shellcheck on PATH -> loud warning, push continues
printf 'set -eu\necho probe-d\n' > "$D/probe-d.sh"
git add "$D"; git commit -qm "probe D: shebang-less script, no shellcheck binary"
NB="$W/nobin"; mkdir -p "$NB"; NEWPATH=""
IFS=: read -r -a _dirs <<<"$PATH"
for d in "${_dirs[@]}"; do
  if [ -n "$d" ] && [ -x "$d/shellcheck" ]; then
    for f in "$d"/*; do [ "$(basename "$f")" = shellcheck ] || ln -sf "$f" "$NB/" 2>/dev/null; done
    d="$NB"
  fi
  NEWPATH="${NEWPATH:+$NEWPATH:}$d"
done
out="$(PATH="$NEWPATH" bash -c 'command -v shellcheck || echo "shellcheck: not on PATH"')"
printf '\n(D precondition) %s\n' "$out"
PATH="$NEWPATH" push "D: shebang-less .sh, shellcheck absent (expect WARNING, accepted)"
echo "probe A commit: $A"
