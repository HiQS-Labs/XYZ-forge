---
title: "GH-1729: close checkout-retirement gaps across kickstart, flywheel, conveyor and start-task"
status: In Progress
created: 2026-11-30
updated: 2026-11-30
owner: operator (via /start-task)
gh_issue: 1729
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1729
doc_type: feature
complexity: 2
risk: 2
effort: 2
ratings_provisional: false
non_goals:
  - Any change to `merge_cleanup.py`, `scan_clones.py` or `jog_run.py` (sibling #1726 owns scratch retention in `merge_cleanup.py` and the `test/gh388` leak)
  - New suites, gates, schedulers, sweeps or removal tools (GH-831)
  - Merging the PR, deploying skills, or retiring any clone this task does not own
goal: >
  Make the four skills that create run/task clones say, in one place each, when and how those clones
  are audited and retired to recoverable Trash, and report `Checkouts retired:` / `Checkouts preserved:`.
---

# GH-1729 — checkout-retirement gaps (items 1, 2, 3, 5b of #1359)

## Status

| What was just completed | What's next |
|---|---|
| Recon of the four skills, `merge_cleanup.py --retire-published-pr` and `WORKTREE-SAFETY.md` §7; edits drafted in the task clone. | Plan QA (Codex), focused tests, smoke, final QA, gate, ready PR (not merged), Step 9 retirement. |

Operator authorized these contract additions in-session (2026-11-30). Every `WORKTREE-SAFETY.md` §7 fail-closed rule is preserved.

## Observed problem (base `373470f7b`)

- `kickstart/SKILL.md` Transition 1 and `flywheel/SKILL.md` Completion contract end with no checkout step, though the
  run creates `exec`, `publication`, `checkpoint` and a `LANDING_CLONE` (`kickstart/SKILL.md` §6 Step 1 table).
- Jog's execution-clone alignment (`_jog_align_target`, `utils/py/jog_run.py:3069`) renames a diverged local
  `development` to `jog-preserved-development-<sha>`. `scan_clones.py` then reports `PRESERVE_UNPUSHED` after the work landed.
- `conveyor/SKILL.md` Step 6 and `## Handoff` have no retirement step; start-task Step 9 does.
- `start-task/SKILL.md` Checkout Manifest omits `/tmp/xyz-gh<N>.*` scratch, and a synthetic repro commit in a
  `-verify` helper keeps it at `PRESERVE_UNPUSHED` after its evidence is committed.
- Driver facts that shape the text: `retire_published_checkouts` (`merge_cleanup.py:2884`) refuses `path == primary`
  (landing clone cannot retire itself) and needs an OPEN/MERGED non-draft same-origin PR whose head branch is still
  fetchable (`scan_clones.py:625-668`), so a checkpoint clone with no PR, or a merged PR with a deleted branch, needs
  start-task Step 9's independent verified-Trash path.

## Plan (docs only, four existing files)

Smallest viable bet: define the closeout contract once and cite it; add no code. Alternatives rejected: a new
retire tool or hook (the driver already exists, GH-831), a ninth `merge_cleanup.py` mode (#1726's lane), duplicating
the `jog-preserved-*` rule in kickstart (cite flywheel instead). Rollback: revert the PR.

1. `skills/2-daily/flywheel/SKILL.md` — new `### Run closeout checkout retirement (GH-1729)` after the Completion
   contract: audit set, route (published-PR mode vs verified-Trash path, landing clone last), the `jog-preserved-*`
   disposition (proof, compare-and-delete, preserve conditions), mandatory report lines. Single owner of the rule.
2. `skills/1-hourly/kickstart/SKILL.md` — Transition 1 bullet citing item 1, adding KS-09 (`--primary <LANDING_CLONE>`),
   KS-07 (background `--execute`), landing-clone-last; Transitions 2/3 retire nothing; one pointer in §6 Step 1.
3. `skills/1-hourly/conveyor/SKILL.md` — new flow step 7 (retire; defer only a clone Step 6 revalidation needs) and
   the `Checkouts retired:` / `Checkouts preserved:` / `NONE_CREATED` lines in `## Handoff`.
4. `skills/1-hourly/start-task/SKILL.md` — manifest lists scratch dirs and synthetic refs; Step 7 keeps synthetic repro in
   a self-cleaning throwaway repo (`WORKTREE-SAFETY.md` §3); Step 9 bullet for scratch and verified-synthetic refs.
   Citation fallout: `kickstart/SKILL.md` cites `start-task/SKILL.md:279-292`; the manifest edit adds three lines before it
   (now `:282-295`). `flywheel/SKILL.md:109-120` (cited by kickstart and `build_queue.py`) is untouched, edits are after line 296.

## Acceptance (what each check observes)

| # | Check | Observes | Red control |
|---|---|---|---|
| A1 | `grep` each new contract string in its file (`Run Closeout Checkout Retirement`, `jog-preserved-*`, `Checkouts retired:`, `Checkouts preserved:`, `--retire-published-pr`, `update-ref -d`) | the requirement text exists | the same grep on base `373470f7b` returns none |
| A2 | `test/gh609`, `gh616`, `gh777`, `gh280` green; `gh615` compared with base | no existing pin broken | `gh615` is already red on base (retired suite, stale GH-1518 pins); result must match base |
| A3 | Cited ranges re-read: `start-task:282-295`, `flywheel:109-120`, `FS:154-165` | no citation drifted | pre-edit range `279-292` no longer holds |
| A4 | `utils/pdda/pdda.sh run` and the classified pre-push gate | repo gates | real push gate, no bypass |
| A5 | Smoke (manual, `TESTS-RESULTS/2026-11-30+GH-1729/`): main path = this task's Step 9 preview/execute; adjacent = a `-verify` helper with a synthetic ref preserved, ref removed per the new bullet, preview now retires; plus a `git cherry` supersession proof for a `jog-preserved-*`-shaped ref | the new instructions work against the real driver | the helper is preserved while the synthetic ref exists |

## Rating (2026-11-30)

`60/35/50/70` (pri/sev/appeal/effort). Severity: accumulation and operator reminders, no data loss observed. Priority:
operator-reported recurrence across runs; trend unknown (no incident count taken). Appeal 50 neutral. Effort 70: four docs edits.
