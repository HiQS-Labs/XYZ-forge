# RELAY · GH-1924 Plan QA — Delta/re-review new-behavior named-test check
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-14.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1924-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md` (a PLAN; no skill edits are written yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-14
- Definition of Done: The plan, if implemented as written, delivers GH-1924 cleanly and DRY across the exact necessary review/relay/Slow-Path/start-task seams without duplicating procedure, widening execution authority, contradicting driven-relay containment (`relay-automation/relay-turn-lib.sh:1123`), violating Forge GH-831 (*No new tests*), or leaking private consumer identifiers; acceptance checks and manual smoke walkthrough witness a genuine pre-fix vs post-fix difference.

### Step 1 — paraphrase first (before opening any other file)
Read ONLY `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md` first (do not open other repo files yet). Write at the top of your block:
- **What this proposes** (2–5 sentences)
- **How the existing system works, per this document** (2–5 sentences)
- **What it's not** (short bullet/sentence grounding exclusions in the plan; distinguish excluded work, deferred work, unresolved choices, and later authorization)
Label inference as inference, and state that these sections were written from the plan alone.

### Step 2 — source-backed review
After completing Step 1, read the source files cited in the plan and label the rest of your review as **source-backed**.

Requirements (GH-1924):
1. When a review checks a fix delta (a re-review, delta verification, or final-verification allowance after remediation), it must also ask: **"What new behavior did this fix introduce, and which named test covers it?"**
2. Behavior added while remediating must get a test named for it (not folded into an existing test named for something else); a "0 net-new tests" outcome reached by folding must be flagged, not treated as a virtue — wherever the target repository's test policy permits or requires named tests (respecting repos that forbid new tests such as XYZ Forge GH-831, and consumer repos that require by-name test approval).
3. Require mutation-to-red per NEW behavior introduced by the fix, consistent with `review-code-xyz`'s "a check that cannot fail is not a check" (and respecting non-executing relay boundaries).
4. Define the check ONCE (DRY) in the canonical location (`skills/2-daily/review-code-xyz/SKILL.md` Phase 2) and reference it from the other applicable entry points (`review-pr-xyz`, `relay`, Slow Path Stage 3 in `merge-cleanup`, `start-task` Step 6/8) rather than copying it.
5. Non-goals: no new scripts, gates, CI steps, suites, or registry entries; no changes to Slow Path stage counts; no widening of execution authority; no private consumer repo names, paths, PR/issue numbers, or code identifiers.

Source paths to check:
- `skills/2-daily/review-code-xyz/SKILL.md`
- `skills/2-daily/review-pr-xyz/SKILL.md`
- `skills/1-hourly/relay/SKILL.md`
- `skills/1-hourly/relay-xyz/SKILL.md`
- `skills/2-daily/merge-cleanup/SKILL.md`
- `skills/1-hourly/start-task/SKILL.md`
- `relay-automation/relay-turn-lib.sh`
- `test/gh778-review-code-skill.sh`
- `utils/ci-route.sh`

Operational envelope & QA questions:
- Grade against the stated requirements, commensurate complexity (`/ponytail`), and XYZ Forge's public-repo & GH-831 (*No new tests*) policies.
- Are all claims grounded in actual `file:line` paths? Is any requirement or delta-review seam missing?
- What prevents an unchanged, unfixed set of skills from passing the manual smoke/red-control check?
- Surface-triggered QA questions: (1) cross-skill link/anchor integrity and DRY (no duplicated procedure); (2) no contradiction with driven-relay worktree restrictions (`relay-automation/relay-turn-lib.sh:1123`); (3) protected Markdown safety on `skills/2-daily/merge-cleanup/SKILL.md` (stage count, hold rules, and driver parity unchanged); (4) PRS rating `75/78/50/88` grounded in evidence with neutral appeal `50`.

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
