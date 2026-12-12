# GH-1838 Part B: shared wait check and owner-controlled return (scope addition)

Refs #1838. Stacked on PR #1839 (Part A, the Rung 2 owner check, head `6ee5a2279`). Part B changes three existing instruction files only; no new suite, gate or registry entry (AGENTS.md GH-831).

Files changed: `skills/1-hourly/unstuck/SKILL.md` (canonical), `PAGES/skills.html` and `skills/2-daily/review-code-xyz/SKILL.md` (the two summaries that restated the old behavior). No owner skill is edited.

## Plan approval status (stated plainly)

The Part B plan is NOT Codex-approved. Codex plan review failed in rounds 1 to 3 and in the restricted fourth review; the operator then authorized a ladder-wide revision and one focused delta review, which passed the ladder-wide wording and failed only a placement check. That check was fixed in plan commit `699a50ba2`, which no reviewer saw. The operator then recorded an explicit plan-approval override: "I accept the revised plan without that review." Accepted plan: `PROJECT/2-WORKING/GH-1838-UNSTUCK-EGM-LITE.md` at `699a50ba261d3445cde1a3c86499d91bfc8f61ab`. Final Codex QA on the implementation is separate and was not waived (see the PR body for its verdict and head).

## What changed

1. Wait check for Tripwires 1-3: a protected wait must be a verified supported continuation for the exact awaited result, with owner, watch or job identity, next action and unexpired deadline in the existing handoff; pending operator decisions, confirmations and documented holds protect only while their condition applies; lost, expired or mismatched continuations, required failed checks, false completion and re-litigation are not excused; no duplicate watchers or polling.
2. One ladder-wide "Owner check, before any write or dispatch" paragraph after the five-rung diagram: under an owning workflow every write or dispatch (intake, repair handoff, cleanup, recovery, re-entry) comes only after the owner's terminal-state, canonical-record, stopped-ownership, saved-result, authorization and remaining-budget checks, in the owner's order; a hold or stop is reported and nothing is written.
3. Rung 5 "Return control through the owning workflow": terminal boundary, stopped-writer proof, then saved-result reconciliation, then the owner's supported verb for the item's actual state on the same record, attempts, absolute deadlines and budgets; never a second writer, fresh allowance or extended deadline. Recital item 5, the diagram line, the Rung 5 heading and the watchdog handshake follow (the handshake no longer says "rather than terminating").
4. PAGES and review-code-xyz: the smallest consistency edits (a bounded wait exception, owner-controlled return wording), not copies of the new paragraphs.
Preserved byte-identical: Rungs 1-4 bodies including the Rung 2 EGM-lite paragraph and the Rung 3 intake line, recital item 4, the UNSTUCK receipt, the routing section and the front matter.

## Evidence in this folder

- `guard-markers.txt`: marker probes with real exit codes (positive markers rc 1 at the PR head and rc 0 at the head; unique negative markers rc 0 then rc 1; retained text rc 0 at both; baseline sanity probes). Includes the placement check against the diagram's closing fence, the falsifier that moves the paragraph one line across the fence (the check fails and marker presence still passes, and the weaker heading-only order check passes it, which is why the stronger check exists), and the overbroad-wait mutation check.
- `guard-diff-check.txt`: per-file hunks and exact removed lines against the PR head, byte-identical section comparison, and the changed-path lists.
- `guard-tabletop.md`: 20 rows (the seven required scenarios with variants, including the unknown-writer Workhorse handoff and the PAGES bullets and the review-code-xyz summary read alone). Each row has an expected result written first, a quoted unchanged-text line as the red control where behavior changed, and rows labelled preserved where it did not.
- `guard-consumer-walk.md`: main and adjacent smoke read-throughs and the remaining-phrase scan.
- `provenance.jsonl`: file hashes, base, commit, and the manual-check records.
The earlier `SUMMARY.md`, `marker-search.txt` and `diff-check.txt` cover Part A and are kept.

## Limits

The tabletop and walks are the author's reading of instruction text against owner contracts. No Kickstart, Flywheel, Jog, Workhorse or merge-cleanup run was started and no write or dispatch was measured. Flywheel step 5 still says "re-drive the primary engine" (owner skill, excluded, compatible because it preserves Jog's recovery order). The XYZ-mini child and the live Pages deploy receive this text only through a later publication and the merge-triggered Pages workflow, which this change does not run.
