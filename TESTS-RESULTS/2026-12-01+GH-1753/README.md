# GH-1753 verification (no new suites, GH-831)

Regression tests added to the existing `test/gh436-merge-cleanup.py` (class `TestVendoredHostHookPolicy`), one per surface:
merge-cleanup default-mode pre-flight, merge-cleanup post-merge push, run_record checkpoint push. Each probe runs the
scripts in a subprocess twice: from a real `<host>/.xyz/` copy (vendored, must pass) and from the Forge checkout (must
keep the GH-1576 refusal; the post-merge case also asserts origin did not move).

- `red-control-unfixed-3ec377779.txt`: the new tests against the unfixed scripts -> 3 FAIL (the vendored host is refused).
- After the fix: 3 passed; the registered `bash test/gh436-merge-cleanup.sh` -> 244 tests OK (`gh436-merge-cleanup-39a2ba702.txt`).
- run_record.py has no registered suite of its own; its regression lives in gh436 next to the other GH-1576 guards.
- Independent review round 1 (Codex) found that `XYZ_VENDORED` / `XYZ_HARNESS` could widen the exemption. Fixed in
  4828bdfcd; `red-control-env-override-39a2ba702.txt` shows the hardened tests fail 3/3 on the first commit; at 4828bdfcd
  they pass and gh436 is 244 OK (`gh436-merge-cleanup-4828bdfcd.txt`). Round 2: Approved
  (`relay-system/2026-12-01/gh1753-final-qa.codex.md`).
