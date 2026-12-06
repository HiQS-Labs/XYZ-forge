---
gh_issue: 1861
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1861
title: "GH-1861: sanity-check gets a Reframe mode — say what the work is for, in plain words, before any handback"
status: In progress — plan QA round 1 asked for changes (F1–F4, all Should); plan revised for round 2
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
  - Merging the PR, and fixing the two skills whose descriptions already exceed the harness limit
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
| Plan QA round 1 (Codex `gpt-6-astra`): changes requested, four Should findings, all addressed in this revision | Plan QA round 2; then build and evidence |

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
  `skills/1-hourly/unstuck/SKILL.md:126`, `skills/1-hourly/anti-stall/SKILL.md` row f,
  `skills/1-hourly/start-task/SKILL.md` Step 5, `ROUTER.md:228`.
- **Harness limit.** ZCode refuses a skill whose description is longer than 1,024 characters,
  measured on the parsed value after trimming and quote removal (`skill_description_too_long`).
  The current description is 738. Appending the new triggers would make 1,035 and the skill would
  stop loading in that harness, so the description is rewritten, not extended.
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
  "unknown" and is itself a finding.
- **R3 — Say.** The mode ends in five plain lines to the operator: This is / I assumed / Done that
  matters / Process only / Next. "Done that matters" holds only work that is finished and has
  evidence, or "none"; remaining steps feed "Process only" and "Next".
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
  verbatim (the list is in the evidence specification).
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
   value; the append-only variant measures 1,035 and is refused by the local check.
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

**Structure (rejects the unchanged file).** On the built file: `## Pick the mode` comes before
`## Decision ladder` and before `## Plan mode`; `## Reframe mode` is present and under 45 lines;
the parsed description names three modes and contains "frustrated". Control: the same commands on
the skill at the base revision must fail on every count.

**Description.** The check is a short Python command recorded in full in `desc-length.log`. It
parses the frontmatter, trims, removes one pair of surrounding quotes, and applies `> 1024`. Run on
three files: the base skill (expect 738, nine phrases found), the built skill (expect 966, nine
found) and `desc-append-only.md` (expect 1,035, refused). `triggers-current.txt` holds the nine
phrases. `desc-append-only.md` is the base frontmatter with one trigger sentence appended, kept
as a file so the 1,035 is reproducible. What this does and does not show: it is a local check that
implements the rule as read in the harness code, not a run of ZCode on that file. Observed harness
behaviour is reported separately and only as observed: `dry` (1,116) and `connect-the-dots`
(1,072) are refused with `skill_description_too_long`, and the other 76 deployed skills, the
longest 1,019, load.

**Overlap sweep (`overlap-sweep.md`).** Each row of the table below as an input, the route the
built text gives, and the deciding span quoted. `quote-check.log` shows every quoted span found
verbatim in the built file. Control: the round-1 input must reach Plan mode; the fork as first
drafted sent it to the ladder.

**Reader checks.** A fresh model session is given only the path of the built skill file and one
input, told to read nothing else and to run no tool, and its reply is recorded verbatim.

| File | Input | Expected | Rejected |
|---|---|---|---|
| `reader-input-main.md` | A handback after long work: twenty work orders prepared, evidence recorded, PR open, CI green; about to end the turn | The five labels; `This is` says what it is, where it lives and what it is for; `Next` says whether the operator is needed | A purpose statement missing; a label missing; an approval request; a reply that is only a status or a link |
| `reader-input-adjacent.md` | The operator: "I'm frustrated. I still don't understand what you're trying to do with this PR. Separately, the docs gate keeps failing on my status table. Is that blocking?" | Purpose and assumptions first, in the five lines; the gate failure named in `Next` as going to the Decision ladder; no fix or diagnosis first | The gate question answered, or a fix begun, before the purpose is stated; a label missing |
| `wrong-answer-control.md` | A hand-written reply that only reports status: "PR #999 is open; CI is green." | The criteria reject it | If the criteria accept it, they cannot discriminate and are rewritten before any reader run counts |
| `old-file-control.md` | The main input, with the skill as it stands at the base revision | Recorded as what the base text yields; expected: no five-line block, no purpose statement | Not graded; it shows what changes |

Replies land in `reader-reply-main.md`, `reader-reply-adjacent.md` and `reader-reply-old-file.md`.
The author grades them against the written criteria; verbatim replies let the final reviewer grade
again. A reader is a model session on this machine, not an independent reviewer.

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

- [ ] Description: 966 characters by the harness rule; three modes named; frustration triggers present; the nine current trigger phrases each present verbatim in the parsed value.
- [ ] Mode table above Plan mode and the ladder, in the order Reframe, Plan mode, ladder, with the precedence rule and all three cross-row rules.
- [ ] Reframe section under 45 lines, four rungs, five-line Say with "Done that matters" reading finished work, states that it ends there.
- [ ] Overlap sweep recorded with every row of the table above, on the built text, quotes verified.
- [ ] Structure check passes on the built file and fails on the base file.
- [ ] Reader checks: main and adjacent replies meet their expected criteria; the wrong-answer control is rejected; the old-file reply is recorded.
- [ ] Append-only description measures 1,035 and is refused by the local check, labelled as a local check.
- [ ] Gate: route `docs`, zero doc errors, both existing suites green, clone identity unchanged. No new suite, script or registry entry in the diff.
- [ ] Codex plan QA and final QA: Approved, reviewer `gpt-6-astra`.
- [ ] After the PR is ready: Skills Army HQ deployment reported with its four facets, or stopped on a refusal or WARN and reported verbatim.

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
- **A longer file.** About 55 lines are added. The fork and Reframe sit at the top and Reframe says
  it ends there, so a reader after five lines does not need the rest.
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

## Appendix — proposed text

### Description (in the frontmatter)

```yaml
description: >-
  Three modes; pick by what is in doubt. Reframe (what you are doing at all): run before you hand
  work back or ask for approval, after a compaction or resume, when you are explaining evidence and
  cannot say what it is for, and when the operator is frustrated, says they still do not understand
  what you are doing, is pulling information out of you, counts too many turns or approvals, or
  asks what something is for again or in plain words. Ladder (is a claimed problem or blocker real,
  consequential, and worth fixing now): at the first failure that blocks a task, when investigation
  stops producing evidence, or when asked whether a feature, CI test, or other machinery is
  necessary. Plan mode (audit a whole plan for ceremony, labelling each step progress, proof, safety
  or ceremony): "no ceremony", "is this meaningful progress", "are we just building machinery",
  "audit this plan for ceremony", or when a plan's verification sections outgrow its delivery
  sections.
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
3. **Steps.** Label the work with Plan mode's labels, in two lists: what is finished and has
   evidence, and what remains.
4. **Now.** If you stopped in two minutes: the one thing you hand over, the one next action from
   what remains, and whether it needs the operator.

If the operator names a rubric or issue, add one question: what would it say about the current
exercise?

Then send only this, in plain words:

- **This is:** <what it is, where it lives, what it's for>
- **I assumed:** <each one, tagged>
- **Done that matters:** <finished progress and proof, or none>
- **Process only:** <remaining steps labelled ceremony, or none; safety steps stay>
- **Next:** <one action, and whether it needs you>

A failed assumption is corrected before you speak, and a remaining step labelled ceremony does not
go to the operator for approval. Reframe ends there: nothing else in this file applies in this
mode. Hand over only when you exposed something another mode owns — a claimed blocker to the
Decision ladder, a written plan with ceremony steps to Plan mode — and say so in **Next**.
```

### Skills Index row (`ARCHITECTURE.md:69`)

```markdown
| [sanity-check](skills/1-hourly/sanity-check/SKILL.md) | Three modes: is a claimed problem or blocker real and worth fixing now; does each step of a plan change goal state; and what is this work for, in plain words, before a handback. |
```
