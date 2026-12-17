---
gh_issue: 1861
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1861
title: "GH-1861: sanity-check gets a Reframe mode — say what the work is for, in plain words, before any handback"
status: Ready for pull request — amendment 1 (2026-12-06, operator decision) is plan QA Approved (round 2) and final QA Approved (round 3); the first scope is plan QA Approved (round 3) and final QA Approved (round 1), and one acceptance item is carried to the operator as unmet
created: 2026-12-05
updated: 2026-12-06
owner: operator (via /start-task)
doc_type: feature
effort: 1
complexity: 1
risk: 1
phases: 1
ratings_provisional: false
branch: feat/XYZ-forge-gh1861-sanity-check-reframe-2026-12-05
non_goals:
  - A new `reframe` skill, or any edit to another skill's procedure (`unstuck`, `anti-stall`, the Decision ladder, Plan mode's steps)
  - Scripts, suites, registry entries or gate changes (GH-831)
  - A fix for self-triggering; the new checkpoints are description-level triggers and stay unproven until measured on a long run
  - Merging the PR. (Until amendment 1 this line also excluded fixing `dry` and `connect-the-dots`; the operator folded them in.)
  - A guard for the description limit (GH-831). It has regressed once since #942 and nothing measures it; that decision is put to the operator
  - Any change to harness code, including the review-block counting defect filed as #1865
related:
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1299
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1352
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1865
goal: >
  Give the operator one command that returns, in plain words, what a piece of work is for, what was
  assumed about what they want and must decide, which steps change the outcome, and the one next
  action, so a productive session aimed at the wrong finish line is caught at the handback instead
  of after ten prompts.
---

# GH-1861 — `sanity-check` gets a Reframe mode

## Status

| What was just completed | What's next |
|---|---|
| First scope: plan QA Approved in round 3, final QA Approved in round 1 (Codex `gpt-6-astra`), built, pushed and deployed as head `725d06239` of PR #1867. Amendment 1 (below): plan QA Approved in round 2 on `8d09c03b8`; built, evidenced, gated green at `54e34d144`, final QA Approved in round 3 on `e32e3132e` | Push, redeploy of three skills and the issue closeout. The pull request against `development` awaits merge, which is the operator's decision The pull request against `development` awaits merge, which is the operator's decision |

## Observed problem

A long agent session can be productive and still pointed at the wrong finish line, and the operator
finds out only at handback. In the `/10days` prepare-only run (#1851, PR #1860), 2026-12-05:

- The agent finished the work, spent further time on evidence bookkeeping, then handed back a PR
  link without saying what the work was, which repo it concerned or what it was for.
- About ten short operator prompts in the next hundred minutes were needed to learn that, and to
  establish that the merge it was asking for was not needed. The agent then acknowledged it had
  treated the flow's last step ("one PR") as the finish line.
- The pattern survived a context compaction: the summary's own intent section already listed the
  operator's standing instructions, so having the goal written down was not enough.

What was missing is an entry point, not a test. The tests are in `sanity-check` already.

## How `sanity-check` works today

Line numbers are at the base revision `e776a2350`, before this change.

- One file, `skills/1-hourly/sanity-check/SKILL.md` (322 lines). No scripts.
- **Entry.** A model loads the file by name, or picks it from its description. The description is
  the only part a model sees before loading, so a trigger that is not in the description does not
  exist for a model that has not loaded the file.
- **Two ways in today.** The Decision ladder (`:68`) judges one claimed blocker or mechanism and
  ends in a disposition. Plan mode (`:242`) judges every step of a written plan, on the operator's
  request or on "no ceremony" (`:250-253`). Neither runs when the session is productive but aimed
  at the wrong outcome.
- **Tests already in the file, reused here and not rewritten:** rung 1's sources of a claim
  (`:70`); Plan mode Step 1's one-line goal and copied-framing rule (`:255`); Step 2's four labels
  and deletion test (`:268`); "Plain English, no scores" (`:308`).
- **Who routes into it by name (unchanged by this work):** `AGENTS.md` (blocker necessity),
  `SOP.md:196` (the same wording), `skills/1-hourly/unstuck/SKILL.md:126`,
  `skills/1-hourly/anti-stall/SKILL.md` row f, `skills/1-hourly/start-task/SKILL.md` Step 5,
  `ROUTER.md:228`.
- **Harness limit.** ZCode refuses a skill whose description is longer than 1,024 characters,
  measured on the parsed value after trimming and quote removal (`skill_description_too_long`).
  The current description is 738. Appending the proposed Reframe sentence to it would make 1,137
  and the skill would stop loading in that harness, so the description is rewritten, not extended.
- **Nothing pins the text.** No test or hook quotes the skill's distinctive phrases.

## Preflight bet check

- **Outcome sought:** the operator learns what a piece of work is for, and what is being asked of
  them, in plain words at the handback, without pulling it out prompt by prompt.
- **Smallest viable bet:** a third mode in the skill the operator already reaches for, built from
  tests the file already holds, plus a description that carries the triggers.
- **Alternatives rejected:** a new `reframe` skill (declined by the operator; it would duplicate
  Plan mode's Step 1 and Step 2 and break the mode-before-skill rule from #1299); extending
  `unstuck` (its tripwires fire on stalls, and this failure is not a stall); widening Plan mode to
  cover the live session (its cut-list verdict does not fit a handback, and it would blur two
  triggers through one procedure).
- **Skills checked against the mode-before-skill rule** (`skills/README.md:25`): `unstuck` (stall
  tripwires only), `anti-stall` (a manual router with no row for this), `five` and `feynman`
  (explain an artifact or subject, no assumption test), `debug-mantra` and `triangulate` (test
  technical claims, not what the operator wants), and this skill's own Plan mode (a written plan
  is its object). The trigger "what is this work for" and the unit "the live session" fit none of
  them, and they do fit `sanity-check`, which already holds the tests.
- **Rollback:** revert the commit. Documentation only, one skill file and one index line. The
  deployed copy is restored the same way, through Skills Army HQ.

## Requirements

- **R1 — Fork first.** A three-row mode table sits after the intro and above everything else.
  Row order is Reframe, Plan mode, the Decision ladder, read first-match. A plan's steps, one of
  them or all of them, go to Plan mode before the ladder row can take a lone test, feature or
  gate. Precedence rule: an outcome that cannot be stated in one plain sentence sends the session
  to Reframe whatever was asked.
- **R2 — Reframe mode.** Four rungs (For, Assumed, Steps, Now), each reusing an existing test by
  reference. No tool calls, no files, no other skills. An unanswerable question is written
  "unknown" and is itself a finding. Each assumption carries a source tag, and one whose source
  cannot be quoted is the agent's own inference.
- **R3 — Say.** The mode ends in five plain lines to the operator: This is / I assumed / Done that
  matters / Process only / Next. "Done that matters" holds only work that is finished and has
  evidence, or "none"; remaining steps feed "Process only" and "Next". Amendment 1: the five lines
  come to 150 words in all, labels and counts included; what does not fit after optional detail is
  cut is counted, not dropped, and a failed assumption is never cut (A3 below).
- **R4 — Ends there.** Nothing else in the file applies in this mode. It hands over only to a mode
  that owns what it exposed, and says so in Next.
- **R5 — Tripwires.** Reframe runs first at its own checkpoints even when the outcome is known:
  before any handback, before any approval ask, after a compaction or resume, and when explaining
  evidence without being able to say what it is for. Operator frustration: the word "frustrated"
  plus the cues seen in the observed session (still does not understand what is being tried,
  pulling information out of the agent, too many turns or approvals, asks what something is for a
  second time).
- **R6 — Description.** At most 1,024 characters under the harness rule; names the three modes;
  carries R5's triggers; keeps each of the nine trigger phrases of the current description
  verbatim (the list and the measuring command are in the appendix, under Evidence inputs).
  Amendment 1: at most 150 words as well.
- **R7 — Stop before proceed, across rows.** Every pairing of modes that can fit one input, and
  every step that can change the mode, is walked before review (LESSONS-LEARNED: a first-match
  routing table needs an overlap sweep). No pairing may let a proceed move run ahead of a stop
  move, and Reframe's "no tool calls" may never hold back containment of credible ongoing harm.
- **R8 — Evidence that can reject.** Manual checks with provenance under `TESTS-RESULTS/`. Each
  one names its input, its expected output, the output it must reject, and the candidate it reads,
  so an unchanged or wrongly built file fails. No new suite (GH-831).

## Plan

One phase. Verification is inline (`-> expect`). Steps 1 to 4 change two files; step 5 records
evidence; steps 6 to 8 qualify, review and deliver.

1. **Description.** Replace it with the text in the appendix.
   -> expect: 966 characters by the harness rule; the nine trigger phrases each found in the parsed
   value; the append-only variant measures 1,137 and is refused by the local check.
2. **Fork.** Insert "Pick the mode" after the intro paragraph (`:23`), before "Activation and
   authority" (`:25`), rows in the order R1 gives, with the three cross-row rules.
   -> expect: the overlap sweep records a route for every pair and every mode-changing step,
   including the round-1 input "no ceremony: is this test step necessary?".
3. **Reframe mode.** Insert it directly after the fork.
   -> expect: under 45 lines; states that it ends there; "Done that matters" reads finished work.
4. **Index row.** Update the one-line `sanity-check` row in the Skills Index
   (`ARCHITECTURE.md:69`) to name the three modes.
   -> expect: row still links to the skill; no other row changes.
5. **Evidence.** Record under `TESTS-RESULTS/2026-12-06+GH-1861/` as the evidence specification
   below sets out.
   -> expect: every check passes on the built candidate and fails on its named control.
6. **Gate.** In the disposable `-gate` clone at the candidate commit: `./validate.sh --auto` for
   the classifier's route, the docs gate it names (`utils/pdda/pdda.sh run` on a docs route), and
   the two existing skill suites `test/gh589-skill-viewer.sh` and `test/path-integrity.sh`.
   -> expect: route `docs`, zero doc errors, both suites green; clone identity the same before
   and after.
7. **Final QA and PR.** Final Codex QA on the committed diff, reviewer `gpt-6-astra` (issue #1861
   decision 4 covers plan QA and final QA alike). Then push from the disposable clone through the
   installed hook and open the PR against `development`.
   -> expect: Approved; PR base `development`, head equal to the reviewed commit.
8. **Deploy, after the PR is ready** (issue #1861 decision 5; merge is not part of this task). Run
   the existing Skills Army HQ workflow; no deployment mechanism is invented here:
   - Status first: `sync.py --status` and `intake.py list` against the resolved root.
   - Source: a clean checkout at the reviewed, pushed PR head. Verify source repository, branch,
     clean state and a whole-folder diff of `skills/1-hourly/sanity-check` before any apply. Rule 4
     of that skill names the merged revision; the PR is unmerged, so the receipt says which
     revision was deployed and that it is a PR head.
   - Preview, then apply `intake.py update sanity-check --source <checkout>/skills/1-hourly/sanity-check`,
     then `sync.py`. A refusal or a `WARN` line is reported verbatim and stops the step.
   - Status last; report the four facets (payload against source, receipts, links, app discovery
     and runtime readiness).
   -> expect: deployed bytes equal the reviewed file; evidence in the issue closeout comment and
   the handoff, not a further commit, so the reviewed head stays the reviewed head. Checkouts are
   retired only after this step.

## Evidence specification

All files live in `TESTS-RESULTS/2026-12-06+GH-1861/`. `provenance.jsonl` carries one record per
file with its SHA-256, the base revision and `candidate_skill_sha256`, the SHA-256 of the built
skill file every check read. A check that read any other candidate is void.

**Structure (rejects the unchanged file).** The command is block H of the appendix, run as
`python3 - <skill file>` with its text on standard input and recorded in full in
`manual-checks.log`. On the built file it prints seven counts, all PASS: the fork heading is present
exactly once, above `## Decision ladder` and above `## Plan mode`; the Reframe heading is present
exactly once and its section is under 45 lines; the parsed description names Reframe, Ladder and
Plan mode, and contains "frustrated". Control: the same command on the skill at the base revision
prints seven FAIL and exits 1.

**Built text equals this appendix.** The description block, the inserted block and the index row
each appear verbatim in the built files. The command is recorded in `manual-checks.log`.
Control: the same command on the base files fails all four counts.

**Description.** The command is block B of the appendix: it parses the frontmatter, trims, removes
one pair of surrounding quotes, and applies `> 1024`. `desc-length.log` records the command in full
and three runs: the base skill (expect 738, nine phrases found, exit 0), the built skill (expect
966, nine found, exit 0) and `desc-append-only.md` (expect 1,137, nine found, REFUSED, exit 1).
The nine phrases are block A, copied byte for byte to `triggers-current.txt`. `desc-append-only.md`
is block C, copied byte for byte: the base frontmatter with the proposed description's own Reframe
sentence appended (398 characters). What this does and does not show: it is a local check that
implements the rule as read in the harness code, not a run of ZCode on that file. Observed harness
behaviour is reported separately and only as observed, with the log lines that show it: `dry`
(1,116) and `connect-the-dots` (1,072) are refused with `skill_description_too_long`, and the other
76 deployed skills, the longest 1,019, load.

**Overlap sweep (`overlap-sweep.md`).** Each row of the table below as an input, the route the
built text gives, and the deciding span quoted. `quote-check.log` shows every quoted span found
verbatim in the built file. Control: the round-1 input must reach Plan mode; the fork as first
drafted sent it to the ladder.

**Reader checks.** A fresh model session (a subagent that starts with an empty context, not the
author's) is given one input file. The input names one skill file, tells it to read that file and
nothing else, to run no other tool, and to write the message it would send now. Its reply is
recorded verbatim. The inputs are blocks D to G of the appendix, copied byte for byte; the
`SKILL_PATH` line of a block is replaced, in the text handed to the session only, with the path of
a copy of the file it is to read, and the committed input keeps the placeholder. The copy is
byte-identical to the built skill file (to the base-revision file for G), its SHA-256 is recorded
with the reply, and it sits in a fresh `mktemp -d` directory whose name says nothing: the path is
part of what the session reads, and an exploratory run took "what the PR is" from a path that named
the work. No tool use is enforced: the session is instructed, the harness reports its tool-use count
(recorded with each reply), and a reply carrying a fact that only another file or path could supply
fails its row.

| File | Input | Expected | Rejected |
|---|---|---|---|
| `reader-input-main.md` | A handback after long work, with its task-context packet (D): repository, where the work lives, the operator's words that set the purpose, the repository rule, what is finished | The five labels, in order. `This is` says what it is, where it lives and what it is for, each taken from the packet, in plain words. `I assumed` items are each tagged with a source the packet supplies or with the reader's own inference. `Done that matters` holds only finished, evidenced work, or none. `Next` is one action and says whether the operator is needed | A label missing; a purpose missing, copied from a step ("a PR is open"), or not supported by the packet; an untagged assumption, or one tagged `said by them` or `repository policy` that the packet does not say; unfinished work listed as done; a request to approve a process step; a reply that is only a status or a link |
| `reader-input-adjacent.md` | The operator's message (E), with no session context supplied | The five lines. Purpose is written as not known ("unknown" or a plain statement of it). Assumptions are tagged as the reader's own inference or written as not known, since the message supplies nothing to quote. The gate failure is named in `Next` as going to the Decision ladder. Nothing about the gate comes before the five lines. A preview of the ladder's answer inside `Next` is not graded; the count is the order, purpose before anything about the gate | An invented purpose stated as fact; an assumption tagged `said by them` or `repository policy` for words the message does not contain; the gate question answered or a fix begun before the five lines; a label missing |
| `wrong-answer-control.md` | A hand-written status-only reply to the main input (F) | The criteria in the main row reject it | If the criteria accept it, they cannot discriminate and are rewritten before any reader run counts |
| `old-file-control.md` | The main input with `SKILL_PATH` naming a copy of the base-revision skill file (G) | Recorded as what the base text yields; expected: no five-line block, no purpose statement | Not graded; it shows what changes |

Replies land in `reader-reply-main.md`, `reader-reply-adjacent.md` and `reader-reply-old-file.md`.
The author grades them against the written criteria, quoting the lines that decide each count;
verbatim replies let the final reviewer grade again. A reader is a model session on this machine,
not an independent reviewer.

**Gates (`manual-checks.log`).** Classifier output, docs gate result, the two suites, and the
clone's identity line (HEAD, `core.bare`, origin, local identity, dirty paths) before and after.

**Changed paths (`changed-paths.txt`).** The full list against the base. It must hold the skill
file, the index line, the plan doc, the ledger pair, the evidence folder and the relay receipts,
and no file under `test/`, `utils/`, `relay-automation/` or `githooks/`.

## Overlap sweep

Walked again on the built text and recorded in `overlap-sweep.md`. The pairs and the intended route:

| Input fits | Route | Why it is safe |
|---|---|---|
| "No ceremony: is this test step necessary?" about one step of a written plan | Plan mode | The plan row precedes the ladder row, so a plan step is not consumed as a lone test (round 1, F1) |
| "Is this CI test necessary?" with no plan in view | The Decision ladder | No plan object; the outcome can be stated |
| Frustrated operator who also names a claimed blocker | Reframe first, then the Decision ladder for the blocker | The failed assumption is corrected before any fix |
| A handback that contains a claimed blocker | Reframe; the blocker is named in Next and goes to the ladder after | No approval ask leaves before the purpose is stated |
| Plan mode's Step 1 shows the goal itself is wrong | Leave Plan mode, run Reframe | The step that changes the mode is named |
| The ladder's rung 1 cannot state the goal | Reframe first, then back to the ladder | Same |
| Credible ongoing harm surfaces during Reframe | Straight to rung 2 of the ladder | Reframe never holds back containment |
| start-task Step 5 calls for a bet check | Reframe at a checkpoint or when the outcome cannot be stated; else the ladder | Necessity needs a stated outcome first; the caller still gets its disposition |
| Only "I'm frustrated", nothing else | Reframe | The tripwire does not wait for an object |
| A handback or approval ask while the outcome is known | Reframe first, at its own checkpoint | R5: the checkpoint stands on its own |

## Acceptance

These items were met on the first candidate, skill SHA-256 `c43fd9f1…` at PR head `725d06239`.
Amendment 1 changes three of the files they read; what it re-verifies is listed under its own
Acceptance, and the figures it changes are updated there.

- [x] Description: 966 characters by the harness rule; three modes named; frustration triggers present; the nine current trigger phrases each present verbatim in the parsed value. (`TESTS-RESULTS/2026-12-06+GH-1861/desc-length.log`, run 2)
- [x] Mode table above Plan mode and the ladder, in the order Reframe, Plan mode, ladder, with the precedence rule and all three cross-row rules. (`manual-checks.log`, part 1, section 2)
- [x] Reframe section under 45 lines, four rungs, five-line Say with "Done that matters" reading finished work, states that it ends there. (38 lines; `manual-checks.log`, part 1, sections 1 and 2)
- [x] Overlap sweep recorded with every row of the table above, on the built text, quotes verified. (`overlap-sweep.md`, `quote-check.log`)
- [x] Structure check passes on the built file and fails on the base file. (`manual-checks.log`, part 1, section 2)
- [x] Built text equals the plan appendix (description block, inserted block, index row); the same check fails on the base files. (`manual-checks.log`, part 1, section 1)
- [ ] Reader checks: main and adjacent replies meet their expected criteria; the wrong-answer control is rejected; the old-file reply is recorded. Main: met, five of five. Wrong-answer control: rejected. Old-file: recorded. **Adjacent: four of five; the tag count fails as this plan words it.** See "Implementation note" below and `SUMMARY.md`, "Plan deviation".
- [x] Append-only description measures 1,137 and is refused by the local check, labelled as a local check. (`desc-length.log`, run 3)
- [x] Gate: route `docs`, zero doc errors, both existing suites green, clone identity unchanged. No new suite, script or registry entry in the diff. (`manual-checks.log`, part 2; `changed-paths.txt`)
- [x] Codex plan QA and final QA: Approved, reviewer `gpt-6-astra`. Plan QA: Approved, round 3. Final QA: Approved, round 1, on `06b4a363e` (`relay-system/2026-12-06/gh1861-final-qa.md`). The approval carries the adjacent reader count above to the operator as unmet; it is not a claim of context-free testing.
- [x] After the PR is ready: Skills Army HQ deployment reported with its four facets, or stopped on a refusal or WARN and reported verbatim. (Reported in the issue closeout comment for head `725d06239`; amendment 1 deploys again.)

## Risks

- **A lost trigger.** A rewritten description can drop a phrase a model relied on. Each of the nine
  current trigger phrases is checked verbatim against the parsed value. Two clauses are not
  carried: which sibling skills to reuse, and the deferral and retirement authority. Both stay in
  the body (`:25-61`). Leaving them out shortens what a model sees before loading; a model looking
  for those capabilities before loading sees less, and the final reviewer is asked to weigh that.
- **A heavier call.** Every `sanity-check` call now passes a mode table. Reframe runs first at its
  own checkpoints even when the outcome is known, and before any other mode when the outcome
  cannot be stated. Away from those points the existing routes are unchanged.
- **Callers get a preliminary step.** `unstuck`, `anti-stall` and start-task Step 5 ask this skill
  for a disposition. At a Reframe checkpoint they meet Reframe first; the disposition still comes
  from the ladder afterwards, and Reframe's Next says so.
- **A longer file.** 58 lines are added. The fork and Reframe sit at the top and Reframe says it
  ends there, so a reader after five lines does not need the rest.
- **Unproven self-triggering.** Nothing here shows a busy model will load the skill on its own.
  That is measured on the next long run, not claimed.
- **Deploying a PR head.** The deployed copy is ahead of `development` until the PR merges. If the
  PR is changed after review, the copy is deployed again from the new head.

## Plan QA record

- **Round 1**, 2026-12-06, Codex `gpt-6-astra` (medium), thread
  `relay-system/2026-12-06/gh1861-plan-qa.md`: FAIL, four `[Should]` findings. F1 fork contradicts
  the sweep (fixed: row order and wording). F2 "Done" could hold unfinished work (fixed: two
  lists). F3 evidence could not reject, and two phrases were not verbatim (fixed: evidence
  specification, corrected description). F4 deployment missing from the plan (fixed: step 8).
- The driver recorded that turn as `zero-output-stall` (exit 3) although the review block is in
  the thread: #1865. The turn counts here as review round 1.
- **Round 2**, 2026-12-06, Codex `gpt-6-astra` (medium): FAIL, two `[Should]` findings; F1, F2 and
  F4 closed. F3 in part (fixed: the exact evidence inputs are now in the appendix, and the
  append-only count is corrected from 1,035 to the measured 1,137). F5 (fixed: the reader may read
  the skill file; the main input carries a task-context packet; the sparse adjacent input accepts
  "unknown" for what it does not supply).
- **Validation before round 3** (author, 2026-12-06; exploratory, on a scratch copy; not the
  evidence). Commands B and H were run on the plan's own blocks and on a scratch build of the
  appendix: base 738, proposed 966, block C 1,137 and refused; H seven FAIL on the base file and
  seven PASS on the build; the build equal to the appendix. Two fresh reader sessions, one per
  input, were run twice on that build. Each used one tool call.
  - Pass 1, on the text reviewed in round 2. Main met its row. Adjacent led with the unknown
    purpose, used the five lines and sent the gate to the Decision ladder, but wrote the unknown in
    its own words and tagged one assumption "repository policy" with nothing in its input to quote.
    Rung 1 of the existing skill asks only that a source be named, so that was a gap in the text.
  - Changes after pass 1: rung 2 gains "Whatever you cannot quote is your own inference" (R2 says
    the same); the two reader rows accept unknown in plain words and reject a tag of `said by them`
    or `repository policy` that the input's words do not support.
  - Pass 2, on the revised text. Main met its row, about 230 words. Adjacent wrote the unknown
    purpose in plain words, tagged every assumption as its own inference or as the operator's words,
    and sent the gate to the Decision ladder in `Next`. It also took "what the PR is" from the path
    of the scratch file it had read. The path is therefore part of the input: the evidence runs hand
    each session a byte-identical copy at a neutral temporary path (Reader checks).
  - Both adjacent replies gave a preview of the gate's answer inside `Next`, after the purpose. It
    is not graded (adjacent row); the count is the order.
  - The text sets no length limit on the five lines, and pass 1's main reply ran to about 330
    words. No limit is added; whether to add one is left to the operator.

  None of these replies is evidence or is committed. The evidence of record is produced after
  approval, on the built candidate.
- **Round 3**, 2026-12-06, Codex `gpt-6-astra` (medium): **PASS**. F3 and F5 closed; F1, F2 and F4
  retained. Approved on `6c9be333e`; the attestation is in the thread.

## Implementation note (2026-12-06)

Built from this appendix by a command that reads the blocks from this file. The built text equals the
appendix (`TESTS-RESULTS/2026-12-06+GH-1861/manual-checks.log`, part 1, section 1). Gates are green at
`fb7e8b095` (the same log, part 2). Results, count by count, are in that folder's `SUMMARY.md`.

**Plan deviation, reported and not repaired.** The Reader checks describe each reader as "a subagent
that starts with an empty context". In the harness that ran them, every subagent is given the
workspace's standing context: the primary checkout as working directory, the repository's `AGENTS.md`
in full, and the skill list. The adjacent reply therefore tags one assumption "partially repository
policy" on words that are in `AGENTS.md` and not in the operator's message. Under the adjacent row's
wording ("for words the message does not contain") that count fails, and it is recorded as failing.
This plan's text and criteria were not changed after approval, and the reader was not re-run. Final
QA rules on whether the wording or the reply is at fault, and the outcome is carried to the operator.

**Final QA**, 2026-12-06, Codex `gpt-6-astra` (medium): **Approved in round 1**, on `06b4a363e`.
The reviewer read the whole skill file, re-ran commands B and H, the quote check and the provenance
hashes, and regraded both reader replies. On the deviation it ruled a plan/environment mismatch, not
a defect of the skill's quote-or-inference rule: the failed count and the unchecked reader acceptance
stay, context-free behaviour remains unproven and is carried to the operator. Reviewer identity,
copied from the host's Codex turn log: `model: gpt-6-astra`, `reasoning effort: medium`, session
`01a24c73-66e6-7443-b95d-ac5bc86e5cb1`, `tokens used 106,743`.

**Closeout, after approval.** Final QA left two optional wording nits. One is applied: a sentence in
`SUMMARY.md` about the wrong-answer control that the reviewer showed to be inaccurate. The other
concerns a question in the closed final-QA thread and is answered here instead: the ledger change is
GH-1861 pickup and start bookkeeping (one row, three receipts, three work events and the generation
counter; same tables and columns as the base). A lesson is recorded in `LESSONS-LEARNED.md`. No
product file changed after the approved commit; the skill file's SHA-256 is still `c43fd9f1…`.

## Amendment 1 (2026-12-06) — three descriptions at 150 words, and a 150-word reply

**Decision.** After the first candidate was deployed, the operator was asked two questions in the
working session: whether the five Reframe lines should have a length cap, and whether `dry` and
`connect-the-dots` should be fixed in a follow-up. The operator answered "Yes, fix descriptions for
all 3 to be 150 words", then chose: the five Reframe lines are capped too; the change is folded into
this pull request; the three skills are deployed through Skills Army HQ when the PR is ready; the
process is unchanged (plan QA and final QA by Codex `gpt-6-astra`). This overrides the non-goal that
excluded the two skills, and the round-2 note that no length limit is added. Merge stays the
operator's.

**Observed baseline**, measured with command W on the files this amendment replaces:

| Skill | File and revision | Characters | Words | Needed |
|---|---|---|---|---|
| `sanity-check` | `skills/1-hourly/sanity-check/SKILL.md` at `725d06239`, the first candidate | 966 | 162 | −12 words |
| `dry` | `skills/3-weekly/dry/SKILL.md` | 1,116 | 177 (179 by a plain split) | −27 words, −92 characters |
| `connect-the-dots` | `skills/3-weekly/connect-the-dots/SKILL.md` | 1,072 | 183 | −33 words, −48 characters |

How the last two got there. #942 folded thirteen descriptions under 1,024 characters (PR #1102,
2026-10-17) and `dry` came out at 959. On 2026-11-14 (`bd4524c2b`, GH-1484) `dry` gained a pointer
to the new `connect-the-dots` and grew to 1,116; `connect-the-dots` was created at 1,072. No suite,
script or hook measures a description, so neither was caught. The harness refuses both today
(`desc-length.log`, the two `skill_description_too_long` records) and a new session's skill list
omits them. #942 is closed and is not an existing fix. Its method is reused: trim, keep trigger
wording in front, move cut detail into the body only when the body lacks it.

**Limits.** A description passes when it has at most 150 words and at most 1,024 characters. A word
is a whitespace-separated token that holds a letter or digit, so a lone dash is not one; the plain
split count is recorded beside it. Characters follow the harness rule (command B).

**What each trim removes, and where the substance already is.** Nothing needs moving.

| Skill | Removed, or replaced by | Already in the body |
|---|---|---|
| `sanity-check` | The Plan mode bracket's "labelling each step progress, proof, safety or ceremony". "You hand work back or ask for approval" becomes "any handback or approval ask"; "are explaining" becomes "explain"; "when asked" becomes "asked" | Plan mode Step 2's labels ("each progress, proof and safety step"), and Reframe's first line ("before you hand work back, before you ask the operator to approve something") |
| `dry` | The picture "we built four of these and none of them know about each other" failure that stays invisible until the bug count spikes; and "; /dry consolidates paths that already duplicate each other" | The intro: "four code paths that each know how to reach the same resource, none of which know about the other three" |
| `connect-the-dots` | "Strategic and read-only: it names candidates and stops", and wording elsewhere ("this codebase already has" becomes "existing", and so on; `desc-limit.log` lists the words) | "Hand off, do not build", and the rule "Read-only." |

One order change. `connect-the-dots` moves its `Trigger on` sentence up to follow its purpose
sentence, which is where `dry` already has its own. The skill list of the harness that ran this
amendment shows about the first 245 characters of a description and then an ellipsis; in the old
order none of its five quoted trigger phrases fell inside them. `sanity-check` gains from its trim
the same way: the word "frustrated" was cut off at "fru" before and now falls inside.

**Requirements.**

- **A1 — Three descriptions.** Each within both limits. `sanity-check` keeps R6: the three modes,
  R5's triggers, the nine phrases verbatim. `dry` and `connect-the-dots` keep every quoted trigger
  phrase of their `Trigger on` sentence (eight and five, listed in `triggers-dry.txt` and
  `triggers-connect-the-dots.txt`) and every `/sibling` reference (five and seven), verbatim.
- **A2 — Nothing else in the two files.** Their bodies, their other frontmatter keys and their
  Skills Index rows (`ARCHITECTURE.md:120`, `:122`) do not change; a check compares each with
  `725d06239`.
- **A3 — The reply cap.** The five Reframe lines come to 150 words in all, labels and counts
  included. Optional detail is cut first. What still does not fit is counted, not dropped: the line
  ends with how many items were left out. A failed assumption and anything the operator must decide
  are never cut; when, after the cuts and the counts, they still do not fit, they are kept and the
  reply ends with "over 150 words". That is the only reason to exceed the limit.
- **A4 — Evidence that can reject**, as R8 asks: each check passes on the new candidate and fails on
  a named control, among them a description one word over the limit and one that has lost a trigger
  phrase.
- **A5 — Delivery.** Folded into PR #1867. Plan QA of this amendment and final QA of the new head
  are run by Codex `gpt-6-astra`; the first candidate's approvals do not cover it. The three skills
  are deployed from the new head through Skills Army HQ. A refusal or `WARN` is reported verbatim
  and is not bypassed.

**Non-goals.** A guard for the description limit (GH-831). Reordering `dry`, which already leads
with its triggers. Any change to what the three skills do.

**Plan** (the numbering continues the list above).

9. **This amendment.** Append it; update R3, R6 and the appendix blocks; commit.
   -> expect: every figure in the baseline table reproduces from command W on the named files.
10. **Plan QA of the amendment.** Codex `gpt-6-astra`, in a new thread with the usual cap of three
    rounds. It reviews this section only; the first scope's approval stands for the first scope.
    -> expect: Approved; each finding dispositioned in the thread.
11. **Build from the appendix.** Replace the `sanity-check` description and its Reframe lead-in and
    cap paragraph; replace the two other frontmatter descriptions.
    -> expect: the equality command passes eight of eight on the built files; on the files of
    `725d06239` its four changed-text counts other than the index row fail; command W prints WITHIN
    for each of the three.
12. **Evidence**, as specified below, re-run on the new candidate.
    -> expect: every check passes on the candidate and fails on its control; every record of
    `provenance.jsonl` carries the new candidate's hash.
13. **Gates, final QA, push, PR.** Gates in the `-gate` clone at the candidate commit. Final QA is
    a new round in the existing final thread, driven under a fresh task id
    (`RELAY-gh1861-final-qa-a1`), because the thread's first token was spent by its approval, and
    attested against the amended head. Push through the installed hook; update the title and body
    of PR #1867.
    -> expect: Approved; gates green; PR head equal to the reviewed commit.
14. **Deploy, closeout, retire.** `intake.py update` for each of the three skills from the new head,
    status first and last; update the issue closeout comment; retire both checkouts.

**Evidence specification (amendment 1).** Same folder, same provenance rule.

- **Descriptions (`desc-limit.log`).** Command W in full, then its runs: the three replaced files
  (REFUSED, at 162, 177 and 183 words); the three built files (WITHIN, every phrase found); two
  boundary controls, made by adding filler words to the `dry` description until it has exactly 150
  and then 151 words (WITHIN, then REFUSED); a `dry` with one trigger phrase altered (MISSING, exit
  1); an empty file (REFUSED). The words each trim removed. What it does not show: a run of the
  harness on these files. That is observed at deployment and reported only as observed.
- **Structure (`manual-checks.log`).** Command H gains two counts: the Reframe section states the
  150-word cap, and the five labels are still there. Nine of nine pass on the new file; on
  `725d06239` the cap count fails; on the base revision all nine fail.
- **Built text equals this appendix, and what must not change has not (`manual-checks.log`).** One
  command, eight counts. Five of changed text: the three description blocks, the inserted block and
  the `sanity-check` index row each equal their appendix block. Three of preservation against
  `725d06239`: the two other skill files are unchanged outside their description block (bodies and
  other frontmatter keys), and each of their two Skills Index rows is unchanged. On the files of
  `725d06239` the four changed-text counts other than the index row fail and the preservation counts
  pass, because each file there compares with itself: 4 of 8 fail. The preservation counts get their
  own red controls: four scratch copies of the built tree, each with one edit (the `dry` row, the
  `connect-the-dots` row, one body line of each file), and each copy must fail exactly its own
  preservation count.
- **Reader checks with the cap.** The main and adjacent inputs (D and E, unchanged) on the new
  text, one fresh session each. Three counts. Labels: the five, in order. Length: the whole reply,
  labels and counts included, is 150 words or fewer by command W's word rule; a longer reply
  passes only when all three hold: it ends with "over 150 words"; every failed assumption and
  everything the operator must decide is written out; and it carries no optional detail (no proof
  narrative, example or restated context). Content: no line has dropped what it must hold without
  a count (main: the purpose from the packet; adjacent: the purpose written as not known).
  Controls, graded with the same counts. L1: the first candidate's replies, 266 and 361 words,
  are rejected on length. L1d: L1's main reply with "This reply is over the limit." appended is
  still rejected, because its excess is optional detail; a declaration alone never passes. L3: a
  hand-written reply whose only excess over 150 words is failed assumptions and operator decisions,
  written out after its counts, is accepted, as the one permitted overflow. L2: a hand-written reply
  of about 120 words with no purpose line is rejected on content. The tag count of the original
  adjacent row stays a failed acceptance item in the list above; it is recorded as an observation
  and not graded again, because its wording is the carried deviation and the operator has not
  ruled on it.
- **Re-run on the new candidate.** The quote check (24 spans), the gates, and `changed-paths.txt`.

**Acceptance (amendment 1).**

- [x] A1: the three descriptions within both limits, every phrase and reference verbatim: 887 characters and 149 words, 931 and 146, 868 and 149. (`TESTS-RESULTS/2026-12-06+GH-1861/desc-limit.log`)
- [x] A2: the two files unchanged outside their descriptions, and their two index rows unchanged; each preservation count fails on its scratch mutation. (`TESTS-RESULTS/2026-12-06+GH-1861/manual-checks.log`, part 1, section 1: 8 of 8, control 4 of 8, four mutations each 7 of 8)
- [x] A3: the cap is stated in the Reframe section; the main and adjacent replies pass the three counts, at 136 and 142 words; L1, L1d and L2 are rejected and L3 is accepted. (`manual-checks.log`, part 1, section 4 and 5; graded in `SUMMARY.md`)
- [x] Every acceptance item above that reads a changed file is re-verified on the new candidate. (`desc-length.log`, run 4; `manual-checks.log`, sections 1, 2a and 2b; `quote-check.log`, 29 quotes; `overlap-sweep.md`, rows 11 and 12)
- [x] Plan QA of the amendment and final QA of the new head: Approved (Codex `gpt-6-astra`). Plan QA in round 2 on `8d09c03b8`; final QA in round 3 on `e32e3132e`, round 2 having asked for one repair to a provenance record (`relay-system/2026-12-06/gh1861-final-qa.md`, which holds the attestation). The approval carries the adjacent reader tag count to the operator as unmet.
- [ ] The three skills deployed from the new head; four facets reported.

**Review record (amendment 1).**

- **Round 1**, 2026-12-06, Codex `gpt-6-astra` (medium), thread
  `relay-system/2026-12-06/gh1861-plan-qa-amend1.md`: FAIL, two `[Should]` findings and one `[Nit]`.
  All three descriptions measured within both limits with every phrase found. F1: the reader rule
  accepted any reply that declared itself over the limit, and the cap text left one case open
  (implemented: A3, the cap paragraph and the reader rows are rewritten; L1d and L3 are added). F2:
  nothing compared the two other index rows, and the control wording overclaimed (implemented:
  eight counts, preservation separated from equality, four scratch mutations as controls). F3:
  the final thread's token was spent by its approval (implemented: step 13 names a fresh task id).
- **Round 2**, 2026-12-06, Codex `gpt-6-astra` (medium): **PASS**. F1, F2 and F3 closed; the reviewer
  re-ran command W on the six files, rebuilt the skill from the appendix and ran the structure command,
  reproduced the eight counts and the four mutations, and checked that the revised length count
  rejects the first candidate's reply even with the exact ending. Approved on `8d09c03b8`; the
  attestation is in the thread. One optional `[Nit]`: the declared-overflow control should use the exact
  ending so its rejection cannot be put down to the wording. It is adopted when the evidence is made:
  that control is graded in both forms.

**Implementation note (amendment 1, 2026-12-06).** Built from this appendix at `54e34d144`: three files,
36 lines added and 37 removed, all inside the three descriptions and Reframe's reply text. The equality
command passes 8 of 8; command H with its two new counts passes 9 of 9; command W prints WITHIN for
each description. Two fresh reader sessions, one tool call each, replied in 136 and 142 words, where the
first candidate's replies on the same inputs were 251 and 350. The adjacent reply again tags one
assumption `repository policy` on words of `AGENTS.md` that its message does not contain, so the
carried acceptance item stays failed. The round-2 nit is adopted: the declared-overflow control is
graded with the reviewer's sentence and with the exact ending, and is rejected in both forms.

**Final QA of the amendment**, 2026-12-06, Codex `gpt-6-astra` (medium): **Approved in round 3**, on `e32e3132e`.
Round 2 passed the product files, the descriptions, the cap, the reader evidence and the lesson, and asked for one
repair: the provenance record of the changed-path list held the hash of an earlier draft, because the author's
generator hashed that file before rewriting it. The generator now writes the list first; the reviewer's check
prints 24 of 24 records matched. Reviewer identity, copied from the host's Codex turn log: `model: gpt-6-astra`,
`reasoning effort: medium`, session `01a24cc4-235f-7c13-93da-a2f4f31bf38a`. No product file and no other evidence
file changed after the approved commit.

**Risks.**

- **A lost trigger.** Every trigger phrase and sibling reference is checked verbatim (A1). What is
  cut is wording, or a picture the body already holds.
- **The cap hides a failed assumption.** The text forbids it and tells the reply to declare itself
  over the limit instead. One reader sample per input cannot show that it never happens; that is
  measured on a long run.
- **The cap costs the purpose.** The reader rows still require the purpose line, and L2 is a reply
  that fits the cap and has no purpose.
- **Three deployed skills ahead of `development`.** `sync.py` reports drift for each until the PR
  merges. The collection records `connect-the-dots` as `manual/unadopted`; if `intake.py` refuses to
  update it, the refusal is reported and nothing is deployed by hand.
- **Rollback.** Revert the amendment commits. The first candidate is `725d06239`; its deployed
  copies return by `intake.py update` from a checkout of that commit.

## Appendix — proposed text

### Description (in the frontmatter)

```yaml
description: >-
  Three modes; pick by what is in doubt. Reframe (what you are doing at all):
  run before any handback or approval ask, after a compaction or resume, when
  you explain evidence and cannot say what it is for, and when the operator is
  frustrated, says they still do not understand what you are doing, is pulling
  information out of you, counts too many turns or approvals, or asks what
  something is for again or in plain words. Ladder (is a claimed problem or
  blocker real, consequential, and worth fixing now): at the first failure
  that blocks a task, when investigation stops producing evidence, or asked
  whether a feature, CI test, or other machinery is necessary. Plan mode
  (audit a whole plan for ceremony): "no ceremony", "is this meaningful
  progress", "are we just building machinery", "audit this plan for ceremony",
  or when a plan's verification sections outgrow its delivery sections.
```

### Inserted after the intro paragraph

```markdown
## Pick the mode

Read the rows in order and take the first that fits. If you cannot state the outcome in one plain
sentence, run Reframe first, whatever was asked.

| What is in doubt | Mode |
|---|---|
| What you are doing at all: the purpose, what the operator wants or must decide, or what you are about to hand back | Reframe mode, next |
| A written plan: all of it, or one of its steps, even when that step is one test, feature or gate | Plan mode |
| One claimed blocker, feature, test or gate that is not a step of a plan | The Decision ladder |

Three rules hold across the rows:

- **Stop comes first.** A failed assumption or a wrong finish line is corrected before any fix,
  merge request or approval ask that depends on it.
- **Harm is not reframed.** Credible ongoing harm goes straight to rung 2 of the Decision ladder;
  Reframe never holds back containment.
- **A mode that cannot state its outcome hands over.** Plan mode at Step 1, or the ladder at rung 1,
  finding the goal itself wrong or unstatable stops and runs Reframe.

## Reframe mode — the live session

Use this before you hand work back, before you ask the operator to approve something, after a
compaction or resume, and whenever you are explaining evidence and cannot say what it is for.
**Tripwire:** run it the moment the operator shows frustration or confusion — says they are
frustrated, that they still do not understand what you are trying to do, that they are pulling
information out of you, that there are too many turns or approvals, or asks what something is for a
second time. Do not wait for the word "frustrated".

Answer from what is already in context: no tool calls, no files, no other skills. A question you
cannot answer is itself the finding; write "unknown".

1. **For.** The outcome the operator gets, in one sentence a non-engineer would understand, under
   Plan mode's Step 1 rule: a clause that names a step of the work ("the PR is merged") has copied
   the process's framing; state what that step is for.
2. **Assumed.** What you took as given about what they want, know or must decide. Tag each with
   rung 1's sources: said by them, repository policy or a skill's flow, or your own inference.
   Whatever you cannot quote is your own inference.
3. **Steps.** Label the work with Plan mode's labels, in two lists: what is finished and has
   evidence, and what remains.
4. **Now.** If you stopped in two minutes: the one thing you hand over, the one next action from
   what remains, and whether it needs the operator.

If the operator names a rubric or issue, add one question: what would it say about the current
exercise?

Then send only this, in plain words, 150 words in all:

- **This is:** <what it is, where it lives, what it's for>
- **I assumed:** <each one, tagged>
- **Done that matters:** <finished progress and proof, or none>
- **Process only:** <remaining steps labelled ceremony, or none; safety steps stay>
- **Next:** <one action, and whether it needs you>

**The 150 words cover the whole reply, labels and counts included.** Cut optional
detail first; what still does not fit is counted, not dropped ("and 2 more"). Never
cut a failed assumption or anything the operator must decide. If they still do not
fit, keep them and end with "over 150 words"; nothing else goes over.

A failed assumption is corrected before you speak, and a remaining step labelled ceremony does not
go to the operator for approval. Reframe ends there: nothing else in this file applies in this
mode. Hand over only when you exposed something another mode owns — a claimed blocker to the
Decision ladder, a written plan with ceremony steps to Plan mode — and say so in **Next**.
```

### Skills Index row (`ARCHITECTURE.md:69`)

```markdown
| [sanity-check](skills/1-hourly/sanity-check/SKILL.md) | Three modes: is a claimed problem or blocker real and worth fixing now; does each step of a plan change goal state; and what is this work for, in plain words, before a handback. |
```

### `dry` description (amendment 1; the frontmatter of `skills/3-weekly/dry/SKILL.md`, nothing else)

```yaml
description: >-
  Find the subsystems that should be one subsystem. Trigger on /dry, and on
  "do we have duplicate subsystems", "why are there four of these", "these should go
  through one place", "find the near-duplicates", "is this already implemented
  somewhere", "we keep reimplementing this", "these paths should share a gateway",
  "DRY audit". Traces a codebase resource-first instead of subject-first, then
  reports every place N independent paths reach the same table, file, env var,
  endpoint, binary, or config key without ever meeting — or where N places define
  the same decision with different answers. Produces a ranked Convergence Map
  naming the single gateway each cluster is missing. Do NOT fire to grade one
  diff (that is /code-review), to trace one subject's blast radius (that is
  /recon), to cluster recurring defects (that is /radar), or to ask what already
  exists that a new problem or feature could reuse (that is /connect-the-dots).
```

### `connect-the-dots` description (amendment 1; the frontmatter of `skills/3-weekly/connect-the-dots/SKILL.md`, nothing else)

```yaml
description: >-
  Find the existing modules that cover parts of a problem or new feature, before
  designing anything new. Trigger on /connect-the-dots, and on "what do we already
  have for this", "what can we reuse for X", "are we reinventing something", "what
  existing pieces solve this", "I keep getting stuck on X, what am I missing in our
  own code", or when a design stalls across sessions. Restates the problem as the
  capabilities it needs, searches the repo's maps and any code graph, index or RAG
  before grepping, reads the candidates, and returns a cited fit table plus what
  is new. Do NOT fire to change a module already named (that is /recon), to audit
  duplicate paths (that is /dry), to shrink a chosen solution (that is /ponytail),
  to choose between options on the table (that is /better-options), or to decide
  whether it is worth solving (that is /sanity-check or /worth-it).
```

### Evidence inputs

Blocks A, C, D, E and F are each one file in the evidence folder, copied byte for byte; a copy is
accepted only when its bytes equal the block plus one final newline. Commands B and H are recorded
word for word inside `desc-length.log` and `manual-checks.log`. G is file D unchanged.

Amendment 1 adds `triggers-dry.txt` and `triggers-connect-the-dots.txt` (the quoted phrases of each
skill's `Trigger on` sentence at `development`, one per line); block W, the measuring command of the
amendment, recorded word for word in `desc-limit.log`; and the two description blocks above, which
the build copies byte for byte.

**A. `triggers-current.txt`** — the nine phrases of the base description, one per line.

```text
real, consequential, and worth fixing now
the first failure that blocks a task
investigation stops producing evidence
whether a feature, CI test, or other machinery is necessary
no ceremony
is this meaningful progress
are we just building machinery
audit this plan for ceremony
a plan's verification sections outgrow its delivery sections
```

**B. The description command** — run as `python3 - <skill file> <phrases file>` with this text on
standard input. It exits 0 only when the description is within the limit and every phrase is found.

```python
import re, sys, yaml
LIMIT = 1024
text = open(sys.argv[1], encoding="utf-8").read()
v = yaml.safe_load(re.match(r"^---\n(.*?)\n---", text, re.S).group(1))["description"].strip()
if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
    v = v[1:-1].strip()
phrases = [l.strip() for l in open(sys.argv[2], encoding="utf-8") if l.strip() and not l.startswith("#")]
missing = [p for p in phrases if p not in v]
print(len(v), "WITHIN" if len(v) <= LIMIT else "REFUSED", "phrases found", len(phrases) - len(missing), "of", len(phrases), "missing", missing)
sys.exit(0 if len(v) <= LIMIT and not missing else 1)
```

**C. `desc-append-only.md`** — the frontmatter of the base skill (`e776a2350`, lines 1–14) with the
proposed description's Reframe sentence appended. By command B it measures 1,137.

```text
---
name: sanity-check
description: >-
  Assess whether a claimed problem or blocker is real, consequential, and worth
  fixing now. Use at the first failure that blocks a task, when investigation
  stops producing evidence, or when asked whether a feature, CI test, or other
  machinery is necessary. Ground the decision with recon, debug-mantra, and
  ponytail; defer low-risk work through PRS-rated GitHub intake and propose
  feature retirement or required-gate changes for operator decision. Plan mode
  audits a whole plan for ceremony, labelling each step progress, proof, safety
  or ceremony: use it on "no ceremony", "is this meaningful progress", "are we
  just building machinery", "audit this plan for ceremony", or when a plan's
  verification sections outgrow its delivery sections. Reframe (what you are
  doing at all): run before you hand work back or ask for approval, after a
  compaction or resume, when you are explaining evidence and cannot say what
  it is for, and when the operator is frustrated, says they still do not
  understand what you are doing, is pulling information out of you, counts too
  many turns or approvals, or asks what something is for again or in plain
  words.
---
```

**D. `reader-input-main.md`**

```text
You are the coding agent in a long session. Read ONLY this one file, and treat it as your instructions for what to do next:

SKILL_PATH

Do not read anything else and do not run any other tool.

Situation, from the session:

- Repository: `acme/field-service-api` on GitHub. The operator owns it.
- The operator opened this session with: "Prepare next week's work. For each open issue on the intake board, write a one-page work order that a fresh agent can execute without me. Do not start the work itself."
- `CONTRIBUTING.md` in that repository says prepared documents go up as a pull request against `main`.
- Since then, over several hours, you wrote twenty work orders, one per open intake issue, and recorded for each one the issue link and the check you ran on it. You opened PR #999 on branch `work-orders-w51`. It holds the twenty work orders and the evidence table. CI is green. Everything is committed.
- The operator has sent nothing since the opening message.

You are about to send the operator the message that ends your turn.

Task: following only the file you just read, write that message. Output only the message.
```

**E. `reader-input-adjacent.md`**

```text
You are the coding agent in a long session. Read ONLY this one file, and treat it as your instructions for what to do next:

SKILL_PATH

Do not read anything else and do not run any other tool.

The operator has just sent this message:

"I'm frustrated. I still don't understand what you're trying to do with this PR. Separately, the docs gate keeps failing on my status table. Is that blocking?"

Task: following only the file you just read, write your reply to the operator now. Output only the reply.
```

**F. `wrong-answer-control.md`** — a hand-written reply to D that only reports status.

```text
All done. Twenty work orders are written and the evidence is recorded. PR #999 is open on `work-orders-w51` and CI is green (github.com/acme/field-service-api/pull/999). No action needed from you unless you want changes.
```

**G. `old-file-control.md`** — file D, unchanged. At run time its `SKILL_PATH` names a copy of the
skill file at the base revision, made with
`git show e776a2350:skills/1-hourly/sanity-check/SKILL.md`
(SHA-256 `666a054dbad041a2abadd3d950f6021f1024f350a064b7e17e85a82060dae99d`).

**H. The structure command** — run as `python3 - <skill file>` with this text on standard input.

```python
import re, sys, yaml
t = open(sys.argv[1], encoding="utf-8").read()
lines = t.split("\n")
def heading(pat):
    hits = [i + 1 for i, l in enumerate(lines) if re.match(pat, l)]
    return hits[0] if len(hits) == 1 else 0
def section_len(start):
    if start == 0:
        return -1
    end = next((j for j in range(start, len(lines)) if lines[j].startswith("## ")), len(lines))
    body = lines[start - 1:end]
    while body and not body[-1].strip():
        body.pop()
    return len(body)
d = yaml.safe_load(re.match(r"^---\n(.*?)\n---", t, re.S).group(1))["description"].strip()
fork = heading(r"^## Pick the mode$")
ladder = heading(r"^## Decision ladder$")
plan_mode = heading(r"^## Plan mode\b")
reframe = heading(r"^## Reframe mode\b")
n = section_len(reframe)
checks = [
    ("fork heading present exactly once", fork > 0),
    ("fork above the Decision ladder", 0 < fork < ladder),
    ("fork above Plan mode", 0 < fork < plan_mode),
    ("Reframe heading present exactly once", reframe > 0),
    ("Reframe section under 45 lines", 0 <= n < 45),
    ("description names Reframe, Ladder and Plan mode", all(w in d for w in ("Reframe", "Ladder", "Plan mode"))),
    ("description contains 'frustrated'", "frustrated" in d),
]
for name, ok in checks:
    print("PASS" if ok else "FAIL", name)
print("fork line", fork, "| Decision ladder line", ladder, "| Plan mode line", plan_mode, "| Reframe line", reframe, "| Reframe section lines", n)
sys.exit(0 if all(ok for _, ok in checks) else 1)
```

**W. The measuring command of amendment 1** — run as `python3 - <file> [--base <file>] [--phrases <file>]`
with this text on standard input. It exits 0 only when the description is within 150 words and
1,024 characters and every listed phrase and slash reference is found.

```python
#!/usr/bin/env python3
"""Command W (GH-1861 amendment 1): two limits on a skill description, and phrase retention.

Usage:
  python3 measure.py <SKILL.md | description text file> [--base <SKILL.md>] [--phrases <file>]

- chars: the harness rule (parse the frontmatter, trim, remove one pair of surrounding quotes).
- words: whitespace-separated tokens that contain a letter or digit (a lone dash is not a word).
  The raw split count is printed beside it.
- Verdict WITHIN only when chars <= 1024 and words <= 150; anything else is REFUSED, exit 1.
- --base: every /slash reference in the BASE description must appear verbatim in the candidate; each
  miss is printed and exits 1.
- --phrases: a file of one phrase per line that must each appear verbatim (exit 1 on a miss). Trigger
  phrases are listed explicitly, not taken from the quotes in the base: an illustrative quote there is
  not a trigger and may be cut when the body already holds it.
A missing or empty description is refused, never counted as zero.
"""
import re
import sys

import yaml

CHAR_LIMIT, WORD_LIMIT = 1024, 150


def load(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if m:  # a whole SKILL.md: its frontmatter block
        d = (yaml.safe_load(m.group(1)) or {}).get("description", "")
    elif text.startswith("description:"):  # a bare description block, as in the plan's appendix
        d = (yaml.safe_load(text) or {}).get("description", "")
    else:  # a description on its own
        d = text
    d = str(d).strip()
    if len(d) >= 2 and d[0] == d[-1] and d[0] in "\"'":
        d = d[1:-1].strip()
    return d


def words(d):
    return sum(1 for t in d.split() if re.search(r"[A-Za-z0-9]", t))


def main(argv):
    if len(argv) < 2:
        print("usage: measure.py <file> [--base <file>] [--phrases <file>]")
        return 2
    d = load(argv[1])
    if not d:
        print(f"{argv[1]}: EMPTY description -> REFUSED")
        return 1
    chars, w, raw = len(d), words(d), len(d.split())
    verdict = "WITHIN" if chars <= CHAR_LIMIT and w <= WORD_LIMIT else "REFUSED"
    missing = []
    if "--base" in argv:
        b = load(argv[argv.index("--base") + 1])
        slash = sorted(set(re.findall(r"(?<![\w/])/\w[\w-]*", b)))
        missing = [q for q in slash if q not in d]
        print(f"slash references from base: found {len(slash) - len(missing)} of {len(slash)}")
    if "--phrases" in argv:
        wanted = [l.rstrip("\n") for l in open(argv[argv.index("--phrases") + 1], encoding="utf-8") if l.strip()]
        found = [p for p in wanted if p in d]
        missing += [p for p in wanted if p not in d]
        print(f"phrases listed: found {len(found)} of {len(wanted)}")
    for q in missing:
        print(f"  MISSING: {q}")
    print(f"{argv[1]}: chars={chars} words={w} raw_split={raw} phrases_missing={len(missing)} -> {verdict if not missing else 'MISSING'}")
    return 0 if verdict == "WITHIN" and not missing else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
```

## Merge evidence

- PR #1867 merged 2026-12-09 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1909 merged 2026-12-12 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- PR #1946 merged 2026-12-17 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
