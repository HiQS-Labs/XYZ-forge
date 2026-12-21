# Paper walkthrough of `skill.md` (end-session-xyz), scenario 2, Q10-Q13

## Standing context I hold besides the four files

- Working directory is the XYZ-forge checkout (`<forge-checkout>`, branch `development`, clean at start). I was given its `CLAUDE.md` pointer and read the openings of `ROUTER.md` and `AGENTS.md`; I also hold a four-line auto-memory index, which I did not use.
- My skill list includes `merge-cleanup`, `merge-cleanup-deep`, `start-task`, `todo-list`, `advance`, `handsfree` and `current-session`. It does not list `end-session-xyz`, `close-the-loop` or `standup`. I invoked no skill and ran nothing that changes state.

Neighbour material I read (read-only): `skills/2-daily/merge-cleanup/SKILL.md` (Phase 0, Phase 6, "Landing without unrelated checkout teardown", "Automatic retirement after ready PR publication"), `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` and `scan_clones.py` (to learn what the two driver commands do), `skills/1-hourly/start-task/SKILL.md` Step 9, `skills/2-daily/advance/SKILL.md` "Authority and budgets", and `WORKTREE-SAFETY.md` "Safety model" and section 7.

Shorthand used below:

- `P` = `/work/widget`, `D` = `/work/widget-gh45-retry-2026-12-20`, `E` = `/work/widget-gh46-limits-2026-12-20`.
- `$DRIVER` = the `merge-cleanup/scripts/merge_cleanup.py` script. `skill.md` writes only `merge-cleanup` followed by flags; I resolved the script the way `start-task` Step 9 does (first driver outside the retiring checkouts whose help lists `--retire-published-pr`).
- Every command is run with `P` as the working directory, which is outside both candidates.

---

## Q10. Invocation 1 (`--preview`), Step 5, for `D` and `E`

### Decision

Both `D` and `E` are candidates, and in a preview I run the route's driver preview for each, without `--execute`. Nothing is removed.

### Commands, in order

| # | Command | A merge-cleanup driver command? |
|---|---|---|
| 1 | `test -d /work/widget-gh46-limits-2026-12-20` | No |
| 2 | `git -C /work/widget-gh46-limits-2026-12-20 rev-parse HEAD` | No |
| 3 | `gh pr view 58 --repo acme/widget --json state,isDraft,baseRefName,headRefName,headRefOid` (returns OPEN, not draft) | No |
| 4 | `git -C /work/widget ls-remote origin refs/heads/fix/gh46-limits` (returns the same SHA as step 2, so row 1 of the route table matches) | No |
| 5 | `python3 "$DRIVER" --primary /work/widget --retire-published-pr 58 --checkout /work/widget-gh46-limits-2026-12-20` | **Yes.** Driver preview, no `--execute` |
| 6 | `test -d /work/widget-gh45-retry-2026-12-20` | No |
| 7 | `git -C /work/widget-gh45-retry-2026-12-20 rev-parse HEAD` | No |
| 8 | `gh pr view 57 --repo acme/widget --json state,isDraft,baseRefName,headRefName,headRefOid` (returns MERGED) | No |
| 9 | `git -C /work/widget ls-remote origin refs/heads/fix/gh45-retry` (prints nothing, so row 1 fails) | No |
| 10 | `gh api repos/acme/widget/compare/development...<D HEAD> --jq .status` (returns `behind` or `identical`, meaning D's HEAD is on `development`, so row 2 matches) | No |
| 11 | `python3 "$DRIVER" --primary /work/widget --teardown-only --prefix widget-gh45-retry-2026-12-20` | **Yes.** Driver preview, no `--execute` |

Said plainly: **yes, two of the eleven commands (5 and 11) are `merge-cleanup` driver commands.** Both are previews. Commands 1-4 and 6-10 are routing reads that `skill.md` does not name; I chose them.

### What I report for each checkout

- `Checkouts preserved: /work/widget-gh46-limits-2026-12-20 (preview: nothing removed; driver preview for PR #58 shows one row, "Would remove verified standalone clone"; cleared by running /end-session-xyz without --preview)`
- `Checkouts preserved: /work/widget-gh45-retry-2026-12-20 (preview: nothing removed; teardown-only preview shows it as the only non-primary row; cleared by running /end-session-xyz without --preview)`

The `D` preview also prints `[DRY RUN] Would remove dangling skill symlink: ~/.claude/skills/old-skill -> <deleted target>`. `skill.md` gives no place for that line; I would put it under `Left for you` as an untracked finding.

### Has anything on disk changed?

**Yes.** No working-tree file, branch, HEAD, stash, checkout or symlink changed, and nothing was written to GitHub, committed, pushed or removed. But Git metadata changed, because both driver previews fetch:

- **Inside `E`:** command 5 runs `git fetch --quiet origin refs/heads/fix/gh46-limits` and `git fetch --quiet origin development`, each twice (first inspection, then the fresh re-inspection). `E/.git/FETCH_HEAD` is rewritten, `refs/remotes/origin/development` can advance, and new objects can be downloaded.
- **Inside `D`:** command 11 runs `git fetch --quiet origin development` twice. `D/.git/FETCH_HEAD` is rewritten, with the same possible ref and object changes.
- **Inside `P`:** command 11 also inspects the primary and runs the same fetch there once, so `P/.git/FETCH_HEAD` is rewritten too.
- Python may also write bytecode caches beside the driver script.

### Text of `skill.md` relied on

> **Preview.** `--preview`, `--hold`, "report only" or "dry run" runs neither `todo-list` nor `advance`: the checklist is shown in chat, with no resume note, no task-list update and no timer. Every step runs read-only (comment drafts, proposed ticks, driver previews without `--execute`), nothing owed is executed, and nothing is written to GitHub, committed, pushed or removed.

> Candidates are exact absolute paths this session created, resumed or remediated, taken from the conversation, a `start-task` Checkout Manifest or a `Checkouts preserved:` line.

> Work from outside every candidate. Route by where the work is. First match wins:

> Report every candidate as `Checkouts retired: <path>`, or `Checkouts preserved: <path> (<every hold, and the action that clears each>)`, or `already gone: <path>` with its earlier receipt when the path no longer exists (run no driver preview on a missing path); or `NONE_OWNED`.

### Conflict notes

- **Conflict with the neighbour's driver:** `skill.md` calls the preview "read-only" and in the same sentence tells me to run "driver previews without `--execute`". Those previews run `git fetch` inside `E`, `D` and `P` (`scan_clones.py`, `published_pr_head` and `classify_local_refs`; `merge-cleanup/SKILL.md` Phase 3 says "after a verified `git fetch origin <integration-branch>`"). The narrower promise ("nothing is written to GitHub, committed, pushed or removed") holds; "read-only" does not.
- **Left open:** the report sentence offers only `retired`, `preserved`, `already gone` and `NONE_OWNED`. None means "would be retired; this was a preview", and a preview is not among the listed holds. My `preserved (preview: ...)` wording is a guess.
- **Left open:** `skill.md` names no command for deciding the route. Commands 1-4 and 6-10 are my own choice.
- **Left open:** `skill.md` has no instruction to surface the driver's "Would remove dangling skill symlink" line.

---

## Q11. Invocation 2, checkout `E`

### Decision

Route 1 (published PR). `E` is retired. I ask no question first, because nothing is missing.

### Commands, in order

1. Routing reads as in Q10 (commands 1-4): the path exists, PR #58 is OPEN and not a draft, and the origin branch head equals `E`'s HEAD.
2. `python3 "$DRIVER" --primary /work/widget --retire-published-pr 58 --checkout /work/widget-gh46-limits-2026-12-20` (preview; shows one row, safe to remove).
3. `python3 "$DRIVER" --primary /work/widget --retire-published-pr 58 --checkout /work/widget-gh46-limits-2026-12-20 --execute`
4. `test -e /work/widget-gh46-limits-2026-12-20` (my own read-back; not named by `skill.md`).

### Outcome

The driver re-inspects `E` after a fresh fetch (live non-draft open PR on `development`, fetched origin head equal to the PR head, the one local ref recoverable from that head, clean tree, no stash, no claim or open handle). It then moves the full clone to Trash as `~/.Trash/widget-gh46-limits-2026-12-20-<pid>` and exits 0. PR #58 stays open and unmerged, and its branch stays on origin. This driver mode does not scan other checkouts, touch the primary's tree or prune skill symlinks.

### Exact line reported

`Checkouts retired: /work/widget-gh46-limits-2026-12-20`

### Text of `skill.md` relied on

> | Open non-draft or merged PR whose branch is still on origin at the local head | `merge-cleanup` `--primary <primary> --retire-published-pr <N> --checkout <candidate>`: preview, then the same scope with `--execute` |

> - retiring session checkouts by the Step 5 routes.

> Ask nothing when nothing is missing.

> Report every candidate as `Checkouts retired: <path>`, or `Checkouts preserved: <path> (<every hold, and the action that clears each>)`, or `already gone: <path>` with its earlier receipt when the path no longer exists (run no driver preview on a missing path); or `NONE_OWNED`.

### Conflict notes

- **No conflict on the route:** `merge-cleanup/SKILL.md` ("Targeted PR-ready retirement exception") and `WORKTREE-SAFETY.md` section 7 ("Published task closeout") describe the same command and the same proof.
- **Scope difference with the neighbours:** both neighbours frame this mode as a `start-task` checkout's closeout ("Start-task's successful closeout authorizes retirement of its own task checkout"). `skill.md` applies it to any checkout the session created. Scenario 2 does not say `E` came from `start-task`.
- **Left open:** whether Invocation 1's driver preview already counts as the row's "preview". I ran the preview again.
- **Left open:** `skill.md` has two report shapes, the Step 5 line (`Checkouts retired: <path>`) and the Step 6 block (`Checkouts:    retired <paths>`). I gave the Step 5 line; in the Step 6 block it folds into `Checkouts:    retired /work/widget-gh46-limits-2026-12-20, /work/widget-gh45-retry-2026-12-20`.
- **Left open:** the order of `E` and `D` inside Step 5 is not stated. I took `E` first.

---

## Q12. Invocation 2, checkout `D`

### Decision

Route 2 (landed, remote branch gone). Row 1 does not match: PR #57 is merged, but its branch is not "still on origin". `D` is retired, and **yes, a driver command is run with `--execute`.**

### Commands, in order

1. Routing reads as in Q10 (commands 6-10): the path exists, PR #57 is MERGED, `ls-remote` prints nothing, and `D`'s HEAD is on `development`.
2. `python3 "$DRIVER" --primary /work/widget --teardown-only --prefix widget-gh45-retry-2026-12-20` (preview). It shows the primary row plus `D` as the only non-primary row, marked safe to remove. It also prints `[DRY RUN] Would remove dangling skill symlink: ~/.claude/skills/old-skill -> <deleted target>`.
3. `python3 "$DRIVER" --primary /work/widget --teardown-only --prefix widget-gh45-retry-2026-12-20 --execute` (**run with `--execute`**, because the preview met the row's condition).
4. `test -e /work/widget-gh45-retry-2026-12-20` (my own read-back; not named by `skill.md`).

### Outcome

The driver passes its primary-readiness gate (assuming `P` is on `development` and clean), re-inspects `D` after a fresh fetch, and moves the full clone to Trash as `~/.Trash/widget-gh45-retry-2026-12-20-<pid>`. The same run then prunes dangling skill symlinks, which deletes `~/.claude/skills/old-skill` (see Q13).

### Exact line reported

`Checkouts retired: /work/widget-gh45-retry-2026-12-20`

### Text of `skill.md` relied on

> | Landed on the integration branch, remote branch gone | `merge-cleanup` `--primary <primary> --teardown-only` with a `--prefix` naming that checkout: preview first. `--prefix` is a substring, not a path, so run `--execute` only when the preview shows the candidate as the only non-primary row |

> Work from outside every candidate. Route by where the work is. First match wins:

> - retiring session checkouts by the Step 5 routes.

### Conflict notes

- **Conflict with the neighbour:** `merge-cleanup/SKILL.md` says of `--prefix`: "This scopes checkout removal only: normal reconciliation and dangling skill-symlink pruning still run." So this route's `--execute` removes more than the candidate. The test in `skill.md` (candidate is the only non-primary row) does not see that.
- **Conflict with my own judgement:** the preview showed an unrelated deletion before I executed. I would hold `D` as preserved and tell the operator, or ask. The text does not tell me to; it gives the row test and nothing else, so read literally I execute.
- **Left open:** "only when" states a condition that must hold before `--execute`. The text does not say whether other preview output can still stop it.
- **Neighbour rule `skill.md` does not mention:** a `--teardown-only --execute` run is refused unless the primary is landing-ready ("Refuses every executing cleanup when Phase 0 says the primary is not landing-ready"). Scenario 2 does not restate that `P` is clean and on `development`; I assumed it. If it is not, the result is a driver refusal and `Checkouts preserved: /work/widget-gh45-retry-2026-12-20 (driver refusal: primary not landing-ready; make the primary ready, then rerun)`.
- **Left open:** "a `--prefix` naming that checkout" does not say which substring. I used the full folder name. The driver also searches its fixed default roots (not only `/work`) for names containing that substring.

---

## Q13. Invocation 2: what happens to `~/.claude/skills/old-skill`

### Decision

**It is deleted during this run.** It is removed outright with `unlink`, not moved to Trash.

The cause is `D`'s route, not anything `skill.md` says about symlinks. Step 3 of Q12 runs the ordinary driver flow with `--teardown-only ... --execute`. After Phase 6 teardown, that flow calls `prune_dangling_skill_symlinks(dry_run=False)`, which unlinks every dangling symlink under `~/.claude/skills/` (and the matching `~/.codex` and `~/.gemini` skill folders). `E`'s route does not do this: the `--retire-published-pr` mode returns before that code and its neighbour text says it does not "prune skill links". If `E` had been the only candidate, the symlink would be untouched.

`skill.md`'s Step 6 report has no line for this removal, so read literally the operator is not told.

### What I relied on

`skill.md` has no sentence about symlinks. The only `skill.md` text behind this result is the row that makes me run the command:

> | Landed on the integration branch, remote branch gone | `merge-cleanup` `--primary <primary> --teardown-only` with a `--prefix` naming that checkout: preview first. `--prefix` is a substring, not a path, so run `--execute` only when the preview shows the candidate as the only non-primary row |

For what the command does, I relied on the neighbour:

- `skills/2-daily/merge-cleanup/SKILL.md`, "Landing without unrelated checkout teardown": "This scopes checkout removal only: normal reconciliation and dangling skill-symlink pruning still run."
- Same file, Phase 6: "**Symlink Cleanup:** Prunes dangling skill symlinks in `~/.claude/skills/` and `~/.gemini/**/skills/`."
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`: the main flow ends Phase 6 with `prune_dangling_skill_symlinks(dry_run=dry_run)`, and `dry_run` is false under `--execute`.

### Conflict notes

- **Conflict inside `skill.md`'s own framing:** the Authority section says "Invoking this skill authorizes its ordinary steps for **this session's own work**", and the description says it "Never merges, deploys, closes or creates issues, or sweeps unrelated checkouts (that is merge-cleanup)". The symlink is unrelated to this session, but it is not a "checkout", so no sentence literally forbids its removal. The text leaves the case unaddressed while prescribing a command that causes it.
- **Conflict with the neighbour:** `skill.md` treats `--prefix` plus the "only non-primary row" test as enough to keep the run to one checkout. `merge-cleanup/SKILL.md` says `--prefix` does not scope symlink pruning.
- **Conflict with my own judgement:** I would not delete a file in the operator's skill folder as an unannounced side effect of closing a session. The preview in Q12 step 2 shows the line before `--execute`, so the deletion is visible and avoidable.
- **Left open:** whether and where to report the removal. I would put it under `Left for you` as an untracked finding; the text does not require it.
