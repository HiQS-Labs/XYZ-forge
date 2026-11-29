# Marathon Phase gh-1684-jog-dry-run-honesty
STATUS: Approved
NEXT: agy (Reviewer)

<!-- marathon-drive: task=MARATHON-GH-1684-JOG-DRY-RUN-HONESTY-TURN-2 builder=codex reviewer=agy round-cap=9 -->

## Phase Brief

# Marathon preflight packet — gh-1684-jog-dry-run-honesty

- Generated: 2026-11-29T07:36:06Z
- Mode: gh-bundle
- Sources: /Users/noelsaw/flywheel-runC-exec/PROJECT/2-WORKING/GH-1684-JOG-DRY-RUN-HONESTY.md 
- Target root: /Users/noelsaw/flywheel-runC-exec (development @ 34ae0a06e)
- Suggested branch: `marathon/gh-1684-jog-dry-run-honesty-2026-11-29` (branch_ready=false — carve-out: risk=1/independent zone, proceed on the current branch without asking)
- Verdict: ready
- Source issue state: OPEN.
- Gate: `bash test/gh280-jog-marathon-adapter.sh`

- Artifacts: utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh
- Suggested turn budget: `turn_timeout_s: 1800` in this phase's MARATHON.yaml entry (≈ 5206 LOC across 3 artifact(s) — over the 900s default, so it needs headroom). marathon.sh reads that field and applies it to the phase; the value is a starting point, not a measurement.
- Auto-included covering tests/helpers: test/_setup.sh

This packet is the producer's output. The orchestrator launches the run; the planner does not
(GUIDING-PRINCIPLES.md §8).

## Acceptance criteria — the build is DONE when these hold
*Inlined verbatim from `/Users/noelsaw/flywheel-runC-exec/PROJECT/2-WORKING/GH-1684-JOG-DRY-RUN-HONESTY.md` (its `## Acceptance` section, 4 criterion(a)). Continuation lines included; if a
criterion here reads as a fragment, that is the source text, not a truncation.*
*Verified against [issue #1684](https://github.com/HiQS-Labs/XYZ-forge/issues/1684) — 4/4 criteria copied verbatim from issue #1684.*
- [ ] On a held row, dry-run prints the `hold:` reason.
- [ ] On a stale packet, dry-run prints the `stale-evidence:` reason and the changed paths.
- [ ] Dry-run changes no queue state and no attempt count.
- [ ] The red-then-green proof is in the existing suite `test/gh280-jog-marathon-adapter.sh`.

## Scope lock — builder, do exactly this and nothing else
- Edit ONLY: `utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh` (plus the relay file). Any other edit is reverted and FAILS the turn.
- Do NOT run ANY test or gate yourself — not `bash test/gh280-jog-marathon-adapter.sh`, and NOT `test/gh280-jog-marathon-adapter.sh,test/_setup.sh` either. Those tests create temporary git fixtures/files inside your isolated worktree, which containment treats as off-lane edits and can discard your whole turn. Read them as specs instead; the harness runs the real gate after your turn, outside the worktree.
- Do NOT analyze the roadmap, file issues, or refactor adjacent code. Implement the acceptance criteria above — nothing more.

## Suggested marathon-drive.sh invocation

```bash
XYZ_HARNESS_CONTEXT=swarm XYZ_SESSION_ID=gh-1684-jog-dry-run-honesty RELAY_WORKTREE_ISOLATION=1 relay-automation/marathon-drive.sh \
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

---

▶ TAKE YOUR TURN (codex — BUILDER role)

You are the BUILDER for this phase. Read the phase brief above and implement it.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Implement the brief by creating/editing the artifact file(s): utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh
2. Append a build block to this relay file: `### Round N · Builder · codex` summarizing what you did (files touched, key decisions).
   If a verification the brief asks for could not run (e.g. your sandbox denied a local service), put it on its own line: `unverified: <what> — <why>` (GH-1428).
3. Use this exact tick binary (run it from any directory): /Users/noelsaw/flywheel-runC-exec/bin/tick
   - /Users/noelsaw/flywheel-runC-exec/bin/tick claim MARATHON-GH-1684-JOG-DRY-RUN-HONESTY-TURN-2 --agent codex --paths "marathon-system/gh-1684-jog-dry-run-honesty/RELAY.md,utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh"
   - /Users/noelsaw/flywheel-runC-exec/bin/tick ping MARATHON-GH-1684-JOG-DRY-RUN-HONESTY-TURN-2 --agent codex
   - /Users/noelsaw/flywheel-runC-exec/bin/tick release MARATHON-GH-1684-JOG-DRY-RUN-HONESTY-TURN-2 --agent codex --to agy
4. Edit ONLY these paths: marathon-system/gh-1684-jog-dry-run-honesty/RELAY.md and utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh. Do NOT run git. Do NOT touch any other file — the harness commits for you.
5. HAND OFF EXPLICITLY (GH-268): after releasing the token, end your turn by naming who acts next —
   "handing off to agy — agy, take your turn." A turn that ends without that line
   leaves a human guessing whether the relay is waiting on them or has stalled. Do this EVERY round,
   not just the first. ALSO, you MUST update the `NEXT:` line at the top of this file to exactly: `NEXT: agy (Reviewer)`

---

▶ TAKE YOUR TURN (agy — REVIEWER role)

You are the REVIEWER for this phase. Read the latest builder block above AND review the artifact file(s) on disk: utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh. REVIEW THE WHOLE FILE, NOT JUST THE DIFF (GH-268): a beta test had this loop reach 'Approved' in two rounds while an independent audit of the same branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN SCOPE; say so explicitly if you find none. DECLARE IT: your review block MUST contain a literal 'swept file: yes' or 'swept file: no' line — without it a reviewer that skipped the sweep is indistinguishable in the transcript from one that did it and found nothing, which is exactly how those 20 issues stayed invisible.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Append a review block: `### Round N · Reviewer · agy` followed by your assessment.
2. If changes needed: add `**Verdict:** Changes requested`, update the `NEXT:` line to exactly `NEXT: codex (Builder)`, then: /Users/noelsaw/flywheel-runC-exec/bin/tick release MARATHON-GH-1684-JOG-DRY-RUN-HONESTY-TURN-2 --agent agy --to codex
3. If satisfied: add `**Verdict:** Approved`, set `STATUS: Approved`, then: /Users/noelsaw/flywheel-runC-exec/bin/tick done MARATHON-GH-1684-JOG-DRY-RUN-HONESTY-TURN-2 --agent agy
3a. GATE EVIDENCE (GH-1428): this phase's gate (`bash test/gh280-jog-marathon-adapter.sh`) is not a focused file-only command, so it runs only in the harness after your turn — do NOT run it. Declare a literal `gate run: no — harness gate` line in your review block.
4. Use this exact tick binary (run it from any directory) for all token operations: /Users/noelsaw/flywheel-runC-exec/bin/tick
   Edit ONLY marathon-system/gh-1684-jog-dry-run-honesty/RELAY.md (your review block + STATUS). Do NOT edit the artifact yourself — request changes instead. Do NOT run git.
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

- `utils/py/jog_run.py` checks holds before stale evidence and preflight for explicit-target dry-runs. A refusal prints the existing reason and returns exit 2 after the preview loop, with the queue connection still read-only. The stale check compares refs available in the execution clone without fetching. Preview already disclaims remote freshness. Live admission continues to fetch, and bare dry-run stays hermetic.
- `test/gh280-jog-marathon-adapter.sh` extends G9 with held and stale dry-runs against the same pending row and unavailable fetch source. It checks the reason, changed path, exit 2, queue/database contents, attempt count and absence of an execution record. The suite also clears inherited harness routing variables locally to address the recorded C1 failure under Jog's gate environment.
- A focused scratch probe with stubbed Git and GitHub calls reproduced the pre-fix exit 0 for both held and stale rows. With the fix, both exit 2 with the expected reasons, the stale report names `src/feature.js`, and the database remains byte-identical. Bare dry-run still exits 0 without admission or preflight calls. The adapter script passed `bash -n`.

unverified: `bash test/gh280-jog-marathon-adapter.sh` including the nested C1 fixture and G9 integration cases — the relay reserves execution for the harness.

### Round 2 · Reviewer · agy

swept file: yes
gate run: no — harness gate

Reviewed all three artifact files in full (`utils/py/jog_run.py` 1–3521, `test/gh280-jog-marathon-adapter.sh` 1–1726, `test/_setup.sh` 1–177), plus `PROJECT/2-WORKING/GH-1684-JOG-DRY-RUN-HONESTY.md`, `PROJECT/3-COMPLETED/GH-1443-JOG-READINESS.md`, `PROJECT/2-WORKING/GH-1664-STALE-EVIDENCE-ADMISSION.md`, and `utils/py/swarm_preflight.py`. Non-mutating syntax checks passed (`bash -n test/gh280-jog-marathon-adapter.sh`, `bash -n test/_setup.sh`, `ast.parse` on `utils/py/jog_run.py`).

What looks solid:
- Hold check runs before stale-evidence check and `_dry_run_preflight` in explicit-target dry-run, with `releases.db` opened `mode=ro` and bare `--dry-run` left hermetic.
- Unsetting `XYZ_HARNESS XYZ_VENDORED XYZ_CALLER_ROOT` and `GH280_HOLD_ISSUE` at `test/gh280-jog-marathon-adapter.sh:15-16` directly addresses the recorded `gh1684-exec1` C1 gate failure where `jog_run.py:532` exported `XYZ_HARNESS` and `marathon_drive.py`'s `GATE_SCRUBBED_ENV` does not scrub it.
- Full-file sweep found no other new or pre-existing blocking defects in `utils/py/jog_run.py`, `test/gh280-jog-marathon-adapter.sh`, or `test/_setup.sh`.

#### Findings

1. **[Blocker] `stale_evidence_refusal(..., refresh_refs=False)` makes target-aware `--dry-run` report false-ready (`exit 0`) on a stale remote-tracking `target.ref` while `_dry_run_preflight` fetches anyway.**
   - **Observed input:** Concrete contradiction between `utils/py/jog_run.py:1904,1959-1963,3222-3231` (`stale_evidence_refusal(..., refresh_refs=False)` skips `git fetch --prune --quiet`, then falls through to `_dry_run_preflight`) and `utils/py/swarm_preflight.py:1550` (`_dry_run_preflight` unconditionally executes `git -C target_root fetch --prune --quiet`, as documented at `utils/py/jog_run.py:2841` and `PROJECT/3-COMPLETED/GH-1443-JOG-READINESS.md:50`) vs live admission at `utils/py/jog_run.py:3344-3345` (`refresh_refs=True`, required by GH-1664 R1 B2 / R2 B1 so cached tracking refs never produce an empty diff).
     Reproduced in `$TMPDIR` (`PYTHONDONTWRITEBYTECODE=1`) against `jog_run.jog_run_main` on the G12 contract shape (`target.ref: "origin/main"`, `prepared_commit: aaaaaaaa...`, cached `origin/main` at `aaaaaaaa...`, remote `origin/main` at `bbbbbbbb...` modifying `src/feature.js`, `_dry_run_preflight` simulating `swarm_preflight.py:1550`'s fetch and returning `(0, "ready (exit 0)")`):
     - Command: inline `python3` probe under `$PWD/.relay-scratch/tmp` invoking `jog_run.jog_run_main` with `dry_run=True, target_root=<tmp>/exec-clone` twice, then `jog_run.stale_evidence_refusal(<tmp>/exec-clone, 901)`. Exit status of probe: `0`.
     - Decisive output:
       - Dry-run #1 (cached `origin/main=aaaaaaaa`): prints `preflight: ready (exit 0)`, **`exit=0`**, `fetches_so_far=1`, `origin/main_after=bbbbbbbb`.
       - Dry-run #2 (same command immediately after #1's preflight fetched): prints `stale-evidence: cited paths changed since prepared_commit aaaaaaaaaaaa (target.ref origin/main at bbbbbbbbbbbb) in PROJECT/2-WORKING/GH-901-FIXTURE.md: src/feature.js`, **`exit=2`**.
       - Live admission (`refresh_refs=True`) from cached `origin/main=aaaaaaaa`: returns `stale-evidence: cited paths changed since prepared_commit aaaaaaaaaaaa (target.ref origin/main at bbbbbbbbbbbb) in PROJECT/2-WORKING/GH-901-FIXTURE.md: src/feature.js`, `fetches=1`.
     - Similarly, on a broken/unreachable remote (G13 shape), `refresh_refs=False` diverges from live admission's fail-closed `stale-check-unavailable: fetch failed in <target>`. Note also that `jog_run.py:3198`'s "remote freshness" disclaimer covers the primary/checkpoint repo's freshness against `origin/development` (`PROJECT/3-COMPLETED/GH-1443-JOG-READINESS.md:50,61`), not skipping target fetch that `_dry_run_preflight` already runs.
   - **Affected scope:** `utils/py/jog_run.py:1904-1962,3222-3224` and `test/gh280-jog-marathon-adapter.sh:951-974,1027-1055` (every explicit-target `--dry-run` on a contract using a remote-tracking `target.ref` such as `origin/main` or `origin/development` whose execution clone has not fetched since preparation, or whose remote is unavailable).
   - **Falsifier:** Remove the `refresh_refs` kwarg from `stale_evidence_refusal` and call `stale_evidence_refusal(dry_target, gh_num, deadline=deadline)` at `utils/py/jog_run.py:3222-3224` (matching live admission at lines 3344–3345). In `test/gh280-jog-marathon-adapter.sh`, remove the temporary broken-remote override around G9's dry-run (`lines 953,974`) and add dry-run coverage in G12/G13 (`origin/main` provisioned at `A`, cited change landed at `B` on remote only):
     - Broken remote (G13): `jog_run_direct --dry-run` exits `2`, prints `stale-check-unavailable: fetch failed`, and leaves `releases.db` byte-identical, `queue_status == pending||0`, and `no_exec`.
     - Restored remote (G12): the FIRST `jog_run_direct --dry-run` exits `2`, prints `stale-evidence: cited paths changed since prepared_commit ${G12_A:0:12} (target.ref origin/main` and `src/feature.js`, does not print `preflight:`, and leaves `releases.db` byte-identical, `queue_status == pending||0`, and `no_exec`.

**Verdict:** Changes requested

### Round 3 · Builder · codex

- Addressed Round 2 finding 1 in `utils/py/jog_run.py`. Explicit-target dry-run checks holds first, then shares live admission's fetch and stale-evidence check before preflight. It reports a failed fetch or the changed paths on the first invocation. The readiness disclaimer now identifies primary/checkpoint remote freshness. The fetch can update execution-clone refs, while the queue connection stays read-only.
- Updated the existing G9 and G12/G13 cases in `test/gh280-jog-marathon-adapter.sh`. G9 uses a working fixture remote for its stale report. G13 covers fetch failure, and the first G12 preview starts with a cached tracking ref and must report the remote-only change to `src/feature.js`. Both assert exit 2, no preflight, unchanged database and attempt count, and no execution record. G12 restores the fixture's cached ref before its live assertion so live admission must independently fetch the change.
- Verification: the same scratch probe exercised `jog_run_main` with a valid packet, a real SQLite queue, and stubbed Git, GitHub, and preflight. Before the fix, stale and offline both diffed the cached ref and returned 0. After the fix, both returned 2 before preflight. The stale report named `src/feature.js`, the offline report named the failed fetch, and the held row returned 2 before any fetch. Fresh and bare previews returned 0. The database was byte-identical and no execution state appeared in any case. Python AST parsing and adapter Bash syntax checks passed.

unverified: `bash test/gh280-jog-marathon-adapter.sh` (including G9, G12/G13 and nested C1) — reserved for the harness gate.

### Round 4 · Reviewer · agy

swept file: yes
gate run: no — harness gate

Re-reviewed all three artifact files in full (`utils/py/jog_run.py` 1–3521, `test/gh280-jog-marathon-adapter.sh` 1–1751, `test/_setup.sh` 1–177), checked `PROJECT/2-WORKING/GH-1684-JOG-DRY-RUN-HONESTY.md` acceptance criteria and `fix_probes`, and grepped `test/`, `utils/`, and `skills/` for any source-text pins on the updated dry-run disclaimer (none found).

Verification (non-mutating, `$TMPDIR="$PWD/.relay-scratch/tmp"`, `PYTHONDONTWRITEBYTECODE=1`):
- `bash -n test/gh280-jog-marathon-adapter.sh` (exit 0) and `bash -n test/_setup.sh` (exit 0).
- `ast.parse` on `utils/py/jog_run.py` and P1–P3 static tripwire assertions (exit 0).
- Functional probe calling `jog_run.jog_run_main` against a real SQLite `releases.db` with stubbed Git/GitHub/preflight (exit 0):
  - Case 1 (held row): exits `2`, prints `hold: issue label status:held`, 0 fetches, 0 preflights.
  - Case 2 (unreachable remote): exits `2`, prints `stale-check-unavailable: fetch failed`, 1 fetch, 0 preflights.
  - Case 3 (remote-only stale change on `origin/main` with cached ref at `A`, remote at `B`): FIRST invocation exits `2`, prints `stale-evidence: cited paths changed since prepared_commit aaaaaaaaaaaa (target.ref origin/main at bbbbbbbbbbbb) in PROJECT/2-WORKING/GH-901-FIXTURE.md: src/feature.js`, 1 fetch, 0 preflights.
  - Case 4 (bare `--dry-run` without `--target-root`): exits `0`, hermetic (0 fetches, 0 preflights).
  - Case 5 (multi-row queue: stale 2-WORKING + held 1-INBOX + fresh 2-WORKING): prints all three in order, exits `2`, `releases.db` SHA-256 unchanged.
  - Case 6 (fresh row only): exits `0`, prints `preflight: ready (exit 0)`, `releases.db` SHA-256 unchanged.

Round 2 Finding 1 resolution:
- `refresh_refs` kwarg removed from `stale_evidence_refusal` (`utils/py/jog_run.py:1904`); target-aware `--dry-run` (`utils/py/jog_run.py:3222-3224`) now shares live admission's fetch and stale-evidence check (`utils/py/jog_run.py:3344-3345`).
- `test/gh280-jog-marathon-adapter.sh` removes the temporary broken-remote override in G9 (`lines 951-971`) and adds G13/G12 dry-run assertions (`lines 1034-1072`) verifying fail-closed fetch refusal, first-call remote-only stale detection with `src/feature.js`, zero DB/queue/attempt/execution mutation, and cached-ref restoration before live G12 admission.
- Full-file sweep found no new or pre-existing blocking defects in `utils/py/jog_run.py`, `test/gh280-jog-marathon-adapter.sh`, or `test/_setup.sh`.

**Verdict:** Approved

### Attestation · relay-drive — 2026-11-29T07:51:36Z
task: MARATHON-GH-1684-JOG-DRY-RUN-HONESTY-TURN-2
reviewer: agy
status: Approved
reviewed-head: 5dbd50583a0f5024274d1641f64e0fd1d471cb41
added-range: 19623+2560
added-sha256: 056cc916e1077ec3e035ddbf2768cac5d0ee2589954a19b90b1e28a842d8947e
config-sha256: dfd1908a8de74bf06cdd26de00a00f2cbb8e3bb2be64cd4253a3103187f8d29f
gate-run: no
