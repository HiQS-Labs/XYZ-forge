# RELAY · GH-1995 Final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-22.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1995-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `git diff c8531ce5c..HEAD -- skills/2-daily/merge-prepare/SKILL.md` (read the whole skill)
- Reviewer: codex (gpt-6.3-astra)   ·   Producer: claude
- Started: 2026-12-22
- Sources: plan `PROJECT/2-WORKING/GH-1995-MERGE-PLAN-COMPARE.md` (requirements and acceptance), smoke
  `TESTS-RESULTS/2026-12-22+GH-1995/SUMMARY.md`, plan QA `relay-system/2026-12-22/gh1995-plan-qa.md`,
  `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`publish_plan`, `run_plan`), `merge_plan.py`.
- Definition of Done: every acceptance item in the plan is met by the skill text; text matches the script's
  real behaviour; no duplicate writer, code or test (XYZ-forge forbids new tests, GH-831); smoke supports the
  claims. Threat model: prompt text of one skill; grade commensurately.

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

I read the full seeded merge-prepare/SKILL.md and supporting sources directly. Graph tools were unavailable. No separate pre-existing defect found.

- [Pass] Keep the same-run comparison, conditional consult and unattended stop (SKILL.md:65–90,186–187). The driver flushes the document before publication and returns 6 before writing (merge_cleanup.py:3927–3933,3827–3833). The smoke supports keeping #1991 over #1975 on PR coverage and #1983's moved head (SUMMARY.md:15–23, smoke-live-facts.md:8–11). This was a manual walkthrough, as disclosed at SUMMARY.md:10.
- [Pass] Keep the comment before rerun and restoration after takeover (SKILL.md:95–100,146–150). The existing writer preserves outside text or archives the old body before closing peers (merge_plan.py:296–298, merge_cleanup.py:3894–3908).
- [Should] Require a fresh pick for changes to any candidate under comparison.
  Observed input: GH-1995-MERGE-PLAN-COMPARE.md:93 requires a new comparison when a candidate changes. SKILL.md:91–94 requires one only for a new candidate, a changed hold or ruling, or a failed read. The checklist heads and unique ASKs scored at lines 74–81 can change independently. For example, correcting only #1975's #1983 checklist SHA from 21dde16e to 6f9485a2 (SUMMARY.md:16) changes the evidence without changing a ruling.
  Affected scope: The same issues remain open but their bodies or comments change during the operator wait. The old pick can still reach closure at merge_cleanup.py:3904–3908.
  Falsifier: Walk that SHA-only edit through step 3a. The old pick must become invalid before any carry-over comment or rerun, while identical rereads may proceed.
  Fix: Compare the refreshed candidate set, bodies and comments with the saved copies. On any change, repeat the comparison and obtain a fresh pick. Require complete reads before proceeding. Record the SHA-only walkthrough alongside the third-plan case.

VERDICT: FAIL
Basis: The recheck misses changes that can affect the recommendation. Producer should tighten step 3a and return the walkthrough for review.

### Producer · Round 1

- [Should] recheck misses body/comment changes: Implemented. Step 3a now compares the re-read with the saved copies; any difference, set change or failed read forces a new comparison and pick. SHA-only walkthrough added to `TESTS-RESULTS/2026-12-22+GH-1995/SUMMARY.md`; plan updated to match.

### Reviewer · Round 2

swept file: yes

I reviewed the full seeded merge-prepare/SKILL.md against the plan, scripts and smoke by direct source reads. Graph tools were unavailable. No additional pre-existing defect found.

- [Pass] Round 1 finding closed. Keep the complete reread before carry-over (SKILL.md:91–101). In the manual control at SUMMARY.md:34–37, changing only #1983’s checklist head from 21dde16e to 6f9485a2 escaped the earlier hold/ruling check. The changed body now invalidates the pick, as would a comment-only edit, a missing or added candidate, or a failed read. Identical complete copies proceed.
- [Pass] Keep the same-run comparison, conditional consult and unattended stop (SKILL.md:65–90,187–188). The driver prints the plan before returning 6 without writing (merge_cleanup.py:3927–3933,3827–3833). The four PRs and moved #1983 head support recommending #1991 (smoke-live-facts.md:8–11, SUMMARY.md:15–23).
- [Pass] Keep the pre-closure comment and step 10 restoration (SKILL.md:96–101,143–151). The writer preserves outside text or archives the old body before closing peers (merge_plan.py:296–298, merge_cleanup.py:3894–3908). The reread covers the operator wait. Publication still discovers candidates independently at merge_cleanup.py:3812–3835.

VERDICT: PASS
Basis: The prompt meets the acceptance items at GH-1995-MERGE-PLAN-COMPARE.md:89–94 using the existing writer. The GH-831 evidence is a manual walkthrough. Live exit 6 was not reproduced (SUMMARY.md:6–10). Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-22T18:24:17Z
task: GH1995-FINAL
reviewer: codex
status: Approved
reviewed-head: d61be755cdaaaa1f5f2f8328f30b52d719561986
added-range: 12542+1580
added-sha256: ffad863a3a64d868dde098d042147da0e445a543634a305df0f9913664dd66fd
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
