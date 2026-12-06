# GH-1838: /unstuck Rung 2 owner check

Refs #1838. Change: one paragraph added to Rung 2 of `skills/1-hourly/unstuck/SKILL.md`, directly above "State the nearest observable milestone in one sentence." Base `f10379fcf`. No new suite, no gate machinery (AGENTS.md GH-831).

Scope addition (2026-12-05): Part B, the shared wait check and owner-controlled return plus the PAGES and review-code-xyz summaries, is recorded in `SUMMARY-guard.md` with its own evidence files. This file and the two Part A check files below cover Part A only.

## Checks run (manual, recorded here)

1. `marker-search.txt`: the new paragraph is absent at the base (`git grep` exit 1, the red control) and present at the head (exit 0). A control search for the existing milestone sentence at the base exits 0, so the search reads the right file. Order at the head: Rung 2 heading (line 86), new paragraph (88), milestone sentence (90), Rung 3 heading (98).
2. `diff-check.txt`: the skill path shows `2 0` (two added lines: the paragraph and its blank separator), one hunk, no removed or changed line. The branch's changed-path list contains only the skill, the plan doc, the relay thread, this evidence folder and the ledger files `releases.db` and `releases.sql`.

## Read-through (author's walk of the changed text, not independent review)

Entry: `/unstuck` loaded, Rung 1 records the four lines, then the new Rung 2 paragraph, then the unchanged milestone sentence and prerequisite list, then Rung 3. Both stalls are owned by Kickstart.

- **Negative control, matching posted #1328 R9 handback.** Owner: Kickstart. Its record: the run record plus the Step 4b `BASELINE: handoff` mirror and the handback comment. Its recovery path: `skills/1-hourly/kickstart/SKILL.md:916-928` (a resume only re-reads; a matching mirror and comment is terminal with zero writes) and the Terminal rule at `:756-766`. The paragraph makes the agent look for that owner and record first, so the milestone it can choose is "the terminal result is reported". It does not choose a relaunch, redispatch, refresh or landing, because those are outside the owner's scope. Rung 3 then classifies any remaining item against that milestone. Result: the walk stops on the owner's terminal result.
- **Positive case, in-flight run with a supported next action.** Owner: Kickstart, recovery by Transition 4 (`:494-519`): stopped-ownership proof, saved-result reconciliation, then `resume` first within the original budgets. The milestone stays inside that ladder (for example "the run resumes from its saved result"), and the walk proceeds to Rung 3 with no added step. Result: proceeds.
- **Not shown by this walk.** Rung 5's existing batch relaunch rule (`unstuck/SKILL.md:186`) and the separate shared wait/duplicate-writer guard are unchanged and untested here. The walk covers Rung 2 routing and the owner's existing stop only.

## Limits

No suite names Rung 2 text, so no existing suite can fail on this wording. `test/gh589-xyz-mini-sync.sh` lists `unstuck` as a published skill name; the final classified gate and that suite result are recorded in the PR. The XYZ-mini child receives the text only through a later downstream publication, which is not part of this change.
