# RELAY · GH-1984 Plan QA — handsfree backup timer on explicit request
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-21.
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
6. **Manual relay: commit only the relay file** (`relay(gh1984-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1984-HANDSFREE-TIMER-BACKUP.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1984-HANDSFREE-TIMER-BACKUP.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-21
- Definition of Done: **Paraphrase-first (GH-1414):** read ONLY `.relay-artifacts/GH-1984-HANDSFREE-TIMER-BACKUP.md` first, without opening other files, and record 2-5 sentences each under `What this proposes` and `How the existing system works, per this document`, plus a short `What it's not` where a consequential expectation could be mistaken (name the input boundary; label inference). THEN do the source-backed technical assessment against `skills/1-hourly/handsfree/SKILL.md` (lines 54-57 and the default wake prompt around 111-120), `skills/2-daily/advance/SKILL.md` (about 228-231, 292-294), `skills/1-hourly/8-minutes/SKILL.md` (line 16), `skills/2-daily/flywheel/SKILL.md` (about 163-165), `skills/1-hourly/anti-stall/SKILL.md` (about 88-90), `AGENTS.md` and GitHub issue #1984.
  **Operational envelope:** a documentation-only wording change to one agent-instruction file in a public repo. Grade against the stated requirements, commensurate complexity (a few sentences, no new section, mechanism, flag, test or tool; XYZ-forge forbids new tests, GH-831) and the repo's own threat model. Do not ask for machinery.
  **Requirements to check the plan against:** (1) default unchanged: prefer the native completion event, no timer for an event-covered wait; (2) an explicit operator timer request (including invoking a timer skill such as `/8-minutes`) arms a backup ALONGSIDE the event, and each wake first checks live state and whether the event path already handled the work, doing nothing if so; (3) stricter host/platform rules still win and, if one blocks the timer, the agent says so and names the rule; (4) one job per note, no second writer, finite cap, deadline, creation/readback/cancel checks and cancel-on-done all stay; (5) a timer grants no new authority to write, merge or deploy; (6) advance and 8-minutes are NOT edited, conflicts are only reported as follow-ups.
  **Questions:** Q1 Does the proposed step-3 text satisfy requirements 1-5 without ambiguity, and could it be misread as permitting a timer where a stricter rule forbids it? Q2 Is the one-clause addition to the default wake prompt needed and sufficient, or is it surplus (the plan says it survives context compaction)? Q3 Is there any other line in `skills/1-hourly/handsfree/SKILL.md` that still contradicts the new rule, or any reference that needs a matching edit? Cite file:line. Q4 Is the follow-up conflict list for advance, 8-minutes, flywheel and anti-stall accurate (quote the conflicting lines)? Q5 For delivery readiness: what prevents an unchanged handsfree file from being reported as delivered, and where is the observed rejection (the old sentence "Explicit timer requests do not create a heartbeat exemption")? Q6 Is the plan surgical and DRY, with no second mechanism? Write findings with `file:line`. Write only this relay file. End with `swept file: yes|no`, `VERDICT: PASS|FAIL|PARKED`, a non-empty `Basis:` line and an explicit handoff.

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

What this proposes

The plan changes handsfree so an explicit operator timer request, including a timer-skill invocation, arms a backup alongside the preferred native event. Each wake checks live state and prior event handling; stricter rules and existing authority limits remain binding. The actual skill edit follows plan QA.

How the existing system works, per this document

Handsfree owns bounded scheduling and currently refuses a timer on an event-covered wait. Its existing lifecycle supplies one job, no second writer, finite caps, deadlines, creation/readback checks and cancellation. Consumer skills impose additional event-first restrictions that this change reports as follow-ups rather than editing.

What it's not

The input boundary is an explicit timer request; inference: a general desire for progress updates alone does not activate this exception. This is neither a new scheduler nor implementation delivery approval. Reader-context caveat: the relay instructions and startup policy were already read before the artifact; the paraphrase above was recorded in commentary before opening the technical comparison sources, but this was not a context-free reader experiment.

- [Pass] Q1 — The replacement preserves the event-first default and states the narrow explicit-request exception, check-before-action, stricter host/platform/owner precedence with named refusal, and no new write/merge/deploy authority (`.relay-artifacts/GH-1984-HANDSFREE-TIMER-BACKUP.md:77-82`). “Stricter ... rules take precedence” makes this no permission to bypass a host restriction. It matches GitHub issue #1984, fetched through the GitHub connector this turn (Outcome and Acceptance). Keep this wording and its limited scope.
- [Pass] Q2 — Retain the prompt clause (`.relay-artifacts/GH-1984-HANDSFREE-TIMER-BACKUP.md:83-85`). The prompt is the actual saved wake instruction (`skills/1-hourly/handsfree/SKILL.md:107-120`), so putting the event-handled check there usefully carries the instruction into a resumed turn. “Only the completion steps below apply” preserves terminal-note/cancel/readback behavior rather than allowing duplicate task work. This is a textual sufficiency assessment, not an empirical claim about compaction behavior.
- [Pass] Q3/Q6 — Swept the entire 106-line artifact and all 168 lines of handsfree. No additional contradictory in-file instruction or pre-existing defect requiring a change was found. The “no-duplicate” check at handsfree:48-49 is resolved by the explicit exception in step 3; handsfree:163-164 prohibits a second work loop or another job for the same note, not a native event plus one timer. Caps/deadlines and busy-wake coalescing remain at handsfree:25-49 and :124-164; creation/readback/cancellation remain at :50-53, :58-105 and :142-159. Plan lines 74 and 86-87 extend the existing owner and preserve those controls. No extra mechanism, test or consumer edit is needed.
- [Pass] Q4 — Follow-up conflicts are accurate, with a scope qualification: 8-minutes:16 is specifically **factory observation**, not its ordinary Launch section. Exact conflicting spans are advance:228-231, “A timer is fallback continuation only when no suitable native event continuation covers the wait” and “even if periodic updates were requested”; its example at :292-293 says “explain why no duplicate check-in timer was armed.” 8-minutes:16 says “Only when no job or event covers the wait may the normal launch contract below apply”. Flywheel:163-165 says “only when no suitable event continuation exists” and “Do not arm duplicate watchers/timers for one wait”. Anti-stall:90-91 says “only the timer fallback Flywheel allows when no event continuation exists”. Keep these as reported follow-ups; their stricter owner rules remain effective as the plan states at :66-67 and :106.
- [Pass] Q5 — Plan QA does not certify delivery: artifact:35 explicitly places the edit and final QA after this review. Its :89-91 requires removal-check, scoped diff and final-commit verification. Observed red control against the unchanged skill this turn: command `python3 - <<'PY'
from pathlib import Path
s=' '.join(Path('skills/1-hourly/handsfree/SKILL.md').read_text().split())
old='Explicit timer requests do not create a heartbeat exemption from those rules.'
print('old prohibition present:', old in s)
print('explicit backup rule present:', 'arm it as a backup alongside the event' in s)
raise SystemExit(1 if old in s or 'arm it as a backup alongside the event' not in s else 0)
PY` → exit **1**, decisive output `old prohibition present: True` / `explicit backup rule present: False`. This rejects the seeded unchanged file, whose old prohibition is at handsfree:56-57. Delivery must still demonstrate the replacement and final scoped diff; no later gate was assumed or run here. Preserve this distinction in final QA.

swept file: yes
VERDICT: PASS
Basis: The surgical two-location wording plan satisfies the six requirements and preserves the existing lifecycle; source-backed consumer conflicts are explicitly deferred. This approves the plan only. Implementation, final-commit gates and delivery evidence remain outstanding, as its status table says.
Handoff: relay closed (Approved), no further turn needed. Producer owns implementation and subsequent final QA outside this closed plan-review relay.


### Attestation · relay-drive — 2026-12-21T22:56:01Z
task: RELAY-gh1984-plan-qa
reviewer: codex
status: Approved
reviewed-head: 52ff1ff65d6b91ebcd84bac447e4a9c93bfa73c2
added-range: 12614+5400
added-sha256: 3c672d6f6bfe7cf8d11d46f2a566e583c04d29e81569d1ecc59db7dea0fadd50
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
