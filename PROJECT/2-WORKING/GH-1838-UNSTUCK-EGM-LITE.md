---
gh_issue: 1838
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1838
title: "unstuck: Rung 2 should name the owning workflow, its record and recovery path before choosing the milestone"
status: "Active (2-WORKING)"
created: 2026-12-05
updated: 2026-12-05
owner: start-task
doc_type: docs
effort: 1
complexity: 1
risk: 1
phases: 1
goal: "Rung 2 of /unstuck names the workflow that owns the next action, its record and its recovery path before the milestone is chosen, so the recovery move does not duplicate or bypass the owner."
---

# GH-1838 · unstuck Rung 2 owner check

## Status

| What was just completed | What's next |
|---|---|
| Issue filed, fresh clone provisioned, recon and plan written. | Codex plan review, then the one-paragraph edit, gate, final review, ready PR. |

## Rating (2026-12-05, existing `rated` vocabulary)

`pri 45 / sev 25 / appeal 50 / effort 90`. Consequence: wasted or duplicated recovery steps when a stalled session picks a milestone without first naming the workflow that already owns the action. No data loss or corruption, hence severity 25. Appeal is the neutral 50 (the operator gave no desirability value). Effort 90: one paragraph in one skill file. Recurrence: one advisory review and no counted incidents, so the trend is unknown. The rating is stored in the RELEASES ledger by `roadmap pickup`; this paragraph is only its rationale.

## Observed problem (recon, base `f10379fcf`)

1. `skills/1-hourly/unstuck/SKILL.md` Rung 1 records the latest authorized outcome, the milestone, the last real movement and the time sink (`:74-79`). Rung 2 then says "State the nearest observable milestone in one sentence" and "List only what must be true for that milestone" (`:88-94`). Nothing between them asks which workflow already owns the next action, where it records state, or how it recovers.
2. Rung 3 protects settled decisions and real failures (`:96-139`). Rung 4 keeps authorization boundaries (`:173-180`). Rung 5 re-drives the primary engine and returns to a parent ladder (`:182-209`). None of them is the owner check, and the issue does not ask to change any of them.
3. Prior art: `prior_art_recon.py` and `gh` searches find no open PR, merged PR or issue for this ask (the one "possible existing fix", #2, is an unrelated closed issue). The shared wait/duplicate-writer guard for Rung 5 is evaluated separately and stays out of this diff.
4. Consumers of the text: the skill is loaded by name. Its Rung 2 summary line (`:38`) is a short recital and is deliberately unchanged. `test/gh589-xyz-mini-sync.sh:62` lists `unstuck` as a published skill name and reads no Rung text. No suite pins Rung 2 wording; `AGENTS.md` *No new tests* (GH-831) forbids adding one.
5. Input evidence: the Codex-only advisory `/consult` of 2026-12-05 (Agy returned quota 429) answered "yes, in a smaller inline form". It is advisory, not cross-model consensus; its suggested wording is a bounded recommendation that this plan adjusts after live source review (next section).

## Plan (one ordered list)

Existing subsystem and writer: the `/unstuck` skill text, extended in place. No new file, artifact, receipt field or runtime path.

1. `skills/1-hourly/unstuck/SKILL.md`, Rung 2: insert one paragraph immediately before "State the nearest observable milestone in one sentence." and leave every other line unchanged. Wording:

   > Before naming the milestone, use Rung 1 and current evidence to briefly restate the latest authorized outcome and identify the workflow that owns the next action, its existing record, and its supported recovery path, where applicable. Choose the milestone within that owner's scope, gates, and remaining budget; this check adds no step before Rung 3.

   Adjustments from the advisory wording, from live source review: (a) "Before naming the milestone" gives the paragraph its antecedent, because it sits above the sentence that names the milestone; (b) "to yourself" is dropped because Rung 1's first recorded line already holds the authorized outcome and the paragraph specifies no output, so the existing record supplies the restatement; (c) "continue directly to the blocker test" becomes "adds no step before Rung 3", because Rung 2's own milestone sentence and prerequisite list still follow the paragraph, and sending the reader straight to Rung 3 would skip them.
   -> expect: `git diff origin/development -- skills/1-hourly/unstuck/SKILL.md` is one hunk of added lines only, directly above the "State the nearest observable milestone" line, with no line of Rungs 1, 3, 4 or 5, the recital, the UNSTUCK receipt or the routing section changed. Separately, `git diff origin/development --name-only` lists only that skill, this working doc, the relay thread and receipts, `TESTS-RESULTS/2026-12-05+GH-1838/`, and the ledger files `releases.db` and `releases.sql`.
2. Manual evidence `TESTS-RESULTS/2026-12-05+GH-1838/` (no suite, no registry entry, GH-831): marker search for the new paragraph at the base commit (red control, exit 1) and at the head (exit 0 with span); an added-lines-only diff check; and a read-through from `/unstuck` entry through Rung 1 and Rung 2 into Rung 3 on two stalls, both owned by Kickstart (the owner of record named at `skills/1-hourly/kickstart/SKILL.md:494-519,756-766,877-884`). Negative control: a run record with a matching posted #1328 R9 handback and no newly authorized receiver work. The owner-first check finds the terminal result, so the milestone is "the terminal result is reported" and it picks no relaunch, redispatch or landing. Positive case: an in-flight run with a supported next action (Transition 4's `resume` first, within remaining budgets). The milestone stays inside that recovery ladder and the read-through proceeds to Rung 3. The proof is limited to Rung 2 routing and the owner's existing stop; Rung 5's relaunch rule and the separate duplicate-writer guard stay outside this diff. `provenance.jsonl` retained.
3. Run the final gate selected by the existing classifier on the approved commit (see Verification).

## Acceptance map

| Issue acceptance item | Observed by | Falsifier |
|---|---|---|
| One paragraph in Rung 2 before the milestone sentence; nothing else behavioral changes | `git diff` shows one inserted paragraph at the Rung 2 heading and no other hunk | A second hunk, or a deleted or changed line, fails it |
| Safety, native-wait, parent-reentry, no-bandages and budget semantics unchanged | Unchanged text of Rungs 3-5 plus the paragraph naming the owner's gates and budget, and read-through result | A diff hunk in Rungs 3-5, or the read-through choosing an action outside the owner's recovery path |
| Independent Codex plan and final review approve | Relay receipts under `relay-system/2026-12-05/` | `STATUS: Approved` absent, nonzero driver exit or empty verdict |
| Routed gate passes on the approved commit | Gate output and receipt | Nonzero exit |

Red control for the marker search: the same command at base `f10379fcf` must exit 1.

## Non-goals

- A mandatory 2-3 sentence paraphrase, a separate non-goals list, a new artifact, receipt field or checklist state, a routine external consult, a new permission, or any delay to the single goal-moving action.
- A Rung 5 redesign. The shared wait/duplicate-writer guard is evaluated separately.
- Editing the recital line at `SKILL.md:38`, installing or deploying the skill, or touching `~/.agents` or any installed copy.
- A new test, suite or registry entry.

## Preflight bet check

- **Outcome sought:** a stalled session picks its recovery milestone from the workflow that owns the next action, so the move does not duplicate that workflow's record or redo a terminal handback.
- **Smallest viable bet:** one added paragraph in Rung 2. Not built: the three-question paraphrase ceremony, any artifact or field.
- **Alternatives rejected:** the full three-question reset duplicates Rungs 1-4 (adjudicated against the source in the advisory review). Folding the check into Rung 1's four lines would change the recorded fields and the recital. Doing nothing leaves the gap between Rung 1 and the milestone choice.
- **Rollback / containment:** one paragraph in one file; revert the single commit. Reversibility: Easy.

## Risks and blast radius

The skill is also published to the XYZ-mini child (`gh589` lists `unstuck`), so the paragraph reaches that child only through the downstream publisher after merge and is not part of this PR. A skill is loaded as instruction text: a poor paragraph could make an agent over-narrate Rung 2. The wording limits this by calling it a brief check with no new step or artifact.

## Verification

Focused: marker search and diff check above. Final gate: selected from the actual changed paths against `origin/development` with the existing classifier (`utils/ci-route.sh`); this skill path and the working doc are expected to route as docs, and the result is recorded, not assumed.

## Lessons Learned

None yet.
