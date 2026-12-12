# RELAY · GH-1782 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-02.
-->

NEXT: done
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
6. **Manual relay: commit only the relay file** (`relay(gh-1782-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Review packet

Goal: final independent QA of GH-1782. Read the approved plan
PROJECT/2-WORKING/GH-1782-FINAL-VERIFICATION.md and plan QA receipt
relay-system/2026-12-02/gh1782-plan.codex.md, then the full changed instruction consumers and
TESTS-RESULTS/2026-12-02+GH-1782/MANUAL.md and its evidence/provenance.
Diff: git diff 8ddb448cc5290fa182db0d0243cd14c5bea53673..HEAD.
Local developer workflow, protocol-only instruction change. No new runtime gates/controllers,
no new suites per GH-831. Grade against operator requirements and commensurate complexity.

Questions:
1. Does the canonical protocol authorize exactly one restricted fourth review after three complete
   full reviews, retain earlier findings, pin candidate/evidence, and stop unresolved without reset?
2. Do manual and emitted driven instructions resolve conflicting cap/full-sweep requirements?
   Are ordinary reviews and serious newly noticed defects still correctly handled?
3. Does existing review-once suffice without stacking convergence/factory consult policies?
4. Do start-task Steps 6/8 and relay-xyz point consistently at the canonical contract?
5. Are retained base red controls nonempty/discriminating, smoke paths honest, and existing checks
   enough for this instruction change? Full qualification is still pending after your approval.
6. Any missing requirements, duplicate writer/subsystem, out-of-scope machinery or misleading claims?

No author conversation history supplied. Read files, cite file:line, report concrete findings.
Only edit this thread; scaffold VERDICT/Basis contract applies. This is first full final QA,
not use of the new restricted fourth allowance. Preserve original scope/severity on findings.

## Setup
- Artifact under review: skills/1-hourly/relay/SKILL.md, skills/1-hourly/relay-xyz/SKILL.md, skills/1-hourly/start-task/SKILL.md, relay-automation/new-relay.sh, relay-automation/README.md
- Reviewer: codex   ·   Producer: host
- Started: 2026-12-02
- Definition of Done: GH-1782 plan acceptance plus honest retained verification evidence; no new runtime enforcement claim.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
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

swept file: yes

Reviewed all five artifact files in full, the approved plan/plan QA receipt, and retained manual evidence, logs, scaffold output and provenance. This is the first full final review, not a restricted fourth. No other pre-existing defect requiring a change was found in the swept files.

- [Should] F1 — Distinguish completed nonapproval from failed dispatch in start-task Step 8. `skills/1-hourly/start-task/SKILL.md:391-393` says “Treat a nonzero driver exit ... as a failed review”; `:388` now says failed reviews stop and cannot qualify for the allowance. This conflicts with the very single-review dispatch the workflow selects.
  Observed input: Form 1 artifact contradiction: `skills/1-hourly/relay-xyz/SKILL.md:492` explicitly defines exit 5 with `review-handback` as a successful completed changes-requested review; `utils/py/relay_drive.py:1581-1585` writes that receipt and exits 5 after an appended review block. Feeding this documented third-review result through start-task `:388,391-393` classifies it as failure instead of an eligible substantive third verdict under `skills/1-hourly/relay/SKILL.md:45-48`.
  Affected scope: host-supervised start-task final QA using `--review-once`, with a substantive nonapproval handback during its first three full reviews. An unresolved fourth must still stop.
  Falsifier: walk a third full review with `VERDICT: FAIL`, `STATUS: Open`, a nonempty review block and stop receipt reason `review-handback`, exit 5. Expected: completed review, eligible for repair plus the single restricted fourth. The same exit with `provider-quota`/`turn-error`, or no review block, must remain a failure; a fourth nonapproval must escalate and stop.
  Proposed fix: qualify the blanket nonzero-exit sentence using relay-xyz's existing stop-receipt distinction, and call dispatch/provider/containment failures failures rather than completed changes-requested verdicts. Record the above small instruction walkthrough; no new runtime machinery or suite is needed.
- [Pass] Canonical scope and stop rules are complete: `skills/1-hourly/relay/SKILL.md:39-70` requires three substantive reviews, same-thread consumption, every outstanding finding/disposition/evidence, an immutable candidate, restricted fix/regression review, serious-defect blocking, unresolved fourth escalation and no fifth/reset. `relay-automation/new-relay.sh` emits “That packet overrides the full-sweep and max-round rules for this turn” and “No fifth review or reset”; ordinary whole-file review remains explicit. The manual appendix likewise points to the canonical exception.
- [Pass] Existing dispatch suffices without another subsystem: `skills/1-hourly/relay-xyz/SKILL.md:499-526` uses the same token and contained shim with `--review-once`, forbids retry/reset and consult stacking, and retains failed consumption. Source inspection at `utils/py/relay_drive.py:231-232,1565-1593` shows one-turn handling returns before convergence/consult at `:1620-1626`. This is textual inspection, not an executed runtime test.
- [Pass] Evidence is appropriately limited. `TESTS-RESULTS/2026-12-02+GH-1782/MANUAL.md` asserts both scaffold outputs nonempty before six base-missing/candidate-present controls; `scaffold-controls.txt` retains those six and the two sweep assertions. `new-relay.log` reports “17 pass, 0 fail”; `pkg.log` reports “3 pass, 0 fail”; both provenance entries identify candidate a3c71a56d and the identity brackets match. The main/adjacent walkthrough explicitly says “manual protocol decisions, not executed autonomous round-four reviews.” These support instruction delivery and existing regression checks, not LLM obedience, effectiveness or full qualification. F1 is a missed consumer interaction in that walkthrough.

VERDICT: FAIL
Basis: textual only — full artifact/consumer review and inspection of retained evidence; one concrete instruction contradiction remains. No git commands, suites, executable fixtures, runtime probes or phase gate were run this turn. Full qualification remains pending; no later gate is assumed.

Handing off to Producer (host) — resolve F1 and retain the distinction in the manual walkthrough before requesting re-review.

### Round 1 · Producer · F1 disposition

Disposition: Implemented F1 [Should], preserving its original scope/severity. Step 8 now classifies
exit 5 by the existing stop receipt and substantive verdict, keeps a fourth nonapproval terminal,
and retains failure stop for provider/dispatch errors. Manual F1 red/green instruction walkthrough
is retained in TESTS-RESULTS/2026-12-02+GH-1782/MANUAL.md. No runtime or new suite needed (Ponytail).
Re-review the changed sentence and evidence; this is full final review round 2, within original budget.
Verification: exact text replacement and git diff --check; prior scaffold/package behavior unchanged.

### Reviewer · Round 2

swept file: yes

Re-read all five artifact files in full, the approved plan and plan QA receipt, retained scaffold output, manual controls, logs, identity brackets and provenance. This is the second full final review, not the restricted fourth allowance. No additional pre-existing defect requiring a change was found in the swept files.

- [Pass] F1 [Should] closed — textually fixed. `skills/1-hourly/start-task/SKILL.md:391-397` now uses the per-invocation stop receipt: exit 5 plus `review-handback` and a substantive verdict is a completed changes-requested review within the first three rounds; provider/dispatch errors, missing verdicts and other failures stop. Fourth nonapproval still escalates. This agrees with `skills/1-hourly/relay-xyz/SKILL.md:489-497` and the actual handback branch at `utils/py/relay_drive.py:1581-1585`. `TESTS-RESULTS/2026-12-02+GH-1782/MANUAL.md:77-85` retains the concrete pre-repair contradiction and corrected third-review/failure/fourth-review walkthrough. Original finding scope and severity are preserved; no runtime exit-code change is claimed.
- [Pass] Canonical contract and consumers remain consistent. `skills/1-hourly/relay/SKILL.md:39-74` pins the original budget, same-thread consumption, outstanding findings/dispositions/evidence and immutable candidate; restricts the fourth review; preserves serious-defect blocking; and stops unresolved without a fifth/reset. `relay-automation/new-relay.sh` emits “That packet overrides the full-sweep and max-round rules for this turn” while retaining the ordinary whole-file instruction. The manual appendix's Ground rules 7 preserves the eligible third-review handback. Start-task Steps 6/8 point to this contract rather than creating another allowance.
- [Pass] Dispatch stays within the existing owner. `skills/1-hourly/relay-xyz/SKILL.md:499-525` uses the existing token, contained shim and `--review-once`, forbids cap/consult stacking and retains failed consumption. `utils/py/relay_drive.py:231-232,1565-1593` returns from review-once before convergence/consult at `:1620-1626`; this is source inspection, not runtime execution. The README's “Host-managed final verification (GH-1782)” points to the same canonical contract and preserves factory policy.
- [Pass] Evidence supports the stated instruction-only scope. `TESTS-RESULTS/2026-12-02+GH-1782/MANUAL.md:5-38` rejects empty scaffold output before six discriminating base-missing/candidate-present controls; `scaffold-controls.txt` retains all six plus the ordinary/restricted sweep assertions. `new-relay.log` reports “17 pass, 0 fail” and `pkg.log` reports “3 pass, 0 fail”; `provenance.jsonl` binds these prior runs to a3c71a56d, with matching identity brackets. `MANUAL.md:65-75` explicitly limits the walkthrough to manual protocol decisions and leaves final qualification outstanding. These earlier runs are not represented as final-commit qualification, executed autonomous fourth reviews, or evidence of intervention reduction. No new runtime enforcement or suite is requested for the textual F1 repair.

VERDICT: PASS
Basis: textual only — full artifact and consumer review, F1 reconciliation against the actual instruction text, and inspection of retained evidence. No git commands, suites, executable fixtures, runtime probes or phase gate were run this turn. Approval covers protocol delivery; exact approved-commit qualification remains pending and no later gate is assumed to pass.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-03T02:36:31Z
task: RELAY-GH1782-FINAL
reviewer: codex
status: Approved
reviewed-head: 9818e70a10df3ddcd2eef8defce63e121e5e1e97
added-range: 15466+3545
added-sha256: f366685905f598d836af09854da74494b9486f087458c945c7bdf7b4e8837079
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
