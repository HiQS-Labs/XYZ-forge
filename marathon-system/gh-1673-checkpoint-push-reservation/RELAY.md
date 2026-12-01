# Marathon Phase gh-1673-checkpoint-push-reservation
STATUS: Open
NEXT: agy (Reviewer)

<!-- marathon-drive: task=MARATHON-GH-1673-CHECKPOINT-PUSH-RESERVATION-TURN builder=codex reviewer=agy round-cap=9 -->

## Phase Brief

# Marathon preflight packet — gh-1673-checkpoint-push-reservation

- Generated: 2026-12-01T04:44:10Z
- Mode: gh-bundle
- Sources: /Users/noelsaw/flywheel-runD2-clones/exec/PROJECT/2-WORKING/GH-1673-CHECKPOINT-PUSH-RESERVATION.md 
- Target root: /Users/noelsaw/flywheel-runD2-clones/exec (development @ 5d2861d95)
- Suggested branch: `marathon/gh-1673-checkpoint-push-reservation-2026-12-01` (branch_ready=false — not cut yet; ask the operator before proceeding, per GUIDING-PRINCIPLES.md §8)
- Verdict: ready
- Source issue state: OPEN.
- Gate: `bash test/gh280-jog-marathon-adapter.sh`

- Artifacts: skills/1-hourly/kickstart/scripts/run_record.py,skills/1-hourly/kickstart/SKILL.md
- Suggested turn budget: `turn_timeout_s: 1800` in this phase's MARATHON.yaml entry (≈ 1542 LOC across 2 artifact(s) — over the 900s default, so it needs headroom). marathon.sh reads that field and applies it to the phase; the value is a starting point, not a measurement.


This packet is the producer's output. The orchestrator launches the run; the planner does not
(GUIDING-PRINCIPLES.md §8).

## Acceptance criteria — the build is DONE when these hold
*Inlined verbatim from `/Users/noelsaw/flywheel-runD2-clones/exec/PROJECT/2-WORKING/GH-1673-CHECKPOINT-PUSH-RESERVATION.md` (its `## Acceptance` section, 4 criterion(a)). Continuation lines included; if a
criterion here reads as a fragment, that is the source text, not a truncation.*
*NOT verified, and NOT verifiable as things stand — issue #1673 has no '## Acceptance' section — nothing to copy from. This list exists only in the capture doc; reading the issue will not confirm it, because the issue states no criteria. Establish the criteria on the issue before treating anything below as the definition of done.*
- [ ] A wired disposable checkpoint clone pushes to a local bare origin without a parent reservation. Its exact remote branch reaches the returned `head_sha` and one manual reservation is completed and archived through the existing writer. Book on the actual branch after its selection and the remote-head comparison.
- [ ] A failed gated push keeps the checkpoint commit recoverable and consumes the reserved attempt. A repeat under the same run identity observes the existing count. Exhaustion refuses without pushing or changing the remote ref. A later successful publication archives the current budget and supports the next distinct checkpoint.
- [ ] With the same published SHA, or without `--push`, book nothing. Preserve existing redaction, confinement, hook verification and result fields. If supporting the existing caller-owned reservation during rollout, validate that it matches before use and avoid double booking or closing another caller's attempt.
- [ ] Run the existing Python manual-writer coverage at `test/gh280-jog-marathon-adapter.sh:693–772` in a disposable full clone. The legacy cap suite is adjacent coverage. Replay the checkpoint-specific checks with the installed hook and retain the refused baseline, finished candidate row, failed retry and cap controls. GH-1576's synthetic wiring checks alone do not prove accounting admission.

## Scope lock — builder, do exactly this and nothing else
- Edit ONLY: `skills/1-hourly/kickstart/scripts/run_record.py,skills/1-hourly/kickstart/SKILL.md` (plus the relay file). Any other edit is reverted and FAILS the turn.
- Do NOT run the full gate (`bash test/gh280-jog-marathon-adapter.sh`) yourself — it can create files that trip containment and discard your turn. Verify with ONLY the specific test for the file(s) you changed; the harness runs the gate after your turn.
- Do NOT analyze the roadmap, file issues, or refactor adjacent code. Implement the acceptance criteria above — nothing more.

## Suggested marathon-drive.sh invocation

```bash
XYZ_HARNESS_CONTEXT=swarm XYZ_SESSION_ID=gh-1673-checkpoint-push-reservation RELAY_WORKTREE_ISOLATION=1 relay-automation/marathon-drive.sh \
  --phase-brief <packet>/packet.md \
  --reviewer agy \
  --builder codex \
  --artifact skills/1-hourly/kickstart/scripts/run_record.py,skills/1-hourly/kickstart/SKILL.md \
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


---

▶ TAKE YOUR TURN (codex — BUILDER role)

You are the BUILDER for this phase. Read the phase brief above and implement it.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Implement the brief by creating/editing the artifact file(s): skills/1-hourly/kickstart/scripts/run_record.py,skills/1-hourly/kickstart/SKILL.md
2. Append a build block to this relay file: `### Round N · Builder · codex` summarizing what you did (files touched, key decisions).
   If a verification the brief asks for could not run (e.g. your sandbox denied a local service), put it on its own line: `unverified: <what> — <why>` (GH-1428).
3. Use this exact tick binary (run it from any directory): /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick
   - /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick claim MARATHON-GH-1673-CHECKPOINT-PUSH-RESERVATION-TURN --agent codex --paths "marathon-system/gh-1673-checkpoint-push-reservation/RELAY.md,skills/1-hourly/kickstart/scripts/run_record.py,skills/1-hourly/kickstart/SKILL.md"
   - /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick ping MARATHON-GH-1673-CHECKPOINT-PUSH-RESERVATION-TURN --agent codex
   - /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick release MARATHON-GH-1673-CHECKPOINT-PUSH-RESERVATION-TURN --agent codex --to agy
4. Edit ONLY these paths: marathon-system/gh-1673-checkpoint-push-reservation/RELAY.md and skills/1-hourly/kickstart/scripts/run_record.py,skills/1-hourly/kickstart/SKILL.md. Do NOT run git. Do NOT touch any other file — the harness commits for you.
5. HAND OFF EXPLICITLY (GH-268): after releasing the token, end your turn by naming who acts next —
   "handing off to agy — agy, take your turn." A turn that ends without that line
   leaves a human guessing whether the relay is waiting on them or has stalled. Do this EVERY round,
   not just the first. ALSO, you MUST update the `NEXT:` line at the top of this file to exactly: `NEXT: agy (Reviewer)`

---

▶ TAKE YOUR TURN (agy — REVIEWER role)

You are the REVIEWER for this phase. Read the latest builder block above AND review the artifact file(s) on disk: skills/1-hourly/kickstart/scripts/run_record.py,skills/1-hourly/kickstart/SKILL.md. REVIEW THE WHOLE FILE, NOT JUST THE DIFF (GH-268): a beta test had this loop reach 'Approved' in two rounds while an independent audit of the same branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN SCOPE; say so explicitly if you find none. DECLARE IT: your review block MUST contain a literal 'swept file: yes' or 'swept file: no' line — without it a reviewer that skipped the sweep is indistinguishable in the transcript from one that did it and found nothing, which is exactly how those 20 issues stayed invisible.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Append a review block: `### Round N · Reviewer · agy` followed by your assessment.
2. If changes needed: add `**Verdict:** Changes requested`, update the `NEXT:` line to exactly `NEXT: codex (Builder)`, then: /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick release MARATHON-GH-1673-CHECKPOINT-PUSH-RESERVATION-TURN --agent agy --to codex
3. If satisfied: add `**Verdict:** Approved`, set `STATUS: Approved`, then: /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick done MARATHON-GH-1673-CHECKPOINT-PUSH-RESERVATION-TURN --agent agy
3a. GATE EVIDENCE (GH-1428): this phase's gate (`bash test/gh280-jog-marathon-adapter.sh`) is not a focused file-only command, so it runs only in the harness after your turn — do NOT run it. Declare a literal `gate run: no — harness gate` line in your review block.
4. Use this exact tick binary (run it from any directory) for all token operations: /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick
   Edit ONLY marathon-system/gh-1673-checkpoint-push-reservation/RELAY.md (your review block + STATUS). Do NOT edit the artifact yourself — request changes instead. Do NOT run git.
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
5. HAND OFF EXPLICITLY (GH-268): end your turn by naming who acts next — "handing off to codex —
   codex, take your turn" when requesting changes, or "relay closed, no further turn needed" when
   approving. The beta report singled this out: the Reviewer turn did not tell the user to go back to the
   Producer, so the relay looked stalled when it was simply waiting. Do this EVERY round.


### Round 1 · Builder · codex

- `run_record.py` now reserves through the canonical manual writer in `--primary` after branch selection, the exact remote-head comparison, and hook verification. It pushes the pinned checkpoint SHA and restores the inherited environment after the operation. The reservation key is a digest of the resolved private record path with the `-checkpoint-publish` suffix. This recipe owns its reservation independently of any caller context.
- A failed push keeps the commit and counts toward the same cap on retry. Successful publication archives the budget. A same-head retry can settle a matching pending finish without booking, and a local-only checkpoint never books. A lost push response can settle from the exact remote ref.
- Kickstart Step 5 now calls the checkpoint helper directly and describes retry identity and accounting recovery.
- Verified with a focused Python probe using the real canonical admission, writer and archive code, with Git and hook wiring simulated. The pre-change helper reproduced the admission refusal. The candidate passed checks for exact-ref publication, redaction, unwired hook, same-head and local-only behavior, gate failure, retry, cap, separate run identities, inherited context isolation, pending completion and archival, and a lost push response. Python syntax, CLI help and the updated recipe also passed. Probe and logs are under `.relay-scratch/`.
unverified: installed pre-push hook and real local bare-origin checkpoint replay — the relay turn prohibits running Git.
unverified: `bash test/gh280-jog-marathon-adapter.sh` — reserved for the relay harness.
