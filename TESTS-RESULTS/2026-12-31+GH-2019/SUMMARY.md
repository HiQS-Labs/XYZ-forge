# GH-2019 manual verification

`/end-session-xyz` is an instruction file, so these are walkthroughs and live read-only runs. No new
suite (GH-831). Text from T3 threads, Slack and private repos is left out on purpose; only counts,
timings and public facts are kept. Nothing was written to Slack, T3, another repo or a server.

## 1. Live preview of the written step (main path)

Read by the author on 2026-12-31, starting 23:44:50Z, by following Step 5D item by item. Part way
through, the wording was corrected (section 4); the GitHub and thread reads used the corrected text.

| Item | Observed |
|---|---|
| Day | 2026-12-31, America/Los_Angeles, `[08:00Z, next 08:00Z)` |
| T3 threads | First page of 15 of 251 reached past the day. Three threads besides this one were inside it, all read from the tail (`itemCount` 502, 80, 12). All three had a run today. No pending requests |
| T3 sub-sessions | 14 rows with the status filter: this thread, one old top-level failure, 12 children. No child was active, created or settled today, so none was kept. None was opened |
| Other machines | One link, expired on Dec 22: coverage gap |
| Slack | Two public searches: 10 messages from the operator, 18 mentioning the operator, one page each at the default size. Seven threads read. Private channels and DMs not searched |
| GitHub | 300 events, 190 inside the day. 49 named items read live, none failed, 3.8 s with six reads at a time |
| Writes | None. Only list, read, search, GET and GraphQL query calls |

What the live read corrected against older text:

- Two PRs named as failing or pending an hour earlier in the hand trial now had green checks. The step
  listed them by the live state, not the trial's.
- Two PRs still described as open work that morning were already merged.
- One PR reads `APPROVED`, but its only approval is for an older commit, so the step calls it stale.
- One thread's next step was already done on its linked issue.

The base skill (`fe67f4776`) has no `Day` line and no sweep across these sources.

## 2. Fresh-reader walkthrough

A separate agent got the skill text only, no plan and no history.

**Round 1**, at `a7fc7fa3d`, 19 scenarios, with the base skill beside it. Every decision was the intended
one: no flag; `--preview -daily`; `-daily -ledger` with a Slack-only ask; a Dec 28 thread with today's
`updatedAt`; a 960-item thread; four children of different age and state; an expired link; an approval
on head A, then head B, then unreadable; an event page that ends yesterday; no Slack tools; a message
telling the agent to merge and deploy; a bot reminder; private DMs; a finished "next step"; 25 active
threads; nothing left but Day items; a trivially fixable item; two failed reads; 60 automated comments.

**Red control:** for the base skill the reader answered "none" for 14 of the 19, because no sentence
decides them. Base text touches the other five only in part: no-flag and no-save are regressions that hold
there too, 5L "reads GitHub only", "It never merges" covers half of the hostile message, and the closing
line exists without Day items.

**Round 2**, at `85cc77eb1`, a new reader, 15 scenarios on the changed rules. All decided as intended;
no contradiction found inside Step 5D.

**Round 3, red control for the review fixes.** A third reader followed the text before those fixes
(`33515eb7a`) and after them (`1fa6a1f4d`) on the same seven made-up examples:

| Example | Before | After |
|---|---|---|
| Pending question visible in the part read | Row has the count; the question is not called for | Row has the question |
| Pending question older than the part read | Same row; the missing question is not flagged | "question not shown", plus a coverage gap |
| Closed issue, later "failing again" comment | "still open", no unverified mark | "closed, reported again", `not verified` |
| Same issue, since reopened | Open | Open (unchanged, as intended) |
| Queued child from yesterday | Status and link only, yet the report line demands what is open and who acts: contradiction | Status and link |
| Old waiting top-level thread | Link only, yet the same demand: contradiction | Link |
| Issue named in a T3 message, then read on GitHub | Allowed, but contradicts "Nothing it reads goes to GitHub" | Allowed and consistent |

Neither text names the group for a recurring closed item or an old waiting thread. That is left to
the agent.

## 3. Red controls on the two read traps

- **Event order.** `users/LOGIN/events?per_page=100`, pages 1-3, none sorted. Page 1 opens with a Dec 30
  event; pages 1, 2 and 3 hold 83, 77 and 30 of the day's 190 events. Stopping at the first old event
  finds 0 of 190.
- **Thread reads.** During the hand trial, `runLimit: 3` without `afterPosition` returned the first
  messages of the 502-item thread. With `afterPosition: 472` it returned today's.

## 4. What the walkthrough and preview changed

| Found by | Gap at `a7fc7fa3d` | Now |
|---|---|---|
| Live preview | 14 closed health-check issues in a second repo had a newer "failing again" comment. "Drop finished items" would have hidden them | Listed as "closed, reported again", `not verified`; one line per run of like alerts |
| Live preview | 49 items against a cap of 40, with no order | Cap 60; T3 and Slack items first, then PRs, then issues |
| Reader | `LOGIN`, the Slack identity, bare numbers, invalid zone and the group for sub-sessions were unstated | Each stated |
| Reader | This session's own work could be listed twice | Left out when the recap or report covers it |
| Reader | An old top-level thread waiting on the operator was dropped | Kept, as a link |

## 4b. PR review comments, before and after

CodeRabbit raised five minor points on PR #2020. All were valid. A fourth reader followed the text
before (`325d242c8`) and after on six examples:

| Example | Before | After |
|---|---|---|
| Thread with 12 items | Sends a negative `afterPosition`, which the tool refuses | Leaves it out |
| Thread with 502 items | About 472 | About 472 (unchanged, as intended) |
| Issue closed in September; today "failing again", then "thanks" | Only the last comment is read, so it is dropped | Listed as "closed, reported again", `not verified` |
| Issue closed at 2 PM, last comment at 1 PM | Dropped | Dropped (unchanged, as intended) |
| Comment the event feed has not published yet | Not disclosed | Disclosed as a fixed limit |
| Ten minutes gone, one source unread | No time limit | No new read; Step 6 runs; the gap is on the coverage line |

Live check of the first row: a 12-item thread read with `afterPosition: 0` came back without its first
message (position 0). Read without the parameter, it began at position 0. The fifth point was the plan's
status row, now updated. Step 5D was also rewrapped; the words were compared and did not change.

## 5. Text checks

- Description: 982 characters, 150 words (limits 1,024 and 150). Base: 963 and 150.
- `utils/pdda/pdda.sh run`: 0 errors, 158 warnings, none new for this change.

## Not covered

- A whole closeout with `-daily`; only the new step was run.
- A T3 or Slack tool call that never returns. The ten-minute rule stops new reads, but the skill cannot
  end a call the host leaves hanging.
- A linked machine that answers, a kept sub-session, and a run that hits a cap. None existed today;
  the readers decided them from the text.
