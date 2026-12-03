---
gh_issue: 1787
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1787
title: "review-pr-xyz: check that cited receipts cover the reviewed head (freshness and provenance under the Evidence claim)"
status: "Active (2-WORKING)"
created: 2026-12-02
updated: 2026-12-02
owner: start-task
doc_type: bugfix
effort: 1
complexity: 1
risk: 1
phases: 1
goal: "Make a review-pr-xyz report say when a cited run does not cover the reviewed head, or when its receipt does not show what its label says."
branch: fix/XYZ-forge-gh1787-receipt-freshness-2026-12-02
context_tags: [qa, review-pr-xyz, receipts, attestation, skills]
non_goals:
  - "No new claim row, verdict word, skill, suite, gate, hook or script"
  - "No edit to relay_attest.py and no change to the other six claim types"
  - "No judgement on whether a post-attestation change was safe"
---

# GH-1787 · Cited receipts must cover the reviewed head

## Status

| What was just completed | What's next |
|---|---|
| Plan QA round 1 (Codex): FAIL, 3 Blockers, 1 Should, 2 Nits. All seven accepted and written into the plan text: one verdict per claim after three checks, transcript-only exclusions by default, comparison pinned to `headRefOid`. Base-rate breakdown recomputed; expected readings pinned for four witness PRs. | Codex plan QA round 2 of 3. On approval: `--accepted-start`, implement the Evidence row, record the witnesses and the smoke, final QA, ready PR. |

## Rating (2026-12-02, existing `rated` vocabulary)

`pri 75 / sev 60 / appeal 50 / effort 90`.

- **Consequence.** A `review-pr-xyz` report can call a PR's evidence valid when the run predates the code it is cited for, so unreviewed changes can merge with an approved review on record. No shipped defect has been traced to it, and recovery is a repeat review. No data loss and no crash, so severity sits below the high band.
- **Recurrence (a steady proxy, not a trend).** PRs merged to `development`, classified by the PR's own non-merge commits after its latest `relay-drive: attest` commit. 2026-11-10 to 11-23: 83 merged, 60 attested, 16 with commits touching implementation paths (27%). 2026-11-24 to 12-02: 72 merged, 47 attested, 14 (30%), 31 with only records after it and 2 with only ledger or view files. A further 23 and 25 merged PRs carry no driver attestation at all. The proxy counts post-attestation changes; it does not by itself show that a stale review was accepted.
- **Same window, by endpoint diff.** 2026-11-24 to 12-02, comparing each PR's head with its attested revision and excluding only `relay-system/`: 7 fresh, 40 with changes. 14 of the 40 changed only records, ledger or view paths. 22 of the 47 merged `development` after the attestation, so an endpoint diff also counts upstream content.
- **Uncertainty.** Classification is by path and commit subject. Only #1588 was read in detail, plus the four witness PRs below. Some of the others may be covered by a manual review the driver does not attest. "Latest attestation" is the newest `relay-drive: attest` commit in the PR's own range, so for a few PRs it is a plan-QA attestation, which covers the plan and not the implementation.
- **Overrides.** None. Appeal is neutral. Priority is severity-led, raised because the operator chose this issue first among #1787–#1790.

## Observed problem

`review-pr-xyz` validates seven claim types. Its Evidence row (`skills/2-daily/review-pr-xyz/SKILL.md:111`) says to re-run the named suite or read the actual check run. It does not ask whether a cited run still describes the PR's head, or whether the receipt shows what its label says.

PR #1588 is the worked case. Its attestation block reads `reviewed-head: 6d507781…`, `status: Approved`, `gate-run: undeclared`, with no `driver-gate:` line (`relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169`). So it carries a Reviewer approval and no gate evidence. Commit `9b7a90b53` then changed five prompt surfaces and three pin suites. The PR merged 27 minutes later. Its live Form 2 smoke had run at `0e7ad6171`. The smoke's `provenance.jsonl` line has a `reviewer` field and no producer field; the transcript names `claude-a` as Producer (`layer-b2-smoke-relay-transcript.md:74`); the only driver log is the Reviewer's.

Witnessed controls, reproduced in the task clone at `development@34d478c84`:

| Control | Command | Result |
|---|---|---|
| Green | `git diff --quiet 6d5077815 ca92a0c02 -- . ':(top,exclude)relay-system'` | exit 0 (transcript-only change) |
| Red | same, with `9b7a90b53` | exit 1 |
| Ancestor | `git merge-base --is-ancestor 6d5077815 9b7a90b53` | exit 0 |
| Missing object | `git merge-base --is-ancestor 0000000000000000000000000000000000000000 9b7a90b53` | exit 128, `fatal: Not a valid commit name` (fails before any diff) |
| Non-ancestor | `git merge-base --is-ancestor 71b7e83e2 9b7a90b53` (`71b7e83e2` resolves, on another branch) | exit 1 |

## Recon (what was traced)

Documentation-only change: the consumer path is an agent invoking `/review-pr-xyz`, which reads Phase 1 and follows the claim table. Phase 0 already pins the report to `headRefOid` (`skills/2-daily/review-pr-xyz/SKILL.md:94–95, 178`). No runtime recon applies.

| Seam | Role |
|---|---|
| `skills/2-daily/review-pr-xyz/SKILL.md:111` | Evidence claim row (the one row edited) |
| `skills/2-daily/review-pr-xyz/SKILL.md:116–120` | Verdicts: Valid / Invalid / Unverifiable (the Invalid line gains `Invalid — stale`) |
| `skills/2-daily/review-pr-xyz/SKILL.md:122–126` | Early exit (gains one sentence) |
| `skills/2-daily/review-pr-xyz/SKILL.md:158–184` | Phase 4 report (the example table gains one row) |
| `utils/py/relay_attest.py:474–529` | `candidate_ok()`: isolation, ancestry (`:508–513`), whole-tree diff with literal exclusions (`:514–526`), error handling (to `:529`). Referenced; not edited |
| `utils/py/relay_attest.py:319–327, 341–349` | `gate-run:` is the Reviewer's declaration; `driver-gate:` is a gate the driver ran |
| `utils/py/relay_attest.py:38` | `PHASE_RECORDS`, excluded only beside the relay file |
| `utils/py/hosted_lane_publish.py:50–51` | `EXACT`: ledger and view files the reconcile writes |
| `utils/pdda/pdda.sh:1039–1048` | The docs gate's input set includes `PROJECT/PDDA.md` |
| `utils/ci-route.sh:6, 43, 54, 461–465` | Route definitions; the ledger files are a real route |
| `test/gh306-registry-bidirectional.sh:60` | `gh778-review-code-skill.sh` is EXEMPT (GH-831) and runs in no runner |

Not traced: how often a review-pr-xyz report already notices a stale receipt unaided (6 reports since 2026-11-24; none records a freshness check).

Lesson applied (`LESSONS-LEARNED.md`, "Ship a gate's producer in the same change you ship the gate"): this rule asks authors for receipts that carry a revision and role fields. The attestation producer already writes `reviewed-head`, `reviewer` and `gate-run`. For a receipt that lacks a field, the rule reads `Unverifiable` and names the missing field as a Suggested Fix, so the review itself drives the producer and nothing gates on a field nobody writes. No producer change is needed in this PR.

## Preflight Bet Check

- **Outcome sought.** A reader of a review-pr-xyz report can tell whether each cited run covers the head, and what the receipt does and does not establish.
- **Smallest viable bet.** One existing claim row, extended; one verdict marked `Invalid — stale`; one example row. One file.
- **Alternatives rejected.** (1) Two new rows and a fourth verdict word: needs the Ladder (`:55`) and Early exit rewritten for no gain (consult, Codex and Agy). (2) An include-list diff (`-- <covered paths>`): misses changes outside a guessed scope (consult, both). (3) Blanket exclusions for `PROJECT/`, `TESTS-RESULTS/` and the ledger: unsound when those files are the receipt's inputs (plan QA round 1, Codex). (4) A mechanical check in `candidate_ok()`: not asked for; add it only if reviews show the manual step is skipped. (5) New pins in `gh778`: the suite is EXEMPT and runs nowhere.
- **Rollback.** `git revert` of the PR. Easy.

## Plan (smallest bet)

All edits are in `skills/2-daily/review-pr-xyz/SKILL.md`.

1. **Evidence row (`:111`).** Add the examples "QA approved", "smoke passed", "red on base", and one sentence: "For a run the PR cites by receipt, also check that the receipt supports its claim (below)."
2. **New block after the verdict list (after `:120`).** The exact text:

   ```markdown
   **Does a cited receipt support its claim?** A receipt is an attestation block, a `provenance.jsonl`
   line, a gate receipt or a recorded smoke. For each run the PR, its body or its plan cites, give the
   claim one verdict after all three checks. Compare against `headRefOid` (Phase 0), not a movable `HEAD`.

   1. *Ancestor.* `git merge-base --is-ancestor <receipt-sha> <headRefOid>` exits 0. A missing SHA,
      an unknown object or a non-ancestor → **Unverifiable**, with that reason. Name the missing field
      as a Suggested Fix for the author.
   2. *Freshness.* List the PR's own paths: `git diff --name-only origin/<base>...<headRefOid>`. Then
      `git diff --quiet <receipt-sha> <headRefOid> -- <those paths>`. Changes merged in from the base
      branch are not the PR's; say so instead of counting them. Exit 0 → fresh. Exit 1 → read each
      changed path. A change to an input the receipt read (the code, the plan for a Plan-QA receipt,
      `PROJECT/PDDA.md` for a docs gate, the ledger for a releases check) → **`Invalid — stale`**.
      A record-only change the receipt did not read (a receipt added later, a status table, a
      regenerated view) → still fresh. List each with its reason. Any other git exit → **Unverifiable**,
      with the error. Freshness is necessary, not sufficient: it says nothing about flags, untracked
      inputs, the working tree, dependencies or the environment.
   3. *Provenance.* Read the receipt's own fields, not its label. A usable receipt names the revision
      it ran at, its stage and scope, who ran it in which role, and the result. Where the claim depends
      on them, it also carries the command, the execution mode and the skip flags, or links evidence
      for those facts. Spellings differ (`reviewed-head`, `reviewed_head`, `candidate_sha`); map them
      by meaning.

   Then the verdict. **Valid**: fresh, and the receipt shows what the label says. **`Invalid — stale`**:
   fresh failed on an input; the run was real and does not describe the head. **Invalid**: the receipt
   contradicts the label (it names `claude-a` for a role the label calls driven). **Unverifiable**: the
   receipt is silent or incomplete on something the claim needs. Report only what the sources
   establish. An attestation block's `gate-run:` line records what the Reviewer declared; its
   `driver-gate:` line records a gate the driver ran. Read both before saying whether a gate ran. A
   receipt that names a narrower scope (`route=docs`) is judged against the coverage that route
   defines in `utils/ci-route.sh`; a red-on-base receipt against its intended base.
   ```

3. **Verdict list (`:118`).** The Invalid line gains: "`Invalid — stale` when the evidence was real but does not cover the head."
4. **Early exit (`:122–126`).** Add: "A stale receipt does not trigger the early exit: a stale supporting claim leaves the core premise to be judged on its own. Continue Phases 2–3 and repeat what can be repeated. A stale Final-QA or qualifying-gate receipt is a `[Blocker]` until repeated or replaced."
5. **Phase 4 example table.** Add one row: a "Final QA approved at 6d507…" claim read `Invalid — stale`, with the receipt SHA, the compared SHA and the decisive path.
6. Run `utils/pdda/pdda.sh run`. → zero errors.
7. Record the witnesses and the smoke under `TESTS-RESULTS/2026-12-02+GH-1787/` with `provenance.jsonl` (see Verification).
8. Final Codex relay QA; ready PR to `development`.

**Decisions (after plan QA round 1)**

- *One verdict per claim, after all three checks.* A clean diff is a freshness result, not a verdict. #1588's trailer at `ca92a0c02` supports "Final QA approved" and cannot support "qualifying gate passed".
- *Transcript-only exclusions by default.* `candidate_ok()`'s literal paths. Every other changed path is read and listed with a reason; the reviewer decides whether the receipt read it as an input.
- *The PR's own paths only.* 22 of 47 attested PRs since 2026-11-24 merged `development` after the attestation.
- *`Invalid — stale` is not an early-exit trigger.* The claim is true; the fix is to repeat the run. The core premise is judged separately.
- *A Plan-QA receipt covers the plan.* #1613's plan changed +9/−9 and #1679's +3/−2 after their Plan-QA approvals, and neither branch carries a Final-QA approval. Both read `Invalid — stale` on the plan input and establish nothing about the implementation.

**Expected readings for the witness PRs** (PR's own paths by `git diff --name-only <merge>^1...<head>`, compared with the latest attested revision):

| PR | Latest receipt | Changed after it, among the PR's own paths | Expected reading |
|---|---|---|---|
| #1608 | Final QA (`b139faad5`) | 13 of 15, including 4 code paths under `skills/3-weekly/skills-army-hq/` | `Invalid — stale` |
| #1613 | Plan QA (`bff4f1ab4`) | 14 of 14, including the plan (+9/−9) | `Invalid — stale` on the plan input |
| #1679 | Plan QA (`115952ba7`) | 13 of 13, including the plan (+3/−2) | `Invalid — stale` on the plan input |
| #1728 | Final QA (`c83a1052d`) | 1 of 15: a file under `relay-system/` | `Valid` |

## Acceptance

- [ ] The Evidence claim row carries the three checks and the four verdict lines. Verdict words are `Valid`, `Invalid`, `Unverifiable`; `Invalid — stale` is Invalid with a reason. No fourth verdict word.
- [ ] Red control on one input: the base text and the new text each read on #1588, as Claim Validation rows, scored against a stated expectation. Base: no stale finding. New: "Final QA approved at `6d507781`" → `Invalid — stale` at `9b7a90b53` with a `[Blocker]`, and `Valid` at `ca92a0c02`; "qualifying gate passed" → `Unverifiable` from that trailer; smoke at `9b7a90b53` → `Invalid — stale`; "driven Producer" → not established (no producer field; transcript names `claude-a`; the driver log is the Reviewer's).
- [ ] A missing object reads `Unverifiable` with the reason `merge-base` gives (exit 128). A resolvable non-ancestor reads `Unverifiable` with "not an ancestor" (exit 1). Two distinct witnesses.
- [ ] #1608 → `Invalid — stale`. #1613 → `Invalid — stale` on its plan input. #1679 → `Invalid — stale` on its plan input. #1728 → `Valid`, with the one transcript change listed.
- [ ] `utils/pdda/pdda.sh run` zero errors on the final revision; the classified gate route passes.
- [ ] No new test file, pin, `validate.sh` entry or gate machinery (GH-831); `relay_attest.py` untouched.

## Verification and test scope

No new suites (GH-831). `test/gh778-review-code-skill.sh`, the pin suite for this skill, is EXEMPT, so verification is recorded manual checks under `TESTS-RESULTS/2026-12-02+GH-1787/` with `provenance.jsonl`:

- **Witnesses** (read-only git, run in the task clone; HEAD, `core.bare`, origin and identity compared before and after): the missing-object and non-ancestor cases; the red control on #1588; #1608, #1613, #1679 and #1728. The Phase 4 example row shows the receipt SHA, the compared SHA and the decisive path.
- **Smoke (GH-1088), main path:** act as a `/review-pr-xyz` consumer on #1608 with the new text and record the resulting Claim Validation rows.
- **Smoke, adjacent path:** the same on #1728. → the attestation reads `Valid`.

## Checkout manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1787. The task clone is the sibling folder `XYZ-forge-gh1787-receipt-freshness-2026-12-02` on branch `fix/XYZ-forge-gh1787-receipt-freshness-2026-12-02`. Helper clones and scratch directories will be recorded there as they are created.
