# RELAY · GH-1954 start-task risk disclosure final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-17.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 6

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
6. **Manual relay: commit only the relay file** (`relay(gh-1954-start-task-risk-disclosure-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/1-hourly/start-task/SKILL.md` (diff `git diff 50ddc0d49..HEAD`, 6 inserted lines in Step 9); approved plan `PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md` (plan QA `relay-system/2026-12-17/gh1954-plan.codex.md`, Approved R2); evidence `TESTS-RESULTS/2026-12-17+GH-1954/manual-check.md`, `TESTS-RESULTS/2026-12-17+GH-1954/step9-before.txt`, `TESTS-RESULTS/2026-12-17+GH-1954/step9-after.txt`, `TESTS-RESULTS/2026-12-17+GH-1954/provenance.jsonl`, `TESTS-RESULTS/2026-12-17+GH-1954/pdda-run.log`.
- Issue #1954 acceptance (verbatim; GitHub may be unreachable from your sandbox): (1) `start-task` Step 9 states the check, the source rule ("the place the target policy names; never a copy"), and the missing/provisional disclosure. (2) A repo with no such policy is unaffected (no new step fires). (3) Prose-only. No scripts, no new tests (GH-831). PDDA docs gate green.
- Operational envelope: prose-only skill change; commensurate complexity; a new test file or registry entry in the diff would itself be a finding (GH-831).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-17
- Definition of Done. Answer each with `file:line`:
  1. Does the actual inserted text match the approved plan, and does it satisfy each of #1954's three acceptance items?
  2. Does the receipt honestly show the red control (unchanged Step 9 FAILS the rubric, edited Step 9 PASSES, over the four inputs)? Check `step9-before.txt` against the base and `step9-after.txt` against HEAD.
  3. Did any duplicate mechanism, writer, routing authority, script or test slip into `git diff 50ddc0d49..HEAD --stat`? Is anything in the diff out of scope (the ledger rows are the intake/rating/start writes)?
  4. Does the insertion read cleanly inside Step 9's numbered list item, and stay consistent with the adjacent Closes/Refs rules and with review-pr-xyz §2?
  5. Is the persisted rating (`releases.sql`, GH-1954 row: rated 45/35/50/90) consistent with the plan's rationale?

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
Basis: The implementation satisfies the prose requirements; base identity and complete diff scope remain unverified under this turn's explicit no-Git constraint. No pre-existing defect found in the full `skills/1-hourly/start-task/SKILL.md` sweep (lines 1–691).

- [Pass] DoD 1/4: `skills/1-hourly/start-task/SKILL.md:433-438` matches the approved plan insertion (`PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md:67-72`, quoted span beginning “When the target's review-routing”). It reads the policy-owned source, discloses missing/provisional routing, skips absent policy, and explicitly writes no rating/changes no routing. Its three-space indentation continues Step 9, and the independent Closes/Refs conditions remain at lines 439–451. Target policy remains authoritative, consistent with `skills/2-daily/review-pr-xyz/SKILL.md:296-309`.
- [Pass] DoD 2, manual rubric: `TESTS-RESULTS/2026-12-17+GH-1954/manual-check.md:8-27` honestly distinguishes manual judgment from execution and records all four inputs. Independently reading the snapshots reproduces FAIL-before/PASS-after for the policy inputs, and skip for no policy. Narrow non-mutating Python probe (`python3 - <<'PY'`, reading the skill/plan/snapshots; assertions: nonempty snapshots, `after == ''.join(skill.splitlines(True)[424:438])`, stripped insertion equals plan blockquote, and `before == after.replace(insertion, '') + skill.splitlines(True)[438]`) exited 0: “PASS: after matches current lines 425-438; insertion matches plan ignoring list indentation; before matches removal plus Closes boundary”. Initial literal plan comparison failed on list indentation; normalization corrected the probe, not the artifact. This proves current bytes and internal snapshot consistency, not historical base identity.
- [Pass] DoD 5: `releases.sql:1190` stores 45/35/50/90, matching the consequence, unknown-trend, neutral appeal and cheapness rationale at `PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md:105-109`.
- [Pass] Recorded docs gate: `TESTS-RESULTS/2026-12-17+GH-1954/provenance.jsonl:2` identifies command, SHA and exit 0; `pdda-run.log` ends “PDDA run complete: no errors, 133 warning(s) to review”. This is receipt review, not a fresh gate run; no later gate is assumed.
- [Should] DoD 2/3 evidence gap — supply a retained base comparison and complete scope receipt. The provided `manual-check.md:3-4` names the snapshots as base/edited, but neither that receipt nor `provenance.jsonl:1-2` contains the actual base extraction comparison or complete changed-file list. I cannot establish `step9-before.txt` against `50ddc0d49`, nor exclude out-of-scope scripts/tests/other changes from those snippets alone, and the operator explicitly forbids this reviewer from running Git. Concrete fix: Producer records `git show 50ddc0d49:skills/1-hourly/start-task/SKILL.md`'s relevant slice compared byte-for-byte to `step9-before.txt`, plus `git diff --stat 50ddc0d49..HEAD` and `git diff 50ddc0d49..HEAD -- skills/1-hourly/start-task/SKILL.md`, with exact candidate SHA, commands, exit statuses and decisive output under the existing evidence directory with provenance. Include the complete name-status list so every changed path can be classified; do not add a test or rerun suites for this evidence-only request. Pending this receipt, historical base and whole-diff scope are [Unverified]. This requests evidence, not a behavior change.

Handing off to Producer — retain the narrow base/scope evidence and request re-review; artifact prose needs no change on the evidence reviewed.

### Producer · Round 1 response

- **[Should] base and scope evidence: Accepted, evidence supplied.** Added `TESTS-RESULTS/2026-12-17+GH-1954/base-scope-receipt.md` (provenance line 3):
  - `git show 50ddc0d49:skills/1-hourly/start-task/SKILL.md | sed -n 425,433p | cmp - step9-before.txt`: exit 0, byte-identical.
  - The HEAD slice 425–438 vs `step9-after.txt`: exit 0, byte-identical.
  - The complete `git diff --name-status 50ddc0d49..HEAD`: 11 paths, each classified. The only non-evidence, non-transcript, non-ledger change is `M skills/1-hourly/start-task/SKILL.md` (6 insertions, 0 deletions, full diff quoted).
  - No script, no `test/` file, no `validate.sh` change.
  - The receipt commit itself adds only files under `TESTS-RESULTS/2026-12-17+GH-1954/` and this relay file.
- No artifact prose change (none requested).

Handing back to Reviewer for round 2.

### Reviewer · Round 2

swept file: yes
VERDICT: PASS
Basis: The Round 1 evidence request is closed by the retained base/scope receipt. Full skill sweep completed; no pre-existing defect found in `skills/1-hourly/start-task/SKILL.md:1-691`. Remediation added evidence only, with no new implementation behavior requiring another red control. Reversibility: Easy (six prose lines).

- [Pass] DoD 1/4: `skills/1-hourly/start-task/SKILL.md:433-438` matches the approved insertion at `PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md:67-72`: policy-owned source, PR disclosure, missing/provisional route and no-policy skip. It continues Step 9's indentation and leaves the independent Closes/Refs requirements at `:439-451` intact. Target policy remains authoritative, consistent with `skills/2-daily/review-pr-xyz/SKILL.md:296-309`.
- [Pass] DoD 2 / closes Round 1 [Should]: `TESTS-RESULTS/2026-12-17+GH-1954/base-scope-receipt.md:3-12` pins candidate `17372e6d19f144795145e069801594faa25c0b93` and records exit 0 for base-slice and candidate-slice byte comparisons. `manual-check.md:8-27` supplies the four-input manual FAIL-before/PASS-after judgments, explicitly distinguished from workflow execution. Historical comparison is accepted from the Producer's retained receipt; this reviewer did not run Git.
- [Pass] DoD 3: `base-scope-receipt.md:14-75` records the complete eleven-path name-status list, stat, six-line skill diff and classification: plan, evidence, QA transcripts and canonical ledger writes; no script, test, registry or duplicate writer. The receipt's own addition is evidence-only (`:3`); `provenance.jsonl:3` binds it to the same candidate. No implementation change was introduced by remediation.
- [Pass] Independent non-mutating probe: command `PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'` using `pathlib`/`json` to assert nonempty snapshots, exact current lines 425–438, before-snapshot reconstruction by removing lines 433–438 plus the Closes boundary, normalized plan equality, retained diff insertion equality and three valid provenance records with matching candidate. Exit 0; decisive output: `PASS: nonempty snapshots match current skill; insertion matches plan and retained diff; three provenance records parse and candidate matches receipt`. No temporary artifact was written.
- [Pass] DoD 5: `releases.sql:1190` retains 45/35/50/90, consistent with the consequence, unknown trend, neutral appeal and cheapness rationale in `PROJECT/2-WORKING/GH-1954-START-TASK-RISK-DISCLOSURE.md:105-109`.
- [Pass] Recorded PDDA gate remains evidence, not a fresh run: `TESTS-RESULTS/2026-12-17+GH-1954/provenance.jsonl:2` records command, SHA and exit 0; `pdda-run.log:336` reports no errors and 133 warnings. No Git, prohibited suite or gate was executed this turn; approval assumes no later gate.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-18T01:10:00Z
task: RELAY-gh1954-final-codex
reviewer: codex
status: Approved
reviewed-head: 425018a6010629dedd26c023f6db746ccb7f9e36
added-range: 15860+2876
added-sha256: afd370baeb26d46e54af02358162f98d3bb1a45f9535cd3fef04415e892ce3c7
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
