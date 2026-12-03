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
| Issue #1787 filed with Codex + Agy consult dispositions. Task clone provisioned at `development@34d478c84`. Ledger row `rmi-01M8X7SHN9JZDQEVF9JETDCKCZ` rated `75/60/50/90`. Recon and plan written. | Codex plan QA (Step 6). On approval: `--accepted-start`, implement the Evidence row, record the witnesses and the smoke, final QA, ready PR. |

## Rating (2026-12-02, existing `rated` vocabulary)

`pri 75 / sev 60 / appeal 50 / effort 90`.

- **Consequence.** A `review-pr-xyz` report can call a PR's evidence valid when the run predates the code it is cited for, so unreviewed changes can merge with an approved review on record. No shipped defect has been traced to it, and recovery is a repeat review. No data loss and no crash, so severity sits below the high band.
- **Recurrence (steady, not rising).** Same method on two windows. 2026-11-10 to 11-23: 83 PRs merged, 60 attested, 16 with their own non-merge commits touching implementation paths after their latest attestation (27%). 2026-11-24 to 12-02: 72 merged, 47 attested, 14 (30%). About 1.1 to 1.6 such PRs a day. A further 23 and 25 merged PRs in the two windows carry no driver attestation at all.
- **Uncertainty.** Classification is by path and commit subject. Only #1588 was read in detail. Some of the others may be covered by a manual review the driver does not attest. "Latest attestation" is the newest `relay-drive: attest` commit in the PR's own range, so for a few PRs it is a plan-QA attestation, where later implementation is expected.
- **Overrides.** None. Appeal is neutral. Priority is severity-led, raised because the operator chose this issue first among #1787–#1790.

## Observed problem

`review-pr-xyz` validates seven claim types. Its Evidence row (`skills/2-daily/review-pr-xyz/SKILL.md:111`) says to re-run the named suite or read the actual check run. It does not ask whether a cited run still describes the PR's head, or whether the receipt shows what its label says.

PR #1588 is the worked case. Its attestation block reads `reviewed-head: 6d507781…`, `status: Approved`, `gate-run: undeclared` (`relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169`). Commit `9b7a90b53` then changed five prompt surfaces and three pin suites. The PR merged 27 minutes later. Its live Form 2 smoke had run at `0e7ad6171`, with `claude-a` as Producer (`TESTS-RESULTS/2026-11-23+GH-1587/provenance.jsonl` line 5 has a `reviewer` field and no producer field).

Witnessed controls, reproduced in the task clone at `development@34d478c84`:

| Control | Command | Result |
|---|---|---|
| Green | `git diff --quiet 6d5077815 ca92a0c02 -- . ':(top,exclude)relay-system'` | exit 0 (transcript-only change) |
| Red | same, with `9b7a90b53` | exit 1 |
| Ancestor | `git merge-base --is-ancestor 6d5077815 9b7a90b53` | exit 0 |
| Missing SHA | `git diff --quiet 6d5077815 0000000000000000000000000000000000000000 -- .` | exit 128 |

## Recon (what was traced)

Documentation-only change: the consumer path is an agent invoking `/review-pr-xyz`, which reads Phase 1 and follows the claim table. No runtime recon applies.

| Seam | Role |
|---|---|
| `skills/2-daily/review-pr-xyz/SKILL.md:111` | Evidence claim row (the one row edited) |
| `skills/2-daily/review-pr-xyz/SKILL.md:116–120` | Verdicts: Valid / Invalid / Unverifiable (one line gains `Invalid — stale`) |
| `skills/2-daily/review-pr-xyz/SKILL.md:122–126` | Early exit (gains one sentence) |
| `skills/2-daily/review-pr-xyz/SKILL.md:158–184` | Phase 4 report (the example table gains one row) |
| `utils/py/relay_attest.py:474–529` | `candidate_ok()`: isolation, ancestry (`:508–513`), whole-tree diff with explicit exclusions (`:514`). Referenced; not edited |
| `utils/py/relay_attest.py:38` | `PHASE_RECORDS` |
| `utils/py/hosted_lane_publish.py:50` | `EXACT`: ledger and view files the reconcile writes |
| `test/gh306-registry-bidirectional.sh:60` | `gh778-review-code-skill.sh` is EXEMPT (GH-831) and runs in no runner |

Not traced: how often a review-pr-xyz report already notices a stale receipt unaided (6 reports since 2026-11-24; none records a freshness check).

Lesson applied (`LESSONS-LEARNED.md`, "Ship a gate's producer in the same change you ship the gate"): this rule asks authors for receipts that carry a revision and role fields. The attestation producer already writes `reviewed-head`, `reviewer` and `gate-run`. For a receipt that lacks them, the rule degrades to `Unverifiable` and names the missing field as a Suggested Fix, so the review itself drives the producer. No producer change is needed in this PR.

## Preflight Bet Check

- **Outcome sought.** A reader of a review-pr-xyz report can tell whether each cited run covers the head.
- **Smallest viable bet.** One existing claim row, extended; one verdict marked `Invalid — stale`; one example row. One file.
- **Alternatives rejected.** (1) Two new rows and a fourth verdict word: needs the Ladder (`:55`) and Early exit rewritten for no gain (consult, Codex and Agy). (2) An include-list diff (`-- <covered paths>`): misses changes outside a guessed scope; an include list is not the semantics of `candidate_ok()` (consult, both). (3) A mechanical check in `candidate_ok()`: not asked for; add it only if reviews show the manual step is skipped. (4) New pins in `gh778`: the suite is EXEMPT and runs nowhere.
- **Rollback.** `git revert` of the PR. Easy.

## Plan (smallest bet)

All edits are in `skills/2-daily/review-pr-xyz/SKILL.md`.

1. **Evidence row (`:111`).** Add the examples "QA approved", "smoke passed", "red on base", and one sentence: "For a run the PR cites by receipt, also check that the receipt covers the head (below)."
2. **New block after the verdict list (after `:120`).** The exact text:

   ```markdown
   **Does a cited receipt cover the head?** A receipt is an attestation block, a `provenance.jsonl`
   line, a gate receipt or a recorded smoke. For each one the PR, its body or its plan cites:

   1. *Ancestor.* `git merge-base --is-ancestor <receipt-sha> HEAD` exits 0. The receipt has no SHA,
      the SHA is missing, or it is not an ancestor → **Unverifiable**. Name the missing field as a
      Suggested Fix for the author.
   2. *Diff.* `git diff --quiet <receipt-sha> HEAD -- . ':(top,exclude)<path>' …` over the whole tree
      minus the excluded paths below. Exit 0 → **Valid**. Changes → **`Invalid — stale`**: the run was
      real and does not describe the head. List changes under `PROJECT/` and `TESTS-RESULTS/` in the
      report; they do not make a receipt stale.
   3. *Provenance.* Read the receipt's own fields, not its label. A receipt covers only the role and
      stage it records (`gate-run: undeclared` means no gate ran). A label wider than the receipt is
      **Invalid**. Record which roles ran headless, which the orchestrating session did by hand, and
      which skip flags were set.

   Excluded paths: `relay-system/`, the relay file, `ESCALATION.md`, `PHASE-INTERRUPTED.md` (what
   `utils/py/relay_attest.py::candidate_ok` allows), plus `TESTS-RESULTS/`, `PROJECT/`, and the
   ledger and view files (`utils/py/hosted_lane_publish.py` `EXACT`, `LESSONS-LEARNED.md`,
   `ARCHITECTURE.md`). A receipt that names a narrower scope (a `route=docs` gate) is judged against
   that scope; a red-on-base receipt against its intended base.
   ```

3. **Verdict list (`:118`).** The Invalid line gains: "`Invalid — stale` when the evidence was real but does not cover the head."
4. **Early exit (`:122–126`).** Add: "A stale receipt does not trigger the early exit: continue Phases 2–3 and repeat what can be repeated. A stale Final-QA or qualifying-gate receipt is a `[Blocker]` until repeated or replaced."
5. **Phase 4 example table.** Add one row: a "QA approved at 6d507…" claim read `Invalid — stale`, with the diff count as evidence.
6. Run `utils/pdda/pdda.sh run`. → zero errors.
7. Record the witnesses and the smoke under `TESTS-RESULTS/2026-12-02+GH-1787/` with `provenance.jsonl` (see Verification).
8. Final Codex relay QA; ready PR to `development`.

**Decisions for plan QA**

- *Excluded paths are wider than `candidate_ok()`.* A review judges receipts; `candidate_ok()` judges merge eligibility. Without `TESTS-RESULTS/`, `PROJECT/` and the ledger and view files, all 47 attested PRs since 2026-11-24 would read stale (31 changed only receipts or records after attestation).
- *Changes under `PROJECT/` are listed, not ignored.* An acceptance criterion edited after approval would otherwise be hidden.
- *`Invalid — stale` is not an early-exit trigger.* The claim is true; the fix is to repeat the run.

## Acceptance

- [ ] The Evidence claim row carries the freshness rule (ancestor, then tree diff) and the provenance rule. Verdicts used are `Valid`, `Invalid`, `Invalid — stale`, `Unverifiable`. No fourth verdict word.
- [ ] Witness on #1588, recorded: attestation `Valid` at `ca92a0c02` and `Invalid — stale` at `9b7a90b53`; smoke `Invalid — stale` at `9b7a90b53`; Producer not driven; no gate run recorded.
- [ ] Witness on one PR from each group (#1608 fix-after-approval, #1613 after cap escalation, #1679 plan-QA latest): `Invalid — stale`. Witness on a records-only PR (#1728): `Valid`.
- [ ] A missing receipt SHA reads `Unverifiable`, witnessed with exit 128.
- [ ] Red control: the base text and the new text applied to #1588 give different readings. The base row yields no stale finding; the new row yields `Invalid — stale` and a `[Blocker]`.
- [ ] `utils/pdda/pdda.sh run` zero errors on the final revision; the classified gate route passes.
- [ ] No new test file, pin, `validate.sh` entry or gate machinery (GH-831); `relay_attest.py` untouched.

## Verification and test scope

No new suites (GH-831). `test/gh778-review-code-skill.sh`, the pin suite for this skill, is EXEMPT, so verification is recorded manual checks under `TESTS-RESULTS/2026-12-02+GH-1787/` with `provenance.jsonl`:

- **Witnesses** (read-only git, run in the task clone; HEAD, `core.bare`, origin and identity compared before and after): the four controls above, the three group PRs, the records-only PR, the missing-SHA case, and the base-text versus new-text reading on #1588.
- **Smoke (GH-1088), main path:** act as a `/review-pr-xyz` consumer on #1608 with the new text and record the resulting Claim Validation rows.
- **Smoke, adjacent path:** the same on #1728, a PR whose only post-attestation commits are records. → the attestation reads `Valid`.

## Checkout manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1787. The task clone is the sibling folder `XYZ-forge-gh1787-receipt-freshness-2026-12-02` on branch `fix/XYZ-forge-gh1787-receipt-freshness-2026-12-02`. Helper clones and scratch directories will be recorded there as they are created.
