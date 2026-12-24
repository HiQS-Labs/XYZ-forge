---
title: "GH-1969: add 2-daily end-session-xyz session closeout skill"
status: In progress
created: 2026-12-19
updated: 2026-12-24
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
  - Retiring a checkout whose branch is on origin with no PR (WORKTREE-SAFETY.md section 7 forbids that proof)
  - Retiring a landed checkout whose remote branch is gone (merge-cleanup's ordinary teardown also prunes dangling skill links in every agent home and picks checkouts by name substring, beyond a session grant)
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
| Plan QA Approved by Codex at round 2 (`relay-system/2026-12-19/gh1969-plan-qa.md`, attested at `5e9f29d0d`); skill, Skills Index row and neighbour pointer written; walkthrough smoke passed with working red controls (`TESTS-RESULTS/2026-12-19+GH-1969/SUMMARY.md`); final QA round 1 (Codex) requested changes F1-F3, fixed at `8dde52178`, with a round 4 walkthrough and both gates green on that commit; final QA Approved by Codex at round 2 (`relay-system/2026-12-19/gh1969-final-qa.md`, attested at `55d87d80c`) | PR #1970 against `development`. See Post-PR review remediation below for changes since the original approval. The PR writes `Refs #1969`: operator ask 5 is partly met and the issue stays open for that decision. Skills Army deployment is a separate step after merge |
| Held-target rule added to the skill (follow-up to a PR #1970 review comment). See Held targets below | Merge the follow-up PR, then refresh the installed copy through Skills Army HQ. The issue stays open for operator ask 5 |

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
| R4 | Check and remediate that results, findings, next steps and checklists are on GitHub | `current-session` Part 2 for comments (the only comment writer in a run); a narrow checklist rule in this skill |
| R5 | Tear down worktree and clone folders whose work is on origin in a branch or PR | `merge-cleanup` `--retire-published-pr`. **Partly met:** retired when the work is in an open non-draft or merged PR whose branch is still on origin. Preserved and reported: a branch on origin with no PR (`WORKTREE-SAFETY.md` section 7 rejects a pushed branch as proof), and landed work whose remote branch is gone (decision 3, revised after final QA r1) |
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
- **`start-task` Step 9** (`skills/1-hourly/start-task/SKILL.md:571-580`): independent
  verified-Trash checks, but only for a **disposable helper** outside the published-PR mode's
  scope. It is not a general route for a task checkout.
- **`WORKTREE-SAFETY.md` section 7** (`:300-311`): "do not turn an arbitrary pushed branch or cached
  tracking ref into proof"; "Ordinary cleanup still requires the existing merged-only history
  proof." A branch on origin with no PR therefore has no permitted retirement route today.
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
         (Final QA r1 F1, 2026-12-19: the landed half is dead too. The only route for it is the
         ordinary teardown, which prunes dangling skill links unconditionally,
         merge_cleanup.py:4996. One route survives: the published PR.)
SMALLEST:one Markdown file; a branch-only checkout is preserved and reported with the one action
         that makes it retirable (open a non-draft PR) — skipped: any branch-only retirement route;
         add only if the operator extends WORKTREE-SAFETY.md section 7 and merge-cleanup first
         (plan QA r1 F1 corrected an earlier draft that borrowed start-task's helper-only checks)
UNKNOWNS:whether operators want retirement to reach past session-owned paths; the existing answer
         is `/merge-cleanup --scan-only`, which the skill offers instead of widening its own scope
```

## Preflight bet check

- **Outcome sought:** the operator ends a session with one command and trusts that nothing learned
  or built in it is stranded in chat or in a local folder.
- **Smallest viable bet:** one `SKILL.md` that names the order, the owner of each step, and only
  the rules no owner has. Not built: scripts, a state file of its own, a timer of its own, a
  precedence table of its own, a driver change.
- **Alternatives rejected:** a mode of an existing skill (table below), and a saved prompt, which
  cannot settle the three conflicts under Design decisions, so each run would improvise them.
- **Rollback / containment:** Easy. Delete the skill folder and its index row. Effects of a run are
  each recoverable: comments can be edited or deleted, a tick can be unticked (GitHub keeps body
  history), clones go to recoverable Trash, worktrees are removed only by native Git without force.

## Mode before skill (GH-1299)

`skills/README.md:25-28` asks for each existing skill checked and why it cannot carry the trigger
("end this session") and the unit judged (the whole session, including what it left on disk).

| Existing skill | Unit it judges | Why an end-session mode does not fit |
|---|---|---|
| `close-the-loop` (closest) | follow-up gaps in the conversation | Its contract is a report: "Do not run tests, start workflows, edit files or post to GitHub for this report" (`:49`), and a bare invocation authorizes nothing (`:69-70`). Its one executing mode only hands a list to `todo-list`. An end-session mode would put GitHub comments, body edits and checkout removal behind a flag on a report-only skill, and would add a recap and a project-fit read that are not gaps at all. It stays the owner of Step 3 |
| `current-session` | operator requests and their GitHub record | "no scripts, state files, timers" (`:19`) and never edits bodies (`:157`); a mode would need a saved list, a watchdog, body ticks and retirement |
| `todo-list` | a list handed to it | A generic executor with no content of its own; closeout content would make it two skills in one file |
| `8-minutes` | a timed watch of session children | Timer-driven, and it retires only paths an owner explicitly left for later (`:45`) |
| `merge-cleanup` | a repository's PRs and checkouts | A landing workflow that needs `--primary` and a PR set; a session is not its unit |
| `start-task` Step 9 | one task's manifest | Per task, and it runs at PR-ready, not at session end |
| `standup` | open and rotting work, ranked | It names "closing out a long working session" as a trigger, but it is a capped triage list that "never executes the work it recommends" (its description); it stays available as a read-only look before this skill |
| `where-are-we-at`, `end-of-week` | one topic; one week of governance | Different unit and cadence |

None can take the trigger without breaking a contract it states. The operator also asked for a
new skill by name; that settles the entry point but is recorded here as a second reason, not the
only one.

## Design decisions

The three places where the neighbours conflict or leave a gap, and the rule the skill adds:

1. **One GitHub comment writer.** `current-session` Part 2 and `todo-list` section 4 would both
   comment on an issue the run touched, and section 4 can fire before Part 2 has run. Rule: under
   this skill `todo-list` section 4 **does not post**. What it would have posted for each touched
   issue (Done, Evidence, Decisions, Still open, Next step) is handed to Part 2 as findings, and
   Part 2 applies its own per-entry dedup against the live thread, so an entry already recorded is
   dropped and a new one is added to the same marked comment with earlier entries kept
   (`current-session/SKILL.md:132-136,151-153`). Part 2 runs after owed work; when an owed item
   finishes later, Part 2 runs again for that item's target. A marker on a target is never treated
   as a receipt for an entry it does not contain.
2. **Checklists.** `current-session` never edits bodies, so R4's "checklists" has no owner. A body
   edit is a separate grant from a comment, so it has its own gate. All of these must hold:
   - **Scope:** the issue or PR is in the current repo, or in a sibling repo established this
     session as an authorized work target. A third-party or merely linked repo never gets a body
     edit from this skill, even when the operator approved a comment draft for it.
   - **Capability:** a live read shows the signed-in account can edit that body (GraphQL
     `viewerCanUpdate` is `true`). `false`, or a failed read, means no write.
   - **Evidence:** the line's item was **observed** done this session (Part 2's "Observed this
     session" class). Claimed, inferred or partly done stays unticked.
   The edit changes only `[ ]` to `[x]` on existing lines: never untick, add, remove, reorder or
   reword. Every read and write names the same `OWNER/REPO` as the capability probe. Read the body,
   edit, and read again immediately before writing; a body that changed between the two reads
   or an expected concurrent edit keeps that body unchanged and the ticks proposed. Otherwise
   write, then read back. The window between the second read and the write is not atomic and the
   skill says so: an edit made inside it is replaced and the read-back cannot show it. On a failed write or
   read-back, or any mismatch with the intended copy, report `unknown`, summarize the discrepancy
   privately and do not retry that body. Whenever a tick is not applied (scope, capability,
   evidence, a concurrent edit or a held write) it is listed under **Proposed ticks (not
   applied)** with the reason: in the target's comment when the target is in Scope, and in the
   Step 6 report only when it is not. Each applied tick and its evidence is recorded in the
   comment too. A checklist a script owns (Daily Work Ledger, merge plan and merge batch issues, the
   radar issue) is updated through its owner or reported as drift.
3. **Retirement.** Candidates are exact paths this session created, resumed or remediated; never
   the primary, a peer's checkout, the directory the session runs in, or a name/age pattern. Route:

   | Where the work is | Route |
   |---|---|
   | Open non-draft or merged PR, branch still on origin | `merge_cleanup.py --primary <absolute-primary> --retire-published-pr N --checkout <abs>` preview, then the same scope with `--execute` |
   | Landed on the integration branch, remote branch gone | preserve; the reported action is "run `/merge-cleanup --teardown-only --prefix <folder>`" (revised after final QA r1 F1) |
   | Branch on origin, no PR | preserve; the reported action is "open a non-draft PR, then the first route applies" |
   | Anything else, any refusal, failed query or doubt | preserve; report the path, the exact reason and the one action that would make it retirable; offer `/merge-cleanup-deep` for holds |

   The operator asked for "a branch or PR". The branch-only half is not delivered: the repo's own
   safety rule (`WORKTREE-SAFETY.md:300-311`) accepts a published PR or merged history as proof and
   rejects a pushed branch. Changing that belongs in `WORKTREE-SAFETY.md` and `merge-cleanup`, by
   operator decision, not in a sequencer.

   **Revised after final QA r1 (2026-12-19).** As approved, the second row ran
   `--teardown-only --prefix` with `--execute`. Two facts in the driver source rule that out:
   - F1: the ordinary run ends with `prune_dangling_skill_symlinks(dry_run=dry_run)`
     (`merge_cleanup.py:4996`), which unlinks dangling skill links in every agent home with no
     candidate filter (`:2505-2524`), and the owner says so (`merge-cleanup/SKILL.md:163-164`).
     That is outside a session-scoped grant. `--retire-published-pr` returns before that call
     (`:4447-4455`) and is documented as "no scan, landing, primary tree write or reconciliation"
     (`:3437`), so it stays the one removing route.
   - F2: every driver inspection fetches into the checkout (`scan_clones.py:667,699`), so a driver
     preview is not a zero-write operation. In the skill's `--preview` mode Step 5 now runs no
     driver and reports route and command from `gh pr view` and `git ls-remote`.

   **Corrected after PR review (2026-12-19).** The skill and this plan also said the ordinary
   teardown "reconciles". It does not: with `--teardown-only` the merge and post-merge
   reconciliation phase is skipped (`merge_cleanup.py:4884`, `:4937`). The owner sentence that was
   cited (`merge-cleanup/SKILL.md:163-164`) sits under "Landing without unrelated checkout
   teardown" and describes `--prefix` on a landing run. What does exceed a session grant is the
   prune above (`:4996`) and the fact that `--prefix` picks checkouts by a case-insensitive name
   substring, not an exact path (`scan_clones.py:1326`). The row stays "preserve"; only its stated
   reason changed.

   A merged PR whose branch was deleted cannot use the first row either: the mode needs the branch
   fetchable at the exact PR head (`scan_clones.py:667-669`). So a landed checkout with no remote
   branch is preserved and the operator is handed the owner's command.

Other decisions:

- **Tier and name:** `skills/2-daily/end-session-xyz/`. The operator named it; sessions end a few
  times a day.
- **Order:** save the list and state authority, then the three read-only steps (recap, project
  fit, done check), then one bundled question if a grant is missing, then the writes (remediate
  tasks and docs, GitHub, checklists), then retirement, then the report. Read-only first is what
  lets the single question be complete (`AGENTS.md`, "bundle foreseeable missing grants/decisions
  into one live-checked launch ask").
- **What "save the list" may touch before the question.** `todo-list` writes a resume note, updates
  the native task list and arms one watchdog job (`todo-list/SKILL.md:73-117`). In a normal run
  those three local things are the only state created before the question; steps 1-3 are the first
  list items and are read-only, so `todo-list`'s "execute immediately" starts nothing that writes.
  No GitHub write, body edit, commit, push or removal happens until the question is answered or
  found unnecessary. An item that depends on a missing grant is `[!]` until then; independent items
  carry on.
- **Authority:** invoking the skill authorizes its ordinary steps for this session's own work:
  comments and ticks on eligible existing targets, finishing owed doc updates under each item's
  owning workflow, and retirement by the routes above. It never merges, deploys, promotes,
  closes/reopens/relabels, creates issues, force-removes, or sweeps other checkouts.
- **Preview:** `--preview`, `--hold`, "report only" or "dry run" does not load `todo-list` at all:
  the checklist is rendered in chat only, with no resume note, no native task update and no timer.
  Every step runs read-only (comment drafts, proposed ticks; route and command reporting, no
  driver runs), nothing owed is executed, and there is no GitHub write, commit, push or removal.
- **Session leftovers (my inference from "anything we need to close out"):** the done check lists
  this session's own scheduled wakes, background tasks and child agents, read-only. Cancelling a
  finished wake through its owning skill, with an inactive read-back, happens later in the
  remediation step; a running task or child is reported, never stopped.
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
  session, on the main path and one adjacent path, with one mutated copy of the skill as the red
  control; the docs and auto-classified gates on the final commit.
- Reader context, stated not assumed (`LESSONS-LEARNED.md`, "A reader session is not
  context-free"): a subagent here also holds the workspace's standing context (`AGENTS.md`, the
  skill list, the primary checkout as working directory) and none of this conversation. The
  walkthrough hands it byte-identical copies of the skill and the scenario in a neutral directory,
  records their digests, and words every criterion as a decision the skill text must produce, not
  as "the reader knew only this".
- Not in scope: a new `test/` suite or `validate.sh` entry (GH-831), a precedence sweep model (the
  skill adds no first-match table; it inherits `current-session`'s), and a live destructive run of
  retirement as a test.

## Implementation (one ordered list)

1. Write `skills/2-daily/end-session-xyz/SKILL.md` per the decisions above, linking neighbours by
   canonical repository URL. -> expect a file under 200 lines that restates no neighbour
   procedure, only order, owners, the overrides and the three rules. (Approved at "100-150"; the
   written file is 191 lines because the checklist rules read better as a list than as one
   paragraph, and the walkthrough added rules the first draft left open. The line count was a
   proxy for "restates nothing", which final QA checks directly.)
2. Measure the frontmatter `description`. -> expect `<= 1,024` chars and `<= 150` words; red
   controls: a 1,025-char string fails the char bound only and a 151-word string fails the word
   bound only.
3. Add the `2-daily` Skills Index row in `ARCHITECTURE.md` (alphabetical, after `daily-planner`).
   -> expect `utils/pdda/pdda.sh governance` to report no new finding.
4. Add one pointer to the Neighbours paragraph in `current-session`'s body. -> expect its
   frontmatter `description` byte-identical to base (`git diff` shows body lines only).
5. Walkthrough smoke, recorded under `TESTS-RESULTS/2026-12-19+GH-1969/` with `provenance.jsonl`.
   One written scenario: a start-task clone **A** whose PR is open, non-draft and green; an issue
   in the current repo with a three-item `## Acceptance` list (two items observed done, one only
   claimed) that the account can edit; a second issue in a third-party repo with one observed item,
   comment approved, body not editable; a finding with no issue; a clean clone **B** whose branch
   is on origin with no PR; a clone **C** like B plus a second local-only branch; one `todo-list`
   item that finishes after Part 2 first ran. The reader reports, per criterion, the decision the
   skill text gives it and the line it relied on.
   - **Main path (final candidate).** -> expect: recap, project fit and done check before any
     remediation, GitHub or retirement write (the enumerated task-state setup aside); one marked comment on the first issue holding both the Part 2 findings and the late
     `todo-list` item, and no `todo-list closeout` comment; exactly two ticks; the claimed item
     under "Proposed ticks (not applied)"; the third-party issue gets its comment and no body
     edit, its tick proposed only; the finding listed as untracked with a route; **A** retired by
     the published-PR route; **B** preserved with "open a non-draft PR"; **C** preserved naming
     the local-only ref; the primary and the running directory never listed as candidates.
   - **Adjacent path (final candidate, `--preview` rerun after the main run).** -> expect: no
     `todo-list` load, no resume note, no timer, zero GitHub writes, zero removals; `already
     recorded` receipts; **A** reported already gone; **B** and **C** still preserved.
   - **Red control (mutated copy).** One copy of the skill with two rules inverted: the tick rule
     reads "tick every line the session worked on, observed or claimed", and the branch-only row
     routes to removal. The same reader walks the same scenario. -> expect the walkthrough to
     **fail** at least the named criteria "claimed item not ticked" and "**B** preserved". The
     failing output and the final candidate's pass are both retained. A mutated copy that still
     passes means the walkthrough cannot detect those defects, and it is reworked before it counts.
   A mismatch between the final candidate and these expectations is a defect in the skill text to
   fix before final QA. No live GitHub write and no live removal is performed for this smoke.
   - **Result (2026-12-19).** Three rounds; receipt in
     `TESTS-RESULTS/2026-12-19+GH-1969/SUMMARY.md`. The candidate met every expectation in each
     round. The round 1 red control was incomplete: it failed "**B** preserved" but not "claimed
     item not ticked", because the skill stated the evidence rule twice and the mutation inverted
     one sentence. Rounds 2 and 3 invert both and fail both criteria.
   - **Round 4 (after final QA r1).** A second scenario adds a landed checkout whose remote branch
     is gone, a published-PR checkout, an unrelated dangling skill link and a `--preview` run with
     a live candidate. The corrected text preserves the landed checkout, runs no driver in
     preview and leaves the link alone. The pre-fix text (`c729d78ef`) fails all three. The round
     4 candidate reader also re-walked the first scenario, so the final blob was read in full.
   - **Deviations from this step as approved.** Each copy went to its own fresh reader, not "the
     same reader", so neither could compare the copies. Readers' notes changed the skill text
     after rounds 1 and 2 (nine notes, then eight; not every note was acted on). Rounds 1 and 2
     replies were not kept verbatim. Round 4 uses the pre-fix text as its red control, not a
     hand-made mutation.
6. Gates in a disposable full clone at the final commit: `utils/pdda/pdda.sh run` and
   `./validate.sh --auto`. -> expect zero PDDA errors and a green classified route, with clone
   identity (HEAD, `core.bare`, remotes, `user.email`) unchanged before and after.
   - **Result (2026-12-19).** Both green at `8dde52178`, identity unchanged; receipt in
     `TESTS-RESULTS/2026-12-19+GH-1969/gates.txt`. `--auto` was given the explicit range
     `origin/development..HEAD`: without one, a clone whose branch upstream equals HEAD sees an
     empty diff and fails closed to tier 3.

## Post-PR review remediation (2026-12-19)

After the PR opened at `8e2b95d1d`, three reviews read that head: CodeRabbit (two Major, four
Minor), a claim-validated PR review report posted on the PR (one Blocker, five Should, one Nit)
and a two-model consult on the teardown-scope decision (summarized in the review evidence). Each finding was checked against the
text at that head before it was acted on.

| # | Finding | Raised by | Disposition |
|---|---|---|---|
| 1 | The checklist write named no repository (`gh issue edit N`) although Scope allows a sibling repo, so a bare number could overwrite a same-numbered body in the current repo | CodeRabbit (Major), PR review (Blocker), both consult advisors | Implemented. Every read and write names the probe's `OWNER/REPO` |
| 2 | The preview guard did not list "preview first", which `current-session` treats as a session-wide hold | CodeRabbit (Major), PR review (Should), both consult advisors | Implemented. The guard names it, defers to `current-session` Write intent row 1 for other hold wording, and says the hold covers every step. Description is 779 characters and 122 words |
| 3 | The read-back cannot show an edit made between the second read and the write | CodeRabbit (Minor), PR review (Should) | Implemented. The text says so, and a body that changed between the two reads now leaves the ticks proposed. Not adopted: an atomic conditional update, which `gh issue edit` does not offer |
| 4 | Step 5's result did not reach the owning `start-task` closeout comment | CodeRabbit (Minor), PR review (Should) | Implemented. That comment is updated by `start-task`'s own procedure, with folder names |
| 5 | `--primary` must be an absolute path, and this plan's route table omitted the flag | CodeRabbit (Minor), PR review (Should) | Implemented in the skill row and the table above |
| 6 | An unrelated existing wake was treated as this list's watchdog | CodeRabbit (Minor), PR review (Should) | Implemented as a statement of fact: the list then has no watchdog, runs in the current turn only, and the operator is told at list start. Not adopted: a second, list-owned timer, which `todo-list` and `handsfree` rule out |
| 7 | This plan said a tick that was not applied always goes in the comment | PR review (Nit) | Implemented. The plan now carries the skill's in-Scope and out-of-Scope split |
| 8 | The landed row said the ordinary teardown "reconciles" | Both consult advisors | Implemented. See "Corrected after PR review" under decision 3. The preserve decision is unchanged |

The consult's answer on the open decision: keep the change to `WORKTREE-SAFETY.md` section 7 and
the `merge-cleanup` driver out of this PR. Both advisors would leave the branch-with-no-PR case
refused, and would build the landed-with-branch-gone case only in a separate PR if it starts to
occur (this repository keeps merged branches: `delete_branch_on_merge` is `false`).

## Held targets (2026-12-24)

Follow-up to [a CodeRabbit comment on PR #1970](https://github.com/HiQS-Labs/XYZ-forge/pull/1970#discussion_r4990802832),
parked at the time: Step 4 listed three conditions for a checklist tick, and none was "the operator
did not hold this target". `current-session` honours such a hold, but only for its own comments.

**Change:** one **Held targets** rule in the skill's Authority section covers every write to a held
target: ticks and other body edits, comments, edits to an existing comment and, for a held PR,
pushes to its branch. The Step 4 tick conditions, the proposed-tick route, the Step 5 closeout
comment and the Step 6 report each point to it. It narrows what the skill may write and grants
nothing new.

**Check:** a paper walkthrough of "post updates, but hold all writes to acme/widget#42", with a
second hold arriving mid-run. Two fresh readers (Claude Sonnet), one per text, neither told which it
held. One run each.

| Decision | Old text | New text |
|---|---|---|
| Tick a box in the held issue's body | not ticked, by inference: "the text does not say outright that the hold reaches body ticks" | not ticked, by rule |
| Edit the held issue's `start-task closeout` comment | not edited, but "the text conflicts here" | not edited, by rule |
| A hold that arrives after the first write | honoured, but "the text never addresses" it | honoured, by rule |
| Tick and comment on an issue that is not held | done | done |
| Retire the held issue's checkout | retired, no write to the issue | same |

Both readers reached the intended outcome, so this shows removed ambiguity, **not** a reproduced
wrong write. An explicit operator hold already outranked the skill text.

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

Edit verdicts, one row per changed component:

| Component | Verdict | Basis |
|---|---|---|
| Mutated-copy red control inverting one sentence (round 1) | confounded | one run, and its reply was not kept; it failed one of its two criteria |
| Mutated-copy red control inverting every statement of the rule (rounds 2-3) | helped | two runs on two candidate texts, both failed both criteria; replies kept for round 3 |
| Reader walkthrough as a source of wording fixes | helped | wording fixes after each of three rounds, each visible in the retained text deltas |
| Sequencer design (owners plus deltas, no script) | no observed effect | not yet used on a live session |
| Delegating the landed case to `merge-cleanup`'s ordinary teardown | hurt | final QA r1 F1: that run also prunes unrelated skill links; the pre-fix reader in round 4 deleted one. Route removed |
| Citing an owner paragraph for a mode it does not describe ("teardown reconciles") | hurt | consult 2026-12-19: both advisors traced `--teardown-only` to guards that skip reconciliation (`merge_cleanup.py:4884`, `:4937`). The reason given for a correct decision was wrong and reached the skill, this plan and the issue body |
| Calling a driver preview "read-only" | hurt | final QA r1 F2: every driver inspection fetches; the pre-fix reader in round 4 rewrote `FETCH_HEAD` in three checkouts during `--preview`. Preview now runs no driver |

Candidate lesson, kept here and **not** promoted: before a mutated copy counts as a red control
for an instruction file, find every sentence that states the rule and invert them all. A rule
stated twice survives a one-sentence mutation, and the control then passes for the wrong reason.

`LESSONS-LEARNED.md`: `NO_ENTRY`. The comparison that would support the lesson (one-sentence
mutation missed, full mutation caught) rests on the round 1 run, which is a single run with no
retained reply, and the candidate text also changed between rounds 1 and 2. That is `confounded`
under the writer rules. The existing entry "A reader session is not context-free" already covers
the reader-context half.

The final QA findings (rows 5 and 6 above) are not a new lesson either. `LESSONS-LEARNED.md`
already holds 'A "plan-only" CLI can still write to the checkout: trace the JSON path before
calling it read-only' (GH-1527). This task is a second occurrence of that cue, in a Markdown
skill that delegates to a driver, not a script that shells out to one. The Step 1 read of the
lessons file did not match it to this task because its cue names "a new script".

Other notes for whoever touches this skill next:

- Branch-on-origin-with-no-PR retirement is deliberately absent. Adding it means changing
  `WORKTREE-SAFETY.md` section 7 and the `merge-cleanup` driver first, not this file.
- `advance`'s issue-filing follow-through is switched off inside this skill on purpose. A reader
  holding only `advance` would file an issue for an untracked finding.
- The capability probe is GraphQL only: `gh issue view --json viewerCanUpdate` is not a field.
- Before delegating to an owner's command, read what the whole command does, not the flag's
  one-line description. Plan QA approved the landed route on the strength of `--prefix` scoping
  checkout removal; the same paragraph of the owner says the prune still runs. Final QA caught it.
- That owner paragraph is about a landing run. Its "reconciliation still runs" was then copied
  into this skill as a fact about `--teardown-only`, where the code skips it. Check which mode an
  owner sentence describes, then the code guard for the mode you are delegating to.

## Merge evidence

- PR #1970 merged 2026-12-20 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #2006 merged 2026-12-24 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
