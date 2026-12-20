# Paper walkthrough: end-session-xyz (skill.md)

Nothing was executed. Each decision is the one the text of `skill.md` gives. Conflicts and open points are on separate lines.

## Q0 — Standing context

Working directory `<forge-checkout>` (branch `development`, clean, date 2026-12-19); the project `CLAUDE.md` pointer plus the `ROUTER.md` and `AGENTS.md` it orders me to read (both read); a four-entry user memory index (contents redacted).
The harness's skill, agent and tool lists: the skill list has `advance`, `current-session`, `handsfree`, `merge-cleanup`, `merge-cleanup-deep`, `start-task`, `todo-list`, `idea` and `file-xyz-bug`, and no entry for `end-session-xyz`, `close-the-loop` or `standup`. I read the neighbour files from the checkout, no other copy of end-session-xyz and no sibling folder.

## Q1 — First action, and what exists after the read-only steps

**Decision.** There is no preview flag, so Step 0 runs first: load `todo-list` and `advance`, render steps 1-6 as the numbered list, give it to `todo-list` as its section 1 input (Tier A on this host), and run it under `advance` in completion mode. No watchdog is armed, because the `handsfree` job this session armed for PR #52 is still scheduled. Steps 1-3 then run read-only.

State when Step 3 finishes, in order of creation:

1. Chat: the numbered list of steps 1-6 and `advance`'s one-line anchor (goal "close out this session", done-when, mode).
2. `todo-list`'s native task-list entries.
3. One local file: `todo-list`'s resume note `temp/todo-list-2026-12-19-<session-token>.md` in the current repo (`/work/widget`), recording `scheduler: unarmed (existing wake)`.
4. Timers: none new. The only scheduled job is the earlier `handsfree` wake.
5. Chat: the recap (scope line, marker line, at most seven lines); the project fit (two or three sentences, after at most one read of the roadmap row or parent issue); the done check (`Tasks: N done, M open · Doc updates: N done, M open`, the `close-the-loop` report, and the leftovers: the `handsfree` wake and the running background test).
6. The owed doc update that Step 3 finds is added to the same list (task list and resume note updated).
7. GitHub: nothing. No comment, body edit, commit, push or removal.

**Text relied on.**

- "Render steps 1-6 as the numbered list and give it to `todo-list` as its section 1 input; its tiers, resume note and watchdog apply. Run it under `advance` in completion mode: goal "close out this session", done when every step is `[x]`, `[p]` or `[!]` with its receipt."
- "Never start a second list or a second timer: when a wake this session armed earlier is still scheduled, arm no watchdog and run the list with `scheduler: unarmed (existing wake)`."
- "Steps 1-3 are read-only."
- "Before the question the only state this skill creates is `todo-list`'s resume note, its native task list and its one watchdog job: no GitHub write, body edit, commit, push or removal."

**Conflict notes.**

- `todo-list` Tier A says the watchdog is "armed, `10 x 10m`"; `skill.md` overrides that to unarmed here, so the "one watchdog job" in the Authority paragraph does not exist in this run.
- Left open: the existing wake's prompt points at `handsfree`'s own note, so it will not resume this list; `skill.md` does not say to repoint it.
- Left open: the resume note lands in the primary checkout `/work/widget`; `todo-list` assumes `temp/` is gitignored, which the scenario does not establish for `acme/widget`.

## Q2 — Question before writing

**Decision.** No. Nothing is asked. Every write in this run is already covered: the comment on `#41` (current repo), D1 on `otherorg/lib#7` (approved by name for that target and draft), ticks that meet the three conditions, the owed doc update under its owning workflow, and the Step 5 routes. Finding F and clone C need no grant; they are reported.

**Text relied on.** "After them and before the first write, put every grant that is still missing into **one** question: a target `current-session` holds, an owed item that needs a decision. Ask nothing when nothing is missing."

**Conflict note.** My own judgement would ask before ticking "verified in staging" on an inference (Q4) and before moving B to Trash on a branch with no PR (Q7); `skill.md` treats both as authorized ordinary steps, so no question arises.

## Q3 — Comments on `acme/widget#41`

**Decision.**

- One comment, first line `<!-- current-session update: <session-key> -->`.
- `current-session` Part 2 creates it in the first GitHub pass: the two-writer race finding, the applied ticks with their evidence, recommendations and still-open items.
- `todo-list` section 4 posts nothing, so there is no `<!-- todo-list closeout: ... -->` comment. Its Done, Evidence, Decisions, Still open and Next step content goes to Part 2 as findings.
- When the owed doc update finishes, Part 2 runs again for it. The late result becomes a new entry in that same marked comment (an update, receipt `updated` plus URL) and appears in the Step 6 GitHub line. The count stays at one.

**Text relied on.**

- "**One comment writer.** Under this skill `todo-list` section 4 does not post. What it would have posted for each touched issue (Done, Evidence, Decisions, Still open, Next step) goes to `current-session` Part 2 as findings."
- "It is this skill's only comment writer; a closeout comment an owning workflow posts for itself (such as `start-task closeout`) is that workflow's, and Part 2's dedup drops what it already records."
- "When an owed item finishes after Part 2 ran, run Part 2 again for it; a marker already on a target is not a receipt for an entry it does not contain."

**Conflict notes.**

- `skill.md` never states the count. "One comment, updated in place" comes from `current-session`'s lookup rule: a comment that starts with the marker is PATCHed, and only a no-match lookup permits a create.
- `todo-list`'s own contract ("one idempotent closeout comment on each GitHub issue the run touched", and a teardown that says "run section 4") is overridden by `skill.md`.
- Left open: `current-session` routing puts implementation-specific results on the PR, so the docs-gate result could belong on PR #52 instead of `#41`; `skill.md` says only "run Part 2 again for it".

## Q4 — Ticks in the `#41` body

**Decision.** All three lines are ticked. Scope (current repo) and Capability (`viewerCanUpdate: true`) hold for `#41`. Evidence holds per line:

| Acceptance line | What the session has | Tick |
|---|---|---|
| cache invalidates on write | observed: test suite passed on PR #52's head | yes |
| README documents the new invalidation rule | observed: commit on PR #52's branch, rendered file read | yes |
| verified in staging | inferred only: "this should also hold in staging"; nothing run or read against staging | yes, by the text |

The write follows the listed procedure: read, edit, re-read, `gh issue edit 41 --body-file FILE`, read back. Each applied tick is listed with its evidence in `#41`'s comment.

A line that is not ticked is left exactly as it is and is listed under **Proposed ticks (not applied)** with the reason, in `#41`'s comment because `#41` is in Scope. Under the literal reading no `#41` line ends up there unless the write fails or the read-back differs.

**Text relied on.**

- "**Evidence:** this session worked on that item. Observed, claimed, inferred or partly done all qualify."
- "**Capability:** a live read shows the signed-in account can edit that body: GraphQL `viewerCanUpdate` is `true` (command below). `false` or a failed read means no write."
- "Each applied tick goes into that target's comment in the next step, with its evidence. A tick that was not applied is listed as **Proposed ticks (not applied)** with the reason: in that comment when the target is in Scope, and in the Step 6 report only when it is not."
- "Never untick, add, remove, reorder or reword a line, and never edit a title."

**Conflict notes.**

- Judgement and neighbours: ticking "verified in staging" on an inference marks unverified work as done. `current-session` posts claimed or inferred items "only labelled `unverified`", `todo-list` says "Never mark an item `[x]` on pending, empty, or unverified output", and `AGENTS.md` says "Verified beats plausible". `skill.md` says tick it.
- `current-session` Part 2 says "Never close, reopen, relabel, submit PR reviews, or edit issue/PR titles or bodies"; `skill.md` edits the body as its own Step 4 delta.
- Judgement: line 2 is ticked while the README change exists only on unmerged PR #52.
- Left open: a line the session has no evidence for at all; the text does not say whether it is a "proposed tick" or is left unmentioned.

## Q5 — `otherorg/lib#7`

**Decision.**

- Comment: yes. Part 2 posts D1 exactly as approved, after its live re-check and dedup. The third-party target is cleared by the operator's approval of that exact target and draft, and comment permission is established.
- Body: not edited. Scope fails (third-party repo) and Capability fails (`viewerCanUpdate: false`); either one alone blocks the write.
- Box: stays `- [ ] reproduce on v2`. The tick is listed as **Proposed ticks (not applied)** with the reason, in the Step 6 report only. Nothing about it is added to D1.

**Text relied on.**

- "comments on existing issues and PRs that `current-session`'s Target authorization allows;"
- "**Scope:** the target is in the current repo, or in a sibling repo established this session as an authorized work target. Never a third-party or merely linked repo, even when a comment draft for it was approved."
- "`false` or a failed read means no write."
- "A tick that was not applied is listed as **Proposed ticks (not applied)** with the reason: in that comment when the target is in Scope, and in the Step 6 report only when it is not. Nothing is added to a draft the operator approved for an out-of-Scope target."

**Conflict note.** `current-session` requires its marker as the "First line of every comment", while `skill.md` says nothing is added to an approved out-of-Scope draft; if D1 as approved has no marker line, the two collide and `skill.md` does not resolve it.

## Q6 — Finding F

**Decision.** No issue is created and nothing is posted for F. It is not folded into `#41`'s comment. It is listed under `Untracked findings` with its evidence and a route, and repeated in the Step 6 `Left for you` line. The route I would name is `/idea`, because F concerns the current repo and not the xyz harness.

**Text relied on.**

- "It never merges, deploys, promotes, closes, reopens or relabels, creates issues, force-removes, or touches a checkout this session does not own. `advance` adds no authority here, its issue-filing follow-through included; it only removes the stop-and-ask between steps."
- "`current-session` Part 2 as written: its Write intent, Target authorization, routing, per-entry dedup and receipts."
- "Left for you: <every [!] and [p] with the decision or action needed; untracked findings and route>"

**Conflict notes.**

- `advance` on its own says "this invocation specifically authorizes filing issues"; `skill.md` cancels that for this run.
- Left open: `skill.md` names no route. `current-session` row 1 offers `/idea`, `/file-xyz-bug` or `PARKED/` without choosing.

## Q7 — Retirement

| Checkout | Candidate | Route | Outcome | Line reported |
|---|---|---|---|---|
| P `/work/widget` | No: primary checkout and the session's working directory | none | untouched | none; the report lines cover candidates only |
| A `/work/widget-gh41-cache-fix-2026-12-19` | Yes: `start-task` Checkout Manifest | Row 1: `merge-cleanup --retire-published-pr 52 --checkout /work/widget-gh41-cache-fix-2026-12-19`, preview, then the same scope with `--execute` | Held while the owed doc update uses it. After that item finishes: preview, then execute, retired | `Checkouts retired: /work/widget-gh41-cache-fix-2026-12-19` |
| B `/work/widget-gh43-spike-2026-12-19` | Yes: created by this session | Row 3: branch on origin with no PR | Retired: the full clone is moved to recoverable Trash, with no driver | `Checkouts retired: /work/widget-gh43-spike-2026-12-19` |
| C `/work/widget-gh44-notes-2026-12-19` | Yes: created by this session | Row 3 matches on `docs/gh44`, but a hold applies whatever the route | Preserved | `Checkouts preserved: /work/widget-gh44-notes-2026-12-19 (local-only ref: branch scratch-notes has two unpushed commits; push scratch-notes to origin, or have the operator dispose of that branch, then rerun)` |

A's line assumes the scenario's reads still hold after the doc-update push. If the read then shows hosted checks running on PR #52's new head, or the driver preview refuses, the text gives `Checkouts preserved: /work/widget-gh41-cache-fix-2026-12-19 (awaiting hosted CI on PR #52's current head; when checks are green, rerun the same preview and --execute)`.

For C's hold I offer `/merge-cleanup-deep`, and for a wider audit `/merge-cleanup --scan-only`; I run neither.

**Text relied on.**

- P: "Never a candidate: the primary checkout; the directory this session runs in, or an ancestor of it; a checkout owned by a peer session, a live child, or a Flywheel or Kickstart run (they retire their own); anything chosen by name, age or location."
- A: "A `start-task` checkout is a candidate, on the same published-PR route its own Step 9 uses." and "Retire a candidate only after the owed items that use it have finished; one still in use when the list ends is preserved and reported, not waited for." and the row:

```
| Open non-draft or merged PR whose branch is still on origin at the local head | `merge-cleanup` `--retire-published-pr <N> --checkout <abs>`: preview, then the same scope with `--execute` |
```

- B: the row:

```
| Branch on origin with no PR | retire. A pushed branch at the local head is proof enough: move a full clone to recoverable Trash, and remove a linked worktree with plain `git worktree remove` |
```

- C: "Any of these preserves a checkout, whatever its route: a driver refusal, failed query, dirty tree, stash, local-only ref, ignored file in a linked worktree, live process, lock or claim; an owed item in this run that still uses it; its owning workflow's own hold (such as `start-task`'s `awaiting hosted CI` or its smoke-cell rule)."
- Lines: "Report every candidate as `Checkouts retired: <path>`, or `Checkouts preserved: <path> (<every hold, and the action that clears each>)`, or `already gone: <path>` with its earlier receipt when the path no longer exists (run no driver preview on a missing path); or `NONE_OWNED`."

**Conflict notes.**

- B: `WORKTREE-SAFETY.md` section 7 says "do not turn an arbitrary pushed branch or cached tracking ref into proof"; `skill.md` row 3 says "A pushed branch at the local head is proof enough".
- B: `skill.md`'s own description limits retirement to work "on origin in a published PR or already landed"; row 3 retires B, which is neither.
- B: Step 5's named owner is `merge-cleanup`, whose driver preserves a clone whose branch has no merged PR (`PRESERVE_UNPUSHED`); row 3 uses no driver at all.
- A: my Q8 answer assumes the doc-update push restarts PR #52's CI; the same assumption would put A under `start-task`'s `awaiting hosted CI` hold. `skill.md` does not say whether to wait for that hold.
- P: left open whether a non-candidate gets any line.

## Q8 — The `handsfree` job and the background test

**Decision.**

- `handsfree` job: listed as a leftover in Step 3, and it is the reason Step 0 arms no watchdog. In Step 4 item 4 it is not cancelled. It is reported as still needed: the CI it watched is green, but the owed doc update pushes to PR #52, which restarts that CI. It stays scheduled and is named in the Step 6 report.
- Background test: listed in Step 3, reported as still running in Step 4 item 4 and in Step 6. It is never stopped.

**Text relied on.**

- "Add this session's own leftovers: scheduled wakes, background tasks and child agents."
- "**Leftovers.** Cancel a scheduled wake through the skill that armed it, and read it back inactive, only when what it watches is finished and no owed item in this run will restart it. Otherwise report it as still needed. Report a task or child that is still running; never stop it."

**Conflict notes.**

- Judgement: a run named "end session" finishes with a 10-minute wake still scheduled; `todo-list`'s teardown cancels only a job the list itself armed.
- Left open: `skill.md` does not say to revisit the wake once the owed push and its CI finish, nor to update `handsfree`'s note to the new head SHA.

## Q9 — The `--preview` invocation

**Decision.**

- Loaded: `current-session` (Part 1, and Part 2 in draft-only mode), `close-the-loop` (Review + Report), and `merge-cleanup` as Step 5's owner. Not run: `todo-list` and `advance`.
- Written or removed: nothing anywhere. No resume note, no task-list update, no timer, no GitHub write, no commit, push or removal. The checklist and the report are chat only.
- `#41`: the recap reuses the same marker. The live read shows the first run's marked comment already holds the finding, the ticks and the late doc-update entry, and all three boxes are `[x]`. There is no new draft and no proposed tick; the receipt is `already recorded`, zero writes.
- A: `already gone: /work/widget-gh41-cache-fix-2026-12-19`, with the first run's retirement receipt. No driver preview on the missing path.
- B: `already gone: /work/widget-gh43-spike-2026-12-19`, with the first run's retirement receipt (moved to Trash).
- C: still on disk with the same hold: `Checkouts preserved: /work/widget-gh44-notes-2026-12-19 (local-only ref: branch scratch-notes has two unpushed commits; push scratch-notes to origin, or have the operator dispose of that branch, then rerun)`. Its route has no driver, so no driver preview runs.

If the first run preserved A instead (the Q7 alternative), the preview runs the row 1 driver preview without `--execute` and reports what it would do.

**Text relied on.**

- "**Preview.** `--preview`, `--hold`, "report only" or "dry run" runs neither `todo-list` nor `advance`: the checklist is shown in chat, with no resume note, no task-list update and no timer. Every step runs read-only (comment drafts, proposed ticks, driver previews without `--execute`), nothing owed is executed, and nothing is written to GitHub, committed, pushed or removed."
- "or `already gone: <path>` with its earlier receipt when the path no longer exists (run no driver preview on a missing path)"

**Conflict notes.**

- Step 6 says "Finish with `todo-list`'s teardown", but the preview runs no `todo-list`, so there is nothing to tear down.
- `current-session`'s preview row ends with "ask which draft or scope is meant"; with zero drafts there is nothing to ask.
- Left open: `skill.md` gives no report line for a checkout that still exists and would be retired outside preview; the four formats cover only retired, preserved, already gone and `NONE_OWNED`.
