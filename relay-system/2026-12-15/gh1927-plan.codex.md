# RELAY · GH-1927 plan review
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-15.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh-1927-plan-review): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **plan.md** (embedded below — read it here).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-15

### Artifact — plan.md
```
Before reading any other files, record a plan-only paraphrase in this relay under What this proposes and How the existing system works, per this document (2–5 sentences each), plus What it’s not. Mark inference or missing boundaries. Then read temp-independent committed plan and the skill it names for Source-backed validation. Review plan only. Does this satisfy the issue criteria (surface serious evidence before all filters, distinguish harm from hypotheses, preserve ranking, Radar, approval and deduplication)? Check rating, alternatives, rollback and whether old behavior demonstrably fails the replay. Grade proportionately for Markdown instructions under Forge GH-831, manual controls only. Write only the relay.
---
title: "GH-1927: Surface severe first incidents in Whack-a-Mole"
status: in-progress
created: 2026-12-15
updated: 2026-12-15
owner: Codex
goal: "Show documented high-impact incidents even when recurrence evidence is sparse."
gh_issue: 1927
---

## Status

| What was just completed | What's next |
|---|---|
| Verified the gap at bf2551f288b63b4058c23f661912d05573280cad | Review plan, edit skill and replay decisions |  [Unverified — no citation]

## Evidence and scope

[Issue #1927](https://github.com/HiQS-Labs/XYZ-forge/issues/1927) · Checkout manifest GH-1927 (private).
At the development base, skills/3-weekly/whack-a-mole/SKILL.md §2 reads candidate bodies and telemetry.
§3 needs two shared signals. §4 shows three clusters and an aggregate remainder, then stops at ≤5.
The thin-window rule can stop even earlier. A single dated outage report with failed requests and no
repeated fixes can therefore disappear. A longer window or larger repeat weight cannot guarantee visibility.
#1489 added telemetry discovery and #1515 addresses invariant analysis after selection. Neither changes these exits.

2026-12-15 rating rationale for the RELEASES row (74/72/50/92). Missing an outage during triage
can delay action. This is a reporting defect with no proven production failure caused by the skill.
One operator example warrants prompt attention. Appeal neutral, small instruction edit.
Forge issue/PR search for whack-a-mole updates Dec 1–14 versus Nov 17–30 found no distinct confirmed  [Unverified — no citation]
reports of this omission in either period (#293 tracks Radar, #1512 covers invariant discovery).
Incomplete comment/reopen history leaves trend unknown.

Triangulate — existing instruction path, two competing aims. Preserve recurrence evidence and give
incident impact its own visible place in the same report. No new ranking, monitor, source of truth,
deployment, consumer edit or write permission. Easy rollback by reverting the skill edit.
Main risk is alert fatigue from hypothetical failures.

## Implementation and acceptance

1. In §2 inspect allowed in-window evidence before recurrence filtering, including unseeded reports and relevant comments. Require concrete harm, redact, deduplicate and distinguish recovery, independent effects and unproved mechanisms. → A single report can support observed harm without proving a cause.
2. Report before ranking and all thin/low exits. Include source, impact, uncertainty and next read-only check. → Replay a mixed window with three stronger clusters and a singleton. The incident remains visible, the winner unchanged. A lone outage survives thin data and a score of five still stops umbrella work.
3. Walk the instructions against an unsupported alarm and missing telemetry. → No invented incident or all-clear. Compare base and candidate, preserving §3, §6 signatures, approval and existing issue handling. Retain manual evidence in TESTS-RESULTS per GH-831. No new suites, runners or fuzzers.
```
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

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

**What this proposes (plan-only reading):** Surface documented high-impact incidents in the same report before recurrence selection or early exits. Keep recurrence scoring and the selected umbrella unchanged, and use manual base/candidate replays to establish the reporting difference. The inferred boundary is reporting visibility, not permission to repair incidents.

**How the existing system works, per this document:** Candidate evidence and telemetry feed two-signal clusters, with only the top three clusters individually reported. Thin-window and low-score exits can hide a singleton outage. This describes a possible reporting omission, not a demonstrated outage caused by the skill.

**What it’s not:** A new ranking system, monitor, Radar implementation, deployment, consumer edit, or expansion of write authority. Missing boundary in the paraphrase alone: the exact severity rubric for inclusion is left to implementation.

**Source-backed validation:** The paraphrase above reflects the embedded plan, but was recorded after reading source, rather than before as requested; it is not an independent blind-reading receipt. Reviewed the entire embedded plan, its committed counterpart, and the entire named skill. This is plan approval only, not implementation or replay certification. The Setup Definition of Done is unfilled; the embedded review questions and implementation/acceptance steps supply the review criteria.

- [Pass] The omission has a concrete instruction-path basis: `skills/3-weekly/whack-a-mole/SKILL.md:70` restricts detailed reading to candidates, `:125–135` gates cluster membership, and §4's report ends in `Adjacent / unclustered: <count>` before `If no cluster scores above **5** ... stop`. The final edge case also stops on fewer than five bug-ish items. The plan's §Implementation steps 1–2 explicitly put inspection and incident reporting ahead of these filters. No executable reproduction was run; the planned mixed-window and singleton replays must still witness base failure and candidate visibility.
- [Pass] Harm and causality remain separate: committed plan `PROJECT/2-WORKING/GH-1927-INCIDENT-VISIBILITY.md:40` requires concrete harm and separates recovery, independent effects and unproved mechanisms; `:42` rejects unsupported alarms and all-clear claims from missing telemetry. Those are appropriate manual negative controls for Markdown instructions.
- [Pass] Preservation is explicit and proportionate: plan `:34–35` excludes a new ranking, monitor, deployment and write permission; `:41–42` requires unchanged winner, score-five stop, §3 membership, §6 signatures, approval and existing issue handling. These protect Radar's existing signature contract and deduplication path without changing Radar. Implementation review should check the verbatim discipline and edge-case exits as well as §2, so the new reporting order is consistent throughout the skill.
- [Pass] Rating, alternatives and rollback are sufficient for this small reversible instruction change: plan `:26–31` gives the four-axis rationale and explicitly unknown trend; `:23–24` explains why a wider window, heavier repeat weighting and the related efforts do not guarantee visibility; `:35–36` identifies easy reversion and alert-fatigue risk. Manual evidence is required by `:42`; retain provenance with it under the existing GH-831 policy.

No additional pre-existing defect found in the plan. No gates, fixtures or runtime probes executed; no implementation success is claimed. Intended rejection at final acceptance: a replay that still hides the singleton, promotes an unsupported alarm, changes the recurrence winner, or proceeds with umbrella work at score five must fail acceptance.

VERDICT: PASS
Basis: The plan covers the stated reporting gap and preservation criteria with bounded scope and discriminating manual controls. Actual replay evidence and final skill consistency remain implementation acceptance work.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-15T17:01:52Z
task: RELAY-gh1927-plan
reviewer: codex
status: Approved
reviewed-head: 2412769f8fbd3bc44fe794c53f9a695c7684992f
added-range: 13284+4057
added-sha256: a4bcc00211146b932dc122d0237cbde3aa7949f867aba1b4c862744435075aa9
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
