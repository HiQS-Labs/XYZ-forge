---
name: merge-prepare
description: >-
  Prepare a merge plan before anything lands: list every open PR with readiness facts and a mechanical
  verdict, the merge sequence, the pinned --prs line and group proposals, then add the judgment a script
  cannot make (review independence, top-3 ranking, feature groups, QA sweeps). Read-only: it never
  merges, pushes, creates or retargets branches or PRs, or starts reviews. Trigger on /merge-prepare,
  "prepare the merge plan", "which PRs are ready", "daily merge plan", or "what can we land today".
  To land the plan, use merge-cleanup.
metadata:
  argument-hint: "[<owner/repo> | path to a clone]"
---

# /merge-prepare — the merge plan, before any merge

`merge-prepare` is the planning front door. The facts come from one command,
`merge_cleanup.py --plan`, which shares its PR discovery, sort, forecast and grouping code with
[`/merge-cleanup`](../merge-cleanup/SKILL.md). This skill holds only the steps that need judgment.
Landing a plan is `/merge-cleanup`'s job and is never done here.

## What the script decides, and what you decide

The script prints one row per open PR with one of four verdicts:

| Verdict | Meaning |
|---|---|
| READY | Passing CI and a GitHub approval on the current head from an account that is neither the PR author nor a bot, and nothing below. |
| NEEDS RULING | The script cannot settle it: a review receipt comment names the current head, the review data could not be read, the head moved during the read, or the head is contained in another open PR. |
| NOT READY | A stated mechanical reason: changes requested, CI failing, pending or absent, no review or receipt on the current head, or a stale review only (with the SHA it covered). |
| HOLD | Draft, hold label, a fork, or not based on the integration branch. |

The script never judges whether a review is independent or cross-model, and it reads no verdict word
from a comment. A **receipt** is a non-bot PR comment that names exactly one commit of the PR by its
full 40-character SHA; the row shows who posted the latest one and its first line. Conflict state is
never a criterion: ledger and changelog edits make every PR conflict.

## Steps

1. **Resolve the driver and check it.** Use the first `merge-cleanup/scripts/merge_cleanup.py` found in
   this order: the current Forge repo's `skills/2-daily/merge-cleanup/scripts/`, then
   `~/.claude/skills/`, `~/.codex/skills/`, `~/.gemini/config/skills/`, then the maintained XYZ-forge
   primary clone. Run it with `python3 -B "$DRIVER" --help` (`-B` so the probe leaves no cache files). If the help does not list `--plan`, say "merge-cleanup here is
   older than `--plan`; update it" and stop. Do not fall back to working the verdicts out by hand.
2. **Fresh target.** Clone the repository's origin fresh (a full clone on the integration branch) into
   `$TMPDIR/merge-plan-<repo>-<YYYY-MM-DD>`. Never plan from the operator's primary or an existing clone.
3. **Run the plan.**

   ```bash
   python3 "$DRIVER" --primary "$CLONE" --plan                      # Markdown
   python3 "$DRIVER" --primary "$CLONE" --plan --plan-format json   # one JSON value on stdout
   ```

   Add `--integration-branch <branch>` when it is not `development`, and `--standalone` for a
   repository without the Forge overlay. Save the full output; do not pipe it through head or tail.
   Exit 2 means the PR list could not be read or hit the 1,000-PR cap: report that, there is no plan.
4. **Rule on every NEEDS RULING row.** Open the receipt or review the row names. Decide READY or
   NOT READY and write the reason beside it: who reviewed, on which model family if it claims to be
   cross-model, and whether its verdict passes. A receipt posted from the PR author's own account
   proves nothing by itself; read what it says. For "head contained in #N", decide whether #N is a
   fold that carries this PR (then this PR waits for #N) or the two merely share history.
5. **Apply what the script does not read.** Repository-specific rules (for example a required approval
   line in the PR body), standing holds recorded in the previous plan or an open HOLD issue, and the
   repository's Slow Path policy. You may downgrade any row. Upgrade a row only with a written reason.
6. **Top 3 and the ASK.** Rank the three PRs most critical to the release target. Any of them without
   a cross-model review on its current head cannot be READY: name it in an ASK line at the top of the
   plan with the exact request to send. Do not start the review yourself.
7. **Sequence.** Use the `Pinned for --execute: --prs N@sha,...` line as printed, in its order. A row
   marked `waiting` is not pinned for the stated reason; do not add it.
   - **If you downgraded a pinned PR,** remove it **and** every pinned PR that depends on it (the
     `After` column, `hard_deps` in JSON), transitively. The script cannot see your ruling, so the
     printed line still contains them.
   - **Keep each remaining pin exactly as printed (`N@sha`).** That SHA is the head whose facts you
     ruled on. Never replace it with a head printed by a later run without ruling on that PR again at
     the new SHA: the ordinary dry run re-pins a moved head to the live one and only notes it.
   - **If a head or the integration branch moved, or you want to add a PR,** run `--plan` again and
     rule again. Do not patch the old plan.
   - **A PR you ruled READY from NEEDS RULING is not in the printed line, and a re-run will not add
     it:** the script reads GitHub, not your ruling, so the row stays NEEDS RULING. List it in the plan
     under "Caller-cleared" as `#N@<full head SHA>` with the reason and the review you relied on. Copy
     the **complete 40-character SHA** from the row's `Head` column (JSON: `head`) of the same plan
     output you ruled on. Never shorten it: a pin is matched by prefix, so a short one would also
     accept a different commit that starts the same way. It lands only when the operator names it
     explicitly to `/merge-cleanup` (`--prs N@<full sha>`, dry run first), which checks its
     prerequisites, order, required checks and that the head has not moved. If that dry run reports
     the pin no longer matches, or prints a different head, the PR changed after your ruling: rule
     again on a fresh plan; do not adopt the new head. Do not splice it into the script's pin line.
   - A forecast for your narrowed list is optional: the ordinary dry run
     (`--prs N@sha,... --prs-only`, with the same `--integration-branch` and `--standalone` options)
     prints it. That dry run is not read-only: it saves a selection file under the clone's `.tick/`
     unless the clone differs from a pinned Jog primary. In the disposable plan clone that is harmless.
8. **Groups.** Use the printed group proposals and their `key:` values so a group keeps its name from
   day to day. Name each group by feature and pick the three sub-systems its QA sweep should cover,
   saying why. Propose only; create no branch.
9. **Conflicts.** Code conflicts (not ledger or changelog) and ambiguous order go through `/consult`.
   Record the reconciled call and any disagreement. Never push a repair.
10. **Write the plan.** One issue per repository, titled `Merge plan <YYYY-MM-DD> - <repo>`, updating
    an open issue with that title instead of creating a second. Never the `merge-batch` label. State
    that the plan goes stale when the integration branch or a pinned head moves. (A `--publish` mode
    that maintains this issue and reports what changed since the previous plan is Delivery 2 of
    HiQS-Labs/XYZ-forge#1904 and does not exist yet.)

## Stops (closed list)

- The driver has no `--plan`: stop at step 1.
- Exit 2 from the plan: report it; do not build a plan from partial data.
- An immediate data-loss or data-corruption risk.

Anything else (an unreadable PR, an incomplete forecast, an unavailable advisor) is recorded in the
plan as unknown and the work continues.
