# RELAY · next-steps-mod merge plan wording final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-23.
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
6. **Manual relay: commit only the relay file** (`relay(next-steps-mod-merge-plan-wording-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: skills/2-daily/next-steps-mod/hooks/register.tsx (diff against 3b584ecdb), with TESTS-RESULTS/2026-12-23+GH-1240/README.md
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-23
- Definition of Done: Final QA of a three-line wording change to the POLICY text in next-steps-mod. Request: Claude's `Next:` line should stop suggesting that one PR be merged when the repo lands PRs from a merge plan, and suggest the next batch from that plan instead. Read-only git such as `git diff 3b584ecdb -- skills TESTS-RESULTS` is fine. Answer each by number: (1) does the new wording do that, and stay correct in a repo that has no merge plan; (2) is it consistent with skills/2-daily/start-day/SKILL.md "No piecemeal merges" and skills/2-daily/merge-prepare/SKILL.md; (3) is anything else in this mod or its SKILL.md now wrong or stale; (4) does the evidence support its claims, and does the old wording fail as the red control; (5) are the TypeScript template literal and the Next:/Also: parser unaffected. Envelope: exempt from issue intake as a 2-3 line fix (ROUTER.md); no new tests (GH-831). Do not ask for new machinery. Pre-existing defects outside the wording can be noted as [Nit].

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
VERDICT: PASS
Basis: Reviewed all of register.tsx and its SKILL.md, the companion manifest/state/config, both landing-policy references, and all seven evidence receipts. The requested wording is correct; no blocking defect found. This approves the wording review, not a live Claude UI or full-suite qualification.

1. [Pass] `hooks/register.tsx:38–41` now says “land the next batch from the open merge plan (one PR alone only if the repo has no merge plan)”. This directly addresses the request and preserves the no-plan case. The mod recommends a prompt; it does not itself land anything (`register.tsx:112–114`).
2. [Pass] Consistent with `skills/2-daily/start-day/SKILL.md:76` (“No piecemeal merges”) and `skills/2-daily/merge-prepare/SKILL.md:21–22` (landing through merge-cleanup after operator acceptance). The recommendation does not grant execution authority; `register.tsx:44–45` reserves listed steps for operator decisions/outside-request/follow-up work.
3. [Nit, optional] Pre-existing ambiguity: `register.tsx:47` asks for “the Next: line first and last”, while `:35` permits subsequent Also: lines. Concrete clarification: “the Next: line first, with the block last in the answer.” This is outside the three-line wording fix. Otherwise the full-file sweep found no additional defect established by the available evidence; SKILL.md's described buttons, hide state, slash command and main-loop parsing agree with the implementation (`SKILL.md:18–30`, `register.tsx:75–152`). Live engine compatibility was not re-tested.
4. [Pass] Evidence supports the bounded claim: README.md:48–53 records three old single-PR recommendations for prompt C; :59–64 records three new batch recommendations; :85–90 preserves single-PR recommendations without a plan. Thus C is a discriminating recorded red control; A alone is not (both versions already recommend a batch). The seven nonempty JSON receipts parse and record exit 0, including C-old's explicit `RED (control)`. These are Producer-recorded runs, not independently replayed model experiments. README.md:11 appropriately limits generalization. The recipes use project settings and do not establish a context-free session, so they do not isolate the policy as the sole influence. No full gate or later gate is assumed.
5. [Pass] Narrow read-only probe: command `node` with an inline script reading register.tsx, extracting POLICY and LINE, evaluating a type-stripped copy of parse, and asserting batch/single-PR results plus JSON receipt integrity; exit 0; decisive output: `PASS: POLICY extracted; no interpolation; batch/no-plan clauses present; Next/Also parser accepts batch and single PR; 7 nonempty JSON receipts parse.` POLICY remains a closed template literal with no interpolation (`register.tsx:28–47`); parser logic is separate (`:51–69`). This is a source-level/parser probe, not a TypeScript compilation or engine integration run. No forbidden suites or executable fixtures were run; no git commands were used.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-24T07:30:35Z
task: RELAY-next-steps-merge-plan-final-qa
reviewer: codex
status: Approved
reviewed-head: 35f542f5884c158ef82e107f7caf4bfc54fd197a
added-range: 10562+3108
added-sha256: 8aa5490bdafb04265832c5bd5ceea8079f36306ec0fe81edcfc52e2795134b8f
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
