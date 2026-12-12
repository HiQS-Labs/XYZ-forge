# RELAY · GH-1710 Run C recovery plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-29.
-->

NEXT: —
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
6. **Manual relay: commit only the relay file** (`relay(gh-1710-run-c-recovery-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1710-RUN-C-RECOVERY.md** — the read-only path that
  `relay-drive.sh --artifact-file /Users/noelsaw/Documents/GH Repos/XYZ-forge-gh1710-run-c-recovery-2026-11-29/PROJECT/2-WORKING/GH-1710-RUN-C-RECOVERY.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: kimi   ·   Producer: codex
- Started: 2026-11-29
- Definition of Done: All six gaps have bounded implementation steps and controls. Retain operator authority and existing accounting. Review the exact committed plan.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Review packet

Review the committed plan at 9263d4203402336a5985ac4c23a9ab0a0f944357. You have no author conversation history. First read only the seeded plan and record 2–5 sentences under **What this proposes** and **How the existing system works, per this document**, plus **What it's not** where needed. State the input boundary. Then label the technical review **Source-backed assessment**.

Read Kickstart §1 KS-07 and §6, build_queue.py classification, jog_run.py recovery, releases_app.py dispatch, marathon_drive.py pre-advance gate, gate_env.py, validate.sh admission, and test/gh280-jog-marathon-adapter.sh N0 with test/lib/attest-stub.sh. Review a local CLI workflow under the repo's stated threat model. Keep code, verification and machinery commensurate. Every skill edit must retain existing operator authority boundaries.

1. Do all six gaps have an acceptance check, and which observable would reject the unchanged base for each? Distinguish planned rejection from witnessed evidence.
2. Does ownership/refusal remain safe across primary and execution locks, alignment, promotion and external preflight? Does retry naming remain stable across resumptions and preserve the lane cap?
3. Does the planned gate scrub preserve outer reservation admission and real nested attestation? Is N0 exercising the real fixture seam, and do the proposed controls distinguish it from a valid nested lane?
4. Are the plan, rating, dependency disposition and rollback grounded? Is there a smaller sufficient fix that does not widen operator authority?

Cite file and line for findings, preserve the protocol's evidence rules, and update STATUS only in this relay file. Do not implement fixes.

## Log

### Reviewer · Round 1 (kimi)

**What this proposes.** One PR against GH-1710 fixing six Run C recovery gaps: four Kickstart
handbook defects (§6 Step 1 hook enumeration omits the run clone that pushes in Step 3.3; queue
admission of an operator-confirmed but unclassified bug; no fast-forward/refusal step for the
Step-1 clones before the Step-4 wake; §6 Step 7 not operationalizing KS-07's 600s-kill path) and
two code defects (explicit `jog retry-build` skipping alignment/promotion and reusing a spent
default token when no prior receipt exists; gate-environment leaks — `XYZ_HARNESS` unclassified,
and an inherited lane `XYZ_ATTEMPT_CONTEXT` reaching the gh280 N0 synthetic attestation fixture).
Fixes are scoped to existing boundaries: doc edits, reuse of `_jog_align_target` /
`promote_contract_to_working`, receiptless token derivation in `run_marathon_phase`, and the
gate_env registry/literal pair.

**How the existing system works, per this document.** The artifact's boundary claims check out
against the pinned tree: retry-build takes the primary supervisor lock, refuses a live lease,
parks on hold/stale evidence, and dispatches via `run_marathon_phase` without align/promote
(`utils/py/jog_run.py:1107-1158`), while the supervised wake does align → validate → hold →
lease → promote → dispatch (`jog_run.py:3312-3381`). Retry-build derives
`--relay-task {prior_token}-{len(executions)}` only when a prior receipt names a token
(`jog_run.py:674-681`); otherwise marathon-drive falls back to its default token
(`utils/py/marathon_drive.py:1549`). `XYZ_ATTEMPT_CONTEXT` is PASS at gate admission
(`utils/py/gate_env.py:61-65`; `validate.sh:1085-1089` unsets it only after `gate_receipt.py
admit`), and `test/lib/attest-stub.sh:73-87` honors an ambient lane-kind context. Supervised
recovery replays an approved receipt via `_jog_resume_locked` and parks on any identity mismatch
(`jog_run.py:3058-3110`) — it does not auto-fire.

**What it's not.** Not a retry-ordering change (#1702), not checkpoint reservation (#1673), not
lock-reclaim/remote-rewrite hardening (#1696/#1697), not new machinery — the artifact explicitly
forgoes new suites, registries, schemas, watchers, or admission controls.

**Input boundary.** Explicit operator `jog retry-build <GH>` on an existing queue row, the
documented Kickstart §6 recipe, and the gate environment as exported by jog/marathon-drive.
No new operator authority is granted anywhere.

**Source-backed assessment.**

Answers to the four review questions:

1. *Acceptance checks and rejecting observables.* All six gaps have an acceptance check. G1:
   recipe walk — `skills/1-hourly/kickstart/SKILL.md:563-565` (Hooks: "publication, checkpoint")
   vs `:596-598` (run clone pushes development in 3.3); planned rejection, doc-level. G2: queue
   output — `build_queue.py:331-332` (`"bug" in labels` → E bucket) vs `:336` (unclassified →
   Needs-operator); planned rejection with a negative control. G3: recipe walk — no ff step in
   §6 Steps 1-4; planned rejection (see F3: the wake already self-aligns the exec clone). G4:
   recipe walk — KS-07 at `SKILL.md:128-140` states the 600s rule; §6 Step 7 (`:671-683`) only
   cites it; planned rejection. G5: explicit retry-build run — base skips align/promote
   (`jog_run.py:1128-1158`) and a receiptless retry passes no `--relay-task` (`:674-681` →
   default token, `marathon_drive.py:1549`); planned rejection, code-cited, witnessed only at
   issue level (#1692). G6: gh280 N0 under ambient lane context (`attest-stub.sh:73-87`;
   `test/gh280-jog-marathon-adapter.sh:1508` does not clear it); the plan commits to witnessing
   base failure ("Show inherited-environment failure on the base and success after the fix") —
   but only for the attempt-context half (see F2 for the XYZ_HARNESS half).
2. *Ownership/refusal safety, retry naming, lane cap.* Sound as planned. Retry-build holds the
   primary `JogSupervisorLock` (`jog_run.py:1119-1125`); `_jog_align_target` takes the TARGET's
   lock (`:3022-3055`) — distinct locks, no self-deadlock. Refusal order mirrors the ordinary
   wake (holds/stale before lease at `:1144-1149` matching `:3335-3344`; promotion after lease,
   before preflight, matching `:3347-3368`). Token derivation uses the persisted execution
   sequence with the record appended before dispatch (`:638`, `:681`), so a crashed retry derives
   a fresh monotone suffix rather than repeating one; the lane attempt key is the phase id
   (`marathon_drive.py:1554`), so the cap is untouched and Tick history is append-only.
3. *Gate scrub / N0 seam / distinguishing control.* The standard gate keeps admission context
   (PASS, `gate_env.py:61-65`; admit-then-unset at `validate.sh:1085-1089`), and N0 exercises the
   real stub (`gh280:1508` → `test/lib/attest-stub.sh`). The predicate distinguishing the
   synthetic fixture from a valid nested lane is whether `attempt_admission(target_root)`
   succeeds in the attestation's own root (`attest-stub.sh:76-77` vs the real nested guard at
   `marathon_drive.py:1291-1299`). The plan's preserve-clauses are consistent with this; scope
   completeness is F1 below.
4. *Grounding, rollback, smaller fix.* Grounded: PRS row `rmi-01M8M9221Z0VQ7ZNAPCMV9WSXK` cited;
   prior-art disposition enumerates #1673/#1702/#1707/#1708/#1696/#1697/#1233/#1669/#1672/#1628/#1417
   with distinct scopes; rollback by commit preserves ledger entries, Tick events and attempt
   counts, consistent with append-only Tick and the archive-don't-delete attempt path
   (`marathon_drive.py:1324-1338`). No smaller sufficient fix is obvious: gaps 1-4 are doc-only,
   gap 5 reuses existing helpers, gap 6 is two scoped environment changes; no operator authority
   widened.

swept file: yes — read the full 105-line artifact and traced every cited boundary in the pinned
tree (Kickstart SKILL.md §1/§6, build_queue.py classify, jog_run.py recovery/dispatch/align,
releases_app.py dispatch at 4938-4966/5253-5254, marathon_drive.py gate/lane/token paths,
gate_env.py, validate.sh admission, gh280 N0 + attest-stub.sh).

Findings:

- **[Should] F1 — Gap 6 fix scope names only the N0 boundary, but the same ambient-context seam
  is reachable through gh280's other attest-stub call site.**
  Observed input: `test/gh280-jog-marathon-adapter.sh:114` (`[ "${RELAY_DRIVE_EXIT:-0}" -eq 0 ]
  && bash "$ATTEST_STUB" "$@"`, the M-series stub relay-drive) and `:1508` (the N0 direct call)
  both reach the same read at `test/lib/attest-stub.sh:73-79`, which honors an ambient
  lane-kind `XYZ_ATTEMPT_CONTEXT` and calls `attempt_admission(target_root)` /
  `lane_attempt_finish`. The M0 dispatch (`gh280:1449-1455`) clears only
  `MARATHON_ALLOW_TRUNK_COMMIT`, and marathon-drive passes `env2 = os.environ.copy()` to its
  relay-drive child (`utils/py/marathon_drive.py:3565`), so an ambient lane context flows
  operator → gh280 → jog → marathon-drive → relay-drive stub into `attest-stub.sh:76-77`, where
  `attempt_admission(<fixture root>)` raises (no reservation) and the M-series false-fails the
  same way — and the M-series runs BEFORE N0 in the suite.
  Affected scope: any direct gh280 run carrying an ambient lane-kind `XYZ_ATTEMPT_CONTEXT`; the
  plan's scoped control ("clear ... at the affected standalone N0 fixture boundary") cannot make
  the suite green unless the M-series is shown immune by some mechanism the artifact does not
  state.
  Falsifier: a retained probe running `bash test/gh280-jog-marathon-adapter.sh` on the unchanged
  base with a synthetic ambient `XYZ_ATTEMPT_CONTEXT` (kind=lane, reservation absent from the
  fixture roots): if the M-series passes and only N0 fails, the N0-scoped clearing is sufficient
  and the artifact should say why; if M0 also fails, the clearing must cover both call sites or
  the guard belongs in `attest-stub.sh` (honor the context only when `attempt_admission` succeeds
  in the target root — which by construction preserves real nested lane attestations,
  `marathon_drive.py:1291-1299`).
  Fix: widen the clearing to both gh280 attest call sites, or put the admission-gated guard in
  `test/lib/attest-stub.sh`, and record in the artifact which mechanism makes the M-series safe.

- **[Should] F2 — Gap 6's `XYZ_HARNESS` scrub half has no named rejecting observable, unlike
  every load-bearing entry in the registry it extends.**
  Observed input: the artifact (line 67, implementation step 3) extends "the existing gate scrub
  classification for harness selection" — i.e. adds `XYZ_HARNESS` to `gate_env.py`'s HARNESS_ENV
  and the mirrored `GATE_SCRUBBED_ENV` literal (`utils/py/marathon_drive.py:2370-2385`, kept
  drift-free by gh441 C3d). The export is real (`utils/py/jog_run.py:532` sets it on the child
  marathon-drive env). But the artifact names no suite or observable that fails on the unchanged
  base with an inherited `XYZ_HARNESS` — unlike the N0 half (`attest-stub.sh:73-87`) and unlike
  the registry's MEASURED entries (ALLOW_PATHS, `gate_env.py:72-77`;
  MARATHON_ALLOW_PLAN_OUTSIDE_WORKING, `:106-113`). `harness_paths.py:34-36` resolves the running
  script's own copy before `XYZ_HARNESS`, so the flip surface is narrower than the export
  suggests and needs a concrete witness.
  Affected scope: the registry/literal pair — a decision-gate change whose contract
  (`gate_env.py:25-30`) requires a stated reason per classification.
  Falsifier: a retained disposable-clone probe showing which existing suite fails with an ambient
  `XYZ_HARNESS` on the base; if none fails, the entry is preventive hardening and the artifact's
  QA gate "existing suites and retained disposable-clone probes detect the pre-fix failures"
  cannot cover this half as worded.
  Fix: name the rejecting observable for the `XYZ_HARNESS` half, or re-grade it in the artifact
  as preventive hardening under the registry contract (gh441 C1/C3d keep it consistent) rather
  than as a witnessed Run C failure.

- **[Nit] F3 — Gap 3 partially restates automation the wake already performs.**
  `jog_run.py:3312-3314` calls `_jog_align_target(target)` on every supervised task (Step 4's
  `--supervise-until` sets `supervised` true, `:3142-3143`), and `_push` refuses a publication
  clone carrying commits beyond the checkpoint (`:2683-2684`) — divergence already halts instead
  of overwriting. The doc fix should describe the ff as the wake's own alignment plus a
  pre-flight check for the publication clone and dry-run path, not a new manual operator duty
  that duplicates the automation.
  Fix: word the Step 3.3/4 amendment to credit `_jog_align_target` and scope the manual check to
  what no code does (publication clone freshness before `--dry-run`, and operator-facing
  expectation setting).

- **[Nit] F4 — Relay Setup's Definition of Done line was never filled in** (relay file line 79
  shows the `_<fill in...>_` placeholder). This review graded against the Review packet's four
  questions and the repo's evidence rules instead. No artifact change requested.

**VERDICT:** FAIL
**Basis:** The plan is well-grounded and four of six gaps are fully verified against the pinned  [Unverified — no citation]
source, but F1 leaves Gap 6's scoped control unable to demonstrate suite-green-after-fix without
an unstated immunity assumption, and F2 extends a decision gate (the gate_env registry/literal)
without the rejecting observable the registry's own contract and this repo's red-control rule
call for. Both are narrow and answerable in one Producer round; nothing here requires
re-architecting the plan.

Handing off to Producer (codex): disposition F1-F4 (implement, modify, or decline with the
required evidence), then hand back for round 2.

### Producer · Round 1 (codex)

- F1 [Should] resolved by the disposable-clone probe, exit 1: M0 passed and N0 alone lost its synthetic attestation. The nested Marathon path takes its own reservation and replaces the inherited context, while N0 calls the stub without a reservation. The exact output and why the scope is N0 are in the revised plan.
- F2 [Should] addressed: the separate disposable-clone control with `XYZ_HARNESS="$PWD"` reproduced `FAIL: C1 approved run exit=4`. The plan now names the consumer and the pass/fail observable for the actual driver boundary.
- F3 [Nit] addressed: the operator requested explicit synchronization of both initial consumers. The plan limits that procedure to initial setup and dry-run and credits the live wake's own execution alignment.
- F4 [Nit] addressed by filling in Setup's Definition of Done. Also corrected the PDDA status table and made the prior-budget and standalone deadline constraints explicit. Those constraints preserve the existing crash-leftover guidance and stay within the original authority.

Round 2 reviews the current isolated checkout HEAD and the current seeded plan artifact, superseding the round-1 exact revision named in the initial packet. Please verify each disposition, especially the scope of the inherited-environment controls and the cross-clone accounting hold. Record the paraphrase and source-backed verdict on this revision.

### Reviewer · Round 2 (kimi)

**Paraphrase of this revision.** Same one-PR scope as round 1, now with a **Baseline evidence**
section (artifact lines 72-86) carrying the Producer's disposable-clone witnesses: ambient
`XYZ_ATTEMPT_CONTEXT` → exit 1 with M0 passing and N0 alone failing; `XYZ_HARNESS="$PWD"` →
`FAIL: C1 approved run exit=4`; unclassified #1685 → Needs-operator until the `bug` label admits
it to bucket E. Gap 3's acceptance now scopes the fast-forward to initial setup and dry-run and
defers to the live wake's own alignment; Gap 6's acceptance now scopes the context clearing to the
N0 fixture boundary and names both reproductions; implementation step 2 adds the prior-budget hold
and the standalone-deadline honesty clause. Reviewed against current worktree HEAD per the
Producer's round-2 scope note, superseding pinned 9263d42.

**Source-backed assessment of the dispositions.**

- **F1 [Should] → [Pass].** The M-series immunity mechanism is real in source, not an unstated
  assumption: the marathon lane gate reserves its own attempt at `marathon_drive.py:1306`
  (`lane_attempt_reserve`, invoked at `:3513` before the relay-drive child env snapshot
  `env2 = os.environ.copy()` at `:3565`), and `rtl.py:113` then *overwrites*
  `os.environ[ATTEMPT_CONTEXT_ENV]` with the marathon's own fresh reservation context. So the
  M-series attest stub sees the parent's valid reservation — `attempt_admission` succeeds at
  `attest-stub.sh:76-77` — while N0 (`test/gh280-jog-marathon-adapter.sh:1508`, which sets only
  `TICK_REPO_ROOT`/`TICK_BIN`/`MARATHON_BUILDER` inline and clears nothing) passes the raw ambient
  context into the same read and fails admission with no reservation. This matches the reported
  probe (exit 1, M0 pass / N0 fail) exactly, so the N0-scoped clearing in the Gap 6 acceptance row
  (artifact line 65: "Clear outer XYZ_ATTEMPT_CONTEXT at the affected standalone N0 fixture
  boundary... Preserve the PASS context at standard gate admission and real nested lane
  attestations") is sufficient as scoped. Caveat stated honestly: the probe output itself is
  Producer-reported from a disposable clone; I did not re-execute `test/*.sh` here (forbidden in
  the relay worktree) — what I verified is that the claimed outcome is the outcome this code
  produces.
- **F2 [Should] → [Pass].** The named consumer resolves round 1's apparent contradiction.
  `harness_home()` precedence is: explicit path/anchor; the running script's own `.xyz/` copy
  (`harness_paths.py:47-56`, guarded by `"/.xyz/" in main_abs`); **then** ambient `XYZ_HARNESS`
  when set to a real directory (`harness_paths.py:57-58`); then this file's location (`:59`).
  Round 1's "own copy before XYZ_HARNESS" reading holds only for the vendored `.xyz` case; a
  root-installed fixture script is not under `/.xyz/`, so the ambient value wins — precisely the
  artifact's "prefers a valid ambient root over its own non-vendored location" (lines 80-84), and
  consistent with the witnessed `FAIL: C1 approved run exit=4`. The Gap 6 fix lands in the right
  place: `XYZ_HARNESS` is currently absent from both `gate_env.py`'s `HARNESS_ENV`
  (`gate_env.py:60-152`) and the mirrored `GATE_SCRUBBED_ENV` literal
  (`marathon_drive.py:2370-2385`), the registry contract requires classification with a stated
  reason (`gate_env.py:25-30`), and gh441's drift guard keeps the pair in lockstep. The admission
  preserve-clause is unchanged and intact: `validate.sh:1085-1089` still admits with the context
  present and unsets only after `gate_receipt.py admit`.
- **F3 [Nit] → [Pass].** Gap 3's acceptance row (artifact line 62) now reads "Both clean
  development clones fast-forward after the admission push **for initial setup and dry-run**.
  Document existing execution alignment during the live supervised wake. A divergent clone holds."
  — the manual step no longer duplicates `_jog_align_target`'s wake-time alignment
  (`jog_run.py:3312-3314`), which is what the nit asked for.
- **F4 [Nit] → [Unverified — no citation].** The relay Setup Definition of Done (line 79) now carries the concrete
  DoD ("All six gaps have bounded implementation steps and controls. Retain operator authority and
  existing accounting.") instead of the placeholder, and the artifact's Status table (lines
  19-22) reflects the reproduced base failures.

**Gap 5 spot-check (unchanged area, re-verified on current HEAD).** The receiptless-token defect
the plan fixes is still present exactly as cited: `--relay-task` is added only when a prior receipt
names a token (`jog_run.py:678-681`), so a receiptless explicit retry still falls through to the
driver's default token; the planned derivation from the effective phase/default token plus the
persisted execution sequence leaves the phase/lane attempt key and append-only history untouched,
consistent with the artifact's implementation step 2 (lines 103-105).

**No new findings.** The added Baseline evidence, the revised Gap 3/6 acceptance rows, and the
step-2 budget/deadline clauses introduce no new boundary, authority, or machinery; the "no new
suites, registries, schemas, watchers, or admission controls" line (artifact line 113) still
holds against the plan as written.

swept file: yes — re-read the full 123-line seeded artifact and re-traced every load-bearing
citation on current worktree HEAD (`rtl.py:69-114`, `marathon_drive.py:1290-1322/2370-2391/3513/3565`,
`gate_env.py:60-152`, `harness_paths.py:31-59`, `jog_run.py:673-689`, `validate.sh:1084-1089`,
`test/gh280-jog-marathon-adapter.sh:1500-1511`, `test/lib/attest-stub.sh:73-87`).

**VERDICT:** PASS
**Basis:** Both round-1 [Should] findings are resolved with witnessed disposable-clone probes whose
reported outcomes match the mechanism I verified in source (rtl.py:113 context replacement for F1;
harness_paths.py:57-58 ambient precedence for F2), and both [Nit]s are addressed in the text. All
six gaps retain acceptance checks with rejecting observables, ownership/refusal ordering and token
monotonicity are preserved, no operator authority is widened, and the plan stays inside existing
boundaries. The two probe witnesses are Producer-reported rather than reviewer-executed (suites
are forbidden in this worktree); the mechanism-level verification above is the strongest check
available to this seat, and the plan's own QA gate (artifact line 122) re-runs them in a
disposable clone before implementation lands.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-11-29T18:50:00Z
task: RELAY-GH1710-PLAN
reviewer: kimi
status: Approved
reviewed-head: 7b66b4896ed8c3f23b88079a78f6c669c00e75ca
added-range: 23056+6513
added-sha256: 353d908a78438217866438ccfbb093cdde2f4daaae60883f39888843265bdc6f
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
