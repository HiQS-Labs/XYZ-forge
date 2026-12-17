# RELAY · GH-1943 sharpen plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-16.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-1943-sharpen-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1943-SHARPEN-SKILL.md
- Reviewer: glm-5.3-max   ·   Producer: gemini-4-neon
- Started: 2026-12-16
- Definition of Done: Issue #1943, all four acceptance items at plan stage, per the plan.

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

### Producer · Gemini 4 Neon via T3, coordinated by Codex

Review the committed GH-1943 plan and any implementation against issue #1943. Check scope, evidence, rating, red control and consumer behavior. Keep HA and runtime machinery out of this read-only skill. Return a source-backed verdict via T3 for transcription here.

### Reviewer · GLM 5.3 Max via T3 · Round 1

**Reviewer · GLM (glm-5.3) · candidate 84c66ee68 — plan-only review, no implementation exists yet**

**Plan-only boundary** (drafted from PROJECT/2-WORKING/GH-1943-SHARPEN-SKILL.md alone, before other sources):

*What this proposes:* A new read-only hourly skill `skills/1-hourly/sharpen/SKILL.md` plus one `ARCHITECTURE.md` index row for #1943. `/sharpen` runs two passes: three parallel read-only subagents (Haiku-preferred, overridable, truthful degradation) across evidence/alternatives/challenges, then the outer agent verifies decision-changing claims against primary sources and returns one prioritized recommendation or sharpened plan. Rollback is a single revert with zero state cleanup.

*How the existing system works:* Skills are tiered SKILL.md instruction folders registered in ARCHITECTURE.md's Skills Index; skills/README.md GH-1299 requires mode-before-skill with the plan naming checked skills and why none fits. GH-831 forbids new test suites; verification is manual receipts under `TESTS-RESULTS/<date>+GH-<n>/` with provenance.jsonl.

*What it's not:* No runtime scripts, CLIs, worktrees, harness/gate machinery, or writes during runs — instruction Markdown plus a docs row.

**Source-backed findings:**

- **[Pass] Grounded requirements.** All four issue-1943 acceptance bullets map to plan Scope (workers/lanes/outputs, outer verification, fresh+refresh, non-activation, no infrastructure). Red controls reject unchanged input: verified on base — `ls -d skills/*/sharpen` fails; `grep -q "skills/1-hourly/sharpen/SKILL.md" ARCHITECTURE.md` no match.
- **[Pass] Existing systems.** GH-1299 satisfied: recon SKILL.md skips non-code plans; consult runs CLIs in a throwaway worktree (consult/SKILL.md:68); stale-issues is 3-Haiku+stronger-outer but tied to issue-closing writes; better-options/triangulate lack parallel workers. Prior art #457 (model aliasing) and #1081 (factory /shift) verified closed and non-matching. Insertion point between sanity-check and standup exists.
- **[Pass] Behavior vs admission, proportionate.** Step-4 walkthroughs (lanes, degradation disclosure, non-triggers) plus `pdda.sh run` docs gate are the right checks for an instruction-only skill; no new tests per GH-831 (AGENTS.md:181–185); provenance.jsonl receipts precedented (TESTS-RESULTS/2026-11-09+GH-1390).
- **[Pass] Rating/rollback.** 55/25/50/90 matches the releases.sql roadmap row for 1943; rollback is one commit deleting SKILL.md plus index row — no state to clean.
- **[Nit] relay-system/2026-12-16/gh1943-plan.codex.md:76,79** — Setup "Artifact under review" and "Definition of Done" remain unfilled scaffold placeholders; the Producer log block supplies scope, so optional: fill both before round 2.

swept file: yes — full plan doc, relay file, issue #1943, five sibling skills, ARCHITECTURE.md index, skills/README.md, GH-831 rail; no pre-existing defects found in touched files beyond the Nit above.

VERDICT: PASS — Basis: plan is grounded, contract-compliant, and proportionate; the only finding is an optional Nit newly raised in an Approved round.

Handing off to the Producer — proceed to implementation per plan steps 1–5.

STATUS: Approved

### Host disposition

Approved. Accepted the setup nit and filled both fields. No substantive changes requested.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
