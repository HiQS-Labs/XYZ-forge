---
gh_issue: 1861
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1861
title: "GH-1861: sanity-check gets a Reframe mode — say what the work is for, in plain words, before any handback"
status: In progress — plan drafted, awaiting plan QA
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
related:
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1299
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1352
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
| Recon done; plan drafted with the full proposed text | Plan QA (Codex `gpt-6-astra`), then build and evidence |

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

Line numbers are at the base revision, before this change.

- One file, `skills/1-hourly/sanity-check/SKILL.md` (322 lines). No scripts.
- **Entry.** A model loads the file by name, or picks it from its description. The description is
  the only part a model sees before loading, so a trigger that is not in the description does not
  exist for a model that has not loaded the file.
- **Two ways in today.** The Decision ladder (`:68`) judges one claimed blocker or mechanism and
  ends in a disposition. Plan mode (`:242`) judges every step of a written plan. Neither runs when
  the session is productive but aimed at the wrong outcome.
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
- **Rollback:** revert the commit. Documentation only, one skill file and one index line.

## Requirements

- **R1 — Fork first.** A three-row mode table sits after the intro and above everything else,
  with Reframe as the first row and a precedence rule: an outcome that cannot be stated in one
  plain sentence sends the session to Reframe whatever was asked.
- **R2 — Reframe mode.** Four rungs (For, Assumed, Steps, Now), each reusing an existing test by
  reference. No tool calls, no files, no other skills. An unanswerable question is written
  "unknown" and is itself a finding.
- **R3 — Say.** The mode ends in five plain lines to the operator: This is / I assumed / Done that
  matters / Process only / Next.
- **R4 — Ends there.** Nothing else in the file applies in this mode. It hands over only to a mode
  that owns what it exposed, and says so in Next.
- **R5 — Tripwires.** Before any handback, before any approval ask, after a compaction or resume,
  when explaining evidence without being able to say what it is for, and operator frustration:
  the word "frustrated" plus the cues seen in the observed session (still does not understand
  what is being tried, pulling information out of the agent, too many turns or approvals, asks
  what something is for a second time).
- **R6 — Description.** At most 1,024 characters under the harness rule; names the three modes;
  carries R5's triggers; keeps every trigger phrase the current description has.
- **R7 — Stop before proceed, across rows.** Every pairing of modes that can fit one input, and
  every step that can change the mode, is walked before review (LESSONS-LEARNED: a first-match
  routing table needs an overlap sweep). No pairing may let a proceed move run ahead of a stop
  move, and Reframe's "no tool calls" may never hold back containment of credible ongoing harm.
- **R8 — Evidence.** Manual checks with provenance under `TESTS-RESULTS/`: description length,
  overlap sweep, a main-path and an adjacent-path run by a fresh reader, a red control, the docs
  gate. No new suite (GH-831).

## Plan

One phase. Verification is inline (`-> expect`).

1. **Description.** Replace it with the text in the appendix.
   -> expect: parsed length 886 by the harness rule; the nine trigger phrases of the current
   description each found in the parsed value; the append-only variant measures 1,035 and is
   over the limit (red control).
2. **Fork.** Insert "Pick the mode" after the intro paragraph (`:23`), before "Activation and
   authority" (`:25`), with the three cross-row rules.
   -> expect: overlap sweep below records a route for every pair and every mode-changing step.
3. **Reframe mode.** Insert it directly after the fork.
   -> expect: section is under 45 lines; it states that it ends there.
4. **Index row.** Update the one-line `sanity-check` row in the Skills Index
   (`ARCHITECTURE.md:69`) to name the three modes.
   -> expect: row still links to the skill; no other row changes.
5. **Evidence.** Record under `TESTS-RESULTS/2026-12-06+GH-1861/`: `desc-length.log`,
   `overlap-sweep.md`, `smoke-main.md`, `smoke-adjacent.md`, `red-control.log`, `gates.md`,
   `provenance.jsonl`.
   -> expect: each file nonempty; each verdict traceable to a recorded command and exit code.
6. **Docs gate.** `utils/pdda/pdda.sh run` in a disposable `-gate` clone at the candidate commit.
   -> expect: zero errors.
7. **Final QA, PR.** Codex final QA on the committed diff; push from a disposable clone through
   the installed hook; PR against `development`.
   -> expect: Approved; PR base `development`, head equal to the reviewed commit.

## Overlap sweep

Walked again on the built text and recorded in `overlap-sweep.md`. The pairs and the intended route:

| Input fits | Route | Why it is safe |
|---|---|---|
| Frustrated operator who also names a claimed blocker | Reframe first, then the Decision ladder for the blocker | The failed assumption is corrected before any fix |
| A handback that contains a claimed blocker | Reframe; the blocker is named in Next and goes to the ladder after | No approval ask leaves before the purpose is stated |
| "Is this step necessary?" about a step in a written plan | Plan mode | The outcome can be stated; the plan is the object |
| Plan mode's Step 1 shows the goal itself is wrong | Leave Plan mode, run Reframe | The step that changes the mode is named |
| The ladder's rung 1 cannot state the goal | Reframe first, then back to the ladder | Same |
| Credible ongoing harm surfaces during Reframe | Straight to rung 2 of the ladder | Reframe never holds back containment |
| start-task Step 5 calls for a bet check | Reframe if the outcome cannot be stated; else the ladder | Its question is necessity, which needs a stated outcome first |
| Only "I'm frustrated", nothing else | Reframe | The tripwire does not wait for an object |

## Acceptance

- [ ] Description: 886 characters by the harness rule; three modes named; frustration triggers present; the current description's nine trigger phrases each present in the parsed value.
- [ ] Mode table above the ladder and Plan mode with the precedence rule and all three cross-row rules.
- [ ] Reframe section under 45 lines, four rungs, five-line Say, states that it ends there.
- [ ] Overlap sweep recorded with every row of the table above, on the built text.
- [ ] Main path and adjacent path each run once by a fresh reader given only the built file and the input; outputs recorded.
- [ ] Red control recorded: the current text has no entry for the handback input; the append-only description is refused by the limit.
- [ ] Docs gate: zero errors. No new suite, script or registry entry in the diff.
- [ ] Codex plan QA and final QA: Approved.

## Risks

- **A lost trigger.** A rewritten description can drop a phrase a model relied on. Every current
  trigger phrase is checked against the parsed value, and the two clauses left out are not
  triggers: which sibling skills to reuse, and the deferral and retirement authority. Both stay in
  the body (`:25-61`).
- **A heavier call.** Every `sanity-check` call now passes a mode table. Reframe runs first only
  when the outcome cannot be stated; otherwise the existing routes are unchanged.
- **A longer file.** About 55 lines are added. The fork and Reframe sit at the top and Reframe says
  it ends there, so a reader after five lines does not need the rest.
- **Unproven self-triggering.** Nothing here shows a busy model will load the skill on its own.
  That is measured on the next long run, not claimed.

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
  stops producing evidence, or when asked whether a feature, CI test or other machinery is
  necessary. Plan mode (audit a whole plan for ceremony): "no ceremony", "is this meaningful
  progress", "are we just building machinery", "audit this plan for ceremony", or verification
  sections that outgrow delivery.
```

### Inserted after the intro paragraph

```markdown
## Pick the mode

Read the rows in order and take the first that fits. If you cannot state the outcome in one plain
sentence, run Reframe first, whatever was asked.

| What is in doubt | Mode |
|---|---|
| What you are doing at all: the purpose, what the operator wants or must decide, or what you are about to hand back | Reframe mode, next |
| One claimed blocker, feature, test or gate | The Decision ladder |
| The steps of a written plan | Plan mode |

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
3. **Steps.** Label what remains with Plan mode's labels: progress, proof, safety, ceremony.
4. **Now.** If you stopped in two minutes: the one thing you hand over, the one next action, and
   whether it needs the operator.

If the operator names a rubric or issue, add one question: what would it say about the current
exercise?

Then send only this, in plain words:

- **This is:** <what it is, where it lives, what it's for>
- **I assumed:** <each one, tagged>
- **Done that matters:** <progress and proof>
- **Process only:** <steps labelled ceremony, or none; safety steps stay>
- **Next:** <one action, and whether it needs you>

A failed assumption is corrected before you speak, and a step labelled ceremony does not go to the
operator for approval. Reframe ends there: nothing else in this file applies in this mode. Hand over
only when you exposed something another mode owns — a claimed blocker to the Decision ladder, a
written plan with ceremony steps to Plan mode — and say so in **Next**.
```

### Skills Index row (`ARCHITECTURE.md:69`)

```markdown
| [sanity-check](skills/1-hourly/sanity-check/SKILL.md) | Three modes: is a claimed problem or blocker real and worth fixing now; does each step of a plan change goal state; and what is this work for, in plain words, before a handback. |
```
