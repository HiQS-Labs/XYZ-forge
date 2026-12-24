# GH-1977 manual witness: reviewed-tree modules imported on the host (2026-12-22)

Blocker on PR #1983 at 6f9485a29: the recipe's three `python3 -c` calls searched the working directory
for imports, so a module in the reviewed checkout ran on the host before any container existed.

Fix: all three use `python3 -I -S -c`; the script also runs from outside the reviewed tree, and
`python3`/`docker` must resolve outside it. `-S` came from the first Codex verification: with `-I`
alone, a trusted venv's path-only `.pth` pointing at the checkout still ran a reviewed
`sitecustomize.py` (the last probe case).

Witness (no Docker daemon; a stand-in `docker` records calls). `host-import-probe.py.txt` extracts the
recipe and selector from a given `SKILL.md`, runs them **from** a reviewed tree holding one colliding
module, and reports whether the host imported it. Run: `/usr/bin/python3 -I host-import-probe.py.txt <SKILL.md>`. Use a base interpreter without its own
`sitecustomize` (Homebrew's ships one, which hides the `.pth` case).
Output: `host-import-before-after.txt`. Before: `subprocess.py`, `json.py`, `calendar.py` and, through the `.pth`, `sitecustomize.py` were imported.
After: none; every case runs like the clean one. No live Docker run in this delta.
