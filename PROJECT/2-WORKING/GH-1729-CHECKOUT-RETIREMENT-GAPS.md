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
| Four skill edits written; Codex plan QA ran 3 rounds and hit the cap (`Escalated`): every SKILL.md finding fixed and graded `[Pass]` in round 3, two evidence-script blockers fixed without a fourth round; focused tests, citations, smoke and PDDA recorded in `TESTS-RESULTS/2026-11-30+GH-1729/`. | Final QA (Codex) also ran 3 rounds and hit the cap (all SKILL.md text graded `[Pass]`; script-only findings fixed). Next: classified pre-push gate, ready PR (not merged; parent runs independent final QA), Step 9 retirement. `--accepted-start` was not set because plan QA did not reach Approved. |

Operator authorized these contract additions in-session (2026-11-30). Every `WORKTREE-SAFETY.md` §7 fail-closed rule is preserved.

## Observed problem (base `373470f7b`)

- `kickstart/SKILL.md` Transition 1 and `flywheel/SKILL.md` Completion contract end with no checkout step, though the
  run creates `exec`, `publication`, `checkpoint` and a `LANDING_CLONE` (`kickstart/SKILL.md` §6 Step 1 table).
- Jog's execution-clone alignment (`_jog_align_target`, `utils/py/jog_run.py:3069`) renames a diverged local
  `development` to `jog-preserved-development-<sha>`. `scan_clones.py` then reports `PRESERVE_UNPUSHED` after the work landed.
- `conveyor/SKILL.md` Step 6 and `## Handoff` have no retirement step; start-task Step 9 does.
- `start-task/SKILL.md` Checkout Manifest omits `xyz-gh<N>.*` scratch directories made with `mktemp -d`, and a synthetic repro commit in a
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
   contract: audit set, one invocation point (standalone at its terminal boundary; under Kickstart, once after KS-13), the
   driver's full admission predicate and `--integration-branch`, the independent verified-Trash path for missing PR provenance
   (checkpoint clone proof by `ls-remote`), and the `jog-preserved-*` disposition by exact ancestry only (fetched
   `origin/development` or a MERGED PR's fetched head; unattached in the worktree family; `git cherry` and whitespace-equal
   content are not proof), compare-and-delete, mandatory report lines. Single owner of the rule.
2. `skills/1-hourly/kickstart/SKILL.md` — Transition 1 bullet citing item 1, adding KS-09 (`--primary <LANDING_CLONE>`),
   KS-07 (background `--execute`), landing-clone-last; Transitions 2/3 retire nothing; one pointer in §6 Step 1.
3. `skills/1-hourly/conveyor/SKILL.md` — new flow step 7 (retire, passing the Step 1 integration branch; defer only a clone Step 6
   revalidation needs) and the `Checkouts retired:` / `Checkouts preserved:` / `NONE_CREATED` lines in `## Handoff`.
4. `skills/1-hourly/start-task/SKILL.md` — manifest lists scratch dirs and, for synthetic refs, every generated commit SHA and
   fixture path; Step 7 keeps synthetic repro in a self-cleaning throwaway repo (`WORKTREE-SAFETY.md` §3); Step 9 bullet for scratch
   (exact resolved path, not CWD/ancestor, no `.git` at any depth) and verified-synthetic refs (`rev-list <PR head>..<ref>` equals
   the recorded commits; `git switch --detach --no-overwrite-ignore`, stop on failure; compare-and-delete).
   Citation fallout: `kickstart/SKILL.md` cites `start-task/SKILL.md:279-292`; the added manifest lines before it move it to `:283-296`
   (byte-compared with base). `flywheel/SKILL.md:109-120` and `FS:154-165` are untouched (edits are after line 296).

Plan QA round 1 (Codex, `relay-system/2026-11-30/gh1729-plan-qa.md`) returned FAIL on three blockers (cherry proof, switch overwriting
ignored files, scratch containing a checkout) and three should-fixes (single invocation point, driver predicate/integration branch,
acceptance honesty). All six are implemented above and below.

## Acceptance (what each check observes)

| # | Check | Observes | Red control |
|---|---|---|---|
| A1 | Per changed section, `grep -F` the section heading plus its caller and safety prerequisite (flywheel: `Run closeout checkout retirement`, `--retire-published-pr`, `merge-base --is-ancestor`, `update-ref -d`; kickstart: `Run Closeout Checkout Retirement`; conveyor: `7. **Retire the conveyor checkouts`; start-task: `Scratch directories and verified-synthetic repro refs`, `--no-overwrite-ignore`) | the new section is present in the section that owns it | the same section-scoped grep on base `373470f7b` finds none (a repo-wide grep would hit pre-existing `--retire-published-pr` text) |
| A2 | `test/gh609`, `gh777`, `gh280` green. `gh615` and `gh616` are retired suites (`test/gh306-registry-bidirectional.sh:64-65`), reported as retained/manual | no live pin broken | `gh615` is red on base (stale GH-1518 pins): result must equal base |
| A3 | Cited ranges byte-compared with base: `start-task` base `279-292` vs now `283-296`; `flywheel:109-120`, `FS:154-165` | no citation drifted | the old `279-292` range no longer holds |
| A4 | `utils/pdda/pdda.sh run` and the classified pre-push gate | repo gates | real push gate, no bypass |
| A5 | Pre-QA walkthrough smoke (manual, `TESTS-RESULTS/2026-11-30+GH-1729/`): helpers bound to an independent open PR (#1706): synthetic ref preserved, then cleared per the rule, then retired; whitespace-variant and novel refs stay preserved; nested-checkout scratch probe. Post-publication: this task's Step 9 preview/execute as follow-up evidence | the new instructions against the real driver's actual disposition and exit before and after | the helper is preserved while the synthetic ref exists; a non-ancestor ref is never deleted |

## Rating (2026-11-30)

`60/35/50/70` (pri/sev/appeal/effort). Severity: accumulation and operator reminders, no data loss observed. Priority:
operator-reported recurrence across runs; trend unknown (no incident count taken). Appeal 50 neutral. Effort 70: four docs edits.
