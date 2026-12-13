---
title: merge-cleanup runs under Python 3.9 and only fails after the merge
status: "Active (2-WORKING) — PR ready; awaiting merge (plan QA and final QA Approved, round 1 each)"
created: 2026-12-12
updated: 2026-12-12
owner: start-task
gh_issue: 1915
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1915
doc_type: bugfix
branch: fix/XYZ-forge-gh1915-merge-cleanup-py39-postmerge-2026-12-12
complexity: 1
risk: 3
effort: 1
phases: 1
reported_from: private consumer repo (vendored .xyz)
harness_commit: ff8605c6
non_goals:
  - Rewriting the harness utils to stay Python 3.9 compatible
  - Choosing, discovering or installing an interpreter on the operator's behalf
  - A new module, helper, test suite or validate.sh entry (AGENTS.md No new tests, GH-831)
  - Changing the `--standalone` path, which skips the post-merge chain and keeps its Python >= 3.9 floor (GH-1662)
related:
  - README.md "gate toolchain requires Python >=3.10"
goal: >
  merge-cleanup refuses to start under Python < 3.10, before any fetch, GitHub call or merge, naming
  the interpreter it found and how to fix PATH. Under >= 3.10 nothing changes.
---

# GH-1915 — merge-cleanup runs under Python 3.9 and only fails after the merge

## Status

| What was just completed | What's next |
|---|---|
| Intake registered (GH-1915 roadmap row, rated 70/72/50/88), recon done, 3.9 red control observed at base `cd6d0df3d`: the unfixed script enters Phase 0 and starts the clone scan with no refusal. | Plan QA Approved by Codex in round 1 (`relay-system/2026-12-12/gh1915-plan-qa.md`, attested at `27585634e`); two optional probe-wording nits adopted below. The edit and smoke are done; final QA Approved by Codex in round 1 (`relay-system/2026-12-12/gh1915-final-qa.md`, attested at `f0e77f57b`). Next: gate, push and PR. |

## Symptom

merge-cleanup started with macOS's system `python3` (3.9) passes its dry run and pre-merge gate, merges the PR, then fails post-merge reconcile with a Python 3.10 syntax error; the run stops with the PR merged but not reconciled. Full report and reproduction: issue #1915.

## Rating (2026-12-12, existing `rated` vocabulary)

`pri 70 / sev 72 / appeal 50 / effort 88`, read back from the ledger after `roadmap pickup`. Consequence: an irreversible merge followed by a stopped batch; no data loss and a known recovery (3.11 first on PATH, `--reconcile-pr N --execute`, `--resume --execute`), hence severity below the data-loss band. Recurrence: one reported incident (a private consumer, 2026-12-12), every time while 3.9 is the starting `python3`; no earlier window exists, so the trend is unknown. Appeal is the neutral 50 (no operator preference given). Effort 88: one version check and one doc line.

## Observed problem (recon, base `cd6d0df3d`)

1. `merge_cleanup.py:main()` (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `def main` at line 4126) builds its parser and calls `parser.parse_args()` (line 4201). Nothing checks the interpreter version in default mode.
2. The post-merge step runs `[sys.executable, str(reconcile_script), ...]` (line 1921). That child imports `wave_reconcile.py` → `marathon_plan.py` → `_marathon_plan.py` → `swarm_preflight.py`, which uses `str | None` at def time (a `TypeError` before Python 3.10). The pre-merge gate and dry run never import that chain, so both pass on 3.9.
3. The only existing version check is `standalone_prerequisites` (line 2043, `row(v >= (3, 9), "Python >= 3.9", ..., True)`, GH-1662), reached only under `--standalone`. `--standalone` skips post-merge `wave_reconcile`/`releases_app`/`pdda.sh` (SKILL.md "Two modes"), so 3.9 is genuinely sufficient there and `STANDALONE.md:27` documents it.
4. `README.md:288` states the gate toolchain floor is Python >= 3.10, and `skills/2-daily/merge-cleanup/SKILL.md:45` says "Python: 3.9 or newer", which contradicts it for the default mode.
5. Red control, 2026-12-12: `/usr/bin/python3` (3.9.6) runs `merge_cleanup.py --primary <clone> --scan-only` at the base commit with no refusal: it prints Phase 0 and starts scanning clones.
6. Prior art: `prior_art_recon.py` found no merged PR or closed issue that enforces the floor; #1599 added git/gh version preflights only. No existing suite pins the 3.9 wording.

## Triangulate routing

Recon read the call path end to end (items 1-4); the mechanism needs to exist (the failure is real and reproduced); evidence floor is the 3.9 red control plus a 3.13 green run, which is bought below. Smallest thing that works: one comparison and one message.

## Preflight bet check

- Outcome: a run that cannot finish the post-merge step never starts a merge.
- Smallest bet: one `sys.version_info < (3, 10)` refusal right after `parser.parse_args()` (so `--help` and argparse errors still work), skipped under `--standalone`; one corrected Prerequisites line. Not built: interpreter auto-discovery, re-exec under another python, a `--python` flag, making the utils 3.9-compatible, a new test.
- Alternatives rejected: (a) making the chain 3.9 compatible, which is a large unrelated rewrite and the README already sets 3.10; (b) catching the reconcile failure post-merge, which still leaves an irreversible merge first; (c) re-exec under a discovered 3.10+, which guesses an interpreter for the operator.
- Rollback: revert the commit. Pure addition at startup.

## Plan (one ordered list)

1. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, in `main()` immediately after `args = parser.parse_args()`: when `sys.version_info < (3, 10)` and not `args.standalone`, `log_err(...)` and `return 2`. The message names `sys.executable` and the version found, says the post-merge reconcile needs >= 3.10 (README floor) and that the merge would otherwise land before failing, and gives the fix: put a Python >= 3.10 `python3` first on PATH (for example `PATH="$HOME/.cache/xyz-forge-test-venv/bin:$PATH"`) and re-run; `--standalone` is named as the only 3.9-capable mode. Exit 2 matches the existing preflight refusal code (`cannot resolve the primary path` returns 2). It sits before every mode dispatch (plan, check-closers, retire, scan, execute), hence before any fetch, GitHub call, clone or merge, in dry-run and `--execute` alike. Existing writer extended: `main()`'s startup validation and `log_err`; no new function.
2. `skills/2-daily/merge-cleanup/SKILL.md` Prerequisites: replace "Python: 3.9 or newer." with "Python: 3.10 or newer (the post-merge `wave_reconcile.py` chain needs it; README toolchain floor). Older Python is refused at startup, before anything is fetched or merged, except under `--standalone`, which needs only 3.9. Fix: put a 3.10+ `python3` first on PATH."
3. Verification (manual, `TESTS-RESULTS/2026-12-12+GH-1915/` with `provenance.jsonl`, no new suite):
   - Red control (base commit, or the file with the guard removed): 3.9 `--scan-only` is not refused (observed above).
   - 3.9 green-of-the-fix: `/usr/bin/python3 merge_cleanup.py --primary <path> --scan-only` → exit 2, stderr is exactly the one refusal line naming `/usr/bin/python3` and `3.9.6`, and stdout is empty (the unfixed script prints its Merge-policy/Phase 0 lines and may call GitHub before them, so empty stdout plus the exact diagnostic, with the guard sitting right after `parse_args()`, is the witness). Also the `--execute` form with a syntactically valid nonexistent PR (`--prs 999999999`; a malformed value fails in argparse before the guard): exit 2, same message.
   - 3.9 `--standalone --scan-only`: not refused by the new guard (adjacent path; its own GH-1662 prerequisites row still applies).
   - 3.13 (venv) `--scan-only`: unchanged, reaches Phase 0.
   - Existing suite on the final commit under the venv: `bash test/gh436-merge-cleanup.sh` (and the `gh534_phase_*` suites the issue names) pass unchanged; they run on >= 3.10 so the guard is inert there, which is the "unchanged" evidence.
4. Gate: classified route for the changed paths (script + SKILL.md), run once on the approved commit in a disposable clone; push via the installed hook.

## Verification plan

- Focused: the manual probes in step 3, then `bash test/gh436-merge-cleanup.sh`.
- Final: classified gate on the approved commit, in a disposable push clone.
- Independent review: Codex relay plan QA before the edit; final QA after. A `SKILL.md` edit needs the attested review.

## Reversibility and blast radius

Easy. One guard at startup plus one doc line. It intentionally refuses every default-mode run on 3.9, read-only ones included (they share the README floor, and the issue's own probe names `--scan-only`). A wrong guard could only refuse a run that would have failed after the merge anyway (default mode) or, if the exemption were wrong, refuse a legitimate standalone run; the exemption is the existing `args.standalone`. Consumers vendoring `.xyz/` get the guard on their next re-vendor.

## Acceptance (from #1915)

- [x] Under Python < 3.10 (default mode), `merge_cleanup.py` refuses before Phase 4/5 and before any remote write, in dry-run and `--execute` alike, naming the interpreter and how to fix PATH.
- [x] Under Python >= 3.10, behavior is unchanged (dry run, landing, reconcile).
- [x] The refusal is covered by a recorded manual check (no new test suite, GH-831).

## Lessons Learned

NO_ENTRY candidate: a one-line guard; the lesson (a documented floor with no enforcement) is already in the issue.

## Merge evidence

- PR #1916 merged 2026-12-13 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
