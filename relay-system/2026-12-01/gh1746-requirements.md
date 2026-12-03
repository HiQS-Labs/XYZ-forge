# GH-1746 requirements (verbatim copy for isolated reviewers)

Source: https://github.com/HiQS-Labs/XYZ-forge/issues/1746 (body, operator comment) and #1340 task 7, copied 2026-12-01. The live issues are the authority.

## Issue title

start-task: write "Closes #N" when a PR fully delivers its issue (Refs only for partial)

## Issue body

**ASK:** have `start-task` Step 9 write `Closes #N` in the PR body when the PR fully delivers a tracked issue, and `Refs #N` only for partial delivery. Today the skill says nothing on this, so agents default to `Refs`, and fully fixed issues stay open after merge.

Evidence: a sweep of BinoidCBD/LTVera-Pandas on 2026-11-30 checked 75 open issues. None of the merged PRs that referenced them used a closing keyword. Several fully fixed their issue but said `Refs` (#1300 → #1299, #1302 → #1250) and had to be closed by hand. The newest example is this repo's own PR #1745 for #1738, written by start-task, which also says `Refs #1738`.

### Questions
1. Should this go into #1340 task 7 (the merge step closes issues) instead of a separate small change to start-task?
2. Should the "fully delivers" test be the issue's acceptance section, i.e. every acceptance item mapped in the PR's issue map? That matches #1340 task 7's proof conditions.

<details><summary>What is already covered, and the proposed edit</summary>

**Already fixed or tracked, so out of scope here:**
- Jog lane PRs: GH-1234 (`b7c3a2271`) added `--lane-closes-issue`, so a one-issue, one-phase lane writes `Closes` (`utils/py/marathon_drive.py:136-145`, flag at `:1209`). LTVera re-vendored it on 2026-11-30.
- Multi-phase wave lanes write `Refs` by design (`marathon_drive.py:137-144`). That is correct.
- `express` commits already say `Closes #N` (`utils/py/express.py:1148`).
- Broad closing ownership and the delivered-but-open sweep: #1333 and #1340 (tasks 7 and 9). The skill sketch in #1738 / PR #1745 is related.

**The gap:** `skills/1-hourly/start-task/SKILL.md:401` asks only for "problem/result, issue mapping", with no closing keyword rule. Staging and fold PRs assembled by merge sequences (for example LTVera SP1–SP4: #1306, #1307, #1309, #1310) also used `Refs` for members they fully delivered.

**Proposed edit (Step 9, one or two sentences):** for each tracked issue in the PR, write `Closes #N` when the issue map shows every acceptance item delivered. Otherwise write `Refs #N` plus one line saying what stays open and where. Never write "does not close #N", because GitHub still closes on that phrase (#1333); write "leaves #N open". The closeout comment records which form was used.

**Done when:** a start-task PR that fully delivers its issue closes it on merge into the default branch, and a partial one leaves it open with the reason stated. Verify by reading one PR of each kind; no new test (GH-831).
</details>


## Operator comment on #1746 (2026-12-01)

Operator answer to Q1: yes, fold this into #1340, as a task tracked there and delivered here through /start-task. For Q2, use #1340 task 7's proof conditions as the 'fully delivers' test.


## #1340 comment 7328618730 (fold-in)

Folding in #1746 at the operator's request (2026-12-01): `start-task` Step 9 writes `Closes #N` when a PR fully delivers its issue, and `Refs #N` plus what stays open otherwise. It applies task 7's 'fully delivered' proof at PR-writing time, so the merge step and the PR body agree. It will be delivered through /start-task on #1746.


## #1340 task 7 (proof conditions), verbatim

### 7. The merge step closes issues under two conditions (decision 4)
- **Where:** the landing step: the merge-cleanup batch, and `jog land` (`utils/py/jog_run.py:1140`).
- **The completion signal must be real.** `--lane-closes-issue` (`utils/py/marathon_drive.py:1148-1149`, used at `:2744`; `Closes` versus `Refs` at `:137-144`) is an intent flag, and Jog sets it whenever the invocation names an issue (`jog_run.py:508-509`). It does not prove the lane covered the whole issue. Condition one needs a reviewed whole-issue coverage assertion.
- **Condition two means:** the issue has a **nonempty** Acceptance checklist and every item in it is checked. Checkboxes elsewhere in the body do not count, and "zero unchecked" on an empty list does not count.
- **What:** close the issue when either condition is independently proven. Otherwise post one comment, "delivered, left open because <reason>". A missing, empty or unknown Acceptance section leaves the issue open unless condition one is proven. Never use negated keywords.
- **Done when:** a one-phase partial delivery with neither proof stays open, and either proof closes it (red/green check in an existing suite or under `TESTS-RESULTS/`).

