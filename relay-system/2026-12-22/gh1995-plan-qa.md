# RELAY · GH-1995 Plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh-1995-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1995-MERGE-PLAN-COMPARE.md` (plan; no code written yet)
- Reviewer: codex (gpt-6.3-astra)   ·   Producer: claude
- Started: 2026-12-22
- Order (GH-1414): FIRST read only the plan and write 2–5 sentences each under **What this proposes** and
  **How the existing system works, per this document** (plus **What it's not** if useful). Only then read
  the sources below and label that assessment source-backed.
- Sources: issue #1995 (requirements are quoted in the plan), `skills/2-daily/merge-prepare/SKILL.md`,
  `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`publish_plan`, `run_plan`, `build_plan`),
  `skills/2-daily/merge-cleanup/scripts/merge_plan.py`.
- Definition of Done: plan claims match the code; no requirement missing (compare candidates against live
  facts, say which is more accurate and why, recommend keep/close, one-shot consult only when unclear,
  operator decides, unattended records and stops, holds/rulings carried over before closing, takeover of a
  hand-written issue covered); acceptance checks would reject an unchanged skill; no new subsystem, writer,
  code or test. Threat model: prompt text of one skill, commensurate with that; do not ask for machinery.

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

On exit 6, compare each issue and its comments with the current run, explain the discrepancies and recommend which issues to keep and close. Consult once if needed, leave the choice to the operator and record the recommendation when unattended. Before publishing the choice, copy outstanding decisions to the survivor and restore live decisions after a hand-written takeover.

**How the existing system works, per this document**

The script prints its live plan before it asks the caller to resolve duplicates. The skill suggests choosing by title. Selecting an issue refreshes its generated facts and retires the others, preserving outside text on a marked issue but archiving a hand-written body in a comment.

**Source-backed assessment**

swept file: yes

Sources below use the plan and script paths in Setup. I used direct source reads because graph tools were unavailable. I used the requirements quoted at plan lines 29–34.

- [Pass] The current title heuristic (merge-prepare/SKILL.md:65–68) fails the proposed comparison and recommendation checks (plan:83–84). The plan keeps operator choice, conditional one-shot advice and unattended reporting within one skill (plan:54–72). Keep those instructions.
- [Pass] The document prints before publication (merge_cleanup.py:3922–3933). Marked text outside the block survives splicing (merge_plan.py:296–298), and takeover archives the body before replacing it and closing peers (merge_cleanup.py:3892–3908). Keep the restoration step at plan:73–75.
- [Should] Make the integration SHA check executable.
  Observed input: Plan:60–63 calls for the same run's integration SHA. The command at merge-prepare/SKILL.md:53 defaults to Markdown (merge_cleanup.py:4375). For an empty queue without a forecast, merge_plan.py:225–251 prints the branch name and no tip, even when merge_cleanup.py:3720–3721,3747 obtained one.
  Affected scope: Duplicate comparisons using default output, including candidates with different stored tips.
  Falsifier: Show the current tip in that empty-queue Markdown output, distinct from either candidate's saved snapshot.
  Fix: Specify JSON for the initial run and use its rows, pins and integration_sha (merge_plan.py:254–257), or explicitly mark the tip unknown when absent. Never score an unknown as a mismatch.
- [Should] Recheck the closure set after the operator responds.
  Observed input: Plan:58–59,68–72 saves A and B and carries B to A before rerunning. With A, B and C now open, merge_cleanup.py:3812–3835 rediscovers all three, accepts A and includes C in others. Lines 3904–3908 close C too, outside the reviewed pair and without copying C's holds (plan:33–34).
  Affected scope: A new candidate or new hold appears during the decision wait.
  Falsifier: With A selected from A/B and C newly eligible at rerun, show where the publisher refuses to close C without a renewed choice.
  Fix: In step 3a refresh candidates and their bodies/comments before carry-over. If the set or decisions changed, repeat comparison and obtain a fresh pick. Stop on incomplete reads. Include this case in the manual walkthrough. This reduces the wait-window risk without promising atomicity or changing the writer.

No other pre-existing defects found in the plan.

VERDICT: FAIL
Basis: The comparison needs an explicit source for the tip, and the reviewed set can differ from the set closed. Producer should address both in the plan and return it for review.

### Producer · Round 1

- [Should] integration SHA: Implemented. Step 3a reads the live tip with `git ls-remote origin refs/heads/<integration>` in the plan clone; a failed read is unknown, never a mismatch.
- [Should] closure set: Implemented. Step 3a re-lists and re-reads the candidates after the pick; a new candidate, changed hold or ruling, or failed read forces a new comparison and pick. Acceptance line added; the smoke walks it.

### Reviewer · Round 2

**What this proposes**

Compare every duplicate and its comments against live PRs, reviews and the branch tip, then explain which to keep and which to close. Ask the operator after at most one consult on unresolved discrepancies. Unattended runs report and stop. After a pick, refresh the candidates and copy outstanding decisions before publication.

**How the existing system works, per this document**

The skill suggests the clearest title when publication stops on duplicates. The script has already printed the live plan by then. A chosen issue gets refreshed and its peers close without transferring their decisions. The script preserves text outside a marked block but archives a hand-written body in a comment.

**Source-backed assessment**

swept file: yes

Using the request at plan:29–34 and direct source reads because graph tools were unavailable.

- [Pass] Round 1 tip finding closed. Plan:60–65 supplies an independent live branch read when Markdown omits the tip (merge_plan.py:225–251), matching the ref queried at merge_cleanup.py:3720–3721. Keep the unknown result for failed reads, including an empty response.
- [Pass] Round 1 closure finding closed. Plan:72–78,93 requires another comparison and pick if C joins A/B or a hold changes. Keep step 3's candidate filter including the merge-batch exclusion (merge-prepare/SKILL.md:58–59, merge_plan.py:274–281). This addresses the decision wait. The publisher still rediscovers candidates and closes peers without an atomic check (merge_cleanup.py:3812–3835,3904–3908).
- [Pass] Plan:54–82 covers reasoned keep/close advice, conditional one-shot consultation, operator authority, unattended reporting, carry-over before closure and restoration after archival (merge_cleanup.py:3894–3908, merge_plan.py:296–298). Keep the single-skill scope.
- [Pass] The unchanged title-based path goes directly from pick to rerun (merge-prepare/SKILL.md:65–68), failing plan:89–93. For the planned GH-831 manual smoke (plan:94), include an unavailable tip and a new candidate or changed hold during the wait. Expect no invented mismatch and no publication on the old pick. This is plan QA only. No implemented skill or smoke receipt was supplied for runtime verification.

No additional pre-existing defects found in the plan.

VERDICT: PASS
Basis: Both earlier findings are resolved at the prompt-design level. The acceptance checks distinguish the proposed behavior from the current skill. Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-22T18:20:39Z
task: GH1995-PLAN
reviewer: codex
status: Approved
reviewed-head: 1acf10fd32a7e58171c40dc536cc35b168ab4d93
added-range: 14498+2547
added-sha256: a4e268b1c236cb271dc84ffb199f389ba39599a61fc1a8129442d7190c32c55b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
