# RELAY · GH-1966 final QA: race-probe shebangs + pre-push shellcheck
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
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
6. **Manual relay: commit only the relay file** (`relay(gh1966-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `githooks/pre-push` and every other file listed under "Changed files" below: the committed
  diff from base 94e0e8b38a76ddc3301668afb77f58a0a3b61aa6 to 3ca27f43d19fc6068efab8ea382c462c9d73e0b8 on `fix/XYZ-forge-gh1966-race-probe-shebangs-2026-12-19` (read the files at HEAD; `git diff` is not available to you,
  so read each changed file). Plan: `PROJECT/2-WORKING/GH-1966-PREPUSH-SHELLCHECK.md`. Plan QA: Part A
  `relay-system/2026-12-19/gh1966-plan-qa.md` (Approved r1), Part B `relay-system/2026-12-19/gh1966-plan-qa-2.md`
  (Approved r1, one Nit on `validate.sh:301`, implemented).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Definition of Done: issue #1966's ASK and the operator's Part B request are delivered as planned, with evidence that
  would reject an unchanged tree, no new tests (GH-831), and nothing outside scope.

### Operational envelope
Local developer push hook and archived evidence scripts in one repo. Commensurate machinery only. A new `test/` suite,
`validate.sh` TESTS entry, or new assertion is a finding; asking for one is out of scope. The operator's 2026-12-19
approval ("I approve re-enabling the pre-push shellcheck of changed `.sh` files, per
`PARKED/2026-11-13-pre-push-shellcheck.md`") is the GH-831 decision for the hook step.

### Changed files (read each)
- `TESTS-RESULTS/2026-12-12+GH-1910/race-probe.sh`, `race-probe-2.sh`: shebang added (Part A).
- `githooks/pre-push`: header paragraph; `check_pushed_scripts`; dispatch `if ! check_pushed_scripts ... elif docs`.
- `test/gh544-pre-push-gate.sh`: twelve `utils/hq/hq.sh` fixture lines now write a shebang.
- `test/gh365-shellcheck-parallel.sh` (header + S1), `ci-local.sh:191-193`, `validate.sh:301`: census wording, three sites.
- `PARKED/2026-11-13-pre-push-shellcheck.md`: "Reversed 2026-12-19" section, `Promoted: #1966`, original kept.
- `PROJECT/2-WORKING/GH-1966-PREPUSH-SHELLCHECK.md`, `releases.db`/`releases.sql` (CLI pickup `rated 40/25/50/75`,
  accepted start; never hand-edited).
- Evidence: `TESTS-RESULTS/2026-12-19+GH-1966/` (README, provenance.jsonl, logs, `hook-probe.sh`).
- Relay threads under `relay-system/2026-12-19/`.

### Acceptance map
| Requirement | Evidence |
|---|---|
| #1966: both probes start with `#!/usr/bin/env bash`, nothing else changes | README Part A; blobs `c9571054c`/`2bcd9aa85` (= PR #1960) |
| #1966: the exact ci-local scan passes | `shellcheck-before.log` exit 1 (2× SC2148) → `shellcheck-after.log` exit 0, 708 files; `ci-local-fast.log` exit 0, 7/7 steps (at `7c04c6454`) |
| B: shebang-less `.sh` push refused | `hook-probe-output.txt` case A (exit 1, remote unchanged) |
| B: adding the shebang lets it through | case B |
| B: no `.sh` change unaffected | case C |
| B: missing binary warns, continues | case D |
| B: red control | case E (old hook accepts case A's commit); gh544 old fixtures 101/20 |
| B: existing hook suites green | gh544 121/0, gh365 10/0, gh35 72/0 |
| PARKED resolved per convention | the note |

Still to run after approval (not evidence yet): `ci-local.sh --fast` on the approved head, and the push from a
disposable clone whose hook runs the full `validate.sh` (the hook change routes to the full gate).

### Questions (answer each, cite file:line)
1. Does `check_pushed_scripts` do what the approved plan says (range reuse, fallback, `--no-renames --diff-filter=AM`,
   pushed bytes via `git show`, refusal on a failed diff, unreadable-SHA note, missing-binary warning, no
   `TESTS-RESULTS/` exclusion, no `shell=bash`)? Any bash 3.2 (macOS `/bin/bash`) or `set -u` empty-array hazard?
2. Can any route or exit (docs, tier 2, receipt reuse, full, delete-only, `XYZ_SKIP_PREPUSH`) bypass it unexpectedly,
   or can it refuse a push it should not (paths with spaces, a pushed tag, multiple refs)?
3. Are the suite edits truthfulness edits only? Is any doc or suite still saying pre-push does not run shellcheck?
4. Does the evidence substantiate each acceptance row, and would an unchanged tree or hook fail it?
5. Does the PR fully deliver #1966 (its ASK, plus the commit-time question it raised, now answered by the operator's
   decision), so that `Closes #1966` is justified? State yes or no explicitly.
6. Is the persisted rating 40/25/50/75 consistent with the evidence? Anything over- or under-built?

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
