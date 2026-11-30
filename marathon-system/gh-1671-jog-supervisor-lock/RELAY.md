# Marathon Phase gh-1671-jog-supervisor-lock
STATUS: Open
NEXT: agy (Reviewer)

<!-- marathon-drive: task=MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN-2 builder=claude reviewer=agy round-cap=9 -->

## Phase Brief

# Marathon preflight packet — gh-1671-jog-supervisor-lock

- Generated: 2026-11-30T16:45:58Z
- Mode: gh-bundle
- Sources: /Users/noelsaw/flywheel-runD2-clones/exec/PROJECT/2-WORKING/GH-1671-JOG-SUPERVISOR-LOCK.md 
- Target root: /Users/noelsaw/flywheel-runD2-clones/exec (marathon/gh-1671-jog-supervisor-lock-2026-11-29 @ 348706a7e)
- Suggested branch: `marathon/gh-1671-jog-supervisor-lock-2026-11-30` (branch_ready=false — not cut yet; ask the operator before proceeding, per GUIDING-PRINCIPLES.md §8)
- Verdict: ready
- Source issue state: OPEN.
- Gate: `bash test/gh280-jog-marathon-adapter.sh`

- Artifacts: utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh
- Suggested turn budget: `turn_timeout_s: 1800` in this phase's MARATHON.yaml entry (≈ 5331 LOC across 3 artifact(s) — over the 900s default, so it needs headroom). marathon.sh reads that field and applies it to the phase; the value is a starting point, not a measurement.
- Auto-included covering tests/helpers: test/_setup.sh

This packet is the producer's output. The orchestrator launches the run; the planner does not
(GUIDING-PRINCIPLES.md §8).

## Acceptance criteria — the build is DONE when these hold
*Inlined verbatim from `/Users/noelsaw/flywheel-runD2-clones/exec/PROJECT/2-WORKING/GH-1671-JOG-SUPERVISOR-LOCK.md` (its `## Acceptance` section, 3 criterion(a)). Continuation lines included; if a
criterion here reads as a fragment, that is the source text, not a truncation.*
*NOT verified, and NOT verifiable as things stand — issue #1671 has no '## Acceptance' section — nothing to copy from. This list exists only in the capture doc; reading the issue will not confirm it, because the issue states no criteria. Establish the criteria on the issue before treating anything below as the definition of done.*
- [ ] In a disposable fixture, pause the first live owner for 11 seconds or longer immediately before it would establish visible ownership. A second unsupervised wake never enters its protected body, and the original enters once after release.
- [ ] An actually abandoned owner-less lock remains recoverable on the supported wake path. A visible live holder still excludes another entrant, and simultaneous contenders cannot both claim a recoverable lock.
- [ ] Run `bash test/gh280-jog-marathon-adapter.sh` in a disposable full clone. Retain the pre-fix red and candidate green manual interleaving with process exit codes and protected-entry counts.

## Scope lock — builder, do exactly this and nothing else
- Edit ONLY: `utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh` (plus the relay file). Any other edit is reverted and FAILS the turn.
- Do NOT run ANY test or gate yourself — not `bash test/gh280-jog-marathon-adapter.sh`, and NOT `test/gh280-jog-marathon-adapter.sh,test/_setup.sh` either. Those tests create temporary git fixtures/files inside your isolated worktree, which containment treats as off-lane edits and can discard your whole turn. Read them as specs instead; the harness runs the real gate after your turn, outside the worktree.
- Do NOT analyze the roadmap, file issues, or refactor adjacent code. Implement the acceptance criteria above — nothing more.

## Suggested marathon-drive.sh invocation

```bash
XYZ_HARNESS_CONTEXT=swarm XYZ_SESSION_ID=gh-1671-jog-supervisor-lock RELAY_WORKTREE_ISOLATION=1 relay-automation/marathon-drive.sh \
  --phase-brief <packet>/packet.md \
  --reviewer agy \
  --builder codex \
  --artifact utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh \
  --pre-advance-cmd 'bash test/gh280-jog-marathon-adapter.sh' \
  --require-clean
```

## Files in this packet
- `run-candidate.json` — normalized run candidate (provenance + contract + checks)
- `freshness.json` — branch state + fix-still-required probes
- `readiness.json` — remediation readiness verdict
- `lane-plan.json` — Codex / agy / orchestrator lane assignment
- `marathon-invocation.txt` — the invocation hint above
- `marathon-invocation.json` — the same invocation as structured data (`swarm-preflight/marathon-invocation@1`, GH-280); supervisors consume this, never the shell text


## Debug mantra (auto-triggered — 1 prior attempt(s) on this phase did not reach Approved)

Before trying again, read `relay-automation/DEBUG-MANTRA.md` (relative to the harness root) and follow its four-step discipline: reproduce reliably, know the fail path, question the hypothesis, treat this round as a breadcrumb for the next one.
Last recorded reason (`marathon-system/gh-1671-jog-supervisor-lock/ESCALATION.md`): `relay-failed-before-gate`. Read it before re-guessing.

---

▶ TAKE YOUR TURN (claude — BUILDER role)

You are the BUILDER for this phase. Read the phase brief above and implement it.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Implement the brief by creating/editing the artifact file(s): utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh
2. Append a build block to this relay file: `### Round N · Builder · claude` summarizing what you did (files touched, key decisions).
   If a verification the brief asks for could not run (e.g. your sandbox denied a local service), put it on its own line: `unverified: <what> — <why>` (GH-1428).
3. Use this exact tick binary (run it from any directory): /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick
   - /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick claim MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN-2 --agent claude --paths "marathon-system/gh-1671-jog-supervisor-lock/RELAY.md,utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh"
   - /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick ping MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN-2 --agent claude
   - /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick release MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN-2 --agent claude --to agy
4. Edit ONLY these paths: marathon-system/gh-1671-jog-supervisor-lock/RELAY.md and utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh. Do NOT run git. Do NOT touch any other file — the harness commits for you.
5. HAND OFF EXPLICITLY (GH-268): after releasing the token, end your turn by naming who acts next —
   "handing off to agy — agy, take your turn." A turn that ends without that line
   leaves a human guessing whether the relay is waiting on them or has stalled. Do this EVERY round,
   not just the first. ALSO, you MUST update the `NEXT:` line at the top of this file to exactly: `NEXT: agy (Reviewer)`

---

▶ TAKE YOUR TURN (agy — REVIEWER role)

You are the REVIEWER for this phase. Read the latest builder block above AND review the artifact file(s) on disk: utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh. REVIEW THE WHOLE FILE, NOT JUST THE DIFF (GH-268): a beta test had this loop reach 'Approved' in two rounds while an independent audit of the same branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN SCOPE; say so explicitly if you find none. DECLARE IT: your review block MUST contain a literal 'swept file: yes' or 'swept file: no' line — without it a reviewer that skipped the sweep is indistinguishable in the transcript from one that did it and found nothing, which is exactly how those 20 issues stayed invisible.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Append a review block: `### Round N · Reviewer · agy` followed by your assessment.
2. If changes needed: add `**Verdict:** Changes requested`, update the `NEXT:` line to exactly `NEXT: claude (Builder)`, then: /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick release MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN-2 --agent agy --to claude
3. If satisfied: add `**Verdict:** Approved`, set `STATUS: Approved`, then: /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick done MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN-2 --agent agy
3a. GATE EVIDENCE (GH-1428): this phase's gate (`bash test/gh280-jog-marathon-adapter.sh`) is not a focused file-only command, so it runs only in the harness after your turn — do NOT run it. Declare a literal `gate run: no — harness gate` line in your review block.
4. Use this exact tick binary (run it from any directory) for all token operations: /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick
   Edit ONLY marathon-system/gh-1671-jog-supervisor-lock/RELAY.md (your review block + STATUS). Do NOT edit the artifact yourself — request changes instead. Do NOT run git.
4b. TO VERIFY A FINDING, WRITE PROBE FILES OUTSIDE THE REPO — under $TMPDIR, never inside the
   working tree. Creating even one scratch file in the repo is an off-lane write: containment
   reverts it and FAILS YOUR WHOLE TURN, discarding the review you just did (GH-441). Observed
   2026-08-08: a reviewer found a real latent crash, wrote two probe files in-tree to demonstrate
   it, and lost the turn for doing so — the finding survived only because RELAY.md happens to be
   on your allowlist. `cp` what you need to "$TMPDIR/probe.$$/" and work there instead. Verifying
   is wanted; verifying in-tree is what costs you the turn.
4c. A finding that asks for a behaviour change is a generalization unless you can paste the concrete
   input — a row, a value, a `file:line` — that fails under the current code (GH-681). Every
   `[Blocker]` or `[Should]` requesting a behaviour change MUST carry `Observed input:`,
   `Affected scope:` and `Falsifier:` lines. `Observed input:` accepts two strict, non-speculative forms:
   (1) Form 1 (observed failure or concrete `fileA:line` vs `fileB:line` artifact contradiction), or
   (2) Form 2 (unrunnable runtime hazard trace, permitted ONLY when verification requires an external service,
   multi-process concurrency, or browser/container runtime forbidden here: hop-by-hop `file:line` trace plus
   an exact `Clone probe:` command/script for the Builder's disposable full clone).
   Default severity for an unexecuted Form 2 hazard is `[Should]`; a `[Blocker]` must cite an observed failure
   (Form 1), and an unexecuted Form 2 hazard stays `[Should]` until a probe reproduces it. Read the probe before
   running it — refuse any probe that reaches the network, credentials, or paths outside the disposable clone
   and record the refusal as `[Unverified — clone probe failed/unavailable]` — then any Form 2 finding remains
   pending probe verification until the Builder executes safe `Clone probe:` commands (reproduced → fix +
   before/after output; falsified → `Declined — falsified by clone probe: <cmd → exit + output>`;
   errored/refused/unavailable → stays OPEN as `[Unverified — clone probe failed/unavailable]`, blocking
   `STATUS: Approved` until re-run cleanly or escalated/parked).
   A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
   This includes earlier [Nit] findings; only a newly raised [Nit] on an Approved verdict remains optional.
   The falsifier names the fixture or data and its expected result.
   The Builder may disposition a request lacking these as `Declined — unproven generalization`.
5. HAND OFF EXPLICITLY (GH-268): end your turn by naming who acts next — "handing off to claude —
   claude, take your turn" when requesting changes, or "relay closed, no further turn needed" when
   approving. The beta report singled this out: the Reviewer turn did not tell the user to go back to the
   Producer, so the relay looked stalled when it was simply waiting. Do this EVERY round.

### Round 1 · Builder · claude

Reviewed the already-committed fix in `utils/py/jog_run.py` (`JogSupervisorLock`): publication (mkdir + PID write), stale takeover and release all run under a `flock` on the stable parent directory (`_owner_fence`); `acquire` takes it non-blocking, so a second unsupervised wake is refused while an owner is paused mid-initialization, regardless of lock-dir age. The kernel drops the flock if the owner dies, so an abandoned owner-less lock stays recoverable (existing 10s grace kept for standalone drivers that do not take the flock). `release` only removes a lock whose PID file is its own. I made no further change to `jog_run.py`.

Added section Q to `test/gh280-jog-marathon-adapter.sh` (no `_setup.sh` change): Q1 paused owner (dir aged 20s at the real mkdir→PID seam) — wake refused (exit 3), original enters once, lock released; Q2 abandoned owner-less lock recovered; Q3 live holder excludes entrant and keeps its PID; Q4 six simultaneous contenders on a recoverable lock — exactly one entry.

unverified: `bash test/gh280-jog-marathon-adapter.sh` and section Q — brief forbids running tests in the worktree; the harness gate runs them.
unverified: pre-fix red / candidate green replay (criterion 3) with exit codes — requires a disposable full clone, not run this turn.
unverified: standalone marathon/relay drivers (no flock) overlapping a Jog owner — not exercised.
