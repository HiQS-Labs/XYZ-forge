# RELAY · GH-1727 plan QA: Jog defer-not-park on GitHub quota failures
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-30.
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
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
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
6. **Manual relay: commit only the relay file** (`relay(gh1727-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review (PLAN, pre-implementation): **PROJECT/1-INBOX/GH-1727-JOG-RATE-LIMIT-DEFER.md** (committed; read it in your worktree, do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-11-30
- Operational envelope: local single-operator CLI harness (`utils/py/jog_run.py`). Grade against the stated requirements (GitHub issue #1727 text is quoted in the plan's Observed problem / Design), commensurate complexity, and this repo's own rules (`AGENTS.md`, notably *No new tests*, GH-831: a new `test/` file or `validate.sh` entry is a finding; verification is existing suites or manual checks under `TESTS-RESULTS/`). Challenge unneeded machinery; do not request speculative layers. Operator decisions already made and settled: a NEW exit-2 stop entry is approved; no new test file.
- Out of scope / settled: issue step 7 (stale hold snapshot) is deferred; no backoff loops.

### Definition of Done (what the reviewer grades)

FIRST, before reading anything beyond the plan document itself, write under a heading `Comprehension (plan only)` 2–5 sentences each for **What this proposes** and **How the existing system works, per this document**, plus **What it's not** where a consequential expectation could be mistaken (label inference vs. stated). Then read the source and grade the plan, labelling that part `Source-backed`.

Source to read: `utils/py/jog_run.py` (lines ~1150-1175, 1838-1917, 2609-2700, 3240-3260, 3320-3400, 3500-3535), `skills/2-daily/jog/SKILL.md` (checkpoint stop list ~342-390), `skills/1-hourly/kickstart/SKILL.md` Step 8, `test/gh280-jog-marathon-adapter.sh`.

Questions (cite file:line):
1. Are the plan's claims about the current code correct (seams, callers, `finish()` behavior with no ledger delta, non-checkpoint `continue` spin)? Is any caller of `hold_refusal` / `_gh_issue_json` missed?
2. For each acceptance item in the plan's table: what prevents an unchanged, unfixed candidate from being reported as delivered, and where is the observed rejection (red control)? Does passing regression coverage alone mask a gap?
3. REST normalisation: is the mapping complete for how callers use the dict (`state`, `labels`, `body`, `url`, MERGED vs closed-unmerged PR at jog_run.py:1905)? Does `gh api repos/{slug}/issues/N` really expose `pull_request.merged_at` so MERGED can be derived? Any fail-open path remaining?
4. `HoldDeferred` as a `str` subclass: does every consumer of `hold_refusal(...) or stale_evidence_refusal(...)` (three sites) behave correctly, including dry-run and `--simulate`? Is a type-tagged string the leanest option, and is it DRY with existing patterns?
5. Deferral stop: does `break` + post-loop `sys.exit(2)` after `checkpoint.finish()` close the journal correctly in checkpoint mode, and stop in supervised and plain modes without spinning? Does exit 2 from `jog run` collide with any existing exit-2 semantics the supervisor or Kickstart branch on?
6. Is `network` appropriately deferrable (versus fail-closed), and is a persistent network/TLS failure bounded (no infinite deferral loop for a supervisor)? Is retry-build's 'one attempt, exit 2' an adequate bound?
7. Is the plan surgical and DRY (extends `hold_refusal`/`_gh_issue_json`, no parallel subsystem), and are the manual-check receipts (stub `gh` kept under `TESTS-RESULTS/`, not `test/`) consistent with GH-831?

Flag anything wrong, missing, or over/under-engineered. Verdict: PASS, FAIL, or PARKED with Basis.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
