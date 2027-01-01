# RELAY · GH-2021 next-steps-mod merge suggestions off by default final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2027-01-01.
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
6. **Manual relay: commit only the relay file** (`relay(gh2021-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the branch diff `git diff 2831f8460 -- skills TESTS-RESULTS PROJECT` (read-only git is fine): skills/2-daily/next-steps-mod/hooks/register.tsx, skills/2-daily/next-steps-mod/SKILL.md, TESTS-RESULTS/2027-01-01+GH-2021/ (README.md, model-sample.txt, validate.txt, provenance.jsonl), PROJECT/2-WORKING/GH-2021-NEXT-STEPS-MERGE-OFF.md (approved plan; plan QA thread relay-system/2027-01-01/gh2021-plan-qa.md). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/2021
- Reviewer: codex   ·   Producer: claude-a
- Started: 2027-01-01
- Definition of Done: Final QA of the implemented GH-2021 change: a policy-text edit to the next-steps-mod Claude Code mod so merge suggestions are off until the operator asks about merging in that conversation, then on for the rest of it (operator decisions are in the plan's Problem section).

  Envelope: a local Claude Code mod (~165 lines of TSX); single operator; no threat model beyond "never auto-submit, never approve/block tool calls". No new tests (GH-831): a new test file or registry entry in the diff would be a finding. Verification is `claude plugin validate` (counting `error TS` lines) and a small recorded `claude -p` sample. Do not ask for new machinery, stored state, a toggle command, or larger samples; grade against commensurate complexity and the plan's stated acceptance thresholds.

  Answer each by number, citing file:line:
  1. Does register.tsx implement the plan's Steps 1 exactly (first-rule list without the merge item; the new rule with all three operator decisions; merge-free Or: example), with nothing else in the file changed? Is the template literal still valid (no backtick or ${ added)?
  2. Is SKILL.md's new sentence accurate to the rule, and is anything else in the mod, its SKILL.md or ARCHITECTURE.md:118 now stale?
  3. Does the evidence substantiate each acceptance item in the plan? For each: what prevents an unchanged mod from passing, and where is the rejection observed in TESTS-RESULTS/2027-01-01+GH-2021/model-sample.txt (the A-old red control) and validate.txt (the red-type control)? Are the README's counts and the C0 run-2 judgment call (a merge commit message draft counted as not a merge step) fair?
  4. Do the provenance rows match the logs and the candidate SHA f2fe52d82b47 (the code commit; later commits on the branch only add evidence/relay files)?
  5. Is the ledger row (releases.sql) for GH-2021 consistent with the plan: doc_path in 2-WORKING, rated 45/25/50/95, accepted-start set?

  Write VERDICT PASS (and STATUS: Approved) only if the change is ready for a PR as is.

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

Basis: Ready for a PR as is within the approved policy-text envelope. Read the entire register.tsx, SKILL.md, plan and evidence files, plus the mod manifest, hook manifest and types. No pre-existing defect found in the swept files. No source edit, suite execution, model invocation or git command was performed; the verdict uses retained manual evidence and narrow read-only checks.

1. [Pass] Exact implementation: skills/2-daily/next-steps-mod/hooks/register.tsx:41–50 removes the unconditional merge candidate and implements all three operator decisions in PROJECT/2-WORKING/GH-2021-NEXT-STEPS-MERGE-OFF.md:51–56,97–108. register.tsx:51–52 supplies the required merge-free Or example. A raw Git-object comparison against base 2831f8460051f53e3479f8edb60dd87c72b70587 found only these three register.tsx hunks and the SKILL sentence within the mod. No added backtick or interpolation; parser, ASK, hooks and UI at register.tsx:60–167 are unchanged. No new test file or registry entry in the candidate delta. No fix needed.

2. [Pass] Documentation: skills/2-daily/next-steps-mod/SKILL.md:21–25 accurately summarizes the default, conversational triggers and persistence; its examples are illustrative. Boundary and interactions still match register.tsx:89–166. ARCHITECTURE.md:118 accurately describes the block, buttons, Tab suggestion, command and HQ loading without claiming unconditional merging. No stale mod description found. No fix needed.

3. [Pass] Acceptance: plan :34–40 is supported by TESTS-RESULTS/2027-01-01+GH-2021/validate.txt:1–49 (candidate validates, zero error TS lines) and :99–137 (backtick mutant rejected with “Syntax Error (line 29, column 18)” at :113 and “Validation failed” at :137). An unchanged mod properly passes syntax/type checking; behavior is distinguished by model-sample.txt:47,54,61, where all three old no-ask blocks offer Merge, versus all three non-merge new blocks at :68–83. Ask runs offer Merge at :89,96,103; resumed ask sessions do so at :117,131; resumed unrelated sessions have no merge/land/post-merge step at :145–146,159–160. README:12–17 counts are fair. C0 run 2's “Write a short summary ... for the merge commit message” (model-sample.txt:160) neither performs nor requires a prior merge; preparation is allowed by the rule. B/C alone would not distinguish old behavior, but the paired A control does. README:23–27 discloses small-sample and trigger-coverage limits. No fix needed.

4. [Pass] Provenance: TESTS-RESULTS/2027-01-01+GH-2021/provenance.jsonl:1–9 consistently records candidate f2fe52d82b4782ad382ceafc47dc630a05313508, base, mutant, command groups and results matching the cited transcripts. Exit codes are Producer-recorded, not re-executed here. Read-only Python standard-library Git-object inspection (no git invocation), command `python3 "$TMPDIR/read_objects.py"`, exited 0 with “candidate mod files match working files” and “POLICY contains no interpolation”. A subsequent comparison to HEAD a8b9c4ba528ab244a7986476341102c5f6d37c94 exited 0, counted “error TS lines: 0”, and found subsequent changes only to the plan, four evidence files, final relay and releases.db/releases.sql; no mod changes. Setup's “only add evidence/relay files” shorthand omits plan/ledger updates, but this does not invalidate the code SHA or receipts. The initial loose-object-only probe exited 1 because the base was packed; the successful reader handled pack indexes and deltas. No fix needed.

5. [Pass] Ledger: releases.sql:1213 points GH-2021 to PROJECT/2-WORKING/GH-2021-NEXT-STEPS-MERGE-OFF.md, in progress, rated 45/25/50/95 as in plan :60–65. releases.sql:7813 records in_flight with accepted_start true. No fix needed.

No later gate is assumed for approval. Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2027-01-01T18:10:21Z
task: RELAY-gh2021-final-qa
reviewer: codex
status: Approved
reviewed-head: a8b9c4ba528ab244a7986476341102c5f6d37c94
added-range: 11941+3893
added-sha256: b0b1345bfc12eb3951fc39e20908b36e396653b40053459d420cc273315dcbdd
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
