#!/usr/bin/env bash
# GH-1881 content-exact scope replay + negative controls. Run inside the disposable -verify clone.
set -u
BASE=95946ce88e9d0987826e86616aea418e3a880486
C="$1"; PY="$2"
E=TESTS-RESULTS/2026-12-08+GH-1881
X=(-- . ':(exclude)PROJECT/2-WORKING/GH-1881-RUFF-QUICK-WINS.md' ':(exclude)TESTS-RESULTS/2026-12-08+GH-1881' ':(exclude,glob)relay-system/2026-12-08/gh1881-*.md' ':(exclude)releases.db' ':(exclude)releases.sql')
G=(git -c user.email=replay@local -c user.name=replay)
echo "## Scope replay  base=$BASE candidate=$C  $($PY -m ruff --version)"
git switch -q -f --detach "$BASE" && git clean -qfdx -e .relay-scratch >/dev/null
# Planned config built independently from the base (final QA r1): only line 2 (comment) and the select line change.
sed -i.bak -e "2s/.*/# Gate set: selected correctness errors, plus F401\/F541 (GH-1881); Ruff's parser reports invalid-syntax regardless of \`select\`./" \
          -e 's/^select = \["E9", "F63", "F7", "F82"\]$/select = ["E9", "F63", "F7", "F82", "F401", "F541"]/' ruff.toml && rm -f ruff.toml.bak
echo "\$ git diff --stat (base -> planned config)"; git diff --stat -- ruff.toml
echo "\$ python3 -m ruff check --no-cache --fix ."; "$PY" -m ruff check --no-cache --fix . 2>&1 | tail -1
echo "\$ git apply $E/exceptions.patch"; git show "${C}:$E/exceptions.patch" | git apply -; echo "exit=$?"
"${G[@]}" commit -qam replay; R=$(git rev-parse HEAD)
echo "\$ git diff --exit-code <replay> <candidate> ${X[*]}"; git diff --exit-code --stat "$R" "$C" "${X[@]}"; echo "exit=$?"
echo "## Negative control (a): candidate + swarm_preflight.py:14 (the DEFAULT_ORCHESTRATOR_ONLY \"bin/\" entry; line 15 on base) -> \"other/\""
git switch -q -f --detach "$C"; sed -i.bak '14s#"bin/"#"other/"#' utils/py/swarm_preflight.py && rm -f utils/py/swarm_preflight.py.bak; git diff --stat; "${G[@]}" commit -qam ctl-a
git diff --exit-code --stat "$R" HEAD "${X[@]}"; echo "exit=$?"
echo "## Negative control (b): candidate + one-line edit to PROJECT/PDDA.md"
git switch -q -f --detach "$C"; echo "control" >> PROJECT/PDDA.md; "${G[@]}" commit -qam ctl-b
git diff --exit-code --stat "$R" HEAD "${X[@]}"; echo "exit=$?"
echo "## Negative control (c): candidate + ruff.toml target-version py310 -> py311 (Ruff stays green)"
git switch -q -f --detach "$C"; sed -i.bak 's/^target-version = "py310"/target-version = "py311"/' ruff.toml && rm -f ruff.toml.bak; "$PY" -m ruff check --no-cache --config ruff.toml . 2>&1 | tail -1; "${G[@]}" commit -qam ctl-c
git diff --exit-code --stat "$R" HEAD "${X[@]}"; echo "exit=$?"
git switch -q -f --detach "$C"
echo "## Ledger row scope: changed INSERT rows in releases.sql, base..candidate (table + first 3 values)"
git diff "$BASE" "$C" -- releases.sql | grep -E '^[+-](INSERT|-- gen)' | sed -E "s/^([+-])INSERT INTO ([a-z_]+)\([^)]*\) VALUES\('([^']*)', '([^']*)', '([^']*)'.*/\1 \2 \3 \4 \5/"
