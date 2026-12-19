---
name: end-session-xyz
description: >-
  Close out the current session in one pass: a compact plain-English recap, 2-3 sentences on how
  the work fits the overall project, a done check for tasks and doc updates, GitHub remediation
  (results, findings, next steps and checklists on existing issues/PRs), and retirement of
  session-owned clones and worktrees whose work is on origin in a published PR or already landed.
  Saves its checklist with todo-list and runs under advance so permissions are settled once, up
  front, not per step. --preview, --hold, "report only" or "dry run" writes and removes nothing.
  Never merges, deploys, closes or creates issues, or sweeps unrelated checkouts (that is
  merge-cleanup). Use for /end-session-xyz, "end this session", "close out this session", or "wrap
  up and tear down".
---

# End session

A thin sequencer. Each step names the skill that owns it: load that skill, follow its rules, and
apply only the deltas written here. This file adds no script, state file or timer of its own.

| # | Step | Owner |
|---|---|---|
| 0 | Save the list and state authority | [`todo-list`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/todo-list/SKILL.md), [`advance`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/advance/SKILL.md) |
| 1 | Recap | [`current-session`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/1-hourly/current-session/SKILL.md) Part 1 |
| 2 | Project fit | this skill |
| 3 | Done check | [`close-the-loop`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/close-the-loop/SKILL.md) Review + Report |
| 4 | Remediate: owed work, GitHub, checklists, leftovers | `todo-list`, `current-session` Part 2, this skill |
| 5 | Retire session checkouts | [`merge-cleanup`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/merge-cleanup/SKILL.md) |
| 6 | Report | this skill |

Neighbours: recap and GitHub updates only, `current-session`; hunting unfinished work only,
`close-the-loop`; a quick read-only look at what is open, `standup`; landing PRs or a machine-wide
checkout cleanup, `merge-cleanup`; one task's own closeout,
[`start-task`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/1-hourly/start-task/SKILL.md)
Step 9.

## Authority: say it once, ask once

Invoking this skill authorizes its ordinary steps for **this session's own work**:

- comments on existing issues and PRs that `current-session`'s Target authorization allows;
- checklist ticks under Step 4's three conditions;
- finishing owed tasks and doc updates under the workflow that owns each one, whose review, gate
  and push rules still apply;
- retiring session checkouts by the Step 5 routes.

It never merges, deploys, promotes, closes, reopens or relabels, creates issues, force-removes, or
touches a checkout this session does not own. `advance` adds no authority; it only removes the
stop-and-ask between steps.

Steps 1-3 are read-only. After them and before the first write, put every grant that is still
missing into **one** question: a target `current-session` holds, a body edit outside Step 4's
scope, an owed item that needs a decision. Ask nothing when nothing is missing. An item that
depends on the answer is `[!]` until it comes; everything else carries on. Before the question the
only state this skill creates is `todo-list`'s resume note, its native task list and its one
watchdog job: no GitHub write, body edit, commit, push or removal.

**Preview.** `--preview`, `--hold`, "report only" or "dry run" does not load `todo-list`: the
checklist is shown in chat, with no resume note, no task-list update and no timer. Every step runs
read-only (comment drafts, proposed ticks, driver previews without `--execute`), nothing owed is
executed, and nothing is written to GitHub, committed, pushed or removed.

## Step 0 — Save the list

Render steps 1-6 as the numbered list and give it to `todo-list` as its section 1 input; its tiers,
resume note and watchdog apply. Run it under `advance` in completion mode: goal "close out this
session", done when every step is `[x]`, `[p]` or `[!]` with its receipt. Two overrides:

- **One comment writer.** Under this skill `todo-list` section 4 does not post. What it would have
  posted for each touched issue (Done, Evidence, Decisions, Still open, Next step) goes to
  `current-session` Part 2 as findings.
- Items Step 3 finds join this same list. Never start a second list or a second timer.

## Step 1 — Recap

`current-session` Part 1 with its scope line and marker line, folded to at most seven lines: group
requests that served one outcome, and keep every pivot, drop and still-open ask.

## Step 2 — Project fit

Two or three plain sentences with no step names: which project goal this session served, what it
unblocks, and what the project still lacks after it. Use what is already in context plus at most
one read of the roadmap row or parent issue. Write "unknown" instead of guessing.

## Step 3 — Done check

`close-the-loop` Review + Report, opened by one line: `Tasks: N done, M open · Doc updates: N done,
M open`. Add this session's own leftovers: scheduled wakes, background tasks and child agents.

## Step 4 — Remediate

In this order:

1. **Owed work.** `confirmed pending` items run under their owning workflow (`close-the-loop`
   Execute mode, steps 2-3).
2. **GitHub.** `current-session` Part 2 as written: its Write intent, Target authorization,
   per-entry dedup and receipts. Invoking this skill is a request naming GitHub updates (its Write
   intent row 4). It is the only comment writer in this run. Next steps go in its
   **Recommendations** and **Still open** sections. When an owed item finishes after Part 2 ran,
   run Part 2 again for that item's target; a marker already on a target is not a receipt for an
   entry it does not contain.
3. **Checklists.** In an issue or PR **body**, change `- [ ]` to `- [x]` on an existing line only
   when all three hold:
   - **Scope:** the target is in the current repo, or in a sibling repo established this session
     as an authorized work target. Never a third-party or merely linked repo, even when a comment
     draft for it was approved.
   - **Capability:** a live read shows the signed-in account can edit that body: GraphQL
     `viewerCanUpdate` is `true` (command below). `false` or a failed read means no write.
   - **Evidence:** this session **observed** that item done, by Part 2's "Observed this session"
     class. Claimed, inferred or partly done does not qualify.

   ```bash
   gh api graphql -f o=OWNER -f r=REPO -F n=N -f query='query($o:String!,$r:String!,$n:Int!){
     repository(owner:$o,name:$r){issueOrPullRequest(number:$n){
       ... on Issue{viewerCanUpdate} ... on PullRequest{viewerCanUpdate}}}}'
   ```

   Then:
   - Read the body, edit, read again immediately before writing and redo the edit if it changed,
     write with `gh issue edit N --body-file FILE` (or `gh pr edit`), then read back.
   - That last gap is not atomic. When the read-back differs by anything other than the ticks,
     report `unknown`, show the difference and do not write again.
   - Never untick, add, remove, reorder or reword a line, and never edit a title.
   - A fully ticked `## Acceptance` list lets a merge close the issue (`PROJECT/PDDA.md`, "Closing
     an issue at merge"), so its last box needs the same observed evidence as any other.
   - A checklist a script owns is updated only through its owner, or reported as drift: the Daily
     Work Ledger (`daily-planner`), merge plan and merge batch issues (`merge-prepare`,
     `merge-cleanup`), the radar issue (`radar`).
   - The target's comment records each applied tick with its evidence, and each tick that was not
     applied under **Proposed ticks (not applied)** with the reason.
4. **Leftovers.** Cancel a finished scheduled wake through the skill that armed it and read it back
   inactive. Report a task or child that is still running; never stop it.

## Step 5 — Retire session checkouts

Candidates are exact absolute paths this session created, resumed or remediated, taken from the
conversation, a `start-task` Checkout Manifest or a `Checkouts preserved:` line. Never a candidate:
the primary checkout; the directory this session runs in, or an ancestor of it; a checkout owned by
a peer session, a live child or a workflow that keeps its own retirement audit (Flywheel,
Kickstart); anything chosen by name, age or location. A worktree the host created for this session
is removed only by the host's own mechanism.

Work from outside every candidate. Route by where the work is. First match wins:

| Where the work is | Route |
|---|---|
| Open non-draft or merged PR whose branch is still on origin at the local head | `merge-cleanup` `--retire-published-pr <N> --checkout <abs>`: preview, then the same scope with `--execute` |
| Landed on the integration branch, remote branch gone | `merge-cleanup` `--teardown-only` with a `--prefix` naming that checkout: preview first. `--prefix` is a substring, not a path, so run `--execute` only when the preview shows the candidate as the only non-primary row |
| Branch on origin with no PR | preserve. A pushed branch is not proof ([`WORKTREE-SAFETY.md`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/WORKTREE-SAFETY.md), section 7). Report: "open a non-draft PR, then the first route applies" |
| Anything else | preserve |

A driver refusal, failed query, dirty tree, stash, local-only ref, ignored file in a linked
worktree, live process, lock or claim preserves the checkout. Never use `rm -rf`, `--force`,
`git clean` or a manual move of a linked worktree. Report every candidate as `Checkouts retired:
<path>` or `Checkouts preserved: <path> (<reason, and the one action that would make it
retirable>)`, or `NONE_OWNED`. For a wider audit offer `/merge-cleanup --scan-only`, and for holds
`/merge-cleanup-deep`; run neither unasked.

## Step 6 — Report

```
Session:      <the recap>
Project fit:  <2-3 sentences>
Done check:   Tasks N done, M open · Doc updates N done, M open
GitHub:       <one receipt line per target, with ticks applied and proposed>
Checkouts:    retired <paths> · preserved <path (reason)> · or NONE_OWNED
Left for you: <every [!] and [p] with the decision or action needed; untracked findings and route>
```

Finish with `todo-list`'s teardown. When nothing is left, say so in one line.

Without a shell or an authenticated `gh`, the owners' degraded modes apply (`todo-list` tiers,
`current-session` paste-ready drafts) and Step 5 is report-only.
