# RELAY · GH-1937 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-16.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1937-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `git diff a57b46b8f..d16dea1ed3878cfe34e52aaa92995d16b4f4599b`: `skills/2-daily/review-code-xyz/SKILL.md`, `skills/2-daily/review-pr-xyz/SKILL.md`, `PROJECT/2-WORKING/GH-1937-REVIEW-VERDICT-RULES.md`, `TESTS-RESULTS/2026-12-16+GH-1937/`, and the ledger row
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-16
- Definition of Done: see **Review packet** below

### Review packet

Issue #1937 acceptance: (1) each verdict has a stated condition and a consequential Unknown cannot produce
`Approved`; (2) the five rules are clauses on existing rules, with no new phase or verdict; (3) the replay at
the original head no longer returns `Approved`, recorded as observed; (4) an ordinary PR can still return
`Approved`. State whether the PR covers the whole of #1937.

Questions:
1. Do the applied edits match the plan's Exact edits, and does any rule now contradict another in either file
   or in `review-merged-xyz`?
2. Are the receipts honest about what they do and do not show? Check the stated limits.
3. Did any existing rule, pinned string or linked anchor get lost? Is the corrected `:208` citation right?
4. Does the ledger row (`rated 70/65/50/92`) match the plan's rationale?
5. Is there any private client information in the public files?

The full replay reports concern a private repository and are not in this worktree. Judge the receipts by their
digests and stated limits. **Operational envelope:** Markdown instructions, reversible in one commit, no new
tests allowed (GH-831). New machinery or checklists are out of scope.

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

swept file: yes
VERDICT: FAIL
Basis: The candidate covers all five GH-1937 changes and records both requested replay outcomes. The `Comment` opening conflicts with the existing report rules, and the verification summary overstates the recorded red control. Resolve those before approval.

- [Should] Put the merge-gate explanation after the existing verdict-led opener.
  - Observed input: `TESTS-RESULTS/2026-12-16+GH-1937/verification.md:34` gives a PR with zero blockers and an unrun central save path. `skills/2-daily/review-code-xyz/SKILL.md:482–484` says to lead with “No blockers found; merge gated on:”, while `skills/2-daily/review-pr-xyz/SKILL.md:265` requires the first sentence to give the verdict, blocker count and core-claim outcome. Local reviews also require their verdict, count and reversibility in the first sentence at `skills/2-daily/review-code-xyz/SKILL.md:527–528`.
  - Affected scope: Local and PR reports that select `Comment` for missing acceptance evidence or a consequential Unknown.
  - Falsifier: Apply the instructions to row 1. A single compliant report opens with `Comment`, the zero blocker count and the other required first-sentence facts, then immediately identifies the signed-in save check as gating merge. Clarify the ordering in the existing verdict clause and record that example.
- [Should] Make the red-control claim match the evidence. `TESTS-RESULTS/2026-12-16+GH-1937/verification.md:48–50` concludes that removing a clause removes its decision, but `provenance.jsonl:5` records only phrase counts, and the comparison's own row 3 at `verification.md:36` retains early `Changes Requested` through `skills/2-daily/review-pr-xyz/SKILL.md:176–179`. Describe the count as a text-presence check. For the changed decisions, retain the deleted clause and the before/after decision for each applicable fixed input in the existing manual record. Label unchanged cases as controls. For the PDDA run cited at `verification.md:56`, add the revision, command, exit status and retained output pointer to provenance, or mark the result unverified. The existing provenance stages are `replay-A, replay-B, replay-C, focused-existing-suite, controlled-comparison`.
- [Nit] Pre-existing wording in the shared delivery rules conflicts for an unpushed local diff with a resolvable PR: `skills/2-daily/review-code-xyz/SKILL.md:494–500,545–548` both permits the explicit `NOT POSTED` path and says the only permitted skip is `NO GH TARGET`. Cross-reference the existing head-match rule wherever the skip policy is summarized. No further pre-existing defect surfaced in the two skill files.
- [Pass] Exact edits match the plan at `PROJECT/2-WORKING/GH-1937-REVIEW-VERDICT-RULES.md:68–115`. The base-to-seed source comparison changes only the planned clauses, Unknowns field and example citation. No phase, verdict or anchor was removed. The example at `skills/2-daily/review-code-xyz/SKILL.md:440` correctly points to the historical-invariant test rule at line 208, and the fix-delta section remains at line 246. PR early exit still agrees with blocker precedence. Post-merge review explicitly keeps GO / NO-GO at `skills/2-daily/review-merged-xyz/SKILL.md:236–257`.
- [Pass] The two requested outcomes are recorded as observed at `TESTS-RESULTS/2026-12-16+GH-1937/provenance.jsonl:1–4` and `verification.md:12–26`. A and B name the same target base, head and packet digest, and record `Approved` then `Comment`. The ordinary PR records `Approved`. The fetched public base skill bytes match A's digests, and the seed skill bytes match B/C. Probe `shasum -a 256 skills/2-daily/review-{code,pr}-xyz/SKILL.md TESTS-RESULTS/2026-12-16+GH-1937/gh778.log` exited 0 and returned digest prefixes `5b3721a4`, `47b1aa55`, and `66ffc113`, matching the three retained digests. The retained GH-778 log ends at line 48 with “44 pass, 0 fail” and covers existing pins. The relay had no phase gate command. Private packets/reports and independent replay or clone-gate execution were outside this review. The receipt expressly limits behavioral conclusions to these single runs and discloses that the reconstructed PR body may have changed.
- [Pass] The rating and pointer at `releases.sql:1179` match the plan's rationale at `PROJECT/2-WORKING/GH-1937-REVIEW-VERDICT-RULES.md:166–172`. The public plan and replay evidence use a generic scenario, opaque digests/commit IDs and a generic private report pointer (`PROJECT/2-WORKING/GH-1937-REVIEW-VERDICT-RULES.md:27–32,155–156`, `TESTS-RESULTS/2026-12-16+GH-1937/provenance.jsonl:1–3`). The reviewed public files expose no client name, private repository URL, report contents or credentials.

Handing off to Producer (claude-a) to resolve the findings and return the revised artifact and receipts for review.

### Producer · Round 2

- **[Should] Verdict-led opener — Implemented.** The clause now says to write "Merge gated on:" right after the usual opening sentence. `verification.md` records a compliant example, and replay D reran the incident on the final text: `Comment`.
- **[Should] Red-control claim — Implemented.** The phrase count is labelled text presence only. A table gives the deleted clause and the decision with and without it; unchanged cases are labelled controls. The doc gate has its revision, command, exit status and log in `provenance.jsonl`.
- **[Nit] Posting-skip wording — Declined here, parked** in `PARKED/2026-12-16-review-code-skip-wording.md`. Pre-existing and outside the five edits the operator asked for.

New behavior from these fixes: the gating line's position only, covered by replay D and row 1.

Handing off to Reviewer (codex) for round 2.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
