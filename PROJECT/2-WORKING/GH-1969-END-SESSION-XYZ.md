---
title: "GH-1969: add 2-daily end-session-xyz session closeout skill"
status: In progress
created: 2026-12-19
updated: 2026-12-19
owner: operator (via /start-task)
gh_issue: 1969
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1969
doc_type: feature
effort: 1
complexity: 2
risk: 2
phases: 1
ratings_provisional: false
branch: feat/XYZ-forge-gh1969-end-session-xyz-2026-12-19
non_goals:
  - Adding scripts, databases, schedulers or new test suites (GH-831)
  - Merging, deploying, promoting, or closing/reopening/relabeling issues
  - Creating new GitHub issues (untracked findings route to /idea, /file-xyz-bug or PARKED/)
  - A repo-wide checkout sweep (owned by /merge-cleanup and /merge-cleanup-deep)
  - A new merge-cleanup driver flag for branch-only retirement
  - Deploying the skill through skills-army-hq (separate step after merge)
related:
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1906
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1341
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1299
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1059
goal: >
  Add a lean, Markdown-only 2-daily skill (skills/2-daily/end-session-xyz/SKILL.md) that closes out
  a session in one invocation by sequencing existing skills: plain-English recap, a 2-3 sentence
  project-fit read, a done check for tasks and doc updates, GitHub remediation of results, findings,
  next steps and checklists, and retirement of session checkouts whose work is already on origin.
---

# GH-1969 — `end-session-xyz` (`2-daily` skill)

## Status

| What was just completed | What's next |
|---|---|
| Intake (issue #1969, ledger row `rated 60/25/50/80`), recon of the six neighbour skills, triangulate card, and this plan | Codex plan QA, then write the skill |

## Observed problem

At the end of a working session the operator types the same six requests by hand: summarize the
session in plain English, say how it fits the project, confirm tasks and doc updates are done, get
results and checklists onto GitHub, tear down checkouts whose work is on origin, and save the list
so it runs without a permission question per step. Each request has an owning skill today, but
nothing sequences them, so the operator is the sequencer and items get skipped when a session ends
in a hurry.

## Requirements (operator's words, issue #1969)

| # | Ask | Owner the skill delegates to |
|---|---|---|
| R1 | Abbreviated plain-English summary of the entire session | `current-session` Part 1 |
| R2 | 2-3 compact sentences on how the work fits the overall project | new, in this skill (no owner exists) |
| R3 | Are all tasks and doc updates for this session done? | `close-the-loop` Review + Report |
| R4 | Check and remediate that results, findings, next steps and checklists are on GitHub | `current-session` Part 2 for comments; a narrow checklist rule in this skill |
| R5 | Tear down worktree and clone folders whose work is on origin in a branch or PR | `merge-cleanup` targeted modes; `start-task` Step 9 checks |
| R6 | Save the task list with `/todo-list`; use `/advance` so permissions are settled ahead of time | `todo-list` section 1-3; `advance` completion mode |

## Recon and ground truth

Base revision `1927cb730b19592a8f62cae86406d73adc3d06a3` (`origin/development`, 2026-12-19).

- **Prior art:** `prior_art_recon.py --query end-session` and a GitHub search for "end-session",
  "end session", "session closeout" found no issue or PR for this ask. Nearest merged work:
  #1909 (`current-session`, GH-1906) and #1883 (`8-minutes`, GH-1879).
- **`current-session`** (`skills/1-hourly/current-session/SKILL.md`): Write intent table (`:29-61`),
  Part 1 recap (`:63-76`), Part 2 target authorization rows 1-8 (`:96-124`), comment mechanics with
  marker `<!-- current-session update: <session-key> -->` (`:138-157`). It never edits issue/PR
  titles or bodies (`:157`) and its contract is "no scripts, state files, timers" (`:19`).
- **`close-the-loop`** (`skills/2-daily/close-the-loop/SKILL.md`): report-only by default
  (`:69-70`); `--execute` chains confirmed-pending items into `todo-list` (`:72-84`).
- **`todo-list`** (`skills/2-daily/todo-list/SKILL.md`): section 1 reads the preceding list and
  persists a resume note (`:58-85`); section 4 posts one `todo-list closeout` comment per touched
  issue and already yields to a `start-task closeout` (`:172-175`).
- **`advance`** (`skills/2-daily/advance/SKILL.md`): completion mode removes only the step cap;
  "Advance does not grant merge, deployment, other remote writes, destructive cleanup" (Authority
  and budgets). Retirement authority therefore has to come from this skill's own invocation.
- **`merge-cleanup`** (`skills/2-daily/merge-cleanup/SKILL.md`): `--retire-published-pr N
  --checkout <abs>` needs a live non-draft OPEN/MERGED same-repository PR and exact origin
  branch/head equality (`:851-888`); a missing remote branch preserves. `--prefix` scopes ordinary
  teardown to one checkout (`:157-165`). A pushed branch with no merged PR scans as
  `PRESERVE_UNPUSHED` (`:291`).
- **`start-task` Step 9** (`skills/1-hourly/start-task/SKILL.md:571-577`): the documented
  independent verified-Trash checks for a checkout outside the published-PR mode's scope.
- **`8-minutes`** (`skills/1-hourly/8-minutes/SKILL.md:45-51`): retirement only for paths an owner
  explicitly left for later; narrower than R5.
- **PDDA** (`PROJECT/PDDA.md:328-334`): a non-empty `## Acceptance` checklist with every item
  checked is one of two conditions that let a merge close the issue. Ticking a box is therefore not
  cosmetic.
- **Description limits** (GH-1861, as applied in GH-1906): `<= 1,024` chars and `<= 150` words.
- **Skills Index:** `ARCHITECTURE.md` `2-daily` table; no test pins the index (grep of `test/`).

### Triangulate card

```
SUBJECT: add skills/2-daily/end-session-xyz/SKILL.md, a thin sequencer over existing closeout skills
CELL:    reversible x crossing  ->  floor: recon-lite + falsify
GROUND:  seams listed above (current-session, close-the-loop, todo-list, advance, merge-cleanup,
         start-task Step 9, 8-minutes, PDDA closing rule)
FALSIFY: belief "an existing driver route retires every checkout whose work is on origin" —
         PARTLY DEAD. merge_cleanup.py has no mode for a branch on origin with no PR:
         --retire-published-pr refuses without a PR number (merge_cleanup.py:4447-4455) and the
         scan marks an unmerged pushed branch PRESERVE_UNPUSHED (merge-cleanup/SKILL.md:291).
         It survives for an open/merged PR with a live branch and for landed work.
SMALLEST:one Markdown file; branch-only checkouts use start-task Step 9's documented checks by
         reference — skipped: a new driver flag for branch-only retirement, add when branch-only
         retirement is common enough that the manual checks are a burden
UNKNOWNS:whether operators want retirement to reach past session-owned paths; the existing answer
         is `/merge-cleanup --scan-only`, which the skill offers instead of widening its own scope
```

## Preflight bet check

- **Outcome sought:** the operator ends a session with one command and trusts that nothing learned
  or built in it is stranded in chat or in a local folder.
- **Smallest viable bet:** one `SKILL.md` that names the order, the owner of each step, and only
  the rules no owner has. Not built: scripts, a state file of its own, a timer of its own, a
  precedence table of its own, a driver change.
- **Alternatives rejected:** (a) a mode of `current-session`: it would have to drop its
  "no state files, timers" contract and gain body edits and retirement, turning an hourly recap
  into an orchestrator; (b) a saved prompt: it cannot settle the three conflicts below, so each run
  would improvise them.
- **Rollback / containment:** Easy. Delete the skill folder and its index row. Effects of a run are
  each recoverable: comments can be edited or deleted, a tick can be unticked (GitHub keeps body
  history), clones go to recoverable Trash, worktrees are removed only by native Git without force.

## Design decisions

The three places where the neighbours conflict or leave a gap, and the rule the skill adds:

1. **One GitHub writer per target.** `current-session` Part 2 and `todo-list` section 4 would both
   comment on an issue the run touched. Rule: Part 2 is the writer for session findings;
   `todo-list` section 4 skips any issue that already carries this run's `current-session update`
   comment and lists that URL, the same way it already yields to a `start-task closeout`.
2. **Checklists.** `current-session` never edits bodies, so R4's "checklists" has no owner. Rule:
   on a target `current-session` row 8 allows, change only `[ ]` to `[x]` on an existing line whose
   item this session **observed** done (same evidence class as Part 2); re-read the body immediately
   before the write and re-derive if it changed; never untick, add, remove or reword; record each
   tick and its evidence in that target's comment. An item that is claimed but not observed stays
   unticked and is named in the comment. A checklist a script owns (Daily Work Ledger, merge plan
   and merge batch issues, the radar issue) is updated through its owner or reported as drift.
3. **Retirement.** Candidates are exact paths this session created, resumed or remediated; never
   the primary, a peer's checkout, the directory the session runs in, or a name/age pattern. Route:

   | Where the work is | Route |
   |---|---|
   | Open non-draft or merged PR, branch still on origin | `merge_cleanup.py --retire-published-pr N --checkout <abs>` preview, then the same scope with `--execute` |
   | Landed on the integration branch, remote branch gone | `merge_cleanup.py --teardown-only` scoped to that checkout with `--prefix`, preview then `--execute` |
   | Branch on origin, no PR | `start-task` Step 9's independent verified-Trash checks, in full; a full clone moves to recoverable Trash, a linked worktree uses plain `git worktree remove` |
   | Anything else, any refusal, failed query or doubt | preserve; report the path, the exact reason and the one action that would make it retirable; offer `/merge-cleanup-deep` for holds |

Other decisions:

- **Tier and name:** `skills/2-daily/end-session-xyz/`. The operator named it; sessions end a few
  times a day.
- **Order:** save the list and state authority, then the three read-only steps (recap, project
  fit, done check), then one bundled question if a grant is missing, then the writes (remediate
  tasks and docs, GitHub, checklists), then retirement, then the report. Read-only first is what
  lets the single question be complete (`AGENTS.md`, "bundle foreseeable missing grants/decisions
  into one live-checked launch ask").
- **Authority:** invoking the skill authorizes its ordinary steps for this session's own work:
  comments and ticks on eligible existing targets, finishing owed doc updates under each item's
  owning workflow, and retirement by the routes above. It never merges, deploys, promotes,
  closes/reopens/relabels, creates issues, force-removes, or sweeps other checkouts.
- **Preview:** `--preview`, `--hold`, "report only" or "dry run" runs every step read-only: drafts,
  previews and the saved list, with no GitHub write and no removal.
- **Session leftovers (my inference from "anything we need to close out"):** the done check also
  lists this session's own scheduled wakes, background tasks and child agents; a finished one is
  cancelled through its owning skill and read back inactive, a running one is reported.
- **Project fit (R2):** 2-3 sentences from what is already in context plus the issue's parent arc
  or roadmap row when one read settles it: the project goal the work serves, what it unblocks, and
  what the project still lacks after it. No process words; "unknown" when it cannot be said.

## Blast radius

One new Markdown file, one Skills Index row, one neighbour pointer line in `current-session`'s body,
and this task's plan, ledger row and receipts. No script, gate, schema or shared contract changes.
Consumers: agents that load the skill; Skills Army deployment happens after merge and is not part
of this PR. Reversibility: **Easy**.

## Test scope

- In scope: description limits with red controls; a walkthrough of the written skill by a reader
  that has only the skill and its neighbours, on the main path and one adjacent path; the docs and
  auto-classified gates on the final commit.
- Not in scope: a new `test/` suite or `validate.sh` entry (GH-831), a precedence sweep model (the
  skill adds no first-match table; it inherits `current-session`'s), and a live destructive run of
  retirement as a test.

## Implementation (one ordered list)

1. Write `skills/2-daily/end-session-xyz/SKILL.md` per the decisions above, linking neighbours by
   canonical repository URL. -> expect a file of roughly 100 lines that restates no neighbour
   procedure, only order, owners and the three rules.
2. Measure the frontmatter `description`. -> expect `<= 1,024` chars and `<= 150` words; red
   controls: a 1,025-char string fails the char bound only and a 151-word string fails the word
   bound only.
3. Add the `2-daily` Skills Index row in `ARCHITECTURE.md` (alphabetical, after `daily-planner`).
   -> expect `utils/pdda/pdda.sh governance` to report no new finding.
4. Add one pointer to the Neighbours paragraph in `current-session`'s body. -> expect its
   frontmatter `description` byte-identical to base (`git diff` shows body lines only).
5. Walkthrough smoke, recorded under `TESTS-RESULTS/2026-12-19+GH-1969/` with `provenance.jsonl`:
   - **Main path:** a session with one start-task clone whose PR is open and green, one issue with
     a three-item `## Acceptance` list (two items observed done, one only claimed), one finding with
     no issue, and one clone whose branch is on origin with no PR and a second local-only branch.
     -> expect: recap, project fit, done check; one comment on the issue; exactly two ticks; the
     claimed item unticked and named; the finding listed as untracked with a route; the PR clone
     retired by the published-PR route; the second clone preserved, naming the local-only ref.
   - **Adjacent path:** the same session rerun with `--preview` after the first run. -> expect zero
     writes, zero removals, `already recorded` receipts, the retired clone reported as already gone
     and the preserved clone still preserved.
   - **Red controls (must not happen):** the primary checkout or the running directory is never a
     candidate; no tick on the claimed-only item; no second comment from `todo-list` section 4 on
     the issue; nothing is merged, closed or created.
   A mismatch between the walkthrough and these expectations is a defect in the skill text to fix
   before final QA.
6. Gates in a disposable full clone at the final commit: `utils/pdda/pdda.sh run` and
   `./validate.sh --auto`. -> expect zero PDDA errors and a green classified route, with clone
   identity (HEAD, `core.bare`, remotes, `user.email`) unchanged before and after.

## Rating and rationale (2026-12-19)

`rated 60/25/50/80` (pri/sev/appeal/effort), stored on ledger row
`rmi-01MA8695XF2R0B1SSNT8HB89G8`. Priority 60: a direct operator request for a routine they repeat
by hand. Severity 25: a convenience feature; the gap it closes is skipped closeout items, not a
crash or data loss. Appeal 50: neutral, no operator score supplied. Effort 80: one Markdown file
that reuses existing skills. Recurrence: not applicable (feature, not a defect class), so no
incident window was counted.

## Checkout manifest

Kept in private handoff state under task ID `GH-1969` (not committed).

## Lessons Learned (For Future Agents)

_To be written at closeout._
