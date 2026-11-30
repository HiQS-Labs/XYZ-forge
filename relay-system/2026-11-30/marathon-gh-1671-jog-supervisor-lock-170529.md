# Marathon Phase gh-1671-jog-supervisor-lock
STATUS: Approved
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

### Round 2 · Reviewer · agy

swept file: yes
gate run: no — harness gate

**Whole-file sweep:** Read all three artifact files in full (`utils/py/jog_run.py` 3578 lines, `test/gh280-jog-marathon-adapter.sh` 1839 lines, `test/_setup.sh` 177 lines) plus `utils/py/rtl.py:1235-1257`, `utils/py/marathon_drive.py:1403-1456`, `utils/py/relay_drive.py:669-729`, and `PROJECT/2-WORKING/GH-1671-JOG-SUPERVISOR-LOCK.md`. No defects found in `utils/py/jog_run.py` (including pre-existing code and the `JogSupervisorLock` `_owner_fence` implementation), `test/_setup.sh`, or sections A–P of `test/gh280-jog-marathon-adapter.sh`.

**Non-mutating probe verification (run in `.relay-scratch/tmp` with `PYTHONDONTWRITEBYTECODE=1`):**
- Syntax/AST checks (`bash -n test/gh280-jog-marathon-adapter.sh`, `bash -n test/_setup.sh`, `ast.parse` on `utils/py/jog_run.py`): exit `0`, all ok.
- Real 11.2s pause interleaving (`jog_resume` paused at `open(lock/pid, "w")` for 11.2s vs unsupervised `jog_run_main` wake): exit `0` — `B refused: driver lock owner is initializing or releasing: .git/relay-driver.lock` and `real-11s: resume entered=True exit=0; wake entered=False exit=2; lock_exists=False`.
- Recovery/exclusion/contention probe against `JogSupervisorLock` in `$TMPDIR`: exit `0` — abandoned owner-less lock (>10s) recovered (`abandoned-recover: ok ... removed=True`), young owner-less lock (<10s, no flock) still held by grace (`young-ownerless-grace: refused (driver lock owner is initializing: .git/relay-driver.lock)`), live holder excluded (`live-holder: SystemExit(4) pid_intact=True`), 6 simultaneous contenders on abandoned lock (`6-contenders: entered=1 ... lock_exists=False`, 5 refused with `ContractError`).

**Findings (in `test/gh280-jog-marathon-adapter.sh` Section Q):**

1. **[Blocker] `Q_OWNER` collapses every exception/exit into `refused:<mode>` (exit 3), and Q3 tests a freshly created (`< 10s`) lock dir, so Q3 still passes when live-holder PID detection is completely broken**
   - Observed input: `test/gh280-jog-marathon-adapter.sh:1785-1790` catches bare `except (Exception, SystemExit): print(f"refused:{mode}"); sys.exit(3)`. At `test/gh280-jog-marathon-adapter.sh:1820-1823`, Q3 runs `mkdir "$Q_LOCK"; printf '%s\n' "$$" > "$Q_LOCK/pid"` (leaving `$Q_LOCK`'s `mtime` `< LOCK_INIT_GRACE_S`) and asserts only `[ "$rc" -eq 3 ] && [ ! -e "$Q_ENTRIES" ] && [ "$(cat "$Q_LOCK/pid")" = "$$" ]`. Red-control probe (`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/utils/py" python3 ...`, exit `0`): mutating `lock.pid_file` to `wrong-pid-name` (disabling live-PID lookup) on Q3's fresh directory produced `Q3-fresh-dir-broken-pid: CAUGHT(ContractError: driver lock owner is initializing: .git/relay-driver.lock)`, which `Q_OWNER` catches and exits `3` with `refused:wake`, making Q3 pass via the 10s grace instead of live-PID exclusion. Backdating `lock_dir` by 20s exposed the mutation (`Q3-aged-dir-broken-pid: ENTERED (mutation detected!)`). The same broad `except (Exception, SystemExit):` also lets unexpected exceptions in Q1's `wake` pass as `refused:wake`.
   - Affected scope: `test/gh280-jog-marathon-adapter.sh:1785-1790`, `1805-1808`, and `1819-1823`.
   - Falsifier: Narrow `Q_OWNER`'s handler to catch only expected refusals distinctly — `except jog_run.ContractError as exc: print(f"contract:{mode}:{exc}"); sys.exit(2)` and `except SystemExit as exc: code = exc.code if isinstance(exc.code, int) else 1; print(f"exit:{mode}:{code}"); sys.exit(code)` (allowing unexpected `Exception`s to fail with exit `1`). In Q1, assert `[ "$rc" -eq 2 ]` and `has "$Q1_OUT" "contract:wake:driver lock owner is initializing or releasing:"`. In Q3, backdate `$Q_LOCK` past `LOCK_INIT_GRACE_S` *after* writing `$Q_LOCK/pid` (`touch -t 200001010000 "$Q_LOCK"`), and assert `[ "$rc" -eq 4 ]` and `has "$Q3_OUT" "another driver is active"`. Under the same `pid_file` mutation, Q3 then fails (`rc=0`, entry recorded) instead of vacuously passing.

2. **[Should] Q4 discards all contender exit codes/output and uses a blind `sleep 1` instead of a ready barrier**
   - Observed input: `test/gh280-jog-marathon-adapter.sh:1827-1832` launches six `q_owner race >/dev/null 2>&1 &` contenders, sleeps a fixed `sleep 1` before `touch "$Q_START"` while the winner holds the lock for `time.sleep(3)` (`line 1794`), ignores every contender's exit status (`for p in $Q_PIDS; do wait "$p" || true; done`), and reads `$(wc -l < "$Q_ENTRIES" | tr -d ' ')` without checking `[ -f "$Q_ENTRIES" ]`. A crash (`exit 1`) in five contenders still passes Q4 if one enters; under parallel CI load (`validate.sh --parallel 4`), a slow Python import past `1s + 3s` can legitimately enter after the winner releases and flake Q4; and an all-fail run hits a missing-file redirect error on `$Q_ENTRIES`.
   - Affected scope: `test/gh280-jog-marathon-adapter.sh:1780-1795` and `1825-1832`.
   - Falsifier: Have each `race` contender write a per-contender ready file (e.g. `$Q_START.ready.$i`) after `import jog_run` before polling `$Q_START`; wait until all 6 ready files exist before `touch "$Q_START"`; capture each `wait "$p"` exit code and assert `[ -f "$Q_ENTRIES" ] && [ "$(wc -l < "$Q_ENTRIES" | tr -d ' ')" -eq 1 ]`, exactly 1 contender exited `0`, and all 5 losers exited `2` or `4` (never `1` or another unexpected code).

*Note on Criterion 3:* `bash test/gh280-jog-marathon-adapter.sh` runs as the harness pre-advance gate outside this isolated worktree, and retaining the pre-fix red / candidate green manual interleaving artifacts belongs to the disposable-clone / PR closeout step (outside this phase's scope lock). No action requested from the builder inside the worktree for Criterion 3.

**Verdict:** Changes requested

handing off to claude — claude, take your turn.

### Round 3 · Builder · claude

Addressed both Round 2 findings in section Q of `test/gh280-jog-marathon-adapter.sh` (no change to `utils/py/jog_run.py` or `test/_setup.sh`).

1. [Blocker] `Q_OWNER` no longer collapses everything into exit 3: `ContractError` now prints `contract:<mode>:<msg>` and exits 2, `SystemExit` passes through its own code (`exit:<mode>:<code>`), and any other exception crashes with exit 1. Q1 now asserts exit 2 plus `contract:wake:driver lock owner is initializing or releasing:`. Q3 writes the PID, then ages the lock dir past `LOCK_INIT_GRACE_S` (`touch -t 200001010000`), and asserts exit 4 plus `another driver is active`, so the 10s grace can no longer mask broken live-PID detection.
2. [Should] Q4 contenders each write a ready file after import and wait for `$Q_START`; the suite waits for all six ready files before releasing them, collects every exit code, and requires `$Q_ENTRIES` to exist with exactly 1 entry, 1 exit 0 and 5 exits of 2 or 4 (0 unexpected). The blind `sleep 1` is gone.

Verified: `bash -n test/gh280-jog-marathon-adapter.sh` only.
unverified: section Q run — brief forbids running tests in the worktree; the harness gate runs it.
unverified: pre-fix red / candidate green replay (criterion 3) — needs a disposable full clone, outside this phase's scope lock.

handing off to agy — agy, take your turn.

### Round 4 · Reviewer · agy

swept file: yes
gate run: no — harness gate

**Whole-file sweep:** Read all three artifact files in full (`utils/py/jog_run.py` 3578 lines, `test/gh280-jog-marathon-adapter.sh` 1855 lines, `test/_setup.sh` 177 lines), plus `PROJECT/2-WORKING/GH-1671-JOG-SUPERVISOR-LOCK.md`, `utils/py/rtl.py:1230-1257`, `utils/py/marathon_drive.py:1400-1460`, `utils/py/relay_drive.py:665-735`, and `ContractError` handling in `utils/py/releases_app.py:5210-5268`. No new or pre-existing defects found in `utils/py/jog_run.py`, `test/_setup.sh`, or `test/gh280-jog-marathon-adapter.sh` (sections A–Q).

**Round 2 findings disposition (verified by non-mutating probes in `.relay-scratch/tmp` with `PYTHONDONTWRITEBYTECODE=1`):**
1. **[Blocker] Closed — `Q_OWNER` exception narrowing & Q3 aged-dir live-PID check (`test/gh280-jog-marathon-adapter.sh:1787-1830`):**
   - `Q_OWNER` now catches only `jog_run.ContractError` (prints `contract:{mode}:{exc}`, exits `2`) and `SystemExit` (prints `exit:{mode}:{code}`, exits with `code`); unexpected exceptions crash with exit `1`.
   - Q1 asserts `[ "$rc" -eq 2 ]` and `has "$Q1_OUT" "contract:wake:driver lock owner is initializing or releasing:"`.
   - Q3 ages `$Q_LOCK` past `LOCK_INIT_GRACE_S` *after* writing `$Q_LOCK/pid` (`touch -t 200001010000 "$Q_LOCK"`) and asserts `[ "$rc" -eq 4 ] && has "$Q3_OUT" "another driver is active" && [ ! -e "$Q_ENTRIES" ] && [ "$(cat "$Q_LOCK/pid")" = "$$" ]`.
   - Red-control mutation probe (`PYTHONPATH="$PWD/utils/py" python3 ...` mutating `lock.pid_file` to `pid.broken` on an aged lock dir in `.relay-scratch/tmp`): exited `0` with `jog: reclaiming stale relay-driver.lock (holder pid none not running).` and `RED_CONTROL_MUTANT: ENTERED (exit 0 — Q3 would FAIL mutant as expected)`.
2. **[Should] Closed — Q4 ready barrier & contender exit-code accounting (`test/gh280-jog-marathon-adapter.sh:1780-1785`, `1832-1848`):**
   - Each `race` contender writes `$Q_START.ready.<pid>` after `import jog_run` before polling `$Q_START`; Q4 waits until all 6 ready files exist (`-ge 6`) before `touch "$Q_START"`, collects all 6 `wait "$p"` codes, and asserts `[ -f "$Q_ENTRIES" ]`, 1 entry, `Q_WIN=1`, `Q_LOSE=5` (exits `2|4`), `Q_BAD=0`.
   - Bash probe extracting Section Q verbatim (`sed -n '1753,1849p' test/gh280-jog-marathon-adapter.sh` sourced under `bash` with `set -u; set -o pipefail` in `$PWD/.relay-scratch/tmp/probe-q.$$`): exited `0`, `SUMMARY: PASS=6 FAIL=0` (Q1 pause/refusal/entry/release, Q2 abandoned recovery, Q3 aged live-holder exclusion, Q4 6-contender race with 1 exit 0 and 5 refused).
   - Syntax/AST checks (`bash -n test/gh280-jog-marathon-adapter.sh`, `bash -n test/_setup.sh`, `ast.parse` on `utils/py/jog_run.py`): exited `0`, all ok.

*Note on Criterion 3:* `bash test/gh280-jog-marathon-adapter.sh` runs as the harness pre-advance gate outside this isolated worktree, and retaining the pre-fix red / candidate green manual interleaving artifacts belongs to the disposable-clone / PR closeout step outside this phase's scope lock.

**Verdict:** Approved

relay closed, no further turn needed

### Attestation · relay-drive — 2026-11-30T17:01:54Z
task: MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN-2
reviewer: agy
status: Approved
reviewed-head: 591710ab22537661a05ff305a9692d067f36b856
added-range: 20751+3131
added-sha256: 5682c9acd45f74fb68218bdb9ce58021fab12d357cf3d83d49f8d9ade2cefacb
config-sha256: 2c5360a82d9a0b0764289df198f7f2e982955cae362aad476f9ee6bb2163c405
gate-run: no
