# RELAY · GH-1969 held targets final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-24.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1969-held-targets-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/end-session-xyz/SKILL.md` (committed on this branch; read it in place, do NOT edit it). Read the change with
  `git diff origin/development...HEAD -- skills/2-daily/end-session-xyz/SKILL.md`, then the whole file.
- Supporting doc: `PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md`, section "Held targets (2026-12-24)".
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-24
- Request: an operator hold on one issue or PR ("post updates, but hold all writes to owner/repo#42") must keep that target
  untouched in every step, while updates to other targets proceed.
- Definition of Done:
  1. No step of the skill, and no owning workflow it calls, is told to write to a held target: ticks, other body edits, new
     comments, edits to an existing comment, pushes to a held PR's branch. Look for any instruction that still contradicts this.
  2. Targets that are not held still get their ticks and comments. A named hold is not treated as a whole-session preview.
  3. The wording agrees with `skills/1-hourly/current-session/SKILL.md` "Write intent" rows 1, 3 and 4.
  4. The change only narrows what the skill may write. It grants nothing new.
  5. The doc section is accurate and does not overclaim: both walkthrough readers reached the intended outcome, so it
     claims removed ambiguity, not a reproduced wrong write.
  6. No new test suite is wanted (GH-831).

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

### Reviewer · Round 1 · codex

swept file: yes

VERDICT: PASS

Basis: Read all 223 lines of the seeded skill and checked the supporting Held targets section, current-session Write intent, and relevant owner instructions. No blocking or optional defects found, including pre-existing defects in the reviewed skill. This is textual QA of the seeded artifact, not a live GitHub or retirement execution claim.

- [Pass] The blanket override covers every step and owning workflow, explicitly excluding body edits, comment creation/PATCH and pushes to a held PR branch (`skills/2-daily/end-session-xyz/SKILL.md:68-74`). The immediate pre-write check covers mid-run holds. Keep this override.
- [Pass] Checklist writes require “No hold” (`skills/2-daily/end-session-xyz/SKILL.md:123-124`); proposed ticks on held targets stay in the report (`:153-156`), and the delegated start-task comment is left unchanged when held (`:202-207`). Owed work remains subject to the blanket rule (`:70-73`, `:111-112`). No contradictory write instruction survives these explicit deltas. Keep these routes.
- [Pass] Independent targets continue (`skills/2-daily/end-session-xyz/SKILL.md:68-69`), while unresolved holds become session-wide (`:74`). This agrees with `skills/1-hourly/current-session/SKILL.md:34-43`, `:48-64`: explicit omissions precede posting and ambiguous holds stop posting. The authority remains limited by `end-session-xyz/SKILL.md:39-49`; the hold grants no new permission. Keep the scope split.
- [Pass] The supporting section accurately describes the rule and explicitly says both readers reached the intended outcome, claiming removed ambiguity rather than a reproduced wrong write (`PROJECT/2-WORKING/GH-1969-END-SESSION-XYZ.md:381-400`). This review checks that wording and its internal agreement; it does not independently reproduce those reader runs.
- [Pass] Loader bounds remain satisfied (`skills/2-daily/end-session-xyz/SKILL.md:3-13`). Probe: `python3` with `Path("skills/2-daily/end-session-xyz/SKILL.md").read_text()`, extract text between `description: >-\n` and the next `\n---`, fold stripped lines with spaces, print character/word counts and assert `len(d)<=1024 and len(d.split())<=150`; exit 0, decisive output: `description: 779 characters, 122 words`. No new test suite is needed or requested.

Verification limits: No Git commands were run, as explicitly required by the driven-turn instruction; therefore the Setup's Git diff command was omitted. No validate.sh, test/*.sh, pytest, executable fixture, external-service write or retirement command was run. No later gate is assumed. Approval rests on the full seeded text and cited contracts, not a claim that runtime behavior or historical walkthrough receipts were reproduced.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-24T17:28:05Z
task: RELAY-gh1969-holds-qa
reviewer: codex
status: Approved
reviewed-head: 79e56f4c117b4f2ee7dc2c3cd8dbd7ab5f0131f5
added-range: 10736+2808
added-sha256: 23a441080cca92d9cac99ef3e856401a464bac25338527a34f041fbbb6be4831
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
