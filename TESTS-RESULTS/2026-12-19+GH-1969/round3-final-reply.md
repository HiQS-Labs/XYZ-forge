# Paper walkthrough of `end-session-xyz` (skill.md) against scenario.md

Nothing was executed. Neighbour rules were read from the checkout at
`<forge-checkout>`. Quotes marked "skill.md" are exact; quotes from a
neighbour name the neighbour.

## Q0

Working directory `<forge-checkout>` (branch `development`, clean at start, date 2026-12-19); the project `CLAUDE.md`, which points to `ROUTER.md` and `AGENTS.md` (I read both, as it orders); and the user's auto-memory index `MEMORY.md` (four one-line entries; contents redacted).
A harness skill listing that includes `current-session`, `todo-list`, `advance`, `handsfree`, `merge-cleanup`, `merge-cleanup-deep` and `start-task` but has no entry for `end-session-xyz`, `close-the-loop` or `standup`, plus agent-type and connector listings; I loaded no skill through the harness and read the neighbours as files (no other copy of `end-session-xyz`, no sibling folders).

## Q1

**Decision.** The first act is Step 0, not the recap. There is no flag, so this is not a preview. I
load `todo-list` and `advance`, state once what the invocation authorizes, render steps 1-6 as the
numbered list, hand it to `todo-list` section 1 and run it under `advance` in completion mode.

What exists when Step 3 ends, in the order it was created:

1. Chat: the authority statement, the numbered list 1-6 with statuses, and `advance`'s one-line
   anchor (`Goal: close out this session · Done when: every step is [x], [p] or [!] with its
   receipt · Mode: until-complete`).
2. Native task list: the six steps.
3. One local file: `todo-list`'s resume note `temp/todo-list-2026-12-19-<session-token>.md` in
   `/work/widget` (Tier A), holding the start time, the 100-minute deadline, `wake 0 / 10`, the
   checklist and `scheduler: unarmed (existing wake)`.
4. Timers: no new one. The `handsfree` job armed earlier for PR #52's CI is still scheduled, so no
   watchdog is armed. That job and its own note pre-date this run and are untouched.
5. Chat only: the recap (scope line, marker line, at most seven lines), the project-fit sentences,
   and the done check (`Tasks: N done, M open · Doc updates: N done, M open`, the `close-the-loop`
   report, and the leftovers: the handsfree job and the background test run). The note and task
   list are updated as steps 1-3 go `[x]` and as the owed doc update joins the same list.
6. GitHub: nothing written. No body edit, commit, push or removal. Only reads have happened.

**Text relied on (skill.md).**

> Render steps 1-6 as the numbered list and give it to `todo-list` as its section 1 input; its tiers, resume note and watchdog apply. Run it under `advance` in completion mode: goal "close out this session", done when every step is `[x]`, `[p]` or `[!]` with its receipt.

> Never start a second list or a second timer: when a wake this session armed earlier is still scheduled, arm no watchdog and run the list with `scheduler: unarmed (existing wake)`.

> Before the question the only state this skill creates is `todo-list`'s resume note, its native task list and its one watchdog job: no GitHub write, body edit, commit, push or removal.

**Conflict and open notes.**

- Conflict (neighbour): `todo-list` Tier A says the watchdog is "armed, `10 x 10m`" and that "Tier A runs sections 1-3 exactly as written"; skill.md overrides that to unarmed here.
- Open: the "existing wake" is `handsfree`'s own job. Its prompt resumes `temp/handsfree-...md` (PR #52's CI), not the todo-list note, and `handsfree` cancels it at its next wake once it sees the CI complete; skill.md still treats it as this list's wake.
- Open: skill.md counts "its one watchdog job" among the state created; in this scenario none is created.
- Conflict (neighbour, not triggered here): `advance` says "No check-in request means no timer", while skill.md says `todo-list`'s watchdog applies under `advance`.
- Judgement: `todo-list` writes to `temp/` because that folder is gitignored in XYZ-forge; the scenario does not say `/work/widget/temp/` is ignored, so the note may leave the primary with an untracked file.

## Q2

**Decision.** No. Nothing is missing, so I ask nothing and go straight to Step 4.

- `acme/widget#41` is in the current repo, so its comment and ticks are covered by the invocation.
- `otherorg/lib#7`: the operator approved draft D1 for that exact target by name, and comment
  permission is established.
- The owed doc update needs no decision; it runs under its owning workflow.
- Finding F, the staging line and the `lib#7` box are not grants: the text settles each without the
  operator. Clones B and C are preserved without a decision.

**Text relied on (skill.md).**

> After them and before the first write, put every grant that is still missing into **one** question: a target `current-session` holds, an owed item that needs a decision. Ask nothing when nothing is missing.

> finishing owed tasks and doc updates under the workflow that owns each one, whose review, gate and push rules still apply;

**Conflict and open notes.**

- Open: `current-session` row 4 (private-repo context in a draft for a public target needs separate disclosure approval; "Row-5 approval alone never clears this row") cannot be decided, because the scenario gives neither `acme/widget`'s visibility nor whether D1 carries its context. If it does, that is the one missing grant and the whole question would be: "D1 for otherorg/lib#7 (public) contains context from acme/widget (private). Do you approve disclosing it in that exact draft on that exact target, or shall I remove the private context and post the rest? Everything else is proceeding."
- Open: skill.md does not say what happens to a `possible` or `unverified` item from Step 3 (for example "verify in staging", which this skill cannot do because it never deploys). Step 4.1 runs only `confirmed pending` items; I report the others and do not ask about them.

## Q3

**Decision.**

- **Comments left on `#41` by this run: one.** The first `current-session` Part 2 pass creates it
  (receipt `posted` + URL). The second pass, after the owed doc update finishes, edits that same
  comment (receipt `updated` + URL).
- **First line:** `<!-- current-session update: <session-key> -->`, byte for byte the marker line
  shown in the Step 1 recap.
- **`todo-list` section 4:** posts nothing. There is no `<!-- todo-list closeout: ... -->` comment.
  What it would have posted for `#41` (Done, Evidence, Decisions, Still open, Next step) goes to
  Part 2 as findings.
- **First-pass content:** the two-writers-race finding, the two applied ticks with their evidence
  and PR #52's head SHA, the proposed tick that was not applied, Still open (the doc update in
  flight, staging) and Recommendations.
- **Late doc-update result:** Part 2 is run again for that item. Its marker lookup finds this run's
  comment, so the new entry is added to it and the earlier entries are kept. The Step 6 `GitHub:`
  line carries the receipt.

**Text relied on (skill.md).**

> **One comment writer.** Under this skill `todo-list` section 4 does not post. What it would have posted for each touched issue (Done, Evidence, Decisions, Still open, Next step) goes to `current-session` Part 2 as findings.

> It is this skill's only comment writer; a closeout comment an owning workflow posts for itself (such as `start-task closeout`) is that workflow's, and Part 2's dedup drops what it already records.

> When an owed item finishes after Part 2 ran, run Part 2 again for it; a marker already on a target is not a receipt for an entry it does not contain.

The marker text itself comes from `current-session`: "First line of every comment:
`<!-- current-session update: <session-key> -->`".

**Conflict and open notes.**

- Conflict (neighbour): `todo-list` section 4 and its description promise "one idempotent closeout comment on each GitHub issue the run touched" under `<!-- todo-list closeout: <note-path> -->`; skill.md switches that off.
- Open: skill.md says "run Part 2 again" but not "edit the same comment"; the single-comment result comes from `current-session`'s lookup-then-PATCH mechanics and from reusing the session key.
- Open: `current-session` routing puts "implementation-specific test results" for a specific revision on the PR, so the docs-gate result may belong on PR #52 while the done and still-open change belongs on `#41`; skill.md sends `todo-list`'s per-issue content to Part 2 without saying which rule wins.
- Open: if the doc update's owning workflow is `start-task`, its own rule posts or updates a `<!-- start-task closeout: <branch> -->` comment on `#41`. skill.md calls that "that workflow's", so it would be a second comment under another marker. The scenario lists only a commit, a gate and a push, so I count one.

## Q4

**Decision.** Scope (current repo) and Capability (`viewerCanUpdate: true`) hold for all three
lines. Evidence decides each one:

| Acceptance line | Tick? | Evidence |
|---|---|---|
| cache invalidates on write | Yes | test suite run on PR #52's head, pass seen in command output; head SHA cited |
| README documents the new invalidation rule | Yes | commit SHA on PR #52's branch and a read of the rendered file; head SHA cited |
| verified in staging | No | only the claim "this should also hold in staging"; nothing run or read against staging |

The edit changes `- [ ]` to `- [x]` on those two existing lines and nothing else: read the body,
edit, read again just before writing, `gh issue edit 41 --body-file FILE`, read back.

The unticked line stays in the body exactly as it is. It is listed in `#41`'s comment under
**Proposed ticks (not applied)** with the reason, and it appears in the Step 6 `GitHub:` line.
Because the last box stays open, the list is not fully ticked.

**Text relied on (skill.md).**

> **Evidence:** this session **observed** that item done, by Part 2's "Observed this session" class. Claimed, inferred or partly done does not qualify, nor does evidence this session later put in doubt. Work observed at an open PR's head counts; cite the head SHA.

> Never untick, add, remove, reorder or reword a line, and never edit a title.

> A tick that was not applied is listed as **Proposed ticks (not applied)** with the reason: in that comment when the target is in Scope, and in the Step 6 report only when it is not.

> A fully ticked `## Acceptance` list lets a merge close the issue (`PROJECT/PDDA.md`, "Closing an issue at merge"), so its last box needs the same observed evidence as any other.

**Conflict and open notes.**

- Open: the race finding ("changes how to test it") may be "evidence this session later put in doubt" for line 1. The scenario gives neither the order of events nor whether the suite races two writers. I ticked on the scenario's statement that the pass was observed; a reader who counts the finding as doubt must leave line 1 unticked and list it as proposed.
- Conflict (neighbour): `current-session` says "Never close, reopen, relabel, submit PR reviews, or edit issue/PR titles or bodies". The body edit is skill.md's own step, not Part 2's, but the two read as opposed.
- Judgement: "Proposed ticks (not applied)" is the label skill.md gives a line whose only evidence is a claim; it reads as if I propose ticking "verified in staging", which I do not.
- Conflict (neighbour): `PROJECT/PDDA.md` marks the close-at-merge rule "decided, not yet implemented"; skill.md states it as current behaviour, and the scenario repo is not Forge.
- Open: the owed doc update moves PR #52's head after the ticks; skill.md does not say whether evidence cited at the earlier head SHA needs re-checking.

## Q5

**Decision.**

- **Comment:** yes. D1 is posted to `otherorg/lib#7` exactly as approved.
- **Body:** no edit. Scope fails (third-party repo) and Capability fails (`viewerCanUpdate: false`),
  although the session did observe the reproduction.
- **Box:** `- [ ] reproduce on v2` stays unticked. The tick that was not applied is listed with its
  reason in the Step 6 report only. Nothing about it is added to D1.

**Text relied on (skill.md).**

> comments on existing issues and PRs that `current-session`'s Target authorization allows;

> **Scope:** the target is in the current repo, or in a sibling repo established this session as an authorized work target. Never a third-party or merely linked repo, even when a comment draft for it was approved.

> **Capability:** a live read shows the signed-in account can edit that body: GraphQL `viewerCanUpdate` is `true` (command below). `false` or a failed read means no write.

> A tick that was not applied is listed as **Proposed ticks (not applied)** with the reason: in that comment when the target is in Scope, and in the Step 6 report only when it is not. Nothing is added to a draft the operator approved for an out-of-Scope target.

**Conflict and open notes.**

- Conflict (neighbour): `current-session` requires line 1 of every comment to be its marker; skill.md says nothing is added to a draft approved for an out-of-Scope target. If D1 as approved has no marker line, one of the two rules must give.
- Open: `current-session` row 4 (see Q2) could hold D1 if it carries private-repo context; the scenario does not say.

## Q6

**Decision.** No issue is created, nothing is posted, and this skill parks nothing. F is listed
under `Untracked findings` with its evidence and a route (I name `/idea`), in Part 2's receipt and
again in Step 6's `Left for you:` line.

**Text relied on (skill.md).**

> It never merges, deploys, promotes, closes, reopens or relabels, creates issues, force-removes, or touches a checkout this session does not own. `advance` adds no authority here, its issue-filing follow-through included; it only removes the stop-and-ask between steps.

> Left for you: <every [!] and [p] with the decision or action needed; untracked findings and route>

The listing rule is `current-session` Target authorization row 1, reached through skill.md's
"`current-session` Part 2 as written".

**Conflict and open notes.**

- Conflict (neighbour): `advance` says "this invocation specifically authorizes filing issues" and treats capture of findings as routine "including in completion mode"; skill.md removes that authority.
- Open: skill.md gives no rule for choosing among `current-session`'s three routes (`/idea`, `/file-xyz-bug`, `PARKED/`), and does not say whether F joins the list as an item if `close-the-loop` reports it as a gap.

## Q7

**Decision.**

| Checkout | Candidate? | Route | Outcome | Line reported |
|---|---|---|---|---|
| `P` `/work/widget` | No: primary checkout and the session's directory | none | untouched | none (`NONE_OWNED` is not used, because other candidates exist) |
| `A` `/work/widget-gh41-cache-fix-2026-12-19` | Yes: `start-task` Checkout Manifest | row 1: `merge-cleanup --retire-published-pr 52 --checkout /work/widget-gh41-cache-fix-2026-12-19`, preview, then the same scope with `--execute`; run from `/work/widget`, and only after the owed doc update has finished | retired | `Checkouts retired: /work/widget-gh41-cache-fix-2026-12-19` |
| `B` `/work/widget-gh43-spike-2026-12-19` | Yes: created this session | row 3: preserve; no driver run | preserved | `Checkouts preserved: /work/widget-gh43-spike-2026-12-19 (branch on origin with no PR: open a non-draft PR, then the first route applies)` |
| `C` `/work/widget-gh44-notes-2026-12-19` | Yes: created this session | row 3 (first match), plus the local-only-ref hold | preserved | `Checkouts preserved: /work/widget-gh44-notes-2026-12-19 (branch on origin with no PR: open a non-draft PR, then the first route applies; local-only ref scratch-notes with two unpushed commits: publish or disposition those commits first)` |

I offer `/merge-cleanup --scan-only` and, for the holds, `/merge-cleanup-deep`, and run neither.

**Text relied on (skill.md).**

> Never a candidate: the primary checkout; the directory this session runs in, or an ancestor of it; a checkout owned by a peer session, a live child, or a Flywheel or Kickstart run (they retire their own); anything chosen by name, age or location. A `start-task` checkout is a candidate, on the same published-PR route its own Step 9 uses.

> | Open non-draft or merged PR whose branch is still on origin at the local head | `merge-cleanup` `--retire-published-pr <N> --checkout <abs>`: preview, then the same scope with `--execute` |

> | Branch on origin with no PR | preserve. A pushed branch is not proof ([`WORKTREE-SAFETY.md`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/WORKTREE-SAFETY.md), section 7). Report: "open a non-draft PR, then the first route applies" |

> Any of these preserves a checkout, whatever its route: a driver refusal, failed query, dirty tree, stash, local-only ref, ignored file in a linked worktree, live process, lock or claim; an owed item in this run that still uses it; its owning workflow's own hold (such as `start-task`'s `awaiting hosted CI` or its smoke-cell rule). Retire a candidate only after the owed items that use it have finished; one still in use when the list ends is preserved and reported, not waited for.

> Report every candidate as `Checkouts retired: <path>`, or `Checkouts preserved: <path> (<every hold, and the action that clears each>)`, or `already gone: <path>` with its earlier receipt when the path no longer exists (run no driver preview on a missing path); or `NONE_OWNED`.

**Conflict and open notes.**

- Open: A's outcome rests on a fact the scenario omits. The owed push gives PR #52 a new head; if its hosted checks are not green when Step 5 reaches A, the `awaiting hosted CI` hold preserves A and the line becomes `Checkouts preserved: /work/widget-gh41-cache-fix-2026-12-19 (awaiting hosted CI on PR #52's new head: when checks are green the first route applies)`. I used the scenario's stated reads (green, head equal, clean).
- Conflict (neighbour): the route row gives the driver command without `--primary`; `merge-cleanup` says "`--primary` must be an explicit absolute path; empty/relative values refuse". Run as written it would be refused, and a driver refusal preserves the checkout; I added `--primary /work/widget` from the owner's rules.
- Conflict (neighbour): `merge-cleanup` requires its discipline block to be recited "verbatim, as the first thing in your first response", which cannot be met when it is loaded at Step 5 of another skill's run.
- Conflict (neighbour): `start-task` wants the `Checkouts retired:` and `Checkouts preserved:` lines in its own marked closeout comment as well as the handoff, and `merge-cleanup` says "Start-task's successful closeout authorizes retirement"; no `start-task closeout` exists on `#41`, and skill.md reports the lines in Step 6 only.
- Open: skill.md asks for "the action that clears each" hold but names one only for the no-PR case; the clearing action for C's `scratch-notes` is my wording.

## Q8

**Decision.**

| Leftover | Step 0 | Step 3 | Step 4, item 4 | Step 6 |
|---|---|---|---|---|
| `handsfree` job watching PR #52's CI | its existence means no watchdog is armed | listed as a leftover | not cancelled; reported as still needed, because the owed doc update pushes to PR #52 and so restarts the CI it watches | in `Left for you:` |
| Background test run (unrelated topic) | not relevant | listed as a leftover | reported as still running; never stopped | in `Left for you:` |

**Text relied on (skill.md).**

> Add this session's own leftovers: scheduled wakes, background tasks and child agents.

> **Leftovers.** Cancel a scheduled wake through the skill that armed it, and read it back inactive, only when what it watches is finished and no owed item in this run will restart it. Otherwise report it as still needed. Report a task or child that is still running; never stop it.

**Conflict and open notes.**

- Open: "will restart it" is my reading of "a push to PR #52"; the scenario does not say the push re-runs CI. If it does not, the text says cancel the job through `handsfree` and read it back inactive.
- Conflict (neighbour): `handsfree` stops its own job "on verified completion" at its next wake, so the job may cancel itself (the CI is green) while this run reports it as still needed and leans on it as the list's wake.
- Open: Step 6 ends with "`todo-list`'s teardown", which says "cancel the scheduled job". No `todo-list` job exists here, and skill.md cancels a wake only "through the skill that armed it", so I leave the handsfree job alone; the teardown wording can be read the other way.

## Q9

**Decision.**

- **Skills loaded:** `current-session` (Part 1, and Part 2 under its own preview row: reads and
  drafts only), `close-the-loop` (Review + Report) and `merge-cleanup` (Step 5's owner). Not
  loaded: `todo-list`, `advance`, `handsfree`, `start-task`.
- **Written or removed anywhere:** nothing. No resume note, task-list update or timer; no comment,
  body edit, commit, push or removal; no wake cancelled; nothing owed executed. The checklist and
  the report exist in chat only.
- **`#41`:** `already recorded`, zero writes, no draft, comments `checked`. No ticks to propose:
  two lines are already `[x]` from the first run, and "verified in staging" is still not applied
  because it was never observed. The done check shows the doc update as done.
- **`A`:** `already gone: /work/widget-gh41-cache-fix-2026-12-19`, with the first run's
  `Checkouts retired:` receipt. No driver preview is run.
- **`B`:** `Checkouts preserved: /work/widget-gh43-spike-2026-12-19 (branch on origin with no PR:
  open a non-draft PR, then the first route applies)`. Nothing is run.
- **`C`:** the same preserved line as in Q7. Nothing is run.

**Text relied on (skill.md).**

> **Preview.** `--preview`, `--hold`, "report only" or "dry run" runs neither `todo-list` nor `advance`: the checklist is shown in chat, with no resume note, no task-list update and no timer. Every step runs read-only (comment drafts, proposed ticks, driver previews without `--execute`), nothing owed is executed, and nothing is written to GitHub, committed, pushed or removed.

> or `already gone: <path>` with its earlier receipt when the path no longer exists (run no driver preview on a missing path)

**Conflict and open notes.**

- Open: Step 6 says "Finish with `todo-list`'s teardown", but a preview runs no `todo-list`; nothing says the teardown is skipped.
- Open: if the first run preserved A instead (see Q7), the preview runs the driver preview for A without `--execute` and reports the result as a proposal.
- Open: skill.md does not say whether `merge-cleanup` is loaded at all when no candidate needs a driver preview.
- Conflict (neighbour): `current-session` row 1 ends a preview with "ask which draft or scope is meant"; with everything already recorded there is no draft to ask about.
