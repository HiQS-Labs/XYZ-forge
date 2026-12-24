# RELAY · GH-1992 post-approval fixes — PR review
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-22.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 2

## Review instructions

`gh1992-final-qa.md` ended Approved; PR #1993 review then changed the skill, so this reviews only that delta: `git diff 623e1f7f3 HEAD -- skills` (3 edits in `skills/2-daily/start-day/SKILL.md`):
(1) one operator-local ledger date and the same issue URL across step 2; (2) `merge-prepare` run with `--plan-issue <number>` of the inspected issue (see `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` `publish` path); (3) resolve a skill by name where a relative link fails.
Check each is true of the owners and causes no regression. Evidence: `TESTS-RESULTS/2026-12-22+GH-1992/pr-review.log`. Prompt-only, no new tests (GH-831). Edit only this thread.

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
6. **Manual relay: commit only the relay file** (`relay(gh-1992-post-approval-fixes-pr-review): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: _<fill in the repo-relative path(s) the turn reviews>_
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-22
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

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
Basis: The inspected issue is pinned, but the flag also authorizes closing other plans. No additional pre-existing defects found in the full start-day skill.

- [Pass] Keep the date and URL handoff in `skills/2-daily/start-day/SKILL.md:38-43,51`. It matches `skills/2-daily/daily-planner/SKILL.md:153,167` and `skills/2-daily/yesterday-today/SKILL.md:13,27-36,109-113`.
- [Pass] Keep the fallback at `skills/2-daily/start-day/SKILL.md:15-18`. The linked names match their owner frontmatter, including `skills/1-hourly/sharpen/SKILL.md:2` and `skills/2-daily/merge-prepare/SKILL.md:2`.
- [Blocker] Preserve operator choice when refreshing a single inspected plan.
  Observed input: `skills/2-daily/start-day/SKILL.md:59-63` supplies choice 11 after inspecting only #11. With #11 and #12 at publication, `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3824-3835,3904-3909` bypasses exit 6 and closes #12 even after an unchanged #11. This contradicts `skills/2-daily/merge-prepare/SKILL.md:7-9,65-68`. Isolated selection and closure branches with a successful target update assumed and writes stubbed (exit 0, no GitHub calls):

  ```sh
  sed -n '3824,3835p;3904,3909p' skills/2-daily/merge-cleanup/scripts/merge_cleanup.py | sed 's/^        //' | python3 -c 'import sys
  found={i:dict(number=i,title="Merge plan") for i in (11,12)}
  cands=list(found.values())
  primary_repo=None
  _plan_write=lambda args,*a:print(args)
  exec("def probe(choice):\n"+"".join("    "+line for line in sys.stdin).replace("    for o in others:", "    n=target[\"number\"]\n    for o in others:"))
  for choice in (None,11): print(choice,probe(choice))'
  ```

  Output: `None 6`, `['issue', 'close', '12', '--comment', 'Superseded by #11 (one open merge plan per repository).']`, `11 0`.
  Affected scope: Another candidate appears between inspection and publication while the inspected plan remains eligible.
  Falsifier: With choice 11 and both candidates, refuse before writes with no close request. With only #11, refresh it. With only #12, refuse.
  Fix: For a prompt-only change, offer the pinned refresh and require explicit acceptance of its duplicate-closure effect before running it. Otherwise defer automatic refresh until the publisher supports a single-candidate guard. Keep the missing-target stop.

Handing off to Producer (claude-a) for the step 6 correction and evidence.

### Producer · Round 1 dispositions

- [Blocker]: Implemented, your first option. The refresh is now offered, not implied by `/start-day`; the closure effect is stated and needs a yes; the missing-target stop stays. A code guard is filed as #1994. Evidence: the walk appended to `pr-review.log`.

### Reviewer (codex)

swept file: yes
VERDICT: PASS
Basis: The Producer implemented the consent option from round 1. The operator now decides whether to accept duplicate closure before the pinned refresh. No other pre-existing defects or regressions found in the full start-day skill.

- [Pass] Close the blocker. Keep `skills/2-daily/start-day/SKILL.md:27-28,59-64`. With #11 inspected, no yes means no refresh. A yes accepts closure of #12 if discovered by the publisher. Missing #11 still stops without retry. This matches `skills/2-daily/merge-prepare/SKILL.md:65-68` and `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3824-3835,3904-3909`. The publisher still closes duplicates. The fix governs consent.
- [Pass] Keep the manual controls in `TESTS-RESULTS/2026-12-22+GH-1992/pr-review.log:20-23`. Independent text probe (exit 0, each phrase returned `1 0` for original and deletion, respectively):

  ```sh
  python3 - <<'PY'
  from pathlib import Path
  s=Path('skills/2-daily/start-day/SKILL.md').read_text()
  for x in ('A merge plan refresh is offered, not implied','also closes, as superseded','run only on a yes','stop; do not rerun without it'):
   print(x, s.count(x), s.replace(x,'').count(x))
  PY
  ```

- [Pass] Retain the name fallback and date/URL handoff at `skills/2-daily/start-day/SKILL.md:15-18,38-43,51`. The linked owner names still match. The planner accepts the timezone and selects the canonical issue (`skills/2-daily/daily-planner/SKILL.md:153,167`), and the editor accepts its URL and checks the live body (`skills/2-daily/yesterday-today/SKILL.md:13,27-36,109-113`).

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-22T17:35:51Z
task: RELAY-gh1992-post-approval-qa
reviewer: codex
status: Approved
reviewed-head: f2ffe1a70cfb38574398c54028cc7929ea2f7f02
added-range: 12985+1659
added-sha256: 3029cba1e13b0f0559e6857a15b34bd585c0210e175ce0009325c0875e15083b
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
