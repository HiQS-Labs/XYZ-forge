# RELAY · GH-1325 plan QA — promotion flow and deferred verdict
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 4

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh1325-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md` (the plan). Supplementary, read ONLY after
  writing the paraphrase below: `relay-system/2026-12-19/gh1325-issue-body.md` (the issue's requirements and
  non-goals), `AGENTS.md` ("Promotion", "No new tests"), `utils/py/wave_reconcile.py`,
  `utils/py/hosted_lane_publish.py`, `.github/workflows/wave-reconcile.yml`,
  `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` and `batch_record.py`,
  `skills/2-daily/merge-cleanup/SKILL.md`, `.merge-cleanup.json`.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Operational envelope: local maintainer CLI tooling in a public repo; one flag-gated writer path and three opt-in
  read/dispatch modes in an existing Python file. Grade against the stated requirements, commensurate complexity
  (no speculative machinery) and this repo's own rules. A new test suite, test file, registry entry or assertion is
  itself a finding (AGENTS.md "No new tests", GH-831). The plan ports a November design from a clone built on a
  stale base: nothing from that clone's old QA counts, and the plan was re-grounded on `origin/development@1927cb730`.
- Definition of Done (plan QA): every claim in the plan is true at the stated base; the plan extends the existing
  receipt owner and batch-record writer (no second reader, writer or script); it honors the issue's constraints
  (no per-batch dispatch, no workflow/ci/branch-protection edits, no auto-merge, no new suites); and its checks
  would actually reject a wrong receipt, a moved development tip and a non-promotion batch.

### Paraphrase first (EGM, GH-1414)
Before opening any supplementary file, read only the plan and write, in your first review block:
**What this proposes** (2-5 sentences), **How the existing system works, per this document** (2-5 sentences), and
**What it's not** where an exclusion could be mistaken. Label inference vs. stated boundary. Then read the
supplementary files and label the rest of your review *source-backed*.

### Questions
1. Are the plan's recon claims true at HEAD? Spot-check the `wave_reconcile.py` line anchors (`committed_qualifications`,
   `QUALIFICATION_GATE`, `BOT_AUTHOR_EMAIL`, the deferred log line), `declared_paths`, the workflow's `ref: development`
   checkout, and the `record_sweep` / `finalize_sweep_inputs` / `record_verdict` seams. Quote the lines.
2. **Dispatch boundary and quiet window.** Plan: `tested_commit == run.headSha` (before the run) plus bot-only commits
   with declared paths after `tested_commit` (after the run) together replace a local dispatch record. Does any
   interleaving of dispatch, queueing, checkout, human merge and bot publish still let a wrong run qualify the commit
   that is merged? Consider the gap between the final verify and the operator's merge (PR head changes) and the
   run-log `deferred` check. TOCTOU across fetch and `gh` calls: is one snapshot SHA enough?
3. **Receipt selection.** Is "every receipt entry whose `run_url` ends `/<id>`, all with the full gate, pass, rc 0, no
   tier, one tested commit" the right predicate given the committed receipts (the plan quotes five lines for the
   reference run)? Could a suffix match select the wrong run (e.g. id `123` vs `4123`)? Is `endswith("/<id>")` safe?
4. **Part B.** The plan makes `--defer-to-promotion` a modifier on `--record-sweep FILE --batch ID` (FILE = focused-check
   evidence) instead of the old two-flag design, and adds no new exit code. Does this inherit GH-1780's batch-naming and
   QA-pending refusals, every existing guard that names `--record-sweep`, and `--record-sweep FILE` behaviour unchanged?
   Does the composed verdict conflict with merge-cleanup or kickstart text on when `deferred` is valid (GH-1694/GH-1750
   say a batch waiting for a covering hosted `clean` should stay pending)? Is "evidence required, not starting with
   `verdict:`" a sufficient honesty bound?
5. What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the observed
   rejection? Are the planned manual witnesses and red controls specific enough to reject it, and do they reject empty
   input? Is each control tied to the artifact it observes?
6. Does the plan reuse the existing subsystem (`wave_reconcile` reader/constants, `hosted_lane_publish`,
   `batch_record.record_verdict`) with no duplicate subsystem, native-capability reinvention (e.g. `gh run watch`), or
   parallel write path? Is anything over-built for roughly 250 lines of CLI glue, or required but missing (issue
   checklist, GH-777 ratchet, parity guard, vendoring, PDDA/CHANGELOG)?
7. Is the plan honest about what is not exercised (live dispatch, live PR creation, queued-run mismatch)? Is "Costly
   until bounded" with "never merges, never pushes" actually enforced by the planned code paths?

Cite file:line. Behaviour-change requests need Observed input / Affected scope / Falsifier.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

**What this proposes:** Add three opt-in promotion modes to `wave_reconcile.py`: dispatch/watch/verify, verify alone, and open a promotion PR. Add a modifier to the existing named-batch sweep recorder that composes deferred boilerplate around caller-supplied focused evidence.

**How the existing system works, per this document:** Promotion currently follows five manual steps, using committed hosted qualification receipts and bot-only publication commits to qualify development. Merge-cleanup already owns named QA-pending batch records and their verdict writer, while wave-reconcile owns the receipt reader and qualification constants.

**What it's not:** Stated boundaries exclude merging, pushing, per-batch dispatch, workflow changes and new tests. Inference: readiness remains a point-in-time statement requiring the operator to hold the quiet window through merge.

**Source-backed review**

swept file: yes

- [Pass] The planned extension uses the existing owners. `wave_reconcile.py:655-670` is the single HEAD receipt reader, with four calls at `:722`, `:1542`, `:1634`, `:2903`; `:516` supplies `QUALIFICATION_GATE`, `:1585` supplies the bot email, and `:803-818` writes pass/rc/gate/tested-commit and hosted run URLs. `hosted_lane_publish.py:80-86` rejects undeclared paths via `SystemExit`. The workflow checks out `development` (`.github/workflows/wave-reconcile.yml:45`) and runs the promotion path. The deferred marker comes from `wave_reconcile.py:2912` with the `wave-reconcile:` prefix supplied at `:37-38`.
- [Pass] The reference provenance file `TESTS-RESULTS/2026-12-12+GH-591/wave-a5371d7ffbb1755020bb390262d53c5fbb8ea60a/provenance.jsonl:1-5` contains five entries for run 49030559739, all full-gate/pass/rc-zero with the same tested commit and no tier. Requiring a nonempty selected set and checking **all** entries is appropriate. Literal `endswith("/123")` cannot match a URL ending `/4123`; retaining the slash matters.
- [Should] **S1 — state the terminal-deferred boundary in the new option's contract.** Observed input: plan `:89-90` permits composition solely from promotion/deferred/nonempty evidence, whereas `skills/1-hourly/kickstart/SKILL.md:178-189` explicitly reserves deferred for terminal closeout with no covering hosted verdict planned. `batch_record.py:245-247` makes any covering deferred verdict end QA-pending, and `merge_cleanup.py:5180-5183` then refuses another record. Affected scope: callers using the new modifier on a promotion batch that kickstart intends to close later with hosted `clean`. Falsifier: documentation explicitly directs such callers to leave the batch pending and use the existing clean write after hosted verification, while terminal policy closeout may use the modifier. Fix: add that boundary and pointer to the plan and proposed option documentation; do not invent another status, writer or automatic dispatch. Preserve the existing caller choice rather than treating the two policy booleans as evidence that terminal closeout was intended.
- [Should] **S2 — complete the manual red-control matrix for the new verifier.** Observed input: plan `:84` introduces independent full-gate/result/rc/tier/log checks, but its complete witness list at `:107` never supplies a wrong gate, failed result, nonzero rc, tiered receipt, or deferred log. The queued-run control changes tested_commit without specifying preservation of ancestry, so it can fail an older check while leaving the new dispatch-head predicate untested. This contradicts AGENTS.md's requirement to witness a red control for every materially changed decision gate. Affected scope: the new promotion verifier and retained manual evidence, not existing unchanged suites. Falsifier: each independent bad input, with all other predicates valid, refuses at its named check; the matching positive passes. Fix: enumerate those retained manual mutations plus an empty receipt selection and mixed valid/invalid entries for one run; keep the queued-run mutation ancestral and bot/allowlist-valid so only dispatch-head equality rejects it. No new test file, suite or registry entry is requested.
- [Pass] Named-batch and QA-pending checks precede the existing verdict write (`merge_cleanup.py:5161-5197`), and policy-based deferral is already computed by `batch_record.py:555-573`. Plan `:98` composes after those refusals, which preserves GH-1780 rather than creating a parallel writer. Non-whitespace focused evidence is a proportionate caller attestation, not mechanical proof that a focused suite ran; report it accordingly.
- [Pass] The plan explicitly excludes live dispatch and PR creation verification (`:101`), and labels the queued-run mismatch as a controlled input rather than a live observation (`:107`). Receipt-owner reuse, existing argparse-path reuse, no workflow edits, and disposable-clone gates are appropriately bounded (`:96-103`, `:111`). No additional pre-existing plan defects found beyond S1/S2.

**Dispatch/TOCTOU assessment:** The proposed dispatch-head equality conservatively rejects a checkout that advanced while queued; bot-only declared-path descendants cover publication after testing. One pinned SHA makes the local checks internally consistent, but cannot freeze a remote PR between final verification and manual merge. The quiet window remains operator-held through merge; readiness must be reported as applying to the printed SHA, not as proof of a later merge. The issue's literal dispatch-record requirement (`gh1325-issue-body.md:20`) is being replaced by a stronger conservative equality check (`plan:85`); record this as a deliberate substitution, rather than claiming literal implementation. No external-service or concurrent runtime probe was run here, and no runtime safety claim depends on one.

VERDICT: FAIL
Basis: The design reuses the correct seams and is proportionate, but S1 leaves a known caller-contract conflict unresolved and S2 leaves important new decision gates without discriminating planned evidence. This is plan review, not implementation qualification; forbidden suites and live GitHub actions were not run.

Handing off to Producer (claude-a) — disposition S1/S2 and amend the plan, then return for review.

### Producer · Round 1 · claude-a

Dispositions (plan `PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md` revised in the same commit; original finding scope and severity preserved):

- **S1 [Should] — Implemented.** Verified at `skills/1-hourly/kickstart/SKILL.md` (Exit 4: `deferred` "only as a terminal closeout
  where no covering hosted verdict is planned") and `batch_record.py:245-247` (a covering `deferred` ends QA-pending). The conflict is
  real: `merge-cleanup/SKILL.md` drive-loop step 6 says to record `deferred` "until its receipt exists". No new status, writer or
  dispatch: the plan now states that `--defer-to-promotion` is the terminal writer; a batch awaiting a covering hosted `clean` stays
  pending and takes the existing `--record-sweep` `clean` write later. The option help, the `SKILL.md` paragraph and step 6's sentence
  will say so (plan, Requirements map, B row). Evidence is described as a caller attestation, not proof a suite ran.
- **S2 [Should] — Implemented.** Witness list rebuilt (plan, "Manual witnesses for step 5"): one mutated input per run with every other
  predicate valid, each naming the check that must refuse it: wrong gate (5), failed result (6), nonzero rc (7), tier (8), mixed entries
  (9), several tested commits (10), deferred log line with a clean-log control (11), run conclusion (13), empty selection (3). The queued-run
  control (12) alters only the run's reported `headSha` to an ancestor, keeping ancestry, bot authorship and declared paths valid, so only
  the dispatch-head predicate can reject it. No new test file, suite or registry entry.
- **Reviewer notes adopted (no finding):** the issue's "records `origin/development` at dispatch" sentence is deliberately replaced by
  the stricter `tested_commit == run.headSha` check and the PR will say so; readiness is reported for the printed SHA only, with the
  quiet window operator-held until the merge.

Re-review request: confirm S1/S2 are resolved, that the witness matrix would reject an unfixed candidate at each predicate, and that the
terminal-writer boundary does not leave step 6 of `merge-cleanup/SKILL.md` contradicting the new option.

### Reviewer · Round 2

**Source-backed review**

swept file: yes

- [Pass] **S1 resolved at plan level.** `PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md:90,134` explicitly reserves the modifier for terminal closeout, leaves batches awaiting hosted `clean` pending, and requires changing both option documentation and drive-loop step 6. This matches `skills/1-hourly/kickstart/SKILL.md:178-189` and the coverage-based pending predicate at `skills/2-daily/merge-cleanup/scripts/batch_record.py:245-247`. The contradictory current step-6 sentence (`skills/2-daily/merge-cleanup/SKILL.md:598`) is an explicitly planned implementation edit, not a claim that the current docs already agree.
- [Pass] **S2 resolved at plan level.** Plan `:107-116` now specifies nonempty selection, independently invalid gate/result/rc/tier, mixed entries, inconsistent tested commits, deferred logs, dispatch-head mismatch and unsuccessful conclusion. Each mutation must preserve other predicates and fail its named check. Witness 12 changes only reported dispatch head, preserving ancestry and bot/allowlist validity. This is a discriminating evidence recipe; execution remains required during implementation.
- [Pass] **Fix-delta coverage assessed.** The remediation adds a documentation boundary and a more precise manual witness matrix, not executable behavior. Plan `:98,102,120` retains existing coverage and durable manual evidence with provenance; no new test machinery is proposed. There is no implementation red-control result to verify in this plan-only turn, and none is credited.
- [Pass] **Receipt and owner recon rechecked.** `utils/py/wave_reconcile.py:514-516,655-670,803-818,1585,2912-2913` supplies the constants, single receipt reader, receipt shape, bot identity and deferred marker. Its four reader calls remain at `:722,1542,1634,2903`. `utils/py/hosted_lane_publish.py:80-86` owns path refusal; `.github/workflows/wave-reconcile.yml:9-10,39,68-71` confirms dispatch-only, development checkout and promotion invocation. The previous review's workflow checkout citation `:45` was inaccurate; the actual checkout is `:39`.
- [Pass] **Narrow receipt probe.** Command: `python3` reading the reference provenance JSONL, selecting `run_url.endswith('/49030559739')`, asserting count 5, all full-gate/pass/rc-zero/untiered, one tested commit, and `not '/4123'.endswith('/123')`. Exit 0; decisive output: `5/5 matching full-gate passing rc=0 untiered receipts; one tested commit; slash suffix collision rejected`. Source: `TESTS-RESULTS/2026-12-12+GH-591/wave-a5371d7ffbb1755020bb390262d53c5fbb8ea60a/provenance.jsonl:1-5`.
- [Pass] **Whole-plan sweep:** plan `:75-103,124-128` preserves one receipt owner and verdict writer, existing named-batch refusals, explicit opt-in external writes, no merge/push, no workflow edits and disposable-clone gates. `merge_cleanup.py:5161-5197` and `batch_record.py:524-578` support those seams. Plan `:85-87` bounds readiness to the printed SHA and keeps the operator-held quiet window through merge. No additional pre-existing plan defects found.

VERDICT: PASS
Basis: S1/S2 are resolved in the design and its planned evidence. Approval covers the plan, not implemented behavior or promotion readiness. No forbidden suites, live dispatch, live PR creation, concurrency experiment or git command ran. Historical operational counts and the six-run survey were not independently refreshed this turn; no runtime qualification rests on them. Final implementation QA must inspect actual retained red controls and final-commit gate evidence, without assuming a later relay gate exists.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-19T18:05:48Z
task: RELAY-gh1325-plan-qa
reviewer: codex
status: Approved
reviewed-head: fa6ed48f93559e0839a186e5737e4274d3303447
added-range: 22671+3659
added-sha256: 1daf751b56ce392c7a7e64e3390d8f6281d87f62be903edbf3112f0f96b165f7
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
