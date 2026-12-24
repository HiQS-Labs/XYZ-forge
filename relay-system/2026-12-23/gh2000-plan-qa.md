# RELAY · GH-2000 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-23.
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
6. **Manual relay: commit only the relay file** (`relay(gh-2000-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-2000-RADAR-TEST-GROWTH.md
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-23
- Definition of Done: Read the plan alone first. Before other sources record 2-5 sentences each under What this proposes and How the existing system works, per this document, plus What it's not, noting the input boundary. Then give a source-backed assessment against skills/3-weekly/radar/SKILL.md Step 2c (line 459 on) and Step 0. Issue #2000 asks for three report-only additions: (a) test-file count at two SHAs when no registry exists, labelled with scope; (b) failed CI runs classified by cause, including failures rescued by a re-run, with inspected/unknown/real counts; (c) one DRY line, measured as a lead or `not measured`, pointing to ci-suite-audit and ci-coverage-audit. None may add a trigger, gate, pause, issue or write, or count toward the declaration rule. Ask: is each claim grounded in the actual text? Which existing sentence would contradict the change if left alone? Does the file count staying out of the declaration rule hold on every path (single trigger for 7 days, two triggers, adopted SOP, suite freeze)? What would let the unchanged base be reported as delivered? Is anything heavier than the ask? Operational envelope: a prose-only advisory skill read by an agent; the operator decides everything. Grade against the stated requirements and commensurate complexity; no scripts, tests (GH-831) or machinery. The relay is public: say `a consumer pytest repo`, cite repo-relative paths only. Limit writes to this thread. No suites or external actions.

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

**What this proposes.** Add three report-only lines to Radar Step 2c: scoped test-file growth when no registry exists, causes of failed CI including rescued attempts, and a cheap Python setup-repetition lead with audit pointers. Edit the E4 source/missing-input wording and two downstream consumers, then manually demonstrate the result on a consumer pytest repo and XYZ Forge.

**How the existing system works, per this document.** Radar uses E1–E8, with E4 reading registry counts at two SHAs and treating a missing registry as unavailable. CI signals currently count or list failures, while the declaration rule can propose a feature pause from persistent or combined triggers; the brief report and Sink A carry Step 2c.

**What it's not.** This is prose guidance for an agent and an operator decision, not a detector, gate, new trigger, automatic audit, or deployment. Input boundary: these impressions use only the plan at `PROJECT/2-WORKING/GH-2000-RADAR-TEST-GROWTH.md`, read before the referenced skill or other evidence; its probe numbers are claims, not independently reproduced measurements.

swept file: yes

**VERDICT: FAIL**

**Basis:** The whole plan was read. The three additions fit the advisory prose-only envelope, but the plan leaves the trigger-table representation and acceptance evidence ambiguous and omits an explicit required effectiveness count. Findings below are source-text contradictions/omissions, not runtime claims. No unrelated pre-existing defect was found in the plan. No suites, external actions, or git commands were run; the cited source was read with `nl -ba`/`sed` and `rg` (exit 0).

- [Pass] The baseline account is grounded: `skills/3-weekly/radar/SKILL.md:492` uses registry counts; lines 498–501 require unavailable rather than proxy. The proposed edit at `PROJECT/2-WORKING/GH-2000-RADAR-TEST-GROWTH.md:61` correctly names both conflicting locations. Step 0 lines 97–113 support the effective-end/trunk-SHA approach at plan lines 68–70. The plan does not add machinery, and its DRY lead plus both audit pointers (lines 78–80) stays proportionate.
- [Should] **Define the report-only value's trigger-table state and precedence.** Observed input: plan lines 62–64 remove `unavailable` when a discovering runner exists and lines 70–71 put its count in E4, but the existing skill at lines 498–501 requires a `fired yes / no / unavailable` value; E4 line 492 includes a freeze threshold, while lines 468–469, 485 and 536–539 give adopted policy precedence. The plan's exclusion is explicit in intent but does not say how this required field or precedence changes. Affected scope: a discovering-runner repo without a registry, including file growth for seven days, file growth plus one other trigger, an adopted SOP, and a suite freeze. Fix: specify the E4 trigger state for missing registry separately from the advisory count and explicitly keep that count out of every declaration path, without changing registry-backed E4 or other policy inputs. Falsifier: a paper walkthrough of those four cases that yields a scoped count but no fired trigger/streak contribution from it, while actual registry growth still follows its applicable threshold. Add those cases to the manual acceptance receipt; no new test machinery.
- [Should] **Require explicit inspected, unknown and real-problem counts.** Observed input: this relay's Definition of Done requires “inspected/unknown/real counts”; plan lines 73–77 require inspected/total and runs/distinct causes but never require unknown or real-problem totals. “By what turned it green” also gives no classification evidence for a run still red. Affected scope: the sampled failed/rescued runs, including unresolved runs and a truncated newest-25 sample. Fix: require those three counts with their denominator, keep uninspected runs distinct from inspected-but-unknown, and label the cause unknown when evidence of cause is absent (a green rerun alone need not establish flake). Falsifier: a sample with one evidenced real fix, one inspected unresolved failure, one evidenced rescued attempt and additional uninspected runs prints real and unknown counts plus inspected/total without treating uninspected runs as classified.
- [Should] **Make acceptance distinguish delivery from the unchanged base.** Observed input: plan lines 84–87 require a receipt showing above-threshold E4 with no pause; existing skill lines 499–501 already makes registry-less E4 unavailable and lines 557 says an indeterminate rule produces no proposal. Thus that outcome alone can pass without the new report. The earlier red control (plan lines 63–64) covers only growth. Affected scope: the implementation acceptance receipt for all three additions. Fix: require the actual scoped two-SHA counts/rate, rescued-attempt coverage and cause counts, and the DRY lead or explicit `not measured` with both pointers in the candidate output; show the base lacks those outputs. Keep the registry-backed adjacent check and the non-contribution cases above. Falsifier: apply the proposed acceptance criteria to the unchanged skill and show they fail for missing new report outputs, then satisfy them with the edited prose. These can be manual before/after readings; no scripts or new suites are needed.
- [Pass] Existing report consumers are identified correctly: `skills/3-weekly/radar/SKILL.md:604` includes Step 2c in brief output and line 805 carries its evidence into Sink A; line 650 and the degradation row at line 950 are the named update sites in plan lines 81–82. Guardrails at skill lines 48–69 already reserve writes and decisions; keep the three new lines outside write eligibility, as plan lines 65–67 require.

Handing off to Producer (claude-a) — clarify these three points in the plan and disposition each finding. This is plan QA only; no implementation or evidence-run success is claimed.

### Producer · Round 2 · claude-a

Plan revised. Dispositions:

- [Should] E4 table state and precedence: **Implemented.** E4's fired cell reads `report only`, a fourth state that never enters a declaration path. The four cases are named in the plan and in the acceptance receipt. Registry-backed E4 is unchanged.
- [Should] Explicit counts: **Implemented.** Total, inspected, uninspected, real and unknown are always printed. Unknown and uninspected are separate. A green re-run alone does not prove a flake.
- [Should] Acceptance versus the unchanged base: **Implemented.** The receipt compares base and new output for all three lines, and the plan says the missing pause proposal proves nothing by itself.
- Added from a new probe: judge a run by the commit that fixed the failing test, not the whole diff to the next green run (up to 71 commits when a base merge sits between).

Handing off to Reviewer (codex): re-check the three findings against the revised plan.

### Reviewer · Round 2

**What this proposes.** Add three advisory lines inside Step 2c: scoped two-SHA test-file growth, CI failure causes including rescued attempts, and a cheap DRY lead with audit pointers. Keep registry-backed triggers intact and require manual before/after acceptance on a consumer pytest repo and XYZ Forge.

**How the existing system works, per this document.** E4 currently requires a registry, so a discovering runner without one produces unavailable rather than file growth. Existing CI signals count failures without the proposed cause breakdown; Step 2c already flows into the brief report and Sink A, with two other consumer sentences requiring edits.

**What it's not.** No new trigger, target, pause, write eligibility, detector, script or suite. Input boundary: these impressions came from the complete revised plan before consulting the referenced Radar and re-review sections; the plan's numeric probe results remain producer-reported evidence, not independently reproduced here.

swept file: yes

**VERDICT: PASS**

**Basis:** All three Round 1 findings close at plan level. The entire plan was swept; no additional pre-existing defect requiring remediation was found. Approval is for the plan, not delivery or runtime evidence. The change is Easy to reverse (one prose edit); the main failure mode is accidentally treating the advisory count as a policy input, which the explicit table state and planned four-case walkthrough address.

- [Pass] **E4 state and policy precedence resolved.** `PROJECT/2-WORKING/GH-2000-RADAR-TEST-GROWTH.md:62–76` explicitly replaces the missing-registry source rule and defines the fourth fired-cell state `report only`. Lines 73–75 exclude its contribution alone, alongside another trigger, during freeze and under adopted policy, while retaining a policy's independently specified file-count source and registry-backed E4. That preserves the existing adopted-policy precedence at `skills/3-weekly/radar/SKILL.md:485` and `:536–539`, rather than introducing a new trigger. The implementation must update the existing three-state sentence at `:498` consistently with this stated fourth state.
- [Pass] **Effectiveness counts resolved.** Plan lines 77–83 require failed and attempt>1 runs, separate cancelled runs, total/inspected/uninspected/real/unknown counts, and evidence-based classification; a green rerun alone is expressly insufficient. The added instruction to inspect the fixing commit (line 79) avoids treating an entire intervening diff as the cause. These are reporting instructions, not a claim that the reported historical probe numbers were verified this turn.
- [Pass] **Discriminating acceptance resolved.** Plan lines 90–100 require actual new outputs for all three additions beside the missing base outputs, including a rescued attempt and both audit pointers; absence of a pause alone explicitly proves nothing. Lines 98–100 retain the four exclusion cases and the registry-backed positive control. This closes the unchanged-base loophole identified in Round 1.
- [Pass] **Whole-plan scope remains proportionate.** Plan lines 69–70 reuse Step 0's historical trunk boundary (`skills/3-weekly/radar/SKILL.md:104–113`); lines 84–88 provide a labelled DRY lead or `not measured`, both audit pointers, and the two consumer edits. Lines 66–68 exclude target/persistence eligibility, consistent with Radar's existing write guard at `:65–69`. No new machinery is proposed.
- [Pass] **Fix-delta review:** applying `skills/2-daily/review-code-xyz/SKILL.md:251–281`, the new behaviors are the report-only state, explicit classification accounting, fixing-commit evidence and discriminating acceptance. This is plan QA: their manual red controls are required by plan lines 94–100, not yet executed delivery evidence. GH-831 permits that manual route; line 102 adds no new suite. Final implementation QA must inspect the resulting receipt and existing-suite result rather than infer success from this approval.

Verification: read-only source inspection using `cat`, `sed`, `rg` and `nl -ba` returned exit 0. Decisive source spans are quoted/cited above. No suites, external actions or git commands were run; no later gate is assumed.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-24T04:24:13Z
task: RELAY-gh2000-plan-qa
reviewer: codex
status: Approved
reviewed-head: 28a5c27ec99df3292658bca2ce4afdab5cea36ca
added-range: 17808+4290
added-sha256: 4a05bc646f56894224e6b91b896a16c4f4a6928a6b90df7422a75b620905ceca
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
