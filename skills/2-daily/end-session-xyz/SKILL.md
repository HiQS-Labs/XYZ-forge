---
name: end-session-xyz
description: >-
  Close out the current session in one pass: a compact plain-English recap, 2-3 sentences on how
  the work fits the overall project, a done check for tasks and doc updates, GitHub remediation
  (results, findings, next steps and checklists on existing issues/PRs), and retirement of
  session-owned clones and worktrees whose work is in a published PR that is still on origin.
  Saves its checklist with todo-list and runs under advance so permissions are settled once, up
  front, not per step. --preview, --hold, "preview first", "report only" or "dry run" writes and
  removes nothing.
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
| 4 | Remediate: owed work, checklists, GitHub, leftovers | `todo-list`, this skill, `current-session` Part 2 |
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
- checklist ticks under Step 4's four conditions;
- finishing owed tasks and doc updates under the workflow that owns each one, whose review, gate
  and push rules still apply;
- retiring session checkouts by the Step 5 routes.

It never merges, deploys, promotes, closes, reopens or relabels, creates issues, force-removes, or
touches a checkout this session does not own. `advance` adds no authority here, its issue-filing
follow-through included; it only removes the stop-and-ask between steps.

Steps 1-3 are read-only. After them and before the first write, put every grant that is still
missing into **one** question: a target `current-session` holds, an owed item that needs a
decision. Ask nothing when nothing is missing. An item that depends on the answer is `[!]` until it
comes; everything else carries on. Before the question the only state this skill creates is
`todo-list`'s resume note, its native task list and at most one watchdog job: no GitHub write, body
edit, commit, push or removal.

**Preview.** `--preview`, `--hold`, "preview first", "report only", "dry run", or any other wording
`current-session` treats as a session-wide hold (its Write intent row 1, such as "don't post yet"
or "hold all writes") holds **every step of this skill**, not only the comments. It runs neither
`todo-list` nor `advance`: the checklist is shown in chat, with no resume note, no task-list update
and no timer. Every step runs read-only (comment drafts, proposed ticks), nothing owed is executed,
and nothing is written to GitHub, committed, pushed or removed. Step 5 skips the driver because
even its preview fetches into the checkout. It reports each candidate's route and the command
a real run would use, from `gh pr view`, `git ls-remote` and local reads under
`GIT_OPTIONAL_LOCKS=0`; in a real run the driver's inspection still decides.

**Held targets.** A hold that names only specific, resolvable targets ("post updates, but hold all
writes to acme/widget#42") is not session-wide: every other target carries on. Nothing in this run
writes to a held target, whichever step or owning workflow would do it: no checklist tick or other
body edit, no comment, no edit to an existing comment, and for a held PR no push to its branch.
Check for a hold right before each write, because one can arrive mid-run. An owed item that cannot
finish without such a write is `[!]`. Step 6 lists each one as `held — operator excluded`, with its
draft comment and proposed ticks. A hold whose target cannot be resolved is session-wide.

## Step 0 — Save the list

Render steps 1-6 as the numbered list and give it to `todo-list` as its section 1 input; its tiers,
resume note and watchdog apply. Run it under `advance` in completion mode: goal "close out this
session", done when every step is `[x]`, `[p]` or `[!]` with its receipt. Two overrides:

- **One comment writer.** Under this skill `todo-list` section 4 does not post. What it would have
  posted for each touched issue (Done, Evidence, Decisions, Still open, Next step) goes to
  `current-session` Part 2 as findings.
- Items Step 3 finds join this same list. Never start a second list or a second timer: when a
  wake this session armed earlier is still scheduled, arm no watchdog and run the list with
  `scheduler: unarmed (existing wake)`. That wake resumes what it was armed for, not this list, so
  the list has no watchdog of its own: it runs in this turn only, and a stall is resumed by hand
  from the resume note. Tell the operator so in chat when the list starts.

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
2. **Checklists.** In an issue or PR **body**, change `- [ ]` to `- [x]` on an existing line only
   when all four are true:
   - **Scope:** the target is in the current repo, or in a sibling repo established this session
     as an authorized work target. Never a third-party or merely linked repo, even when a comment
     draft for it was approved.
   - **Capability:** a live read shows the signed-in account can edit that body: GraphQL
     `viewerCanUpdate` is `true` (command below). `false` or a failed read means no write.
   - **Evidence:** this session **observed** that item done, by Part 2's "Observed this session"
     class. Claimed, inferred or partly done does not qualify, nor does evidence this session
     later put in doubt. Work observed at an open PR's head counts; cite the head SHA.
   - **No hold:** the target is not held (**Held targets** above). Scope, Capability and Evidence
     never override a hold.

   ```bash
   gh api graphql -f o=OWNER -f r=REPO -F n=N -f query='query($o:String!,$r:String!,$n:Int!){
     repository(owner:$o,name:$r){issueOrPullRequest(number:$n){
       ... on Issue{viewerCanUpdate} ... on PullRequest{viewerCanUpdate}}}}'
   ```

   Then, naming the same `OWNER/REPO` as that probe in every read and write (a bare number resolves
   in the current repo, which is the wrong body for a sibling target):
   - Read the body with `gh issue view N --repo OWNER/REPO --json body` or
     `gh pr view N --repo OWNER/REPO --json body`. Prepare the ticked copy locally and repeat
     the same read immediately before writing. If either read fails, the body changes, or a
     concurrent edit is expected, skip edits to **that body** for this run. Report its proposed
     ticks and continue with the other targets and comments.
   - Otherwise write with `gh issue edit N --repo OWNER/REPO --body-file FILE` or
     `gh pr edit N --repo OWNER/REPO --body-file FILE`. Repeat the same read. Count the ticks as
     applied only if the write succeeded and the returned body exactly matches the intended copy.
     On failure or mismatch report `unknown`, describe the discrepancy without exposing private
     text, and do not retry that body.
   - These commands cannot make the edit atomic. A write can overwrite an intervening edit
     after the second read even if the read-back matches.
   - Never untick, add, remove, reorder or reword a line, and never edit a title.
   - A fully ticked `## Acceptance` list is closing authority: it lets a PR write `Closes #N`
     (`PROJECT/PDDA.md`, "Closing an issue at merge"). Its last box needs the same observed
     evidence as any other.
   - A checklist a script owns is updated only through its owner, or reported as drift: the Daily
     Work Ledger (`daily-planner`), merge plan and merge batch issues (`merge-prepare`,
     `merge-cleanup`), the radar issue (`radar`).
   - Each applied tick goes into that target's comment in the next step, with its evidence. A tick
     that was not applied is listed as **Proposed ticks (not applied)** with the reason: in that
     comment as a finding subject to Part 2 dedup when the target is in Scope and not held. For any
     other target, use the Step 6 report alone, even if the operator approved a comment draft.
3. **GitHub.** `current-session` Part 2 as written: its Write intent, Target authorization,
   routing, per-entry dedup and receipts. Invoking this skill is a request naming GitHub updates
   (its Write intent row 4). It is this skill's only comment writer; a closeout comment an owning
   workflow posts for itself (such as `start-task closeout`) is that workflow's, and Part 2's
   dedup drops what it already records. Next steps go in **Recommendations** and **Still open**.
   When an owed item finishes after Part 2 ran, run Part 2 again for it; a marker already on a
   target is not a receipt for an entry it does not contain.
4. **Leftovers.** Cancel a scheduled wake through the skill that armed it, and read it back
   inactive, only when what it watches is finished and no owed item in this run will restart it.
   Otherwise report it as still needed. Report a task or child that is still running; never stop
   it.

## Step 5 — Retire session checkouts

Candidates are exact absolute paths this session created, resumed or remediated, taken from the
conversation, a `start-task` Checkout Manifest or a `Checkouts preserved:` line. Never a candidate:
the primary checkout; the directory this session runs in, or an ancestor of it; a checkout owned by
a peer session, a live child, or a Flywheel or Kickstart run (they retire their own); anything
chosen by name, age or location. A `start-task` checkout is a candidate, on the same published-PR
route its own Step 9 uses. A worktree the host created for this session is removed only by the
host's own mechanism.

Any of these preserves a checkout, whatever its route: a driver refusal, failed query, dirty tree,
stash, local-only ref, ignored file in a linked worktree, live process, lock or claim; an owed item
in this run that still uses it; its owning workflow's own hold (such as `start-task`'s `awaiting
hosted CI` or its smoke-cell rule), judged by that workflow's rule on a live read, not by an
earlier audit line. Retire a candidate only after the owed items that use it have
finished; one still in use when the list ends is preserved and reported, not waited for. Never use
`rm -rf`, `--force`, `git clean` or a manual move of a linked worktree.

Work from outside every candidate. Route by where the work is. First match wins, and the first row
is the only one that removes anything:

| Where the work is | Route |
|---|---|
| Open non-draft or merged PR whose branch is still on origin at the local head | `merge-cleanup` `--primary <absolute-primary> --retire-published-pr <N> --checkout <candidate>`: preview, then add `--execute` only if the driver confirms that exact checkout is eligible. This mode acts on the named checkout only: no scan, landing, primary write or reconciliation |
| Landed on the integration branch, remote branch gone | preserve. The only driver route is `merge-cleanup`'s ordinary teardown, which also removes dangling skill links in every agent home and picks checkouts by a name substring, not an exact path: beyond this skill's grant. Report: "run `/merge-cleanup --teardown-only --prefix <folder>`" |
| Branch on origin with no PR | preserve. A pushed branch is not proof ([`WORKTREE-SAFETY.md`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/WORKTREE-SAFETY.md), section 7). Report: "open a non-draft PR, then the first route applies" |
| Anything else | preserve |

Report every candidate as `Checkouts retired: <path>`, or `Checkouts preserved: <path> (<every
hold, and the action that clears each>)`, or `already gone: <path>` with its earlier receipt when
the path no longer exists (run no driver preview on a missing path); or `NONE_OWNED`. For a wider
audit offer `/merge-cleanup --scan-only`, and for holds `/merge-cleanup-deep`; run neither unasked.

Retiring or preserving a `start-task` checkout here finishes that task's own Step 9 audit, so its
marked `start-task closeout` comment must carry the final result. Replace any interim audit line in that comment by
`start-task`'s own procedure, with folder names in place of absolute paths. If that issue is held,
leave the comment as it is and give the result in the Step 6 report only. It stays
`start-task`'s comment; `current-session` Part 2 is still this skill's only writer for everything
else.

## Step 6 — Report

```
Session:      <the recap>
Project fit:  <2-3 sentences>
Done check:   Tasks N done, M open · Doc updates N done, M open
GitHub:       <one receipt line per target, held ones included, with ticks applied and proposed>
Checkouts:    retired <paths> · preserved <path (holds)> · already gone <paths> · or NONE_OWNED
Left for you: <every [!] and [p] with the decision or action needed; untracked findings and route>
```

Finish with `todo-list`'s teardown (a preview has none). When nothing is left, say so in one line.

Without a shell or an authenticated `gh`, the owners' degraded modes apply (`todo-list` tiers,
`current-session` paste-ready drafts) and Step 5 is report-only.
