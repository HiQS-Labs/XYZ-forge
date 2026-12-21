# RELAY · GH-1981 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-21.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1981-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1981-PROACTIVE-LOOKAHEAD.md
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1981-PROACTIVE-LOOKAHEAD.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: producer
- Started: 2026-12-21
- Definition of Done: Independently review the complete diff from pinned baseline `a73124880` to candidate `41d0382ee` across `skills/2-daily/advance/SKILL.md`, `skills/1-hourly/8-minutes/SKILL.md`, `skills/1-hourly/recon/SKILL.md`, `PROJECT/2-WORKING/GH-1981-PROACTIVE-LOOKAHEAD.md`, `TESTS-RESULTS/2026-12-21+GH-1981/SUMMARY.md`, `TESTS-RESULTS/2026-12-21+GH-1981/provenance.jsonl`, `releases.db`, and `releases.sql`. Verify all acceptance criteria of GitHub Issue #1981 (3-way classification + 4-state grounding gate in `advance` Step 2; non-blocking lead-time heads-up in Step 4; Pre-Handback Bundling Rule in Step 5; explicit outreach carve-out in `Reversible follow-through` and `Authority and budgets`; report-only Wake-Step-1-2 rollup + order-independent shared-gate deduplication + non-terminal forecast carve-out preserving separately-owned-watch vs reused-owner-job vs R9 split in `8-minutes`; 1-sentence Lane D cue in `recon` with `Step 3.5` and non-code skip untouched; zero diff in `skills/1-hourly/handsfree/SKILL.md`; witnessed red controls and provenance in `TESTS-RESULTS/2026-12-21+GH-1981/`; PRS rating `70/52/50/85` and `--accepted-start`; no new test suites per GH-831). State whether this PR covers the whole of #1981. Record reviewer model if known. Declare `swept file: yes`. Limit writes to this thread; no test suites or external actions.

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

Reviewer model: Codex (GPT-6)
swept file: yes
VERDICT: PASS
Basis: The PR covers the whole of #1981 as specified in Setup and the seeded plan:61–92. I reviewed the local snapshots directly because graph tools were unavailable. No external issue fetch, suite, scheduler run or later gate underlies this verdict.

- [Pass] Advance SKILL.md:91–115,118–150 classifies three ways, requires live unmet proof for Confirmed, retains triggers and missing proof, and omits satisfied needs. Keep the early notice during eligible work and the single zero-step handback grouped by owner and urgency. Lines 164–174,192–202 exclude even matching issue comments, bind asks to authorized criteria and protect credentials.
- [Pass] 8-minutes SKILL.md:20,25,37–41 limits the report to inspected artifacts. SUMMARY.md:78–91 keeps both distinct heads under one gate, suppresses a reversed reload and reports promotion once above Next. Keep the forecast exception and actual stop split at :14,16,41. Dedicated watches cancel with readback, reused jobs stay under owner control and R9 ends observation without refresh. The pre-existing factory prompt gap at :27 remains separately tracked under #1887 per plan:35 and SUMMARY.md:25. Compacted factory replay remains unverified.
- [Pass] Read-only Python comparison of local object trees a73124880 → 41d0382ee exited 0. Nine changed paths include the eight in Setup plus the plan receipt (gh1981-plan-qa.md:180). Recon's only hunk was “@@ -73 +73 @@”, preserving :35 and :79–110. No handsfree or test changes. Keep the single Lane D cue. Immutable SQLite readback returned “[(70, 52, 50, 85)]” and “accepted_start”: true, matching releases.sql:1194,7557.
- [Pass] SUMMARY.md:29–91 records matched manual controls. Base advance:91–120,134–140 lacks the bundle, grounding and outreach exclusions. Base 8-minutes:25,39,41 lacks membership and the explicit forecast exception. These are instruction checks, not observed live cancellations. The 353f7670e → 41d0382ee delta contains only SUMMARY.md and provenance.jsonl. `shasum -a 256 TESTS-RESULTS/*1981/SUMMARY.md` exited 0 with e7bfb1c354db0bfdc1c2708e73a2a2a071de42f9cbfa794de9cb27714a69eb85, matching provenance.jsonl:1. Retain that evidence pin.
- [Nit] Plan:26 still lists writing walkthroughs as next. Move that item to completed on the next status refresh (SUMMARY.md:29–97).

No other pre-existing defects found. Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-21T21:35:05Z
task: RELAY-gh1981-final-qa
reviewer: codex
status: Approved
reviewed-head: 5c19faad690533240999d477006e9bcfcf36bc29
added-range: 10950+2508
added-sha256: ff1e97a15ad14402585eddd7d859f39dfb17b7ce803335d04a729c6dcc5f8ba8
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
