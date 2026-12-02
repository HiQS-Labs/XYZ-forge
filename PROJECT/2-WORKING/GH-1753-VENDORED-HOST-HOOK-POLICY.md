---
gh_issue: 1753
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1753
title: "merge-cleanup and run_record.py refuse a vendored host (no githooks/install.sh)"
status: "Active (2-WORKING)"
created: 2026-12-01
updated: 2026-12-01
owner: start-task
doc_type: bugfix
effort: 1
complexity: 1
risk: 2
phases: 1
goal: "Let merge-cleanup and run_record.py follow a vendored host's hook policy the way Jog does, without weakening GH-1576 for Forge or a native overlay."
---

# GH-1753 · Vendored host hook policy for merge-cleanup and run_record

## Status

| What was just completed | What's next |
|---|---|
| Narrow `is_vendored()` exemption added to the three push guards (merge-cleanup gate probe and default-mode pre-flight, run_record checkpoint push); one regression test per surface in `test/gh436-merge-cleanup.py`; red control on the unfixed scripts recorded. | Independent review receipt, full gate via the installed hook from a disposable clone, then the ready PR. Operator decides the merge (gate surface). |

## Rating (2026-12-01, existing `rated` vocabulary)

`pri 70 / sev 60 / appeal 50 / effort 85`. Consequence: every LTVera landing and checkpoint push is refused, which blocks OL-16 in the Flywheel Day 7 run (#1750) and forces the XYZ-forge fallback. No data loss; the refusal is fail-closed.

## Observed problem

Found by the #1750 Day 7 pre-flight (S1, S2). In a vendored host such as BinoidCBD/LTVera-Pandas (overlay present, `.xyz/` gitignored, no `githooks/install.sh`):

- `default_mode_preflight` warns that every landing clone refuses (GH-1576), and `gate_unwired_reason` refuses in each landing clone.
- `--standalone` is refused by `standalone_overlay_found` because the overlay exists. That refusal is correct and is unchanged: a vendored host has a ledger, so it must use default mode.
- `commit_and_push_phase5_writes` refuses the post-merge reconcile push.
- `run_record.py checkpoint --push` refuses in `_require_gate_wired`.

Jog's `_require_gate_wired` (`utils/py/jog_run.py`) already exempts a vendored harness (`is_vendored()`); these did not.

## Fix

- One detection, cited, not re-derived: `harness_paths.is_vendored()` (`utils/py/harness_paths.py`), the check Jog uses.
- `merge_cleanup.vendored_host_hook_policy(root)` loads it through the installation's existing shared path policy (`ledger_merge.harness_paths_module`) and is consulted only when `githooks/install.sh` is absent, by `gate_unwired_reason` (all push sites: landing clones, the local-merge rung, post-merge writes) and by `default_mode_preflight`.
- `run_record._harness_is_vendored()` imports the same function from the harness the script ships in; `_require_gate_wired` consults it only when the installer is absent.
- Both call `is_vendored(<this script's lexical install root>)`, never the no-argument form, so `XYZ_VENDORED=1` or an `XYZ_HARNESS=.../.xyz` export cannot switch the exemption on for a Forge checkout (independent review finding, round 1). A symlinked `.xyz/` keeps its identity because the path is not resolved.
- Not changed: an installer that is present is always run with `--check`; a Forge checkout and any repository with the overlay installed natively are not vendored and keep the GH-1576 refusal. No new flags. The landing clones of a vendored host have no `.xyz/` (it is gitignored), so the detection is keyed on the running harness's own install path, the layout check Jog's `is_vendored()` makes.

Reversibility: Easy (three guarded early returns; revert the commit).

## Verification

- Regression tests (existing suite `test/gh436-merge-cleanup.py`, class `TestVendoredHostHookPolicy`): default-mode pre-flight, post-merge push and run_record push, each run from a real `<host>/.xyz/` copy (pass) and from the Forge checkout (GH-1576 refusal, origin unchanged).
- Red control and suite results: `TESTS-RESULTS/2026-12-01+GH-1753/`.
