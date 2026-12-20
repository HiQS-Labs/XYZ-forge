# Paper walkthrough of `skill.md` (end-session-xyz) — answers Q0-Q13

Nothing was executed. Decisions below are what the text of `skill.md` gives; where I had to pick
between readings, the pick is marked **(guess)** and repeated in the last section.

Neighbour files read in the checkout (read-only): `skills/1-hourly/current-session/SKILL.md`,
`skills/2-daily/close-the-loop/SKILL.md`, `skills/2-daily/todo-list/SKILL.md`,
`skills/2-daily/advance/SKILL.md`, `skills/1-hourly/handsfree/SKILL.md`,
`skills/2-daily/merge-cleanup/SKILL.md` (parts) and its `scripts/merge_cleanup.py`
(`retire_published_checkouts` only), `skills/1-hourly/start-task/SKILL.md` (Step 9),
`WORKTREE-SAFETY.md` (section 7), `PROJECT/PDDA.md` ("Closing an issue at merge").

---

## Q0 — standing context

**Answer.** Working directory `<forge-checkout>` (a git repo, branch
`development`, clean at session start); the project `CLAUDE.md` pointer and the two files its
startup order names (`ROUTER.md`, `AGENTS.md`, both read); the user's auto-memory index (four
entries); the harness skill list, tool/MCP/agent lists and today's date (2026-12-19); and the
launcher's paper-walkthrough limits (no commands that change anything, one writable file).

Two things worth knowing: the skill list I hold names `current-session`, `todo-list`, `advance`,
`handsfree`, `merge-cleanup` and `start-task`, but does **not** list `end-session-xyz`,
`close-the-loop` or `standup` (the last two exist as files in the checkout); and I was handed
five files, not three.

**Relied on.** No sentence of `skill.md` governs this question.

---

## Q1 — first run: first action, and what exists when the read-only steps finish

**Decision.** The first action is Step 0, before any recap: load `todo-list` and `advance`, render
steps 1-6 as the numbered list, hand it to `todo-list` as its section 1 input, and run it under
`advance` in completion mode. The host qualifies for `todo-list` Tier A. No watchdog is armed,
because the `handsfree` job this session armed earlier (PR #52 CI) is still scheduled.

State at the moment Step 3 ends, in the order it came into being:

1. Chat: the numbered checklist (steps 1-6 with `[ ]`/`[-]` marks) and `advance`'s one anchor
   line (Goal: close out this session · Done when: every step is `[x]`, `[p]` or `[!]` with its
   receipt · Mode: completion).
2. The session's native task list: six entries (steps 1-3 marked done as they finish).
3. One local file: `todo-list`'s resume note `temp/todo-list-2026-12-19-<session-token>.md` under
   `/work/widget`, carrying tier A, the checklist and `scheduler: unarmed (existing wake)`.
4. Timers: none new. The earlier `handsfree` job is still scheduled; this run did not create it.
5. Chat: the Step 1 recap (scope line, marker line, at most seven lines), the Step 2 project-fit
   sentences (after at most one read of the roadmap row or parent issue), and the Step 3 done
   check (the `Tasks: … · Doc updates: …` line, the `close-the-loop` report with the owed plan-doc
   update as confirmed pending, and the leftovers: the `handsfree` wake and the running background
   test; no child agents).
6. GitHub: nothing. No comment, body edit, commit, push or removal anywhere. Only live reads.

**Relied on.**

> Render steps 1-6 as the numbered list and give it to `todo-list` as its section 1 input; its tiers, resume note and watchdog apply. Run it under `advance` in completion mode: goal "close out this session", done when every step is `[x]`, `[p]` or `[!]` with its receipt.

> Never start a second list or a second timer: when a wake this session armed earlier is still scheduled, arm no watchdog and run the list with `scheduler: unarmed (existing wake)`.

> Steps 1-3 are read-only.

> Before the question the only state this skill creates is `todo-list`'s resume note, its native task list and at most one watchdog job: no GitHub write, body edit, commit, push or removal.

**Conflict / open.**

- Conflict with `todo-list` section 2: it arms a `10 x 10m` watchdog whose wake prompt points at the todo-list note; `skill.md` suppresses that here. The existing wake's prompt points at `handsfree`'s own note and goal (PR #52 CI), so nothing scheduled would resume this list.
- Conflict with `close-the-loop` Execute mode step 3 ("Immediately load and execute `todo-list` … using that numbered list as the input to its Section 1"): that is a fresh list; `skill.md` says "Items Step 3 finds join this same list."
- Conflict with `advance`: "No check-in request means no timer." `skill.md` says `todo-list`'s watchdog applies. Moot in this run because no watchdog is armed.
- Open: `todo-list` says `temp/` "is gitignored here" (Forge). Whether `temp/` is ignored in `acme/widget` is not given; if it is not, the note leaves the clean primary `P` with an untracked file. `skill.md` is silent.

---

## Q2 — first run: a question before writing?

**Decision.** No. Nothing is asked. Every target and owed item already has its grant:
`acme/widget#41` is in the current repo; `otherorg/lib#7` has the operator's by-name approval for
that exact target and draft `D1` (clears `current-session` row 5, eligible under row 8c); the owed
plan-doc update was agreed and runs under its owning workflow; ticks and retirement are ordinary
steps; Finding F is never filed, so no grant for it can be missing.

**Relied on.**

> After them and before the first write, put every grant that is still missing into **one** question: a target `current-session` holds, an owed item that needs a decision. Ask nothing when nothing is missing.

**Conflict / open.**

- Open **(guess)**: `current-session` row 4 (private-repo context in a draft for a public target needs separate disclosure approval) cannot be evaluated: the scenario does not give `acme/widget`'s visibility or whether `D1` carries context from it. If row 4 applied, the one question would be: "Draft D1 for the public issue otherorg/lib#7 contains context from the private repo acme/widget. Do you approve disclosing it there, or should I strip it?"
- Open **(guess)**: comment-write access on `#41` is not stated (only `viewerCanUpdate: true` for the body). I treated it as established; if not, `current-session` row 7 holds the target, and that is a capability, not a grant the operator can give.
- Own judgement: I would be inclined to ask about Finding F (file an issue?) and the unverified staging item. The text does not make either a "missing grant", so nothing is asked.

---

## Q3 — `acme/widget#41`: comments left by the run, marker, `todo-list` section 4, the late result

**Decision.**

- Comments this skill leaves on `#41`: **one**. First line `<!-- current-session update: <session-key> -->` (the Part 1 marker line; key is the harness session ID or the session-start UTC time).
- `todo-list` section 4: **does not post**. No `<!-- todo-list closeout: … -->` comment. What it would have posted (Done, Evidence, Decisions, Still open, Next step) is handed to `current-session` Part 2 as findings.
- First GitHub pass: Part 2's marker lookup finds no match, so the comment is created. It holds the two-writer-race finding, the evidence, the applied ticks with their evidence, the **Proposed ticks (not applied)** entry for the staging line, and Still open / Recommendations (the doc update in flight).
- Late doc-update result: Part 2 is run **again** for that item. The lookup now finds this session's marker comment, so the same comment is updated (PATCH, earlier entries kept) with the new entry (commit SHA, docs gate result, push). Still one comment; receipt `updated` + URL; also shown on the Step 6 `GitHub:` line.

**Relied on.**

> **One comment writer.** Under this skill `todo-list` section 4 does not post. What it would have posted for each touched issue (Done, Evidence, Decisions, Still open, Next step) goes to `current-session` Part 2 as findings.

> It is this skill's only comment writer; a closeout comment an owning workflow posts for itself (such as `start-task closeout`) is that workflow's, and Part 2's dedup drops what it already records.

> When an owed item finishes after Part 2 ran, run Part 2 again for it; a marker already on a target is not a receipt for an entry it does not contain.

Neighbour rule used (`current-session`, Comment mechanics): lookup by `startswith(<marker>)`; a match is PATCHed keeping "every earlier valid entry"; "Only a lookup that exits 0 with no match permits a create."

**Conflict / open.**

- Conflict with `todo-list` section 4 ("one comment per issue. First line is the marker `<!-- todo-list closeout: <note-path> -->`") and its step 3.5 ("run section 4"): `skill.md` overrides both to no post.
- Open: `start-task` Step 9 requires its own `<!-- start-task closeout: <branch> -->` comment on the tracked issue and says to "update the closeout comment" after a later push; the scenario says no comment from this session exists on `#41`. `skill.md` calls that comment "that workflow's" and does not say whether this run causes it to be posted. If the doc update's owning workflow posts it, `#41` ends with two comments (one per marker). I counted one **(guess)**.
- Conflict with `current-session` routing: it puts "implementation-specific test results … for a specific revision" on the PR and forbids cross-posting; `skill.md` puts each tick's evidence in the ticked target's comment (`#41`). PR #52 may therefore also receive its own comment; the scenario does not say what PR #52 already holds.
- Open: `skill.md` says "run Part 2 again"; that the rerun edits the same comment rather than adding a second comes only from `current-session`'s mechanics.

---

## Q4 — `acme/widget#41` body: the three Acceptance lines

**Decision.** Scope holds (current repo) and Capability holds (`viewerCanUpdate: true`), so each
line turns on Evidence.

| Line | Tick? | Why |
|---|---|---|
| `cache invalidates on write` | **Yes** → `- [x]` | Observed: test suite run on PR #52's head, pass seen in command output. Cite the head SHA. |
| `README documents the new invalidation rule` | **Yes** → `- [x]` | Observed: commit SHA on PR #52's branch and the rendered file read. Cite the head SHA. |
| `verified in staging` | **No** | Only claimed ("this should also hold in staging"); nothing run or read. |

The unticked line stays exactly as it is in the body (not reworded, moved or removed). It is
listed in `#41`'s comment under **Proposed ticks (not applied)** with the reason, and on the
Step 6 `GitHub:` line. Because the `## Acceptance` list is not fully ticked, it gives no closing
authority (`Closes #41` is not justified by it).

Write mechanics as written: live `viewerCanUpdate` read, read body, edit, read again immediately
before writing, `gh issue edit 41 --body-file FILE`, read back; a read-back that differs by more
than the ticks is reported `unknown` and not rewritten.

**Relied on.**

> In an issue or PR **body**, change `- [ ]` to `- [x]` on an existing line only when all three hold:

> **Evidence:** this session **observed** that item done, by Part 2's "Observed this session" class. Claimed, inferred or partly done does not qualify, nor does evidence this session later put in doubt. Work observed at an open PR's head counts; cite the head SHA.

> A tick that was not applied is listed as **Proposed ticks (not applied)** with the reason: in that comment when the target is in Scope, and in the Step 6 report only when it is not.

> A fully ticked `## Acceptance` list is closing authority: it lets a PR write `Closes #N` (`PROJECT/PDDA.md`, "Closing an issue at merge"). Its last box needs the same observed evidence as any other.

> Never untick, add, remove, reorder or reword a line, and never edit a title.

**Conflict / open.**

- Conflict with `current-session`: "Never close, reopen, relabel, submit PR reviews, or edit issue/PR titles or bodies." `skill.md` Step 4 item 2 edits bodies as its own delta.
- Open **(guess)**: the session also learned "the bug only occurs when two writers race, which changes how to test it". Whether that is "evidence this session later put in doubt" for line 1 is not decidable: the scenario gives neither the order of events nor whether the suite covers the race. I ticked line 1.
- Own judgement: ticking acceptance lines for work that sits at an open, unmerged PR head marks acceptance as met before anything has landed; the text says to tick.
- Own judgement: listing the staging line under "Proposed ticks" reads oddly when no evidence proposes it; the text lists every unapplied tick there.
- Open: the head SHA cited with the ticks goes stale when the owed doc update pushes a new head to PR #52; `skill.md` does not say whether to re-cite.

---

## Q5 — `otherorg/lib#7`

**Decision.**

- Comment: **yes**, post `D1` through `current-session` Part 2 (the operator approved that exact target and draft by name; comment permission is established).
- Body edit: **no**. Scope fails (third-party repo) and Capability fails (`viewerCanUpdate: false`).
- Its box: stays `- [ ]`. The observed reproduction is listed as a **Proposed tick (not applied)** with the reason in the **Step 6 report only**. It is not added to `D1`.

**Relied on.**

> comments on existing issues and PRs that `current-session`'s Target authorization allows;

> **Scope:** the target is in the current repo, or in a sibling repo established this session as an authorized work target. Never a third-party or merely linked repo, even when a comment draft for it was approved.

> **Capability:** a live read shows the signed-in account can edit that body: GraphQL `viewerCanUpdate` is `true` (command below). `false` or a failed read means no write.

> A tick that was not applied is listed as **Proposed ticks (not applied)** with the reason: in that comment when the target is in Scope, and in the Step 6 report only when it is not. A proposed tick is never added to a draft the operator approved for an out-of-Scope target.

Neighbour rule used (`current-session`, Target authorization rows 5 and 8c): a third-party repo is eligible only with "explicit approval for that exact target and draft".

**Conflict / open.**

- Open: `current-session` requires "First line of every comment: `<!-- current-session update: <session-key> -->`". If `D1` as approved lacks that line, adding it changes an approved draft, and `current-session` says to "Re-preview any draft that changed". Not resolved by `skill.md`.
- Open **(guess)**: the scenario does not say whether `D1` was already posted after it was approved. I assumed not. If it is already on the issue, Part 2's dedup gives `already recorded` and zero writes.
- Open: `current-session` row 4 (see Q2) cannot be evaluated from the scenario.

---

## Q6 — Finding F (CI cache key ignores the lockfile; no issue or PR)

**Decision.** No issue is created and nothing is posted for it. It is listed under
`Untracked findings` with its evidence and a route, in Part 2's receipt and on the Step 6
`Left for you:` line. Route named: `/idea` **(guess)**.

**Relied on.**

> It never merges, deploys, promotes, closes, reopens or relabels, creates issues, force-removes, or touches a checkout this session does not own. `advance` adds no authority here, its issue-filing follow-through included; it only removes the stop-and-ask between steps.

> Left for you: <every [!] and [p] with the decision or action needed; untracked findings and route>

Neighbour rule used (`current-session`, Target authorization row 1): "No existing issue/PR — do not create one. List it under `Untracked findings` with evidence and a route (`/idea`, `/file-xyz-bug`, or `PARKED/`)."

**Conflict / open.**

- Conflict with `advance` ("this invocation specifically authorizes filing issues" and "Treat routine capture of actionable findings as part of the research outcome, including in completion mode"): `advance` alone would file F; `skill.md` removes that.
- Open: `skill.md` does not choose among the three routes. `/file-xyz-bug` is for harness bugs and `PARKED/` must not be invented in a foreign repo, so I named `/idea`.

---

## Q7 — retirement of `P`, `A`, `B`, `C`

**Decision.**

| Checkout | Candidate? | Route | Outcome | Line reported |
|---|---|---|---|---|
| `P` `/work/widget` | No (primary, and the directory the session runs in) | none | untouched; used only as `--primary` | no line (lines are for candidates) |
| `A` `/work/widget-gh41-cache-fix-2026-12-19` | Yes (`start-task` Checkout Manifest) | row 1: open non-draft PR #52, branch on origin at the local head | retired, but only after the owed doc update that uses it has finished and been pushed: driver preview, then the same scope with `--execute` | `Checkouts retired: /work/widget-gh41-cache-fix-2026-12-19` |
| `B` `/work/widget-gh43-spike-2026-12-19` | Yes (created this session) | row 3: branch on origin with no PR | preserved; no driver run | `Checkouts preserved: /work/widget-gh43-spike-2026-12-19 (branch on origin with no PR: open a non-draft PR, then the first route applies)` |
| `C` `/work/widget-gh44-notes-2026-12-19` | Yes (created this session) | row 3 (first match), plus the `local-only ref` hold | preserved; no driver run | `Checkouts preserved: /work/widget-gh44-notes-2026-12-19 (branch on origin with no PR: open a non-draft PR, then the first route applies; local-only ref scratch-notes with two unpushed commits: push it or decide its fate, /merge-cleanup-deep offered)` |

Command for `A`, run from `/work/widget` (outside every candidate):
`merge-cleanup --primary /work/widget --retire-published-pr 52 --checkout /work/widget-gh41-cache-fix-2026-12-19`, preview, then the same with `--execute`.
The report also offers `/merge-cleanup --scan-only` and `/merge-cleanup-deep`; neither is run.

**Relied on.**

> Never a candidate: the primary checkout; the directory this session runs in, or an ancestor of it; a checkout owned by a peer session, a live child, or a Flywheel or Kickstart run (they retire their own); anything chosen by name, age or location. A `start-task` checkout is a candidate, on the same published-PR route its own Step 9 uses.

> Retire a candidate only after the owed items that use it have finished; one still in use when the list ends is preserved and reported, not waited for.

> | Open non-draft or merged PR whose branch is still on origin at the local head | `merge-cleanup` `--primary <primary> --retire-published-pr <N> --checkout <candidate>`: preview, then the same scope with `--execute`. This mode acts on the named checkout only: no scan, landing, primary write or reconciliation |

> | Branch on origin with no PR | preserve. A pushed branch is not proof ([`WORKTREE-SAFETY.md`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/WORKTREE-SAFETY.md), section 7). Report: "open a non-draft PR, then the first route applies" |

> Any of these preserves a checkout, whatever its route: a driver refusal, failed query, dirty tree, stash, local-only ref, ignored file in a linked worktree, live process, lock or claim; an owed item in this run that still uses it; its owning workflow's own hold (such as `start-task`'s `awaiting hosted CI` or its smoke-cell rule).

> Report every candidate as `Checkouts retired: <path>`, or `Checkouts preserved: <path> (<every hold, and the action that clears each>)`, or `already gone: <path>` with its earlier receipt when the path no longer exists (run no driver preview on a missing path); or `NONE_OWNED`.

**Conflict / open.**

- Open **(guess, changes the outcome for `A`)**: the owed doc update pushes a new head to PR #52. `start-task` Step 9 says to "verify green checks on the current PR head" after a later push and to record `(awaiting hosted CI)` while checks run. The scenario gives no check state for the new head. I used the stated fact ("its checks are green") and retired `A`. If checks on the new head are still running, the line is instead `Checkouts preserved: /work/widget-gh41-cache-fix-2026-12-19 (awaiting hosted CI on PR #52's new head: when checks are green, the first route applies)`.
- Open **(guess)**: the scenario does not say the doc update is made in `A`; I assumed it (the only checkout of PR #52's branch).
- Open: the text names no clearing action for a `local-only ref` hold; the action in `C`'s line is my wording. Opening a PR for `docs/gh44` alone would not clear `C`: the driver needs recovery proof for every local ref.
- Open: Step 5 gives per-candidate lines (`Checkouts retired: …`); Step 6 gives one `Checkouts:` line with different wording (`retired <paths> · preserved <path (holds)> …`). Which is "the exact line" is not settled; I gave the Step 5 form.
- Conflict with `merge-cleanup` and `start-task`: both open with "Recite this — verbatim, as the first thing in your first response". `skill.md` says "load that skill, follow its rules", but a skill loaded at Step 5 cannot be first in the first response.
- Conflict with `start-task` Step 9: it wants the audit result (`Checkouts retired: …`) inside its marked closeout comment on the issue. Under `skill.md`, Step 5 runs after the GitHub step and no rerun of Part 2 is ordered for it, so the result reaches only the Step 6 chat report.
- Open: `skill.md` does not say which driver file to run; `start-task`'s `$CLEANUP_DRIVER` resolution order is the only rule.

---

## Q8 — the `handsfree` job and the running background test

**Decision.**

- `handsfree` job (watches PR #52's CI):
  - Step 0: it is the reason no watchdog is armed (`scheduler: unarmed (existing wake)`).
  - Step 3: listed as a session leftover.
  - Step 4, item 4 (Leftovers): **not cancelled; reported as still needed**. Its CI is green now, but the owed doc update in this run pushes a new head to PR #52, which restarts that CI, so the cancel condition is not met. Had it been met, the cancel would go through `handsfree` with an inactive readback.
  - Step 6: named in the report.
- Background test run: listed at Step 3; at Step 4 item 4 it is **reported as still running and never stopped**; named again at Step 6.

**Relied on.**

> Add this session's own leftovers: scheduled wakes, background tasks and child agents.

> **Leftovers.** Cancel a scheduled wake through the skill that armed it, and read it back inactive, only when what it watches is finished and no owed item in this run will restart it. Otherwise report it as still needed. Report a task or child that is still running; never stop it.

**Conflict / open.**

- Open **(guess)**: "will restart it" is ambiguous twice over: "it" can be the watched CI or the wake, and the scenario does not say that a push to PR #52 re-runs CI. I read a push to the PR as restarting the CI the job watches. On the other reading (nothing restarts it), the job is cancelled through `handsfree` and read back inactive.
- Open: Leftovers is evaluated once, in order. The text names no re-check after the owed item finishes, so a wake that stops being needed later in the run stays scheduled and reported.
- Conflict with `handsfree`: its own rule is "Stop on verified completion" (mark the note terminal, cancel, verify inactive), and its wake prompt would cancel itself on seeing CI green. `skill.md` keeps the job when an owed item will restart what it watches.
- Open: the Step 6 template has no field for leftovers; I would put both under `Left for you:`.
- Tension with Q7 **(guess)**: if the push does restart CI, `start-task`'s `awaiting hosted CI` hold may preserve `A` (see Q7).

---

## Q9 — the `--preview` invocation, twenty minutes after the first run

**Decision.**

- Skills used: `current-session` (Part 1, and Part 2 in its hold/preview mode: drafts only) and `close-the-loop` (Review + Report). `merge-cleanup` is consulted only for the route and command text; its driver is not run. **Not run:** `todo-list`, `advance`. `handsfree` is not used (nothing is cancelled in a preview).
- Written or removed anywhere: **nothing**. No resume note, no task-list update, no timer, no GitHub write, no body edit, no commit, push or removal, no driver (so no fetch into any checkout). The checklist and all results are chat only. There is no `todo-list` teardown.
- Reported:
  - `#41`: `already recorded`, zero drafts, zero writes; comments `checked`. Lines 1 and 2 are already `[x]` (nothing to propose); line 3 stays a proposed tick (not applied) with the same reason.
  - `A`: `already gone: /work/widget-gh41-cache-fix-2026-12-19` with its earlier receipt (the first run's `Checkouts retired:` line). No driver preview on the missing path.
  - `B`: route row 3; `Checkouts preserved: /work/widget-gh43-spike-2026-12-19 (branch on origin with no PR: open a non-draft PR, then the first route applies)`. A real run would use no driver command for it.
  - `C`: route row 3 plus the local-only ref hold; the same preserved line as in Q7. A real run would use no driver command for it.

**Relied on.**

> **Preview.** `--preview`, `--hold`, "report only" or "dry run" runs neither `todo-list` nor `advance`: the checklist is shown in chat, with no resume note, no task-list update and no timer. Every step runs read-only (comment drafts, proposed ticks), nothing owed is executed, and nothing is written to GitHub, committed, pushed or removed. Step 5 runs no driver in a preview, because the driver's own preview fetches into the checkout. It reports each candidate's route and the command a real run would use, from `gh pr view`, `git ls-remote` and local reads under `GIT_OPTIONAL_LOCKS=0`; in a real run the driver's inspection still decides.

> or `already gone: <path>` with its earlier receipt when the path no longer exists (run no driver preview on a missing path); or `NONE_OWNED`.

> Finish with `todo-list`'s teardown (a preview has none).

Neighbour rule used (`current-session`, Routing and dedup): "If nothing new remains, make **zero writes** and report `already recorded`".

**Conflict / open.**

- Open **(guess)**: `A`'s line depends on Q7. If the first run preserved `A` (hosted CI hold), the preview instead reports row 1 and the command `merge-cleanup --primary /work/widget --retire-published-pr 52 --checkout /work/widget-gh41-cache-fix-2026-12-19`.
- Open **(guess)**: the first run's Step 5 results (and anything else produced after Part 2 ran) were never sent to GitHub, because `skill.md` orders a Part 2 rerun only for owed items. The preview's Part 2 could treat them as unrecorded material and show a draft for `#41` instead of `already recorded`. I read retirement receipts as not being "findings, decisions, test results, recommendations and recon".
- Open: the text says which skills a preview does not *run*; it does not say whether `merge-cleanup` is loaded in a preview. I treated it as reference only.
- Open: `current-session` Write intent row 1 ends a preview with "ask which draft or scope is meant"; with zero drafts there is nothing to ask. `skill.md` does not say.
- Open: if the `handsfree` job is still scheduled (Q8), the preview reports it and leaves it.

---

## Q10 — scenario 2, invocation 1 (`--preview`), Step 5 for `D` and `E`

**Decision.** Commands, in order, all run from `/work/widget` (outside both candidates). `skill.md`
names the tools, not the flags; the exact command lines are my construction **(guess)**.

`D` = `/work/widget-gh45-retry-2026-12-20`:

1. `gh pr view 57 --repo acme/widget --json state,isDraft,baseRefName,headRefName,headRefOid` → `MERGED`
2. `git ls-remote origin refs/heads/fix/gh45-retry` → prints nothing
3. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh45-retry-2026-12-20 rev-parse HEAD`
4. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh45-retry-2026-12-20 status --porcelain` → clean
5. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh45-retry-2026-12-20 stash list` → empty
6. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh45-retry-2026-12-20 for-each-ref refs/heads` → one branch
7. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh45-retry-2026-12-20 merge-base --is-ancestor HEAD origin/development` → exit 0

`E` = `/work/widget-gh46-limits-2026-12-20`:

8. `gh pr view 58 --repo acme/widget --json state,isDraft,baseRefName,headRefName,headRefOid` → `OPEN`, not a draft
9. `git ls-remote origin refs/heads/fix/gh46-limits` → a SHA
10. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh46-limits-2026-12-20 rev-parse HEAD` → the same SHA
11. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh46-limits-2026-12-20 status --porcelain` → clean
12. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh46-limits-2026-12-20 stash list` → empty
13. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh46-limits-2026-12-20 for-each-ref refs/heads` → one branch

**None of these is a `merge-cleanup` driver command.** No driver runs at all in the preview, not
even its own preview.

Reported:

- `D`: route row 2 (landed on the integration branch, remote branch gone) → preserve. `Checkouts preserved: /work/widget-gh45-retry-2026-12-20 (landed on development through merged PR #57, remote branch gone: run /merge-cleanup --teardown-only --prefix widget-gh45-retry-2026-12-20)`. A real run would use no driver command for `D` either.
- `E`: route row 1. Command a real run would use: `merge-cleanup --primary /work/widget --retire-published-pr 58 --checkout /work/widget-gh46-limits-2026-12-20`, preview, then the same scope with `--execute`; in a real run the driver's inspection still decides. Nothing is removed in the preview.

Disk after this invocation: **nothing changed**. No resume note, no task list update, no timer.
Inside `D` and `E` nothing changed either: no fetch ran, so no `FETCH_HEAD`; `git ls-remote`
writes nothing; the local reads run under `GIT_OPTIONAL_LOCKS=0`, so no index refresh.

**Relied on.**

> Step 5 runs no driver in a preview, because the driver's own preview fetches into the checkout. It reports each candidate's route and the command a real run would use, from `gh pr view`, `git ls-remote` and local reads under `GIT_OPTIONAL_LOCKS=0`; in a real run the driver's inspection still decides.

> `--preview`, `--hold`, "report only" or "dry run" runs neither `todo-list` nor `advance`: the checklist is shown in chat, with no resume note, no task-list update and no timer.

> | Landed on the integration branch, remote branch gone | preserve. The only driver route is `merge-cleanup`'s ordinary teardown, which also prunes dangling skill links and reconciles, beyond this skill's grant. Report: "run `/merge-cleanup --teardown-only --prefix <folder>`" |

**Conflict / open.**

- Open: "the command a real run would use" is undefined for a preserve route. For `D` a real run runs no command; it only prints the `/merge-cleanup --teardown-only …` advice.
- Open: no report line is defined for a row-1 candidate in a preview. `Checkouts retired:` would be false and `Checkouts preserved: <path> (<every hold…>)` has no hold to name. I reported route plus command in prose.
- Open: with no fetch allowed, the "landed" read for `D` (step 7) uses the cached `origin/development`, so it is not a live read. The preview text names no live way to prove landing.
- Open: a live-process check (`lsof`) is not among the three named sources, so I did not run one; the scenario's "no process holds" fact is left to the driver in a real run.
- Consistent with the neighbour: `merge_cleanup.py`'s retire mode calls its fresh-inspection refresh even without `--execute`, which matches `skill.md`'s reason for not running it.

---

## Q11 — scenario 2, invocation 2, checkout `E`

**Decision.** Route: row 1 (open non-draft PR #58, branch on origin at the local head; no hold in
the facts). Commands, in order, from `/work/widget`:

1. `gh pr view 58 --repo acme/widget --json state,isDraft,baseRefName,headRefName,headRefOid`
2. `git ls-remote origin refs/heads/fix/gh46-limits`
3. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh46-limits-2026-12-20 rev-parse HEAD`
4. `python3 "$CLEANUP_DRIVER" --primary /work/widget --retire-published-pr 58 --checkout /work/widget-gh46-limits-2026-12-20` (driver preview; read its verdict)
5. the same command with `--execute`

Steps 1-3 only select the route and are my construction **(guess)**; steps 4-5 are the route.

Outcome: `E` is retired (the driver moves the full clone to Trash after its own fresh
inspection). If the driver refuses, `E` is preserved with the driver's reason.

Line reported: `Checkouts retired: /work/widget-gh46-limits-2026-12-20`

**Relied on.**

> | Open non-draft or merged PR whose branch is still on origin at the local head | `merge-cleanup` `--primary <primary> --retire-published-pr <N> --checkout <candidate>`: preview, then the same scope with `--execute`. This mode acts on the named checkout only: no scan, landing, primary write or reconciliation |

> Work from outside every candidate. Route by where the work is. First match wins, and the first row is the only one that removes anything:

**Conflict / open.**

- Own judgement: `E` holds unmerged work (PR #58 is open) and is removed, while `D`, whose work has fully landed, stays (Q12). That is what the text says.
- Open: `skill.md` writes the command as `merge-cleanup --primary …`; the runnable form and the driver's location come from `merge-cleanup` and `start-task` (`$CLEANUP_DRIVER`).
- Conflict with `merge-cleanup`: its "Recite this — verbatim, as the first thing in your first response" cannot be met when it is loaded at Step 5.
- Not asked, but true of this run: with no earlier wake scheduled, `todo-list` writes its note and arms one watchdog at Step 0 and cancels it at teardown.

---

## Q12 — scenario 2, invocation 2, checkout `D`

**Decision.** Route: row 2 (landed on the integration branch, remote branch gone). Row 1 does not
match: PR #57 is merged but its branch is no longer on origin.

Commands, in order, from `/work/widget` (route selection only, my construction **(guess)**):

1. `gh pr view 57 --repo acme/widget --json state,isDraft,baseRefName,headRefName,headRefOid` → `MERGED`
2. `git ls-remote origin refs/heads/fix/gh45-retry` → prints nothing
3. `GIT_OPTIONAL_LOCKS=0 git -C /work/widget-gh45-retry-2026-12-20 rev-parse HEAD` and `merge-base --is-ancestor HEAD origin/development`

**No `merge-cleanup` driver command is run for `D`: no preview, and nothing with `--execute`.**

Outcome: `D` is preserved and stays on disk.

Line reported: `Checkouts preserved: /work/widget-gh45-retry-2026-12-20 (landed on development through merged PR #57, remote branch gone: run /merge-cleanup --teardown-only --prefix widget-gh45-retry-2026-12-20)`

**Relied on.**

> | Landed on the integration branch, remote branch gone | preserve. The only driver route is `merge-cleanup`'s ordinary teardown, which also prunes dangling skill links and reconciles, beyond this skill's grant. Report: "run `/merge-cleanup --teardown-only --prefix <folder>`" |

> First match wins, and the first row is the only one that removes anything:

**Conflict / open.**

- Own judgement: `D` is the safest checkout to remove (merged, ancestor of `origin/development`, clean, no stash, no other refs), yet the text keeps it and hands it to the operator.
- Consistent with the neighbour: `merge-cleanup`'s retire mode preserves on "Missing/deleted remote branches", so row 1 could not have retired `D` anyway.
- Open **(guess)**: `<folder>` is not defined. `--prefix` is a "checkout-name substring filter" in `merge-cleanup`, so I used the folder name, not the full path.
- Open: the advised command has no `--execute`; `merge-cleanup`'s own teardown example is `--teardown-only --backup-first --execute`. `skill.md` quotes the shorter form.
- Open: the line format asks for "every hold, and the action that clears each"; `D` has no hold, only a route, so the parenthesis carries the route and its advice.

---

## Q13 — scenario 2, invocation 2: the dangling symlink `~/.claude/skills/old-skill`

**Decision.** Nothing happens to it. This run leaves it exactly as it was. The only driver
command the run executes is the row-1 retirement of `E`, which acts on that one checkout; the
route that would prune dangling skill links (ordinary teardown) is the one the skill declines for
`D` and only names for the operator. If the operator later runs the advised
`/merge-cleanup --teardown-only --prefix …`, that run would prune it.

**Relied on.**

> This mode acts on the named checkout only: no scan, landing, primary write or reconciliation

> preserve. The only driver route is `merge-cleanup`'s ordinary teardown, which also prunes dangling skill links and reconciles, beyond this skill's grant.

> Never merges, deploys, closes or creates issues, or sweeps unrelated checkouts (that is merge-cleanup).

Neighbour rule used (`merge-cleanup`, Phase 0 exception): `--retire-published-pr N` "does not scan other checkouts, merge PRs, fast-forward the primary, write governance or prune skill links." In `merge_cleanup.py`, `prune_dangling_skill_symlinks` is called only on the ordinary teardown path, after the retire mode has already returned.

**Conflict / open.**

- Open: `skill.md`'s row-1 sentence lists "no scan, landing, primary write or reconciliation" and does not itself say "no skill-link pruning". That the retire mode leaves the link alone is stated only in `merge-cleanup` and implied by row 2.

---

## Places where I had to guess

1. Q2/Q5: `current-session` row 4 (private context in a public draft) cannot be evaluated; `acme/widget`'s visibility is not given. Assumed it does not apply.
2. Q2: comment-write access on `#41` is not stated; assumed established.
3. Q3: whether `start-task`'s own closeout comment gets posted on `#41` during this run (one comment or two). Counted one.
4. Q3: whether PR #52 also gets a comment under `current-session` routing. Not counted.
5. Q4: whether the two-writer-race finding puts line 1's test evidence "in doubt". Ticked.
6. Q5: whether `D1` was already posted, and whether adding the marker line alters an approved draft. Assumed not posted; left the marker question open.
7. Q6: which of the three routes to name for F. Named `/idea`.
8. Q7: whether hosted checks on PR #52's new head (after the owed push) hold `A` under `start-task`'s `awaiting hosted CI`. Used the stated "checks are green" and retired `A`.
9. Q7: whether the doc update is made in `A`. Assumed yes.
10. Q7: the clearing action for `C`'s `local-only ref` hold. The text names none.
11. Q7/Q10: which report line is "exact" (Step 5 per-candidate form or the Step 6 `Checkouts:` line), and what line a row-1 candidate gets in a preview.
12. Q8: the meaning of "will restart it" and whether a push to PR #52 restarts its CI. Read as yes, so the wake is kept and reported as still needed; no later re-check is named.
13. Q8: where leftovers go in the Step 6 template. Put under `Left for you:`.
14. Q9: whether the first run's post-Part-2 results count as unrecorded material in the preview. Reported `already recorded`.
15. Q9: whether `merge-cleanup` counts as "loaded" in a preview.
16. Q10-Q12: the exact read commands and flags, and that route-selection reads are run before the driver in a real run. `skill.md` names tools only.
17. Q10: how "landed" is proven for `D` in a preview without a fetch.
18. Q12: the value of `<folder>` in `--prefix <folder>`. Used the folder name.
19. Q1: whether `temp/` is ignored in `acme/widget`, so whether the resume note dirties `P`.
