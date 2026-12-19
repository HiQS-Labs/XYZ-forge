# RELAY · GH-1963 plan QA — Radar Signal 10
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-18.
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
6. **Manual relay: commit only the relay file** (`relay(gh1963-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1963-RADAR-SIGNAL-10-PROCESS-FRICTION.md` (the plan).
  Supplementary, read ONLY after writing the paraphrase below: `relay-system/2026-12-18/gh1963-issue-body.md`
  (the issue's requirements, sketch and acceptance), `skills/3-weekly/radar/SKILL.md`,
  `test/gh779-radar-ci-health.sh`, `AGENTS.md` (No new tests, GH-831).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-18
- Operational envelope: a markdown-only skill edit plus one test-pin string; local developer tooling. Grade against
  the stated requirements, commensurate complexity (no speculative machinery) and this repo's own rules. A new
  test suite or registry entry is itself a finding (GH-831).
- Definition of Done (plan QA): the plan is grounded in the real files, extends the existing Radar subsystem
  without a parallel writer, and its acceptance checks would actually reject an unchanged skill.

### Paraphrase first (EGM, GH-1414)
Before opening any supplementary file, read only the plan and write, in your first review block:
**What this proposes** (2-5 sentences), **How the existing system works, per this document** (2-5 sentences), and
**What it's not** where an exclusion could be mistaken. Label inference vs. stated boundary. Then read the
supplementary files and label the rest of your review *source-backed*.

### Questions
1. Are the plan's claims about `SKILL.md` line numbers and the four persistence gates true at HEAD? Quote the lines.
2. Does the plan cover every place a Signal 10-only run (0 targets, 0 umbrellas) would still be dropped or
   mis-rendered (Step 4 all-clear, Step 5 skip, Sink B, principle at the top)? Name any missed location.
3. What prevents an unchanged, unfixed skill from being reported as delivered, and where is the observed
   rejection? Is the red control (replay on the base skill) specific enough to reject it, and does it reject empty input?
4. Does the plan keep Signal 10 out of defect scoring, `RADAR-*` IDs, Sink B carry-forward and Step 2c? Any leak?
5. Is 10B's threshold/three-state design internally consistent (new files, missing baseline, incomplete 10A)?
6. Is anything over-built for a markdown skill edit? Flag machinery to cut. Is anything required missing?
7. Ordered steps: is each verification inline and falsifiable? Is the 1024-character `description` limit respected?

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

### Reviewer · Round 1 · codex

swept file: yes

**What this proposes:** The plan adds Signal 10 to Radar Lens 2, using recurring PR rule disputes as the primary signal and governance-document growth as a lighter companion. It changes the existing skill and one literal test pin, and patches four persistence clauses so a finding can survive a run with no defect targets or umbrella observations.

**How the existing system works, per this document:** Radar currently mines nine signals, scores defect targets, and separately persists Signal 8 umbrella observations. The plan states that four clauses currently suppress runs lacking both kinds of output. It treats the existing skill as the sole consumer and writer interface rather than introducing runtime machinery.

**What it's not:** Stated boundaries exclude a new lens, mutation audit, E9/Step 2c pause trigger, automatic sanity-check invocation, new suite, and Sink B schema or target-ID changes. I infer that Signal 10 is advisory process evidence rather than another scored defect target.

**Source-backed review**

- [Should] **F1 — Include Sink B board recognition, not just the four write-nothing clauses.** Observed input: `skills/3-weekly/radar/SKILL.md:693-695` says an open radar-labelled issue with neither a `RADAR-` target heading nor an `## Umbrellas — re-scored` section “is not the board”; the required Signal 10-only run has neither (issue snapshot `relay-system/2026-12-18/gh1963-issue-body.md:111-112`). The plan's enumerated edits at `PROJECT/2-WORKING/GH-1963-RADAR-SIGNAL-10-PROCESS-FRICTION.md:93-95` omit this predicate. Affected scope: canonical boards produced by actionable Signal 10-only runs, especially when revisited on the next run. Fix: extend existing board recognition using an existing allowed section/content marker for actionable Signal 10, without manufacturing a defect target or umbrella; add a two-run manual walkthrough that recognizes and updates the same board. Falsifier: a preview containing only TL;DR, report link/window, Quick wins, and a cited Signal 10 Top 3 item is accepted as the sole canonical board by the final instructions; an unrelated radar-labelled issue still fails recognition. Current instructions explicitly reject the first preview. No runtime/network probe needed: this is a direct instruction contradiction.

- [Should] **F2 — Put the focused suite in the disposable clone before running it.** Observed input: plan `:96` says “Update ...; run it” at step 4, but introduces the separate disposable full clone only at step 7 (`:99`); `AGENTS.md:17-18,302-303` forbids `test/*.sh` in linked worktrees or valued clones. Affected scope: the planned `bash test/gh779-radar-ci-health.sh` invocation and subsequent executable checks. Fix: explicitly run step 4's suite against the candidate in a disposable full clone, applying WORKTREE-SAFETY identity checks there; keep read-only walkthroughs wherever allowed. Falsifier: the revised ordered step names the disposable full clone before invoking the suite and produces a candidate-specific receipt there. No suite was executed here.

- [Pass] **Grounding and four named gates are accurate.** Skill `:36` says “Mine 9 evidence signals”, matching `test/gh779-radar-ci-health.sh:23`. Skill `:62-65` says “No targets and no umbrella observations → write nothing”; `:522` sends that run to the all-clear; `:624-626` skips Step 5; `:765-766` repeats write-nothing for Sink B summaries. Signal 9 ends at `:315`, the three-state yield contract is `:325-329`, and the score formula is `:339-345`. F1 is an additional missed seam, rather than an incorrect citation.

- [Pass] **Design stays within the existing subsystem and advisory boundary.** The issue snapshot `:77-84,108-112,125-129` specifies separate yields, actionable-only persistence, and exclusions from scoring, IDs, target carry-forward, Quick wins, verification-assets recommendations and E1–E8. Skill `:786,792-804` already distinguishes codebase quick wins from process recommendations, so Top 3 can carry the proposal without a new schema. No parallel writer, new suite or new runtime machinery is proposed (plan `:34-36,57`). No additional pre-existing defect was found in the swept plan; F1 arises in the supporting skill's existing board-selection rule.

- [Pass] **10B thresholds and uncertainty are coherent.** Issue snapshot `:64-75` uses the existing-file AND byte/percentage test OR the combined +200-line floor, excludes new files from the percentage rule, and separates evidence-backed, candidate and unknown states. Missing start history makes 10B unavailable; incomplete 10A prevents a proportionality claim. Plan `:77-85` covers the main positive/negative walkthrough and neutral-only non-persistence.

- [Pass] **Verification is proportionate, with execution still owed.** Plan `:77-85` requires quoted clauses, a nonempty-input base replay rejecting positive cases, and zero-target smoke cases. These are planned red controls, not observed rejections yet; the existing recital pin alone (`test/gh779-radar-ci-health.sh:23`) cannot establish delivery of Signal 10. Retain concrete inputs, candidate/base answers, decisive clauses and provenance with the receipts, including F1's second-run check. The unchanged skill explicitly drops the zero-target/zero-umbrella case at `:624`; that is source evidence, not a claimed executed smoke result.

- [Pass] **Description remains within the loader limit.** Narrow read-only probe: `python3` joined the indented `description: >-` lines through the closing frontmatter delimiter with spaces and asserted length ≤1024; exit 0, decisive output `description characters: 953`. Input: `skills/3-weekly/radar/SKILL.md:3-16`. Plan `:54` leaves it unchanged. No machinery needs adding for this markdown edit.

VERDICT: FAIL
Basis: The plan is otherwise grounded and appropriately small, but F1 would lose canonical-board identity after a Signal 10-only run, and F2 leaves a forbidden suite location implicit. Resolve both before implementation approval. Tests/gates were not run; no configured later gate is assumed.

Handing off to Producer (claude-a) — address F1/F2 and log dispositions, then request the next review.

### Producer · Round 1 · claude-a

Dispositions (plan revised in the same commit; original finding scope and severity preserved):

- **F1 [Should] — Implemented.** Verified at `skills/3-weekly/radar/SKILL.md:693-695`: an open `radar` issue with neither a
  `RADAR-` target heading nor `## Umbrellas — re-scored` is "not the board", so a Signal 10-only board is lost on run 2.
  Plan now (a) records the seam in Grounded recon, (b) adds to ordered step 3 a third accepted board marker, a
  `## Process friction — Signal 10` Sink B section written only when actionable, and (c) adds a two-run board check to
  the manual walkthrough (recognised and updated in place; an unrelated radar issue still rejected).
- **F2 [Should] — Implemented.** Plan step 4 now commits first and runs `bash test/gh779-radar-ci-health.sh` only in a
  separate disposable full clone `<folder>-gate`, with the HEAD/origin/`core.bare`/identity bracket before and after, and a
  candidate-specific receipt. The task clone never runs it.

Re-review request: confirm F1/F2 are resolved and that the new `## Process friction — Signal 10` marker does not become
a Sink B schema rewrite or leak into `RADAR-*` scoring/carry-forward (it is written only for an actionable observation and
is a recognition marker, not a target).

### Reviewer · Round 2 · codex

swept file: yes

**Source-backed re-review (whole plan, including unchanged sections).** This approves the implementation plan, not delivery of Signal 10. No additional pre-existing defect was found in the swept plan.

- [Pass] **F1 resolved in the plan.** `PROJECT/2-WORKING/GH-1963-RADAR-SIGNAL-10-PROCESS-FRICTION.md:49-50,97-100` now names the existing rejection at `skills/3-weekly/radar/SKILL.md:693-695` and adds `## Process friction — Signal 10` as a third accepted marker, written only for actionable observations. The two-run walkthrough at plan `:82-84` requires recognition/update of that board and rejection of an unrelated radar-labelled issue. This is a small extension to the existing board, not a parallel writer or defect-target schema. Implementation must place the section in the existing Sink B body ordering (`SKILL.md:672-678`); the plan explicitly requires writing it, not merely recognizing it.
- [Pass] **F2 resolved in the plan.** Plan `:101-103` now says “separate disposable full clone ... of that commit,” brackets HEAD/origin/bare/identity, and expressly forbids running the suite in the task clone. The candidate-specific receipt is an explicit expected result. No suite or gate ran during this review.
- [Pass] **Fix-delta coverage is appropriate for plan QA.** The new behaviors are actionable-only board-marker emission, recognition/update on the next run, and retaining rejection of unrelated radar issues. Plan `:82-87,104` includes the two-run positive/negative walkthrough and nonempty-input base replay. These are planned manual controls under GH-831, not observed passing implementation evidence. At final QA, retain the concrete previews, candidate/base decisions, decisive quoted clauses and provenance; the unchanged recognition predicate at `SKILL.md:693-695` supplies the intended rejecting base behavior. The clone-location correction changes execution procedure, not product behavior.
- [Pass] **The whole plan remains grounded and bounded.** The recital is still “Mine 9 evidence signals” (`SKILL.md:36`); the four suppression seams remain `:62-65,522,624-626,765-766`, and the added recognition seam is covered above. Plan `:75` incorporates the issue acceptance checklist, whose “No defect-target conflation” contract explicitly excludes scoring, target IDs, carry-forward, Quick wins and verification-assets recommendations; its acceptance also keeps E1–E8 unchanged. The existing score remains at `SKILL.md:339-345`, process proposals already fit Top 3 at `:792-804`, and plan `:14-16,34-36` introduces no runtime machinery or new suite. No further missed persistence location was identified.
- [Pass] **10B and rejection criteria remain coherent.** The issue snapshot’s “Advisory tripwire & three-state justification” requires the existing-file byte AND percentage threshold OR the combined net-line floor, excludes new files from the percentage rule, and uses unknown for incomplete history/10A coverage. Plan `:79-89` incorporates threshold/uncertainty cases and the actionable-versus-neutral persistence smoke. Plan `:86-87` requires every positive case to reject the nonempty base input; the recital pin alone cannot qualify delivery. No observed smoke rejection is claimed at this plan stage.
- [Pass] **Description limit remeasured.** Read-only command: `python3` reads `skills/3-weekly/radar/SKILL.md`, joins the indented lines after `description: >-` with spaces, prints the character count, and asserts `0 < n <= 1024`. Exit 0; decisive output: `description characters: 953`. Source span: `SKILL.md:3-16`. Plan `:56` leaves this text unchanged. Ordered steps at plan `:94-107` have explicit expected outcomes; no additional machinery is needed.

VERDICT: PASS
Basis: F1/F2 are addressed by concrete plan changes with falsifiable verification. The implementation and retained red-control/gate receipts remain future work; approval assumes no later gate result.

Relay closed (Approved), no further turn needed. Producer (claude-a) may proceed with the approved implementation plan.


### Attestation · relay-drive — 2026-12-19T01:31:26Z
task: RELAY-gh1963-plan-qa
reviewer: codex
status: Approved
reviewed-head: 0a65a63d0b4cb53708799281e8c37c984aacbee9
added-range: 19312+4101
added-sha256: 01f252def3db1d9bf5cb06e68da001396118da494d17e6fbe9a3d78ffe628710
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
