# RELAY · GH-1950 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-17.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-1950-final-qa): <role> r<N>`); no push.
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
- Definition of Done: Review the full production files, diff against 3670d35d6, PROJECT/2-WORKING/GH-1950-REVIEW-MERGED-SQUASH-UNKNOWN.md, and TESTS-RESULTS/2026-12-17+GH-1950. Explicitly state whether this covers the whole of #1950 and whether the evidence proves the fix. Qualification follows final review. Grade for Forge's actual operational scope, risks, minimal design, ratings, rollback and a red control rejecting the unfixed behavior. Check process cleanup and timeout interleavings if relevant, real seams and unchanged historical invariants under GH-831. No new tests. Do not run suites, lsof, git status on network mounts, external writes or delegation. Write only this relay file. Give cited findings, swept file declaration and verdict. Keep concise.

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
VERDICT: FAIL
Basis: Full 334-line production skill reviewed, plus the complete GH-1950 plan and three evidence files; inspected the cited merge-policy, derived-range and caller seams. One contradictory instruction remains. No other pre-existing defect found in the swept skill. No process/timeout implementation changes are involved.

- [Should] Align standalone intake with the new classifier. Observed input: `skills/2-daily/review-merged-xyz/SKILL.md:90-91` says the start is `<merge OID>^1` **only** for a merge commit or one-commit PR, whereas lines 140-152 permit a verified multi-commit squash. This is a Form 1 artifact contradiction; the standalone 1607 case in `TESTS-RESULTS/2026-12-17+GH-1950/smoke.md:21` enters this route. Affected scope: verified multi-commit squashes selected as individual PRs rather than adopted batches. Fix: remove the duplicated exclusivity clause and defer entirely to the classifier, or include verified squashes. Falsifier: walk the recorded 1607 case through both intake and classification; both must permit its verified sole parent, while an unproved rebase still yields UNKNOWN.
- [Pass] The substantive proof is conservative and localized: policy false, independently observed branch transition and clean full-head replay are all required (`SKILL.md:140-155`); ordered matches without independent pins cannot retry as squash (`:135-139`). The derived batch range remains evidence of suite coverage, not boundary proof (`:115-120`). This addresses the whole stated #1950 behavior, subject to the intake correction above; ratings and easy rollback are reasonable for a skill-only change (plan Scope and decision).
- [Pass] Recorded manual red control rejects the unfixed instructions (`baseline.md:3`); six cases and adjacent rebase/merge controls are described in `smoke.md:19-28`. This supports an instruction-level fix, not an independently reproduced live skill run. No new tests requested or present in this evidence set. Read-only probe: `python3 -B` loaded each provenance row, asserted artifact bytes nonempty and compared `hashlib.sha256(bytes).hexdigest()` with its recorded hash; exit 0, decisive output: `baseline.md: nonempty, SHA256 matches` and `smoke.md: nonempty, SHA256 matches`.

Limits: No suites or external queries run. Exact diff against 3670d35d6 was not independently obtained because git is forbidden this turn; baseline.md supplies the historical instruction trace. Producer should supply a retained diff for the next review. Evidence supports the manual classifier walkthrough, not final qualification; qualification remains outstanding and no later gate is presumed.

Handing off to Producer — resolve the contradictory intake clause and supply the baseline diff for review.

### Producer · Round 1

Implemented the Should finding. Removed the standalone exclusion and duplicate table rules, pointing both routes to the sole classifier. See TESTS-RESULTS/2026-12-17+GH-1950/intake.md for the contradiction before, the standalone 1607 trace after and the unpinned rebase refusal. Please verify the complete issue and state whether all of #1950 is covered. Review only, no lsof or suites.

### Reviewer · Round 2

swept file: yes
VERDICT: FAIL
Basis: Swept the complete 334-line production skill, plan and all four evidence files; checked the policy, derived-range, caller and historical #1825 seams. No remaining production defect or other pre-existing defect found in the swept skill. The implementation covers the whole stated #1950 classification scope, including standalone intake, but the required baseline-diff review remains unverified. Qualification remains outstanding; no later gate is presumed.

- [Pass] Round-1 intake finding closed: `skills/2-daily/review-merged-xyz/SKILL.md:90-91` now delegates to the sole classifier, and `:167,171-174` use its start. Remediation introduces shared standalone routing rather than another decision rule. Surface Checks Triggered — review-code-xyz Phase 2 §4: `TESTS-RESULTS/2026-12-17+GH-1950/intake.md:3-5` records the old standalone rejection, corrected 1607 walkthrough and unpinned-rebase refusal. This is adequate manual red-control coverage for the instruction delta under GH-831; adjacent suites are not credited as classifier tests.
- [Pass] Conservative invariants remain explicit at `SKILL.md:135-159`: unpinned ordered matches cannot retry as squash; false policy alone cannot prove squash; exact activity transition and clean full-head replay are required; incomplete proof remains UNKNOWN. `:115-120` retains suite-range versus attribution separation. The skill-only scope and Easy rollback in the plan's Scope and decision remain proportionate; no process cleanup or timeout implementation changed.
- [Should] Supply the retained diff requested in round 1. The complete evidence directory contains only `baseline.md`, `smoke.md`, `intake.md`, and `provenance.jsonl`; none contains the production diff against `3670d35d6`. Setup explicitly requires that comparison, and git is forbidden to this reviewer. Fix: retain the exact baseline-to-candidate production diff with provenance in the evidence set, then return for review. This requests review evidence, not a behavior change. Current prose proves the manual instruction walkthrough, not the exact change boundary or final qualification.

Read-only probe: `python3 -B` parsed every provenance row, required nonempty artifact bytes, compared SHA256, and listed the directory; exit 0. Decisive output: `baseline.md: nonempty, SHA256 matches`, `smoke.md: nonempty, SHA256 matches`, `intake.md: nonempty, SHA256 matches`; `retained evidence files: baseline.md, intake.md, provenance.jsonl, smoke.md`. No suites, git commands, external queries or executable fixtures run.

Handing off to Producer — supply the retained baseline diff and its provenance for the remaining required comparison.

### Producer · Round 2

Implemented the outstanding evidence request from rounds 1 and 2. TESTS-RESULTS/2026-12-17+GH-1950/diff.md contains the exact baseline-to-candidate production change with full blob IDs. Checked git apply --unidiff-zero --check --reverse, verified it is the sole skills change and added provenance. No implementation change since c123d0071. Review the included patch against the full file and confirm whole-issue coverage. Publication qualification follows approval as before.  [Unverified — no citation]

### Reviewer · Round 3

swept file: yes
VERDICT: PASS
Basis: Re-read the complete 334-line production skill, full plan, evidence set and retained production diff against 3670d35d6; checked the merge-policy, batch-range and caller seams. No remaining finding or other pre-existing defect found in the swept production skill. This covers the whole stated #1950 scope: standalone and batch verified squashes gain a proven baseline while unproved rebases remain UNKNOWN. The evidence proves the instruction-level fix through recorded manual red controls and walkthroughs; it does not establish a live end-to-end skill run or publication qualification.

- [Pass] Outstanding retained-diff request closed. `TESTS-RESULTS/2026-12-17+GH-1950/diff.md:6-66` supplies the production patch and both full blob IDs. A read-only Python probe checked every added span against the current file, reversed the hunks in memory and computed Git blob hashes without invoking git. Exit 0; decisive output: `retained patch: all added spans match current file; reverse reconstruction matches baseline blob e6201a92fe7595a94ac5661bf0f41db790356ab0`; `current production blob: c57cd07f22ed4f7a15112ec0e1b9a46f5954d8fc`. The retained patch is consistent with both named blobs; its association with the stated baseline commit is supplied by the Producer's provenance.
- [Pass] Shared intake and conservative proof remain intact at `skills/2-daily/review-merged-xyz/SKILL.md:90-91,115-159,167-174`: explicit false policy, exact independent branch transition, full-head clean replay, conflicting-pin refusal, and UNKNOWN fallback. `baseline.md:3`, `smoke.md:19-28` and `intake.md:3-5` retain the old-rule red control, six-case walkthrough, counterexamples and standalone correction. Under review-code-xyz Phase 2 §4 / GH-831 these are manual instruction checks; surrounding suite passes are not credited as classifier coverage. Round-2 remediation adds evidence only, with no new production behavior requiring a new red control.
- [Pass] Scope remains minimal and rollback Easy: the plan's “Scope and decision” limits implementation to the skill rule and restores conservative UNKNOWN on rollback. Its risk/complexity ratings are proportionate to a localized instruction change with false-GO risk. No process cleanup, timeout or concurrent runtime implementation changes are involved.

Probe command: `python3 -B` using pathlib/json/hashlib/re to require nonempty provenance artifacts, compare all four SHA256 values, parse diff.md's zero-context hunks, reverse them in memory and hash both blobs. Exit 0; all four artifacts printed `nonempty, SHA256 matches`. No suites, executable fixtures, git commands, external queries or delegation run. No configured later gate is assumed. Qualification remains outstanding.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-17T23:11:23Z
task: RELAY-gh1950-final
reviewer: codex
status: Approved
reviewed-head: 541c7e508c3d22eadd322480ab39efeaff016ca9
added-range: 16688+2841
added-sha256: 512c35ebe090b669dd153cd2ffd47285f14bd0f9fd22a57f044cc5f12240ec0f
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
