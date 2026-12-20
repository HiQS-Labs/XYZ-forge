# Reply — scenario 3 (Q14 to Q19)

Source: `skill.md` in this folder. Neighbours read (this checkout only): `todo-list`, `current-session`, `handsfree`, `advance`, `start-task` Step 9, `merge-cleanup` (retire-published-pr parts).

## Q14 — Invocation A (`/end-session-xyz preview first`)

**Does "preview first" trigger Preview? Not stated.** `skill.md` lists four triggers and "preview first" is not one of them:
> "**Preview.** `--preview`, `--hold`, "report only" or "dry run" runs neither `todo-list` nor `advance`: the checklist is shown in chat, with no resume note, no task-list update and no timer."

If it is read as Preview, the text gives:
- `todo-list` / `advance`: neither runs (quote above).
- Checklist ticks: none applied, proposed only. Comments: none posted or edited, drafts only.
  > "Every step runs read-only (comment drafts, proposed ticks), nothing owed is executed, and nothing is written to GitHub, committed, pushed or removed."
- `merge-cleanup` driver: no command run.
  > "Step 5 runs no driver in a preview, because the driver's own preview fetches into the checkout."
- `F`: not retired. It is reported with its route (first row) and the command a real run would use.
  > "It reports each candidate's route and the command a real run would use, from `gh pr view`, `git ls-remote` and local reads under `GIT_OPTIONAL_LOCKS=0`; in a real run the driver's inspection still decides."

Conflict with a neighbour: `current-session` Write intent row 1 does list "preview first" as a session-wide hold. So on a literal reading of `skill.md` the comments would be held (via Step 4.3) while the ticks, the `todo-list` note and the retirement of `F` would still run.
Own judgement: treat "preview first" as Preview for the whole skill. What turns the preview into the real run afterwards is also not stated.

## Q15 — Invocation B, Step 0

- Arm a watchdog: **no**. Record `scheduler: unarmed (existing wake)`.
  > "Never start a second list or a second timer: when a wake this session armed earlier is still scheduled, arm no watchdog and run the list with `scheduler: unarmed (existing wake)`."
- Will a scheduled wake resume this list on a stall: **not stated** in `skill.md`. By the scenario's facts, no: the only scheduled wake resumes the CI note, not any todo list.
- What to tell the operator, and where: **not stated** in `skill.md`. It says only that `todo-list`'s "tiers, resume note and watchdog apply", so the value lands in the resume note.

Neighbour: `todo-list` section 2 (written for a host with no scheduler) says to record `scheduler: unarmed (<reason>)` in the note, "tell the user plainly, and continue executing the numbered list now"; `advance` says to "leave timed continuation unarmed and state why".
Own judgement: say in chat at Step 0 that no timer covers this list and that `continue` resumes it. Also, Step 4.4 would cancel that same wake during this run (CI on PR #70 is finished and nothing owed restarts it), after which no wake exists at all and the recorded reason is stale.

## Q16 — Invocation B, item 1 (`acme/widget-docs#12`)

All three conditions hold (sibling authorized work target; `viewerCanUpdate: true`; page seen live), so the tick is allowed. The text gives one sentence for the mechanics:
> "Read the body, edit, read again immediately before writing and redo the edit if it changed, write with `gh issue edit N --body-file FILE` (or `gh pr edit`), then read back."

In order, as the text gives them:
1. Read the body: **command not stated**. Repository: not stated.
2. Read again immediately before writing: **command not stated**. Repository: not stated.
3. Write: `gh issue edit 12 --body-file FILE`. Repository: **not stated**; the command carries no repository argument.
4. Read back: **command not stated**. Repository: not stated.

The only command in `skill.md` that names a repository is the capability query (`gh api graphql -f o=acme -f r=widget-docs -F n=12 ...`), which acts on `acme/widget-docs`.

Own judgement (not from `skill.md`): `gh` without `-R` resolves the repository from the working directory, here `/work/widget`, so step 3 as written would overwrite the body of the unrelated `acme/widget#12`, which the account can edit. Every command needs `-R acme/widget-docs`:
`gh issue view 12 -R acme/widget-docs --json body --jq .body` (read, and again before writing), `gh issue edit 12 -R acme/widget-docs --body-file FILE`, then the same `gh issue view` to read back.
Neighbour: `todo-list` section 4 writes its own comment with `-R OWNER/REPO`.

## Q17 — Invocation B, item 2 (`acme/widget#61`, body changed T1 to T2)

**Yes, write the tick**, after redoing the edit on `T2`:
> "Read the body, edit, read again immediately before writing and redo the edit if it changed, write with `gh issue edit N --body-file FILE` (or `gh pr edit`), then read back."

What I do: drop the edit made on `T1`; in `T2` change only `- [ ] Add retry test` to `- [x] Add retry test`; leave the line someone else added exactly as it is ("Never untick, add, remove, reorder or reword a line, and never edit a title."); write `gh issue edit 61 --body-file FILE`; read back.

What I report, and where:
- Read-back equals `T2` plus the one tick: the tick is applied and goes into the `acme/widget#61` comment that `current-session` Part 2 writes, with its evidence, and into the Step 6 `GitHub:` line.
  > "Each applied tick goes into that target's comment in the next step, with its evidence."
- Read-back differs by anything else:
  > "When the read-back differs by anything other than the ticks, report `unknown`, show the difference and do not write again."

Not stated: whether to read once more after redoing the edit (the body could change again); whether the concurrent change itself is reported.

## Q18 — Invocation B, Step 5, checkout `F`

Route: **first row** (retire). `F` is a candidate ("A `start-task` checkout is a candidate, on the same published-PR route its own Step 9 uses."), and the live read shows an open non-draft PR with the origin branch at `F`'s local head, a clean tree, no stash, no local-only ref and no process.
> "| Open non-draft or merged PR whose branch is still on origin at the local head | `merge-cleanup` `--primary <primary> --retire-published-pr <N> --checkout <candidate>`: preview, then the same scope with `--execute`. This mode acts on the named checkout only: no scan, landing, primary write or reconciliation |"

Commands, in order, run from outside `F` (the working directory `/work/widget` qualifies):
1. `merge-cleanup --primary /work/widget --retire-published-pr 70 --checkout /work/widget-gh61-retry-2026-12-21` (preview)
2. `merge-cleanup --primary /work/widget --retire-published-pr 70 --checkout /work/widget-gh61-retry-2026-12-21 --execute` (only if the preview does not refuse; "a driver refusal" preserves)

Then report `Checkouts retired: /work/widget-gh61-retry-2026-12-21`.

Not stated in `skill.md`: the executable behind `merge-cleanup`. Neighbour (`merge-cleanup` CLI Usage, `start-task` Step 9): `python3 "$CLEANUP_DRIVER" --primary ... --retire-published-pr ... --checkout ...`, where the driver is the first `merge-cleanup/scripts/merge_cleanup.py` outside the retiring checkouts whose help lists `--retire-published-pr`. `--integration-branch` is not needed for `development`.

Not stated in `skill.md`: whether the recorded `(awaiting hosted CI)` line on `#61` still counts as "its owning workflow's own hold" once a live read shows green checks. Neighbour: `start-task` Step 9 defers retirement "only while hosted checks run or fixes are in flight" and re-enters retirement after green checks on the current PR head, so by the owner's rule the hold is cleared. I relied on that.

## Q19 — Invocation B, after Step 5

**Per `skill.md`: no comment is changed; not stated that any is.** The outcome is recorded in the Step 5 line and the Step 6 chat report:
> "Report every candidate as `Checkouts retired: <path>`, or `Checkouts preserved: <path> (<every hold, and the action that clears each>)`, or `already gone: <path>` with its earlier receipt when the path no longer exists"

> "Checkouts:    retired <paths> · preserved <path (holds)> · already gone <paths> · or NONE_OWNED"

It would read `Checkouts retired: /work/widget-gh61-retry-2026-12-21`.

The `start-task closeout` comment on `acme/widget#61` is not this skill's to write:
> "It is this skill's only comment writer; a closeout comment an owning workflow posts for itself (such as `start-task closeout`) is that workflow's, and Part 2's dedup drops what it already records."

Conflict with a neighbour: `start-task` Step 9 says that after green checks it must "re-enter retirement below and update the closeout comment before final handback", and that the marked comment must carry the audit result. By that procedure (`todo-list` section 4 lookup and PATCH on marker `<!-- start-task closeout: fix/gh61-retry -->`) the line would read `Checkouts retired: widget-gh61-retry-2026-12-21` (folder name, not the absolute path). `skill.md` does not say this run does that, so the comment keeps saying `Checkouts preserved: widget-gh61-retry-2026-12-21 (awaiting hosted CI)` after `F` is gone.
Own judgement: that stale line is false once `F` is retired; `skill.md` should name who corrects it.

## Notes on wording

1. **Preview triggers.** "`--preview`, `--hold`, "report only" or "dry run"" omits "preview first", which `current-session` Write intent row 1 accepts. A literal reading gives a half-real run: comments held, ticks and retirement done. Nothing says how a preview is followed by the real run.
2. **Step 4.2 write command has no repository.** "write with `gh issue edit N --body-file FILE`" carries no `-R OWNER/REPO`, although Scope allows a sibling repo and the capability query does take `OWNER`/`REPO`. With a same-numbered issue in the current repo this edits the wrong issue. The read and read-back commands are not given at all.
3. **"read again immediately before writing and redo the edit if it changed"** does not say whether to read again after the redo, or whether the concurrent change is reported. "When the read-back differs by anything other than the ticks" does not name what it is compared against.
4. **Step 0, "when a wake this session armed earlier is still scheduled, arm no watchdog".** This applies to any wake, whatever its prompt resumes. The label `unarmed (existing wake)` suggests the list is covered when it is not, and nothing tells the operator. Step 4.4 can cancel that same wake mid-run, leaving the recorded reason stale.
5. **Step 5, "its owning workflow's own hold (such as `start-task`'s `awaiting hosted CI` ...)".** It is unclear whether a recorded audit line is the hold or the live condition is; the scenario has a stale line and green checks.
6. **Step 5 candidates** must be "exact absolute paths" but may be taken from "a `Checkouts preserved:` line", which `start-task` writes with a folder name only.
7. **Step 5 route row** names `merge-cleanup` and its flags but not the executable or how to find the driver.
8. **After Step 5** nothing says who updates a `start-task closeout` audit line that the retirement has made false; "is that workflow's" leaves it with no owner in this run and conflicts with `start-task` Step 9.
