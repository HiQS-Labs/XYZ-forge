# GH-1688 manual rehearsal: admission, then wake with `--checkpoint-root`, then a fresh landing clone

Code under test: `utils/py/jog_run.py` at `50c426ce2` (`origin/development` at plan time). No code was changed.
Driven by `rehearsal-gh1688.py.txt` (run as `python3 rehearsal-gh1688.py.txt <rev> <source-clone> <workdir>`), built from the
GH-1453 fixture method (`TESTS-RESULTS/2026-11-13+GH-1453/fixture-checks.py.txt`). No suite is added (GH-831).

## Correction to #1694's premise

#1694 says the existing checkpoint cases in `test/gh280-jog-marathon-adapter.sh` may already cover the procedure. They do
not. Neither `test/gh280-jog-marathon-adapter.sh` nor `test/jog-queue.sh` references `--checkpoint-root` or `JogCheckpoint`
(`rg -c checkpoint-root test` finds nothing; gh280's only "checkpoint" mention is a GH-1576 comment at line 175, and the
GH-1453 `SUMMARY.md` says "Neither suite exercises `--checkpoint-root`"). The only coverage was the GH-1453 manual fixture
checks A1-A16, which never admit rows with `jog add` and never put hold rows in the queue. This rehearsal fills that.

## Result: 3 checks, 0 failed

| Check | What it observes | Result |
|---|---|---|
| R1 main path | Run owner `jog add` 9001, 9002 (work) then 9003, 9004 (holds, last), commits the owned ledger paths and pushes. A wake writes lease+`failed` (9001), lease+`completed` (9002), and `parked` with a hold reason, no lease (9003, 9004, as `jog_run.py:3341` does). A fresh clone of origin then reads `jog_queue` | PASS: the fresh clone's four rows equal the primary's, position, status, attempts and reason; `releases check` clean; primary HEAD equals origin `development`; admission order 9001..9004 |
| R2 adjacent | Between wakes the owner admits pending sentinels 9006 and 9007, runs `jog retry 9001` (re-queued behind both: position 3), then `jog bump 9001` (position 1; sentinels 2 and 3). An uncommitted edit makes `begin()` refuse. The owner commits and pushes. Another session pushes a disjoint `jog add 9005`. Second wake writes lease+`failed` on 9007 | PASS: the dirty primary is refused by name; positions after retry and bump are 3 and 1 (a no-op or lost bump would show 3); second wake prints `reconciled wake checkpoint onto moved development` then `published primary checkpoint`; fresh clone equals primary: 9001 `[1, pending, 1]` ahead of 9006, 9007 `[failed, 1, second wake fail]`, holds untouched, 9005 present; `releases check` clean |
| R3 red control | The Run A/B shape: admission left uncommitted, or committed but not pushed | PASS (red shape shown): `checkpoint refuses pre-existing ledger changes without an active journal`, and `checkpoint refuses unpublished local commits`; a fresh clone sees zero scoped rows in both |

Verdict for #1688: **no code needed.** The existing `JogCheckpoint` already publishes the exact scoped rows, states and
attempts, holds included, once the run owner publishes the admission (and any between-wake edit) before the wake.
The guarantee is for the owner's successful push and ordinary fast-forward movement of `development`; a force-rewrite of published history is outside it (not rehearsed; Codex plan QA Round 1, declined as out of scope). The suspected gap, between-wake `retry`/`bump` excluded from moved-base replay (`jog_run.py:2761-2813`), does not occur:
`begin()` (`:2604`, `:2609`) forces those edits onto `origin/development` before the anchor, so replay never needs them.

## What this does not show

- The publication clone's pre-push hook is replaced by a stub that keeps the installer marker and exits 0 (local bare
  origin only), so `install.sh --check` passes but the real pre-push gate and the administrative-gate admission
  (`utils/py/gate_receipt.py:103-111`) are not exercised. The first run without the stub stopped at
  `refusing push: this clone's pre-push gate is not installed (GH-1576)`, which is the intended refusal.
- The wake is driven through `JogCheckpoint` and the canonical writers, not a builder or reviewer turn. R1 also ran
  `jog run --dry-run --checkpoint-root` once; it exited 0 on an empty queue and is observed, not asserted.
- Real GitHub, the hosted gate and merge-cleanup's later reconcile are not touched. `jog land` completion at landing is
  existing behaviour (#1688 acceptance item 2 "already works once rows exist") and is not re-proved here.

Log: `rehearsal-R1-R3.log` (fixture paths replaced with `<fixture-dir>` and `<task-clone>`).
