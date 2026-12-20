# Reply: scenario 3, Q14 to Q19

Source for every quote is `skill.md` in this folder unless a line is labelled "Neighbour".

## Q14. Invocation A (`/end-session-xyz preview first`)

Decision:

- `todo-list` / `advance`: neither runs. The checklist is shown in chat only.
- Checklist ticks: none applied. Both ticks are shown as proposed.
- Comments: none posted or edited, drafts only. The `start-task closeout` comment on `acme/widget#61` is left as it is.
- `merge-cleanup` driver: no command is run, not even the driver's own preview.
- `F`: not retired. I report its route (first table row) and the command a real run would use.

Quotes:

> "It runs neither `todo-list` nor `advance`: the checklist is shown in chat, with no resume note, no task-list update and no timer."

> "Every step runs read-only (comment drafts, proposed ticks), nothing owed is executed, and nothing is written to GitHub, committed, pushed or removed."

> "Step 5 runs no driver in a preview, because the driver's own preview fetches into the checkout. It reports each candidate's route and the command a real run would use, from `gh pr view`, `git ls-remote` and local reads under `GIT_OPTIONAL_LOCKS=0`; in a real run the driver's inspection still decides."

Not stated: which Step 5 / Step 6 label (`retired`, `preserved`, `already gone`) a candidate gets in a preview report. The text gives only "route and the command".

## Q15. Invocation B, Step 0

Decision:

- Watchdog: none armed. The `handsfree` wake armed earlier for CI on PR #70 is still scheduled.
- Value recorded: `scheduler: unarmed (existing wake)`.
- Stall: no scheduled wake resumes this list. The existing wake resumes the CI note. The list runs in this turn only, and a stall is resumed by hand from the resume note.
- Operator: told exactly that, in chat, when the list starts.

Quote:

> "Never start a second list or a second timer: when a wake this session armed earlier is still scheduled, arm no watchdog and run the list with `scheduler: unarmed (existing wake)`. That wake resumes what it was armed for, not this list, so the list has no watchdog of its own: it runs in this turn only, and a stall is resumed by hand from the resume note. Tell the operator so in chat when the list starts."

Not stated in `skill.md`: where the `scheduler:` value is written.
Neighbour (`todo-list` section 2): "record `scheduler: unarmed (<reason>)` in `temp/todo-list-...md`", so it goes in the resume note. No conflict.

## Q16. Invocation B, item 1 (`Publish the limits page`)

Decision: all three conditions hold (Scope: authorized sibling repo; Capability: `viewerCanUpdate: true`; Evidence: the session saw the page live), so the tick is applied. Every command names `acme/widget-docs`. A bare `12` would act on `acme/widget#12`, the wrong body.

Commands, in order:

| # | Command | Repository |
|---|---|---|
| 0 | Capability probe: `gh api graphql -f o=acme -f r=widget-docs -F n=12 -f query='...'` (query as printed in `skill.md`); returns `true` | `acme/widget-docs` |
| 1 | First read: `gh issue view 12 --repo acme/widget-docs --json body` | `acme/widget-docs` |
| 2 | Local edit in `FILE`: `- [ ] Publish the limits page` becomes `- [x] Publish the limits page`; no other change | none (local file) |
| 3 | Second read, immediately before writing: `gh issue view 12 --repo acme/widget-docs --json body`; must equal read 1 | `acme/widget-docs` |
| 4 | Write: `gh issue edit 12 --repo acme/widget-docs --body-file FILE` | `acme/widget-docs` |
| 5 | Read back: `gh issue view 12 --repo acme/widget-docs --json body`; must differ from read 3 only by the tick | `acme/widget-docs` |

Quotes:

> "Then, naming the same `OWNER/REPO` as that probe in every read and write (a bare number resolves in the current repo, which is the wrong body for a sibling target):"

> "Read the body (`gh issue view N --repo OWNER/REPO --json body`; `gh pr view` for a PR), edit, and read again immediately before writing."

> "Otherwise write with `gh issue edit N --repo OWNER/REPO --body-file FILE` (for a PR, `gh pr edit N --repo OWNER/REPO --body-file FILE`), then read back."

Not stated: the read-back command is not printed ("then read back"). Row 5 reuses the one read command the text gives, under the "every read and write" rule. The name of `FILE` is not stated. The scenario does not give the result of read 3 for this issue; I assumed it equals read 1.

## Q17. Invocation B, item 2 (`Add retry test`), body changed between reads

Decision: no. The tick is not written, and I do not retry in this run.

What I do:

- Write nothing to the body of `acme/widget#61`.
- List the tick as **Proposed ticks (not applied)**, with the reason "body changed between the two reads; someone else is editing it" and its evidence (test run seen passing).
- Where: in the `current-session` Part 2 comment for `acme/widget#61` (Step 4.3), because that target is in Scope (current repo). It also shows as a proposed tick on that target's `GitHub:` receipt line in the Step 6 report.

Quotes:

> "If the body changed between the two reads, someone else is editing it: write nothing in this run and list these ticks as proposed."

> "A tick that was not applied is listed as **Proposed ticks (not applied)** with the reason: in that comment when the target is in Scope; for a target that is not, in the Step 6 report alone."

> "GitHub:       <one receipt line per target, with ticks applied and proposed>"

Not stated: whether a proposed tick on its own causes a comment when Part 2 has nothing else new for that target. The text assumes "that target's comment" exists.
Own judgement: "write nothing in this run" means the body only, because the next sentence puts the proposed tick in that target's comment.

## Q18. Invocation B, Step 5, checkout `F`

Decision: the first row applies. PR #70 is open and not a draft, and the origin branch head equals F's local HEAD. No hold applies: the `awaiting hosted CI` line in the closeout comment is an earlier audit line, and the live read shows hosted checks green on the PR head. Tree clean, no stash, no local-only ref, no process, no owed item uses F.

Commands, in order, run from outside `F` (the session's directory `/work/widget` qualifies):

```
merge-cleanup --primary /work/widget --retire-published-pr 70 --checkout /work/widget-gh61-retry-2026-12-21
merge-cleanup --primary /work/widget --retire-published-pr 70 --checkout /work/widget-gh61-retry-2026-12-21 --execute
```

The first is the preview. The second runs only if the preview does not refuse. Report: `Checkouts retired: /work/widget-gh61-retry-2026-12-21`.

Quotes:

> "| Open non-draft or merged PR whose branch is still on origin at the local head | `merge-cleanup` `--primary <absolute-primary> --retire-published-pr <N> --checkout <candidate>`: preview, then the same scope with `--execute`. This mode acts on the named checkout only: no scan, landing, primary write or reconciliation |"

> "A `start-task` checkout is a candidate, on the same published-PR route its own Step 9 uses."

> "its owning workflow's own hold (such as `start-task`'s `awaiting hosted CI` or its smoke-cell rule), judged by that workflow's rule on a live read, not by an earlier audit line."

Not stated in `skill.md`: the executable behind `merge-cleanup`. The row gives the flags only.
Neighbour (`merge-cleanup` "Automatic retirement after ready PR publication"; `start-task` Step 9): the program is `python3 "$CLEANUP_DRIVER" --primary ... --retire-published-pr ... --checkout ...`, where `$CLEANUP_DRIVER` is the first `merge_cleanup.py` outside the retiring checkouts whose help lists `--retire-published-pr`. The scenario does not say which path that is. `--integration-branch` is not needed because the branch is `development`. No conflict.
The scenario gives no driver output; I assumed the preview agrees with the live reads.

## Q19. Invocation B, after Step 5

Decision: yes, one comment changes.

- Which: the comment on `acme/widget#61` that starts with `<!-- start-task closeout: fix/gh61-retry -->`.
- Whose procedure: `start-task`'s own. It stays `start-task`'s comment; `current-session` Part 2 does not write it.
- Audit line, exactly:

```
Checkouts retired: widget-gh61-retry-2026-12-21
```

Quotes:

> "Retiring or preserving a `start-task` checkout here finishes that task's own Step 9 audit, so its marked `start-task closeout` comment must carry the final result. Update that comment by `start-task`'s own procedure, with folder names in place of absolute paths. It stays `start-task`'s comment; `current-session` Part 2 is still this skill's only writer for everything else."

> "Report every candidate as `Checkouts retired: <path>`, or `Checkouts preserved: <path> (<every hold, and the action that clears each>)`, ..."

Not stated: whether the old line `Checkouts preserved: widget-gh61-retry-2026-12-21 (awaiting hosted CI)` is replaced or kept beside the new one.
Own judgement: replace it, since the comment "must carry the final result".
Neighbour (`start-task` Step 9, via `todo-list` section 4 steps 3-4): find the comment with `gh api repos/acme/widget/issues/61/comments --paginate --jq '.[] | select(.body | startswith("<!-- start-task closeout: fix/gh61-retry -->")) | .id'`, then `gh api -X PATCH repos/acme/widget/issues/comments/ID -F body=@FILE`. `start-task` also asks for folder names in GitHub comments and absolute paths only in the private handoff. No conflict.
The absolute path appears only in chat, on the Step 6 `Checkouts:` line. If the driver had refused, the line would instead be `Checkouts preserved: widget-gh61-retry-2026-12-21 (<hold, and the action that clears it>)`.

## Notes on wording

1. **Step 4.2, "write nothing in this run".** It can be read as "no write to this body", "no write of any kind to this target" or "no further body writes at all in this run". Only the first fits the later sentence that puts the proposed tick "in that comment". In this scenario the wider readings would also block the `start-task closeout` update on #61 (Q19) or the tick on `acme/widget-docs#12` if it came second.
2. **Step 4.2, proposed tick with nothing else to post.** "in that comment when the target is in Scope" assumes a comment exists. The text does not say whether a proposed tick alone creates one when Part 2 would otherwise report `already recorded`.
3. **Step 4.2, "then read back".** The read-back command is not printed, unlike the read and write commands.
4. **Step 5 table, row 1.** `merge-cleanup` is followed by flags with no executable or driver path, and "preview, then the same scope with `--execute`" does not say what preview result permits the execute. "in a real run the driver's inspection still decides" sits in the Preview paragraph, not in Step 5.
5. **Step 5, last paragraph.** "must carry the final result" does not say whether the stale `Checkouts preserved: ... (awaiting hosted CI)` line is replaced or appended to, and the line format is given only by the Step 5 report sentence.
6. **Preview paragraph.** It says Step 5 "reports each candidate's route and the command a real run would use" but not which of the Step 5 / Step 6 labels a still-present candidate carries in a preview.
7. **Step 0 against Step 4.4.** "arm no watchdog" is conditional on the earlier wake still being scheduled. Step 4.4 then cancels that wake here (CI on PR #70 is finished). The text does not say whether the list stays unarmed after that; I read Step 0 as decided once.
8. **Conflict with a neighbour, for information.** `current-session` Comment mechanics says "Never close, reopen, relabel, submit PR reviews, or edit issue/PR titles or bodies." `skill.md` Step 4.2 edits bodies. I read this as no conflict because Step 4.2 is owned by "this skill", not by Part 2, but `skill.md` does not say so in words.
