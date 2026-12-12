# RELAY · GH-1710 Run C recovery final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-29.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1710-run-c-recovery-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: GH-1710 code, handbook and verification at committed candidate `89eb86bcbc4358ef884ef7821cc4eb0e422ec30c` against `b82a45bd54f3df907867ef22415719cd098b1b0c`.
- Reviewer: kimi   ·   Producer: codex
- Started: 2026-11-29
- Definition of Done: All six GH-1710 gaps are satisfied with scoped evidence, compatibility and authority preserved.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Review packet

The exact reviewed candidate is `89eb86bcbc4358ef884ef7821cc4eb0e422ec30c` and its integration base is `b82a45bd54f3df907867ef22415719cd098b1b0c`.
Review with `git diff b82a45bd54f3df907867ef22415719cd098b1b0c...89eb86bcbc4358ef884ef7821cc4eb0e422ec30c`. Confirm the worktree's HEAD matches the candidate.
Read the approved plan `PROJECT/2-WORKING/GH-1710-RUN-C-RECOVERY.md`, the plan relay
`relay-system/2026-11-29/gh1710-plan.kimi.md`, and
`TESTS-RESULTS/2026-11-29+GH-1710/SUMMARY.md` plus `provenance.jsonl`.
Focused checks used `7f6ac33437a4561418782c484e2c43a9402f93be`; the subsequent
reconciliation/evidence commits preserve the five tested implementation and fixture files.
The classified full pre-push gate is intentionally pending exact-revision approval.

Grade the local CLI and its documented threat model, with commensurate complexity. Review only.
Leave the primary, other checkouts and candidate files untouched.

1. Map the diff and test receipts to all six gaps. Identify the observed rejection of
   the original behavior. Verify the handbook's operator authority, deadlines, hold and
   recovery instructions against KS-07, Transition 3 and the existing Jog policies.
2. Verify receiptless alignment, promotion and token allocation, including same-root
   attempt accounting and the nearby receipt-backed K4 path. Check lock-to-I/O
   handoff assumptions and legacy receipt / retry compatibility.
3. Verify the exact pre-advance environment scope and protected gate admission.
   Audit GH-441 and GH-280 controls for real seam coverage and no inverted invariant.
4. Confirm the plan's accepted scope, canonical PRS row, evidence hashes and PR
   base. #1702 and #1707 reached development separately. Open #1708's pinned head was
   checked with merge-tree and produced no conflict. The original scorecard is origin only.
5. Give a concrete, source-cited PASS or FAIL, with falsifiers for requested changes.
   Review the changed Kickstart SKILL.md explicitly. Approve only the exact candidate
   if it meets the documented gates that belong before full qualification.

## Log

### Reviewer — Round 1 (kimi)

swept file: yes — swept the full diff `b82a45bd...89eb86bc` (11 files, all in scope), the whole of
`utils/py/jog_run.py`, `utils/py/gate_env.py`, the `GATE_SCRUBBED_ENV` region of
`utils/py/marathon_drive.py`, the `cmd_jog_retry` region of `utils/py/releases_app.py`, the N0 region
of `test/gh280-jog-marathon-adapter.sh`, and the Kickstart SKILL.md sections this diff touches.
Worktree HEAD confirmed = candidate `89eb86bcbc4358ef884ef7821cc4eb0e422ec30c`
(`git rev-parse HEAD`); base `b82a45bd` = "chore: reconcile after PR #1707", consistent with
#1702/#1707 having landed separately. No pre-existing defects found in the touched code beyond the
two nits below (both are context exposed by this change, not pre-existing logic defects).

- [Pass] Gap 5 retry-build ordering and safety. `utils/py/jog_run.py:1147-1174`: target validated
  (`_execution_root`), then receipt-backed lane preservation (`1148-1155`: skip alignment only when a
  loadable receipt names the same clone via `target_repo.path` realpath AND the same non-integration
  `head_branch`), then hold/stale admission before the lease (`1156-1160`), promotion after lease
  before preflight (`1161-1166`), dispatch pinned to `exec_root` (`1171`). Plan ordering matched.
  `jog_set_status` clears the lease by default (`utils/py/releases_app.py:5113` `clear_lease=True`),
  so the promote-failure park releases it. `_jog_align_target` (`3048-3085`) refuses dirty/detached/
  worktree-bearing clones and preserves a diverged local development as
  `jog-preserved-development-<sha>` — crash-leftover preservation holds.
- [Pass] Gap 5 receiptless fresh token. `utils/py/jog_run.py:678-684` derives
  `MARATHON-{phase.upper()}-TURN` when no prior receipt names a token; this matches the driver's own
  default `relay_task = args.relay_task or f"MARATHON-{args.phase_id.upper()}-TURN"`
  (`utils/py/marathon_drive.py:1549`), so the retry token family is the one the original dispatch
  used. GH-491 suffix semantics (`-{len(state['executions'])}`) are unchanged for the receipt-backed
  case. Producer measured `MARATHON-GH-901-FIXTURE-LANE-TURN-2`, attempt 2/2, original done token
  intact (SUMMARY.md "Interrupted and receipt-backed Jog recovery"; provenance.jsonl lines 5-6 red→green).
- [Pass] Gap 6 gate-env seam. `utils/py/gate_env.py:103-107` adds `XYZ_HARNESS: (SCRUB, "MEASURED…")`
  and the driver literal carries it (`utils/py/marathon_drive.py:2384`); `test/gh441-gate-env-contract.sh:94-103`
  (C3d) asserts literal == registry, so both sides were verifiably updated together; producer ran
  gh441 green (18 passed, provenance line 8). Neighbour suites are containment/membership checks, not
  equality: gh307 checks only that its three tags are scrubbed (`test/gh307-gate-env-scrub.sh:28,77-88`),
  gh217/gh346 check membership of their own vars — none break from the addition. `XYZ_ATTEMPT_CONTEXT`
  is NOT in the registry, so the standard-gate admission context is preserved as Gap 6 requires.
- [Pass] Gap 6 N0 fixture boundary. `test/gh280-jog-marathon-adapter.sh:1508-1510` runs the standalone
  attestation stub under `env -u XYZ_ATTEMPT_CONTEXT`, scoped to exactly the synthetic N0 call with a
  comment marking it "outside any Marathon attempt"; the nested M0 reservation path is untouched.
  Red control recorded on base: `XYZ_ATTEMPT_CONTEXT='{"kind":"lane"}' bash test/gh280-jog-marathon-adapter.sh`
  exit 1, M0 pass / N0 no attestation (SUMMARY.md, provenance line 3).
- [Pass] Gaps 1-4 handbook. Run clone added to the hooks line (`(run, publication, checkpoint)`),
  consistent with Step 3.3 where the run clone pushes `development`. Step 3.4 fast-forward procedure
  matches `_jog_align_target` semantics and documents live-wake alignment (called at
  `utils/py/jog_run.py:3339`). The 600s rule at Step 7 agrees with KS-07 (`SKILL.md:128-137`) and
  Transition 3 (`SKILL.md:446`). Step 8.4's retry-build description matches the code: branch
  preservation, alignment fallback, hold/stale, promotion, fresh token in the same lane, no
  `--supervise-until` on standalone retry-build. `jog retry` retained-position (#1702) verified in the
  candidate: pending/running rows keep `row["position"]`, terminal rows clamp into the active queue
  (`utils/py/releases_app.py:4963-4976`).
- [Pass] Evidence integrity. `provenance.jsonl` sha256 `abe594af…e461` matches the committed
  SUMMARY.md byte-for-byte (`shasum -a 256`, exit 0, verified locally). Red controls recorded on base
  `b6974799` (C1 exit 4, N0 missing attestation, retry-build preflight refusal exit 6), green on
  focused candidate `7f6ac334`. Post-focus commits preserve the five tested files:
  `git diff --stat 7f6ac334..89eb86bc -- utils/py/jog_run.py utils/py/gate_env.py
  utils/py/marathon_drive.py test/gh280-jog-marathon-adapter.sh skills/1-hourly/kickstart/SKILL.md`
  → empty output, exit 0. `releases.sql` diff adds only the canonical GH-1710 PRS row
  (`rmi-01M8M9221Z0VQ7ZNAPCMV9WSXK`, rated 85/84/50/70 — matches the plan) plus its op receipts.
- [Nit] Handbook JR line pins drifted under this diff's own line shifts. Observed input: Kickstart
  Step 3.3 cites "checkpoint refuses pre-existing ledger changes … and unpublished commits
  (JR:2604, 2609)", but in the candidate those strings live at `utils/py/jog_run.py:2630` and `:2635`
  (+26); Step 8.4's `JR:3142-3150` → actual ≈ `3167-3176` ("supervision deadline already expired" at
  3174) and `JR:3254-3275` → ≈ `3279-3301`. Affected scope: absolute `JR:` pins in sections this PR
  edits. Falsifier: if pins are intended base-relative, point them at the base revision explicitly.
  Fix (optional): re-anchor pins in edited sections against the candidate, or use string-relative
  cites. Not blocking — the cited content verifies everywhere, only the line numbers slid.
- [Nit] Frozen Bash twin does not scrub `XYZ_HARNESS`: `relay-automation/marathon-drive.sh:529`
  unsets only `XYZ_HARNESS_CONTEXT XYZ_SESSION_ID MARATHON_LANE_NS`, so under the `XYZ_PYTHON=0`
  legacy fallback the C1 leak path remains. This is the deliberate GH-308 freeze shape (behavior
  fixes land in the Python default; twin untouched and the twin guard passes) — recorded for
  completeness, no change requested.

VERDICT: PASS

Basis: all six GH-1710 gaps are met with scoped, red/green-controlled evidence on the exact
candidate `89eb86bcbc4358ef884ef7821cc4eb0e422ec30c`; the two nits are optional documentation/
fallback notes. The classified full pre-push gate remains intentionally pending on this exact
revision (review packet) — approval covers the gates documented as belonging before full
qualification; that gate run is the outstanding qualification step, not a defect. STATUS: Approved.


### Attestation · relay-drive — 2026-11-29T19:33:12Z
task: RELAY-GH1710-FINAL-RESUME
reviewer: kimi
status: Approved
reviewed-head: 89eb86bcbc4358ef884ef7821cc4eb0e422ec30c
added-range: 10112+6766
added-sha256: 92a4d41aedbaae6bf20aa902b9cefb994a8a8b093278d26ad8d7209d94a267e0
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
