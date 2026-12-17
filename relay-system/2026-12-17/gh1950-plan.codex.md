# RELAY · GH-1950 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-17.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1950-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: PROJECT/2-WORKING/GH-1950-REVIEW-MERGED-SQUASH-UNKNOWN.md and its named source files
- Reviewer: codex   ·   Producer: host
- Started: 2026-12-17
- Definition of Done: Read PROJECT/2-WORKING/GH-1950-REVIEW-MERGED-SQUASH-UNKNOWN.md first. In the relay receipt before other sources, paraphrase the plan under What this proposes and How the existing system works per this document (2–5 sentences each), and What it's not. Then mark Source-backed assessment and validate against the named sources, the captured acceptance and the evidence in TESTS-RESULTS/2026-12-17+GH-1950. Review plan only, no implementation yet. Grade for Forge's actual operational scope, risks, minimal design, ratings, rollback and a red control rejecting the unfixed behavior. Check process cleanup and timeout interleavings if relevant, real seams and unchanged historical invariants under GH-831. No new tests. Do not run suites, lsof, git status on network mounts, external writes or delegation. Write only this relay file. Give cited findings, swept file declaration and verdict. Keep concise.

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

**What this proposes:** Add a conservative squash-classification branch to the post-merge review skill for target repositories explicitly disabling history preservation. It requires a GitHub activity boundary, policy pinned before landing, and a clean replay whose tree equals the landed tree.

**How the existing system works per this document:** The skill already recognizes merge commits, single-commit landings and independently pinned ordered rebases. It rejects multi-commit single-parent landings because a squash and a rebase tail are otherwise ambiguous; merge-cleanup can explicitly rebase even when history preservation is false.

**What it's not:** No change to Forge's merge policy, merge driver, receipt format, private projects or test suites; no acceptance of unproven rebase tails.

**Source-backed assessment:**

- [Pass] The defect and existing invariant are explicit in `skills/2-daily/review-merged-xyz/SKILL.md:131–145`: multi-commit squashes are UNKNOWN, and matching rebase patches require an independently confirmed boundary. Plan lines 92–94 retain those rules while requiring an independent activity boundary plus exact replay, rather than reviving the rejected file-list heuristic.
- [Pass] Real seams match the diagnosis: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:627–634` permits explicit rebase with false policy; `skills/2-daily/merge-cleanup/scripts/batch_record.py:529–533` derives the first-parent range; `skills/2-daily/merge-cleanup/SKILL.md:611–624` delegates the report without transferring suite ownership. No driver or process lifecycle change is proposed, so timeout/process-cleanup interleavings are outside this change.
- [Pass] Scope, low ratings and Easy rollback are proportionate for this bounded instruction change (`PROJECT/2-WORKING/GH-1950-REVIEW-MERGED-SQUASH-UNKNOWN.md:81–94`). The manual matrix includes single/first-in-batch use, missing/mismatched evidence and conflicting pins, while retaining merge/rebase behavior and GH-831's no-new-tests constraint. The unfixed rule's rejection is retained in `TESTS-RESULTS/2026-12-17+GH-1950/baseline.md:3`; #1825's historical controls remain required by plan line 94.
- [Pass] Replay rather than head-tree equality addresses the concrete moved-base observation for PR 1607 (`TESTS-RESULTS/2026-12-17+GH-1950/baseline.md:12,18`). Narrow integrity probe: `python3 -B` with `assert b; assert hashlib.sha256(b).hexdigest()==r['sha256']` over the provenance-named baseline → exit 0, `nonempty baseline; provenance SHA-256 matches`.
- Evidence limit: the six private observations are producer-reported summaries, not independently reproduced here. GitHub activity API documentation retrieval was unavailable; endpoint/runtime behavior and the candidate's positive/negative walkthroughs still need implementation-stage evidence in a disposable full clone. No suite or executable fixture was run; approval is for the plan only, with no assumption of a later automatic gate.

swept file: yes

Swept the entire plan and review-merged skill; inspected the named source seams and retained #1825 evidence. No additional pre-existing defect found in that sweep.

**VERDICT: PASS**

**Basis:** Minimal, fail-closed design matches the captured acceptance and keeps the historical boundary protections. Implementation and final QA remain outstanding.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-17T23:06:01Z
task: RELAY-gh1950-plan
reviewer: codex
status: Approved
reviewed-head: 5ba82ccade938be63c6eaf103eb29ebda24f8e2b
added-range: 10389+3437
added-sha256: fb61d9f61b100d3fe739e60cf6ae3304679be8877119976a18c24e1d7540b593
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
