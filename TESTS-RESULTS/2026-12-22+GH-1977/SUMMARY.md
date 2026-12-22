# GH-1977 manual witness: reviewed-tree modules imported on the host (2026-12-22)

Blocker on PR #1983 at 6f9485a29: the recipe's three `python3 -c` calls searched the working directory
for imports, so a module in the reviewed checkout ran on the host before any container existed.

Fix: all three use `python3 -I -c`; the script also runs from outside the reviewed tree.

Witness (no Docker daemon; a stand-in `docker` records calls). `host-import-probe.py.txt` extracts the
recipe and selector from a given `SKILL.md`, runs them **from** a reviewed tree holding one colliding
module, and reports whether the host imported it. Run: `python3 -I host-import-probe.py.txt <SKILL.md>`.
Output: `host-import-before-after.txt`. Before: `subprocess.py`, `json.py`, `calendar.py` were imported.
After: none; every case runs like the clean one. No live Docker run in this delta.
