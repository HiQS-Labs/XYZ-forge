# RELAY · GH-1874 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-07.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1874-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: skills/2-daily/review-code-xyz/SKILL.md and skills/2-daily/review-pr-xyz/SKILL.md
- Reviewer: codex   ·   Producer: host
- Started: 2026-12-07
- Definition of Done: Issue #1874 and PROJECT/2-WORKING/GH-1874-CALLBACK-REVIEW.md acceptance; manual evidence under TESTS-RESULTS/2026-12-07+GH-1874/.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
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

VERDICT: PASS
Basis: Both complete skills were reviewed against issue #1874 (read through the GitHub connector) and the working plan. The requested instruction changes and bounded documentation evidence are adequate. Approval covers this text-only review, not the outstanding classified qualification or runtime/browser behavior.

- [Pass] The conditional shared probe delays delivery, replaces the owner, includes matching business identifiers, preserves replacement state and valid same-owner completion, and inspects actual callback wiring (skills/2-daily/review-code-xyz/SKILL.md:221–228). PR review inherits it without duplication (skills/2-daily/review-pr-xyz/SKILL.md:198–213).
- [Pass] Actual versus modeled transitions, blocked replacement, modeled lock release/guard bypass and unknown browser reachability are separated without dismissing handler defects (skills/2-daily/review-code-xyz/SKILL.md:230–237). PR reports preserve those limits and exact-head claim validation (skills/2-daily/review-pr-xyz/SKILL.md:128–168,210–213).
- [Pass] Existing mutation, real-seam, negative-control and target test-policy obligations remain (skills/2-daily/review-code-xyz/SKILL.md:167–217); PR execution remains isolated and report-only (skills/2-daily/review-pr-xyz/SKILL.md:87–90,248–261). No material pre-existing defect requiring a change was identified in the full-file sweep.
- [Pass] Evidence limits itself to instruction coverage, without improved-recall or browser-execution claims (TESTS-RESULTS/2026-12-07+GH-1874/README.md:3–17). Narrow probe command: Python json.loads of provenance.jsonl and walkthrough.jsonl, hashlib.sha256(Path(f).read_bytes()) compared with every artifact_sha256, assert len(rows) == records == 4, and assert retained shared-instruction.txt is a substring of the shared skill. Exit 0; decisive output: 'hash matches:' for both skills and walkthrough.jsonl; '4 nonempty records; retained instruction matches source'. This establishes artifact consistency only.

Verification limits: No git, tests, executable fixtures or gates were run. The recorded base-negative-control observation was inspected, not independently rerun. Final classified qualification remains outstanding; this approval does not assume a later gate passes.

Relay closed (Approved), no further turn needed. Producer owns remaining qualification and delivery outside this relay.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->

### Producer · Final packet

Review the complete two changed skill files, plan and documentation walkthrough evidence against issue #1874. Task is text-only: make delayed-response/context-replacement review checks explicit and qualify modeled-lock handler evidence versus browser reachability. No runtime code, test suite, browser harness or deployment is requested.

Questions: Are both operator requirements fully delivered through local and PR review paths? Is the shared check defined once, scoped to relevant async state callbacks, preserving valid completion, real callback wiring, old review obligations and report-only permission? Do modeled lock releases remain disclosed without dismissing handler defects or claiming browser reachability? Does the source-walkthrough evidence accurately state its limits rather than claim improved model recall? Are any changes unnecessary or conflicting? Are all #1874 acceptance requirements covered by the proposed PR, apart from the final classified gate which producer runs after approval?

Read only; write only this relay. Do not execute tests or gates in the relay worktree. Cite source spans for verified findings, report unverified claims plainly. End with VERDICT: PASS|FAIL|PARKED and Basis: explanation; declare swept file: yes/no; set STATUS and hand off under the existing protocol.  [Unverified — no citation]
