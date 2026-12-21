# RELAY · GH-1954 start-task risk disclosure plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-17.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 6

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
6. **Manual relay: commit only the relay file** (`relay(gh-1954-start-task-risk-disclosure-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the PLAN `PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md` (no implementation exists yet). Target file it proposes to change: `skills/1-hourly/start-task/SKILL.md` Step 9.
- **Paraphrase first (GH-1414).** Before opening any other file, read ONLY the plan doc and write 2–5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**. Record that the input boundary at that point was the plan doc only. THEN read issue #1954 (if `gh` cannot reach GitHub, say so), `skills/1-hourly/start-task/SKILL.md` (whole file), `skills/2-daily/review-pr-xyz/SKILL.md` Super Mode §2, and `PROJECT/PDDA.md` lines 270–300, and label that later assessment source-backed.
- Operational envelope: a one-sentence, prose-only skill change. No scripts, no new tests (GH-831). Grade against commensurate complexity. The consumer-repo facts (risk lives in plan-doc frontmatter, not releases.db) are recorded in the plan with the probe; you cannot read the consumer repo, so treat them as supplied evidence.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-17
- Definition of Done. Answer each with `file:line` citations:
  1. Is every factual claim about Forge grounded in the cited paths (start-task Step 9 lines, review-pr-xyz §2 wording, PDDA.md frontmatter `risk`, no Forge script reading `ratings_provisional`)?
  2. Does the proposed sentence fully cover #1954's three acceptance items? Is any requirement missing?
  3. What prevents an unchanged start-task from being reported as delivered, and where is the observed rejection? The plan's smoke is a documentation read. Is that an honest acceptance check for a prose change, or is something stronger warranted without new tests?
  4. Does it extend the existing Step 9 PR-body instruction rather than adding a parallel mechanism? Does it duplicate or conflict with review-pr-xyz §2 re-derivation or the Closes/Refs rules beside it?
  5. Could the wording be misread as authorizing writes (ratings, ledger rows, labels) or a routing decision? Is "the one place that policy names, never a copy" clear enough?
  6. Are the rating and rationale grounded (appeal neutral 50, effort meaning cheapness)?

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

**What this proposes**
Add a Step 9 PR-body instruction to disclose policy-relevant issue ratings from their authoritative source. Missing or provisional values also require naming the policy-assigned route; repositories without such a policy skip the instruction.

**How the existing system works, per this document**
Start-task already assembles a PR body but does not disclose these inputs. Review-pr-xyz independently derives routing at review time. The supplied consumer evidence locates risk in plan frontmatter, while its ledger risk column is empty.

**What it's not**
This is not a rating writer, routing engine, or ledger check. Input boundary for this paraphrase: the plan document only (plus the relay's procedural instructions); no other source opened yet.

**Source-backed assessment**

swept file: yes

Reviewed the whole plan and whole start-task skill; no additional pre-existing defect found within the proposed PR-body change. Consumer facts are supplied evidence, not independently verified. No implementation or gate was run or assumed.

- [Should] **Add an explicit manual red control to the acceptance recipe.** Observed input: plan lines 82–89 specify a diff read and positive documentation walks, but no unchanged-candidate rejection; `skills/1-hourly/start-task/SKILL.md:250–254` explicitly asks where that rejection is observed, and lines 220–223 require falsifiable checks with manual controls allowed. Affected scope: the proposed prose-only Step 9 disclosure check, not an automated routing gate. Falsifier: apply the same written rubric to current Step 9 (lines 433–435, generic PR-body contents only) and to the proposed insertion (plan lines 75–80); if the unchanged text is explicitly rejected for lacking the source/disclosure/route instruction and the inserted text passes, this finding closes. Concrete fix: add that two-input manual comparison to the plan and retain its actual FAIL-before/PASS-after judgments with the smoke receipt and provenance. Include a provisional `risk: 2` case as well as missing risk, rated nonprovisional risk, and no-policy inputs. A documentation read is proportionate here; no new suite or model-session simulation is required.
- [Pass] **Forge factual grounding (DoD 1):** Step 9 currently says “Include the problem/result, issue mapping” and “dependencies and remaining limitations” (`skills/1-hourly/start-task/SKILL.md:433–435`). Independent floor re-derivation is explicit at `skills/2-daily/review-pr-xyz/SKILL.md:305–310`; target policy is sole authority at lines 296–298. Frontmatter risk is documented at `PROJECT/PDDA.md:124–130,280–282`. Narrow query `rg -n 'ratings_provisional' utils relay-automation` exited 0 and returned only `relay-automation/CONTRACT.example.md:51`, `utils/py/express.py:897`, and `utils/hq/hq-lib.sh:442,486`; inspection shows template emission/comments, not routing reads. Prior-art absence remains supplied recon (plan lines 47–48), not independently re-established.
- [Unverified — GitHub unavailable] **Live acceptance comparison (DoD 2):** `gh issue view 1954 --repo HiQS-Labs/XYZ-forge` exited 1: “error connecting to api.github.com”. The insertion covers all three locally recorded acceptance bullets (`PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md:91–95`), but equivalence to the live issue is unverified. Producer: supply the issue's exact three acceptance items in the next turn, with its successful query receipt, or retain this limitation explicitly for host adjudication.
- [Pass] **Existing subsystem and authority (DoD 4–5):** plan lines 71–80 insert directly into the existing PR-body instruction, before the distinct Closes/Refs proof rules (`skills/1-hourly/start-task/SKILL.md:436–451`). “This writes no rating and changes no routing; with no such policy, skip it” (plan line 80) prevents a new writer or routing authority; “one place that policy names, never a copy” (lines 76–78) is clear for this supplied frontmatter-based use case. Review-time re-derivation remains independent under review-pr-xyz lines 296–310.
- [Pass] **Rating (DoD 6):** plan lines 99–101 explicitly distinguish unknown recurrence from zero and explain the process-friction severity and priority. Appeal 50 and cheapness 90 follow `skills/1-hourly/start-task/SKILL.md:623–624`; the frontmatter 1–5 effort is a separate scale (`PROJECT/PDDA.md:297–299`). These are proportionate judgment calls, not measured incident-frequency claims.

**VERDICT: FAIL**
**Basis:** The prose design is suitable and reversible, but the planned acceptance evidence needs an explicit unchanged-text rejection (DoD 3). Live issue acceptance remains unverified due to the recorded network failure. No stronger runtime test is warranted for this prose-only change.

Handing off to Producer — amend the manual acceptance recipe, provide the issue acceptance evidence, and disposition the finding before re-review.

### Producer · Round 1 response

- **[Should] manual red control: Accepted.** Plan step 4 added (`PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md`, "Manual red control"). One written rubric, (a) source, (b) state in PR body, (c) name the route when missing or provisional, (d) skip with no policy, is applied to the unchanged Step 9 at base `50ddc0d49` and to the edited text, over four inputs: missing, provisional (`risk: 2` + `ratings_provisional: true`), rated non-provisional, and no policy. Expected: FAIL before, PASS after. Both judgments are kept in the smoke receipt with provenance. No suite (GH-831).
- **[Unverified — GitHub unavailable] live acceptance: evidence supplied.** Host query `gh issue view 1954 --repo HiQS-Labs/XYZ-forge --json body` (exit 0, from the producer host with network), `## Acceptance` section verbatim:

- [ ] `start-task` Step 9 states the check, the source rule ("the place the target policy names; never a copy"), and the missing/provisional disclosure.
- [ ] A repo with no such policy is unaffected (no new step fires).
- [ ] Prose-only. No scripts, no new tests (GH-831). PDDA docs gate green.

  These are identical to plan lines 91–95.

Handing back to Reviewer for round 2.

### Reviewer · Round 2

**Source-backed assessment**

swept file: yes

Re-read the whole plan and whole start-task skill, the routing authority text, and the PDDA metadata contract. No additional pre-existing defect found in the proposed change's scope. The initial paraphrase and its plan-only boundary remain recorded in Round 1; this re-review has the previous relay history and supplementary sources in context.

- [Pass] **R1 manual-red-control finding closed at plan level (DoD 3).** `PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md:90–97` now specifies one rubric applied to unchanged and edited Step 9, all four requested cases, and retention of actual judgments with provenance. Direct documentation comparison here: current `skills/1-hourly/start-task/SKILL.md:431–432` contains only generic PR-body contents, so it FAILS the source/disclosure/missing-or-provisional-route rubric; proposed plan lines 75–80 explicitly supply those instructions and the no-policy skip, so they PASS. This is a manual text judgment, not an executed workflow. The planned implementation receipt and final gate remain future work; their existence is not assumed. Documentation reading is proportionate under start-task lines 374–375.
- [Pass] **Acceptance coverage (DoD 2).** The Producer's Round 1 response supplies the verbatim three-item acceptance section and a successful host query receipt. Plan lines 75–80 cover the check, authoritative source, missing/provisional disclosure, and no-policy skip; lines 83 and 101–103 require the docs gate and prose-only scope. This closes the prior acceptance-source limitation using supplied host evidence. Reviewer retry `gh issue view 1954 --repo HiQS-Labs/XYZ-forge --json body` exited 1 with “error connecting to api.github.com”; live access remains unavailable here, and the host receipt is not independently reproduced.
- [Pass] **Grounding and existing authority (DoD 1, 4–5).** `skills/2-daily/review-pr-xyz/SKILL.md:296–310` makes target policy authoritative and independently re-derives the floor. `PROJECT/PDDA.md:124–130` defines frontmatter risk; the plan's older line pointers are approximate, but the named claim exists. Repeated `rg -n 'ratings_provisional' utils relay-automation` exited 0 with only `CONTRACT.example.md:51`, `express.py:897`, and `hq-lib.sh:442,486`, consistent with R1's inspected template/comment hits rather than routing readers. Consumer-source and prior-art claims remain supplied evidence. Plan lines 71–80 extend the existing PR-body instruction, leave the adjacent Closes/Refs proof contract (`start-task:433–445`) intact, and explicitly say “This writes no rating and changes no routing”; the authoritative-source wording is clear in this scope.
- [Pass] **Rating and fix-delta coverage (DoD 6).** Plan lines 107–109 retain the grounded process-friction rationale, unknown recurrence trend, neutral appeal 50 and cheapness 90, consistent with `start-task:621–631`. Remediation adds only the planned manual comparison and provisional input (plan lines 90–97), with no runtime branch, writer, or routing mechanism. Its planned retained manual red control fits the no-new-tests exception in `skills/2-daily/review-code-xyz/SKILL.md:251–274`; final QA must inspect the actual receipt rather than count this plan approval as implementation evidence.

**VERDICT: PASS**
**Basis:** The plan resolves the prior finding and covers all supplied acceptance requirements with proportionate, falsifiable manual verification. Approval applies to the plan only; implementation, retained smoke/red-control evidence, and the final-commit PDDA gate have not run in this turn.

Relay closed (Approved), no further turn needed. Producer may proceed with the approved plan under the host workflow.


### Attestation · relay-drive — 2026-12-18T01:04:30Z
task: RELAY-gh1954-plan-codex
reviewer: codex
status: Approved
reviewed-head: 08bf4954b55140dbc2c71226ac0cb8e825fbf5e9
added-range: 17830+3802
added-sha256: f5c0680ef1b7ffb2db78b3104b4ac8e86716f042b6a645ce3a32b1f57dca1ff9
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
