# GH-1726 manual evidence (closes #1726 and #1578; GH-831: no new test, no suite registry change)

Code under test: `skills/2-daily/merge-cleanup/scripts/{merge_cleanup,scan_clones}.py`, `test/gh388-run-log-durability.sh`
at the revision recorded in `provenance.jsonl`. Base is `origin/development` e71aacd0d.

| File | What it is |
|---|---|
| `manual_fixture_gh1726.py` | Drives the real `prune_retained_scratch`, `_remove_own_scratch`, `_release_landed_scratch`, `prepare_landing_clone`, `main()` (`--reconcile-pr`) and, through gh436's own Phase 5 harness, the real `_land_prs_loop`. Only `pgrep` and `gh` are stubbed (fake `gh` serves a canned `pr view`). |
| `fixture-base-red.log` | Same script against the base scripts: **5/34** (the five that must not change still pass; everything the fix adds is red). The fast-path controls read "feature absent" on base because the base pruner has no merged-PR path; their negative arms are meaningful only on the candidate (each is the positive control with exactly one condition changed). |
| `fixture-candidate-green.log` | **34/34**. |
| `gh388_leak_check.sh` / `gh388-leak-base-red-candidate-green.log` | Dedicated empty outer `TMPDIR`: base leaves `rtl-wt.*`, `rtl-wt.*.seedsig`, `claude-turn-shadow.*`, `marathon-adjudicated.*` (suite still 25/25); candidate leaves nothing. A planted entry of each family makes the check fail. |
| `gh436-suite.log` | Existing `test/gh436-merge-cleanup.sh` at the final revision. |
| `smoke.md` | Step 7 smoke: main path and adjacent paths. |

Plan-QA reviewer's required controls and where they are:

- Real exit-3 deletion order: `exit3/verify-first-releases-both` (both clean clones released) and `exit3/old-order-strands-verify-RED` (candidate with the old queue order restored strands the verify clone while removing its landing sibling).
- `mirror-github.com` preserved, SSH matches HTTPS primary: `fast/mirror-github.com-preserved`, `fast/ssh-origin-matches-https-primary`, `fast/mirror-with-legacy-matcher-RED` (legacy matcher removes the mirror child), `slug/canonical_github_slug`.
- Occupied-holder replay: `fast/occupied-holder-replay` (a process whose cwd is the holder: holder and child survive; the same fixture without the process removes the child).
- Witness preserved (final QA r1): `fast/verify-witness-preserved-then-ordinary-prune` (recovery pass keeps landing + verify; once the floor expires the ordinary rule removes the whole holder) and `fast/guard-off-strands-verify-RED` (guard disabled strands verify).
- Wrong PR URL, head mismatch, merge commit not in `origin/<branch>`, lookup failure, other repo with the same N, not reconciled in this process, still open, wrong base: one `fast/*` control each.
- #1578 matrix: `keep/*` (unpushed repair kept inside keep=3 via the direct deleter and outside it via the pruner; sole verify clone kept; published verify HEAD plus a never-pushed branch kept; pushed repair eligible; fully published holder still pruned; git error keeps; `merge-check-*` unchanged).
- Fork-PR detached head is a real tracking ref: `clone/fork-pr-head-is-a-tracking-ref` (real `prepare_landing_clone`).
- Wiring: `wiring/landing-loop-passes-reconciled-prs` (real `_land_prs_loop`), `wiring/reconcile-pr-*` (real `main()`), dry run prunes nothing.

Known limits (non-goals in the plan): a stale remote-tracking ref counts as published; `merge-check-*` clones track the local primary and keep today's policy; clones made before this change that hold a fork-PR head stay kept until the temp dir ages them out.
