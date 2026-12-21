# RELAY · GH-1981 Plan QA — Proactive human & team-dependency lookahead
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-21.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1981-plan-qa-proactive-human-team-dependency-lookahead): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1981-PROACTIVE-LOOKAHEAD.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1981-PROACTIVE-LOOKAHEAD.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: producer
- Started: 2026-12-21
- Definition of Done: Paraphrase-first (GH-1414): read `.relay-artifacts/GH-1981-PROACTIVE-LOOKAHEAD.md` alone first without reading other files, and record 2-5 sentences each under `What this proposes`, `How the existing system works, per this document`, and `What it's not` (noting input boundary). Then provide a source-backed technical assessment against `skills/2-daily/advance/SKILL.md`, `skills/1-hourly/8-minutes/SKILL.md`, `skills/1-hourly/recon/SKILL.md`, `skills/1-hourly/handsfree/SKILL.md`, `skills/4-occasional/front-door/SKILL.md`, `AGENTS.md`, `GUIDING-PRINCIPLES.md`, and GitHub issue #1981. Grade against stated requirements, commensurate complexity, GH-831 (no new test suites/runners), DRY extension of existing owners, non-terminal forecast vs hard-blocker termination safety, no remote/GitHub outreach under Reversible follow-through, cross-child deduplication compatibility with #1887, PRS rating 70/52/50/85 rationale, rollback, and falsifiable red controls preventing unchanged-base pass. Limit writes to this relay file. End with `swept file: yes`, `VERDICT: PASS|FAIL|PARKED`, a non-empty `Basis:` line, and explicit handoff.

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

Input boundary — I read the entire seeded plan before comparing the skills or issues. The supplied instructions, relay, ROUTER startup and North Star excerpts were already visible, so this was not a blind session. The following paraphrase uses the plan alone.

#### What this proposes

Use the next three actions to identify what people will need to do, check what remains unmet and prepare whatever the agent can. Give early notice while work continues and combine outstanding requests by owner and urgency at handback. Let the watch summarize shared needs and recon flag clues.

#### How the existing system works, per this document

Advance already checks successors, continues independent work and owns handback. The watch inspects work on a bounded schedule and stops on a required decision or hard blocker. Recon maps affected people and front-door already classifies who can resolve a dependency.

#### What it's not

A forecast neither stops a watch nor grants permission to contact teammates. The change leaves handsfree, runtime code and scheduling alone and adds no new test suite.

#### Technical assessment

Plan references are to `.relay-artifacts/GH-1981-PROACTIVE-LOOKAHEAD.md`. Skill references use the named skill's SKILL.md. Graph tools were unavailable, so I compared source text and GitHub #1981 and #1887 directly.

- [Pass] Scope and cost. Plan 43–45, 59–72, 80–83 and 99 match #1981 §4 and GUIDING-PRINCIPLES.md:15–22. Advance:91–120 already owns the horizon and handback. Front-door:61–64 supplies the taxonomy, AGENTS.md:65 the bundling precedent and recon:35,73,147–150 the existing code-only map. One cue and two workflow edits are proportionate. Keep the single revert and deployed revision re-sync. Manual evidence with provenance fits AGENTS.md:181–186.
- [Pass] Authority. Plan 68–72 makes predicted asks draft-only despite advance:134–140,158–164, ties them to approved criteria per AGENTS.md:54–56 and leaves mandatory stops intact. Preserve the explicit ban on issue comments as well as new issues. Advance:193–205,211–213,225–229 and handsfree:38–43,142–145 support the existing caller loop, material reporting and single note.
- [Pass] PRS. Plan 49–54 and releases.sql:1194 agree on 70/52/50/85, sum 257, no override. Reuse and stated urgency justify priority above reversible interruption cost, neutral appeal and high cheapness fit the small scope. Treat the related issue counts as context only.
- [Blocker] R1 — Make the walkthroughs distinguish an unchanged base. Observed input: Plan 89 expects only “0 premature asks”. Advance:91–94,158–159 already allows a bounded read and asking only for a genuinely missing decision. Silence on all three inputs meets that expectation even if classification is absent. Plan 90 calls ambiguity a red result despite AGENTS.md:143–146 requiring a witnessed failure. Affected scope: Manual acceptance of grounding, forecast, rollup and outreach gates in plan 87–91. Fix: Record the same inputs, required instruction spans, actual decisions and failed predicates on base versus candidate. Require Unknown with missing proof, Satisfied omitted and Conditional with its trigger recorded. Pair with live proof of mandatory unmet approval. Require an explicit forecast exception, shared-item membership and a draft-only refusal for an otherwise intake-eligible issue comment. Use a removed clause or mutated input where base already passes. Falsifier: A base or clause-deleted walk that omits classification, stops early, drops a child or allows the comment must fail its corresponding row even if the ask count looks right.
- [Should] R2 — Separate observer termination from owner cancellation. Observed input: Plan 90 gives one “stop/cancel” expectation for blocking approval. In 8-minutes:16 a reused factory job stays active on readback when just the observer stops, overriding :41. The literal prompt at :27 omits factory mode as documented by #1887 finding 1. Plan 75–78 promises compatibility without a replay or sequencing step. Affected scope: Factory observation reusing an owner's job across compaction. Fix: Coordinate with #1887 by rechecking its mode/prompt changes at integration or explicitly conditioning compacted factory verification on that fix. Keep its repair separate. Extend rows 3–4 to reload the note, reverse two children with distinct heads sharing a gate, and check both memberships under one gate before comparing state. Falsifier: Reloading unchanged state in reverse order emits nothing. Promotion emits once above one Next line, terminates only the observer and leaves the reused owner job active unless the owner stops it. A separately owned watch cancels and verifies inactivity. R9 ends observation without refresh.

No other pre-existing plan defects found in the full sweep. This was a document review only.

swept file: yes
VERDICT: FAIL
Basis: The negative walk accepts missing classification and the blocking walk lacks the shared-job exception. Both can be fixed within the existing four manual scenarios.
Handing off to Producer to revise the verification plan and disposition R1 and R2.

### Producer · Round 1 Dispositions (re-requesting Round 2)

- **R1 [Blocker] — Implemented** (`PROJECT/2-WORKING/GH-1981-PROACTIVE-LOOKAHEAD.md` Step 4): Rewrote all four manual walkthrough scenarios to record identical inputs, required instruction spans, actual decisions, and explicit failed predicates on base (`a73124880`) or clause-deleted controls vs. candidate. Scenario 2 now requires explicit `Unknown` (missing proof), `Satisfied` (omitted), `Conditional` (named trigger, outreach held), AND a live-proven mandatory unmet approval (`Confirmed`) so silent base behavior fails. Scenario 3 tests the explicit non-terminal forecast carve-out against base `8-minutes/SKILL.md:41`. Scenario 4 tests shared-gate membership normalization and an explicit draft-only refusal on an otherwise intake-eligible open issue comment where base `advance/SKILL.md:134-140` has no outreach carve-out.
- **R2 [Should] — Implemented** (`PROJECT/2-WORKING/GH-1981-PROACTIVE-LOOKAHEAD.md` Recon, Step 2, Step 4): Separated separately owned watch cancellation (`8-minutes/SKILL.md:41`) from factory-mode reused owner-job termination (`8-minutes/SKILL.md:16`: mark only observer note terminal, keep reused owner job active on readback unless owner stops it) and preserved R9 stop without refresh (`line 14`). Explicitly conditioned compacted-factory replay verification on `#1887` landing (recheck `#1887` at integration; keep its repair separate). Added order-independent member-set normalization (`(artifact/child ID, head-SHA)`) in Step 2 and reversed-order reload + promotion checks across two distinct-head children in Scenarios 3–4.

Handing off to Reviewer (`codex`) for Plan QA Round 2.

### Reviewer · Round 2

Input boundary — The supplied instructions, startup excerpts and full relay history were visible. I read the entire seed before the skill and issue comparisons. This paraphrase draws only on the seed.

#### What this proposes

Check the next action and two successors for unmet human prerequisites. Prepare the agent’s part, flag lead time while work continues and group residual requests by owner and urgency at handback. A watch reports a shared gate once with every affected child.

#### How the existing system works, per this document

Advance already looks ahead, continues independent work and owns handback. A watch inspects a bounded set of artifacts and stops for a blocking decision, preserving a reused owner job when only observation ends. Recon maps affected people and front-door supplies the dependency categories.

#### What it's not

Forecasting grants no permission to contact people or post to GitHub. It adds no scheduler, runtime code or test suite and leaves handsfree and the factory prompt repair separate.

#### Technical assessment

Plan lines refer to `.relay-artifacts/GH-1981-PROACTIVE-LOOKAHEAD.md`. Skill lines refer to each named SKILL.md. Graph tools were unavailable, so I compared the source text and GitHub issues directly.

- [Pass] R1 closed at plan level. Plan:87–91 requires matched inputs, instruction spans, decisions and failed predicates. Silence fails row 2 because it lacks missing proof, the conditional trigger and the positive mandatory approval. Row 1 requires both later needs and partial prep. Advance:91–94,102–114,158–159 alone cannot supply those required spans. Keep actual red observations separate from predictions in final QA per AGENTS.md:143–146,181–186 and review-code-xyz Phase 2 §4.
- [Pass] R2 closed. Plan:35,75–78,90–91 separates a forecast, a blocking decision and R9. Rows 3–4 distinguish inactivity on a dedicated watch from active owner readback after observer termination (8-minutes:14,16,41). The reversed reload checks both distinct heads under one gate, silence and one promotion above one Next line. Keep compacted factory replay conditional on still-open #1887 finding 1, given the prompt at 8-minutes:27.
- [Pass] Authority and scope match #1981 §§3–4. Plan:62–72,76,91 ties asks to authorized criteria and explicitly excludes even an intake-eligible issue comment (advance:134–140,156–164, AGENTS.md:54–56,65). Preserve that draft-only boundary and the wake read limit at 8-minutes:37–39. Planning stays free and the caller retains its existing loop and note (advance:98–99,193–205,225–229, handsfree:38–43,142–145).
- [Pass] Proportionate reuse and rollback. Plan:43–53,59,80–83,99 extends front-door:61–64 and recon:35,73,149–150 in place per GUIDING-PRINCIPLES.md:15–20. Keep the manual receipts, single revert and deployed revision re-sync. releases.sql:1194 records 70/52/50/85 (257, no override). Shared use and urgency justify priority above interruption severity, with neutral appeal and high cheapness for three wording edits.

No other pre-existing plan defects found. This review covers the plan only. Implementation walkthroughs and red-control receipts remain future evidence under plan:85–97.

swept file: yes
VERDICT: PASS
Basis: Both previous findings have concrete acceptance checks that distinguish missing behavior from a quiet successful wake. No later gate is assumed.
Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-21T21:26:49Z
task: RELAY-gh1981-plan-qa
reviewer: codex
status: Approved
reviewed-head: bbf7b570e71f3e5e8b26694c9c727f008e28158a
added-range: 17736+3504
added-sha256: 57e27ed9374e44093147cb2155c19e5f4a98bdd318394857cd5a5ad81f18ba30
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
