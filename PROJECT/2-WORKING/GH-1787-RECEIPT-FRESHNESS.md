---
gh_issue: 1787
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1787
title: "review-pr-xyz: check that cited receipts cover the reviewed head (freshness and provenance under the Evidence claim)"
status: "Active (2-WORKING)"
created: 2026-12-02
updated: 2026-12-03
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
| Plan QA Approved (Codex, round 4): receipt `reviewed-head 945f52664`, attested at `c323421c3`. Evidence rule implemented in `b1bb67cf5` as the plan's exact text. Verification recorded under `TESTS-RESULTS/2026-12-03+GH-1787/`: source-level red control (base `0/2`, new `2/2`), 74 read-only witnesses with two identity brackets, the #1588 red control, consumer smokes on #1608 and #1728, and `pdda.sh run` with zero errors. Final QA rounds 1 and 2 returned findings on the evidence records only (six in all); each is corrected without a skill-text or witness change. Final QA Approved (Codex, round 3 of 3): `reviewed-head 1610ba894`, attested at `61af11dbc`. PR #1798 opened at `8f4c65fd8`. CodeRabbit's two Minor findings on it were adjudicated: the plan's gate checkbox now names each tested revision; the `relay-system/` exclusion gap is filed as #1799 and the skill text is unchanged. | Ready PR to `development` (#1798) from branch `fix/XYZ-forge-gh1787-receipt-freshness-2026-12-02`; awaiting merge, which stays with the operator. Open follow-up: #1799. |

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
| Non-ancestor | `git merge-base --is-ancestor 2ac998d13 9b7a90b53` (`2ac998d13` is #1588's merge commit on `origin/development`, resolvable publicly) | exit 1 |
| Red-on-base (intended base) | `git merge-base --is-ancestor 34d478c84 34d478c84` and `git diff --quiet 34d478c84 34d478c84 -- . ':(top,exclude)relay-system'` | exit 0 and exit 0 (fresh against intended base even when the PR head modifies `SKILL.md`) |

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
- **Alternatives rejected.** (1) Two new rows and a fourth verdict word: needs the Ladder (`:55`) and Early exit rewritten for no gain (consult, Codex and Agy). (2) An include-list diff (`-- <covered paths>`) or a PR-own-path filter (`origin/<base>...<headRefOid>`): misses tracked inputs outside a guessed scope, including inputs merged from base (consult, both; plan QA round 2, Codex). (3) Blanket exclusions for `PROJECT/`, `TESTS-RESULTS/` and the ledger: unsound when those files are the receipt's inputs (plan QA round 1, Codex). (4) A mechanical check in `candidate_ok()`: not asked for; add it only if reviews show the manual step is skipped. (5) New pins in `gh778`: the suite is EXEMPT and runs nowhere.
- **Rollback.** `git revert` of the PR. Easy.

## Plan (smallest bet)

All edits are in `skills/2-daily/review-pr-xyz/SKILL.md`.

1. **Evidence row (`:111`).** Add the examples "QA approved", "smoke passed", "red on base", and one sentence: "For a run the PR cites by receipt, also check that the receipt supports its claim (below)."
2. **New block after the verdict list (after `:120`).** The exact text:

   ```markdown
   **Does a cited receipt support its claim?** A receipt is an attestation block, a `provenance.jsonl`
   line, a gate receipt or a recorded smoke. For each run the PR, its body or its plan cites, give the
   claim one verdict after all three checks.

   First, pin the claim's **target revision** (`<target-sha>`): for a claim about the PR head, use
   `headRefOid` (Phase 0), not a movable `HEAD`; for a red-on-base claim (Defect row), use the PR's
   intended base revision (the pinned SHA of `origin/<base>` at review time, or `<merge>^1` when
   auditing a merged PR). A Valid red-on-base receipt establishes only that the failure reproduced on
   base; it never establishes a pass on `headRefOid`. A historical claim ("Final QA approved at
   `<sha>`") names its own revision and can be Valid on its own. When the PR relies on that receipt
   for the head, score head coverage as a second claim against `headRefOid`.

   1. *Ancestor.* `git merge-base --is-ancestor <receipt-sha> <target-sha>` exits 0. A missing SHA,
      an unknown object or a non-ancestor → **Unverifiable**, with that reason. Name a missing field
      as a Suggested Fix for the author.
   2. *Freshness.* Compare the whole tree between `<receipt-sha>` and `<target-sha>`, excluding only
      `relay-system/` and (when the receipt is a relay attestation outside `relay-system/`) the relay
      file itself plus any `ESCALATION.md` or `PHASE-INTERRUPTED.md` beside it
      (`utils/py/relay_attest.py:514–522`):
      `git diff --quiet <receipt-sha> <target-sha> -- . ':(top,exclude)relay-system'`.
      Exit 0 → fresh. Exit 1 → list and read the changed paths (whether from PR commits or merged in
      from the base branch). Any change to an input the receipt read (code, tests, dependencies, the
      plan for a Plan-QA receipt, `PROJECT/PDDA.md` for a docs gate, the ledger for a releases check)
      → **`Invalid — stale`**, citing the decisive path(s). If the receipt's input scope cannot be
      determined → **Unverifiable**. A change stays fresh only if you establish that every changed
      path is outside the receipt's inputs (a record added later, a status table, a regenerated view,
      or a base-merge change proven outside the receipt's scope); name each additional excluded path
      or group with its reason. Any other git exit → **Unverifiable**, with the error. Freshness is
      necessary, not sufficient: it says nothing about flags, untracked inputs, the working tree,
      dependencies or the environment.
   3. *Provenance.* Read the receipt's own fields, not its label. A usable receipt names the revision
      it ran at, its stage and scope, who ran it in which role, and the result. Where the claim depends
      on them, it also carries the command, the execution mode and the skip flags, or links evidence
      for those facts. Spellings differ (`reviewed-head`, `reviewed_head`, `candidate_sha`); map them
      by meaning.

   Then the verdict. **Valid**: fresh against `<target-sha>`, and the receipt shows what the label
   says. **`Invalid — stale`**: fresh failed on an input; the run was real and does not describe
   `<target-sha>`. **Invalid**: the receipt or its linked evidence contradicts the label (a Plan-QA
   receipt cited as Final QA; a "driven Producer" label on a turn the evidence shows was manual).
   **Unverifiable**: the receipt is silent or incomplete on something the claim needs (an actor is
   named without an execution mode). Report only what the sources establish. An attestation block's
   `gate-run:` line records what the Reviewer declared; its `driver-gate:` line records a gate the
   driver ran. Read both before saying whether a gate ran. A receipt that names a narrower scope
   (`route=docs`) is judged against the coverage that route defines in `utils/ci-route.sh`.
   ```

3. **Verdict list (`:118`).** The Invalid line gains: "`Invalid — stale` when the evidence was real but does not cover the claim's target revision."
4. **Early exit (`:122–126`).** Add: "A stale receipt does not trigger the early exit: a stale supporting claim leaves the core premise to be judged on its own. Continue Phases 2–3 and repeat what can be repeated. A stale Final-QA or qualifying-gate receipt that the PR relies on for the target revision is a `[Blocker]` until repeated or replaced."
5. **Phase 4 example table.** Add one row to the Claim Validation table (`:167–172`), after the "Tests pass" row:

   ```markdown
      | "Final QA covers the reviewed head" | PR body | Invalid — stale | Receipt `6d507781` (`reviewed-head`, `relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169`); `utils/py/marathon_drive.py` changed between `6d507781` and head `9b7a90b5` |
   ```

6. Run `utils/pdda/pdda.sh run`. → zero errors.
7. Record the witnesses and the smoke under `TESTS-RESULTS/2026-12-03+GH-1787/` with `provenance.jsonl` (see Verification).
8. Final Codex relay QA; ready PR to `development`.

**Decisions (after plan QA rounds 1–3)**

- *One verdict per claim, after all three checks.* A clean diff is a freshness result, not a verdict. #1588's trailer at `ca92a0c02` supports "Final QA approved" and cannot support "qualifying gate passed".
- *Whole-tree freshness diff with transcript-only default exclusions (round 2).* `candidate_ok()`'s literal paths (`relay-system/`, plus the relay file and `ESCALATION.md`/`PHASE-INTERRUPTED.md` beside it when outside `relay-system/`). Every other changed path — whether from PR commits or merged from base — is checked against the receipt's inputs. Filtering to PR-own paths (`origin/<base>...<headRefOid>`) would hide tracked inputs merged from base; PR-own paths may explain authorship or the recurrence proxy, not which inputs a run covered. Any additional exclusion requires a stated reason showing it is outside the receipt's inputs.
- *Select the claim's target revision before Git checks (round 2).* Head claims compare against `headRefOid`; red-on-base claims compare against the PR's intended base (`origin/<base>` pinned at review time, or `<merge>^1` for a merged PR). A base receipt at the intended base stays fresh when the PR head changes the defect file, and establishes only that the failure reproduced on base (never a head pass).
- *`Invalid — stale` is not an early-exit trigger.* The receipt is authentic for its original revision; the fix is to repeat the run. The core premise is judged separately.
- *A Plan-QA receipt covers the plan.* #1613's plan changed +9/−9 and #1679's +3/−2 after their Plan-QA approvals, and neither branch carries a Final-QA approval. Both read `Invalid — stale` on the plan input and establish nothing about the implementation.
- *`Invalid` needs a contradiction (round 3).* A named actor without an execution mode is `Unverifiable`, not `Invalid` (`AGENTS.md:261–265` allows an explicitly chosen driven Claude builder). The skill's example is now a stage contradiction or an evidence-contradicted label.
- *Score the head-coverage claim (round 3).* "Final QA approved at `6d507781`" is true of `6d507781` (`relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169`). The Phase 4 example and the red control score "Final QA covers the reviewed head", with the receipt SHA in the Evidence column. The `[Blocker]` applies when the PR relies on the receipt for the target revision.

**Expected readings for the witness PRs** (whole-tree diff excluding `relay-system/`: `git diff --name-only <receipt-sha> <target-sha> -- . ':(top,exclude)relay-system'`, graded against each receipt's actual stage, target and scope):

| Witness | Receipt (stage & SHA) | Target (`<target-sha>`) | Whole-tree non-relay diff | Expected reading |
|---|---|---|---|---|
| #1608 | Final QA (`b139faad5`, `gate-run: undeclared`) | `headRefOid` `76c34facb` | 910 paths (base merge + 13 PR paths incl. 4 code files under `skills/3-weekly/skills-army-hq/`, e.g. `scripts/intake.py`, `scripts/sync.py`) | Final QA → `Invalid — stale` (code inputs changed); gate claim from trailer → `Unverifiable` |
| #1613 | Plan QA (`bff4f1ab4`, `gate-run: undeclared`) | `headRefOid` `515c998b9` | 12 paths (no base merge), incl. plan `PROJECT/2-WORKING/GH-1612-YESTERDAY-TODAY-RUN-SHEET.md` (+9/−9) and `skills/2-daily/yesterday-today/SKILL.md` | Plan QA → `Invalid — stale` on plan input; establishes nothing about Final QA or implementation |
| #1679 | Plan QA (`115952ba7`, `gate-run: undeclared`) | `headRefOid` `98ecb746f` | 183 paths (base merge incl. `utils/py/jog_run.py` + 13 PR paths incl. plan `PROJECT/2-WORKING/GH-1649-EXPRESS-SKILL-VERIFIER-MAP.md`, +3/−2) | Plan QA → `Invalid — stale` on plan input; establishes nothing about Final QA or implementation |
| #1728 | Final QA (`c83a1052d`, `gate-run: undeclared`) | `headRefOid` `00a1e1ad3` | 0 paths (1 path under `relay-system/`: `relay-system/2026-11-30/gh1671-final3.codex.md`) | Final QA → `Valid` (transcript-only diff); gate claim from trailer → `Unverifiable` |
| GH-1787 red-on-base | Red-on-base check at `34d478c84` (unchanged `SKILL.md` lacks freshness criteria) | Intended base `34d478c84` (while PR head modifies `SKILL.md`) | 0 paths against intended base `34d478c84` | Red-on-base → `Valid` on its own evidence (proves base defect; cannot establish a head pass) |

## Acceptance

- [x] The Evidence claim row carries up-front `<target-sha>` selection, the three checks (whole-tree freshness diff with explicit transcript-only exclusions), and the four verdict lines. Verdict words are `Valid`, `Invalid`, `Unverifiable`; `Invalid — stale` is Invalid with a reason. No fourth verdict word.
- [x] Red control on one input: the base text and the new text each read on #1588, as Claim Validation rows, scored against a stated expectation. Base: no stale finding. New text, on one trailer (`reviewed-head: 6d507781…`, `relay-system/2026-11-23/gh1587-final-qa-v2.md:162–169`): (a) the historical claim "Final QA approved at `6d507781`" → `Valid` on its own terms and it supports nothing about the head; (b) the head claim "Final QA covers the reviewed head" (receipt SHA `6d507781` in the Evidence column) → `Invalid — stale` at `9b7a90b53` with a `[Blocker]` (relied on for the target revision; decisive path `utils/py/marathon_drive.py`) and `Valid` at `ca92a0c02`; (c) "qualifying gate passed" → `Unverifiable` from that trailer; (d) the smoke (`candidate_sha 0e7ad6171`) cited for the head → `Invalid — stale` at `9b7a90b53`; (e) "driven Producer" → `Unverifiable` from the existing sources (no producer field; the transcript names `claude-a` without an execution mode; the driver log is the Reviewer's), and `Invalid` with explicit evidence of a manual Producer turn.
- [x] Both target types recorded in the manual reading: `headRefOid` claims (above) and a red-on-base receipt whose SHA equals the intended base (`34d478c84`) while the tested file (`skills/2-daily/review-pr-xyz/SKILL.md`) changes on the PR head → `Valid` as red-on-base, cannot establish a head pass.
- [x] Whole-tree base-merge falsifier recorded: a base-merged change to a receipt's tested input (e.g. a gate covering `utils/py/jog_run.py` on #1679's endpoint diff `115952ba7..98ecb746f`) is surfaced by the whole-tree diff and reads `Invalid — stale`, whereas a change proven outside the receipt's input scope stays fresh with a stated reason.
- [x] A missing object reads `Unverifiable` with the reason `merge-base` gives (exit 128). A resolvable public non-ancestor (`2ac998d13` vs `9b7a90b53`) reads `Unverifiable` with "not an ancestor" (exit 1). Two distinct witnesses.
- [x] #1608 → `Invalid — stale` (Final QA). #1613 → `Invalid — stale` on its plan input (Plan QA). #1679 → `Invalid — stale` on its plan input (Plan QA). #1728 → `Valid` (Final QA), with the one transcript change listed.
- [x] `utils/pdda/pdda.sh run` exits 0 with no errors at `b1bb67cf5` (`TESTS-RESULTS/2026-12-03+GH-1787/pdda-run.log`) and again through the pre-push documentation gate at each later pushed revision (`de1ce676c`, `8f4c65fd8`; records in `provenance.jsonl`, full outputs not committed). The classified route is docs, tier 1; its gate is the documentation gate.
- [x] No new test file, pin, `validate.sh` entry or gate machinery (GH-831); `relay_attest.py` untouched.

## Verification and test scope

No new suites (GH-831). `test/gh778-review-code-skill.sh`, the pin suite for this skill, is EXEMPT, so verification is recorded manual checks under `TESTS-RESULTS/2026-12-03+GH-1787/` with `provenance.jsonl`:

- **Witnesses** (read-only git, run in the task clone; HEAD, `core.bare`, origin and identity compared before and after): the missing-object and public non-ancestor (`2ac998d13` vs `9b7a90b53`) cases; the red control on #1588; both target types (`headRefOid` witnesses and the GH-1787 intended-base red-on-base control at `34d478c84` with `SKILL.md` modified on the PR head); the whole-tree base-merge input check on #1679 (`utils/py/jog_run.py` surfaced in `115952ba7..98ecb746f`); and #1608, #1613, #1679 and #1728 graded against their actual stage and scope. The Phase 4 example row shows the receipt SHA, the compared SHA and the decisive path.
- **Smoke (GH-1088), main path:** act as a `/review-pr-xyz` consumer on #1608 with the new text and record the resulting Claim Validation rows.
- **Smoke, adjacent path:** the same on #1728. → the Final QA attestation reads `Valid` (and a gate claim from its trailer alone reads `Unverifiable`).

## Checkout manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1787. The task clone is the sibling folder `XYZ-forge-gh1787-receipt-freshness-2026-12-02` on branch `fix/XYZ-forge-gh1787-receipt-freshness-2026-12-02`. Helper clones and scratch directories will be recorded there as they are created.
