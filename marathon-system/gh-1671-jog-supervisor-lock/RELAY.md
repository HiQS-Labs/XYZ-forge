# Marathon Phase gh-1671-jog-supervisor-lock
STATUS: Open
NEXT: codex (Builder)

<!-- marathon-drive: task=MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN builder=codex reviewer=agy round-cap=9 -->

## Phase Brief

# Marathon preflight packet — gh-1671-jog-supervisor-lock

- Generated: 2026-11-29T22:11:56Z
- Mode: gh-bundle
- Sources: /Users/noelsaw/flywheel-runD2-clones/exec/PROJECT/2-WORKING/GH-1671-JOG-SUPERVISOR-LOCK.md 
- Target root: /Users/noelsaw/flywheel-runD2-clones/exec (development @ e56f4cccb)
- Suggested branch: `marathon/gh-1671-jog-supervisor-lock-2026-11-29` (branch_ready=false — not cut yet; ask the operator before proceeding, per GUIDING-PRINCIPLES.md §8)
- Verdict: ready
- Source issue state: OPEN.
- Gate: `bash test/gh280-jog-marathon-adapter.sh`

- Artifacts: utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh
- Suggested turn budget: `turn_timeout_s: 1800` in this phase's MARATHON.yaml entry (≈ 5294 LOC across 3 artifact(s) — over the 900s default, so it needs headroom). marathon.sh reads that field and applies it to the phase; the value is a starting point, not a measurement.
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


---

▶ TAKE YOUR TURN (codex — BUILDER role)

You are the BUILDER for this phase. Read the phase brief above and implement it.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Implement the brief by creating/editing the artifact file(s): utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh
2. Append a build block to this relay file: `### Round N · Builder · codex` summarizing what you did (files touched, key decisions).
   If a verification the brief asks for could not run (e.g. your sandbox denied a local service), put it on its own line: `unverified: <what> — <why>` (GH-1428).
3. Use this exact tick binary (run it from any directory): /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick
   - /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick claim MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN --agent codex --paths "marathon-system/gh-1671-jog-supervisor-lock/RELAY.md,utils/py/jog_run.py,test/gh280-jog-marathon-adapter.sh,test/_setup.sh"
   - /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick ping MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN --agent codex
   - /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick release MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN --agent codex --to agy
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
2. If changes needed: add `**Verdict:** Changes requested`, update the `NEXT:` line to exactly `NEXT: codex (Builder)`, then: /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick release MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN --agent agy --to codex
3. If satisfied: add `**Verdict:** Approved`, set `STATUS: Approved`, then: /Users/noelsaw/flywheel-runD2-clones/exec/bin/tick done MARATHON-GH-1671-JOG-SUPERVISOR-LOCK-TURN --agent agy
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
5. HAND OFF EXPLICITLY (GH-268): end your turn by naming who acts next — "handing off to codex —
   codex, take your turn" when requesting changes, or "relay closed, no further turn needed" when
   approving. The beta report singled this out: the Reviewer turn did not tell the user to go back to the
   Producer, so the relay looked stalled when it was simply waiting. Do this EVERY round.


### Round 1 · Builder · codex

- `utils/py/jog_run.py` serializes Jog's PID publication and stale takeover with a nonblocking advisory lock on the driver lock's parent directory. The kernel releases it on process exit. Jog enters only after the PID write succeeds. The existing PID directory, age threshold for unknown owners, conservative refusal and nested-driver flag are preserved.
- The adapter suite already covers live PID refusal and normal cleanup. Kept the existing suite and fixtures intact.
- The advisory lock covers Jog contenders. Standalone Marathon, Relay and older Jog processes that share this directory use their own protocol, so simultaneous initialization or recovery with those writers remains a limitation.
- Manual replay used `jog_resume` and the unsupervised `jog_run_main` wake with a barrier immediately before the PID write. After an 11-second pause the baseline resume and wake each entered once and exited 0. On the candidate the resume entered once and exited 0, and the wake entered zero times and exited 2.
- Recovery probe killed the initializer at the same seam (exit 23, PID absent), aged the empty directory, and started two contenders. One entered and exited 0, the other entered zero times and exited 4. Dead-PID recovery produced one entry and exits 0/2. A visible live owner excluded both contenders (zero entries, exits 4/4). Injected PID write failure yielded zero entries, exit 4 and a removed lock directory.
- Manual probe scripts and logs are in the turn's `.relay-scratch/`. Counts and exits are recorded above because the harness excludes scratch from copyback.

unverified: `bash test/gh280-jog-marathon-adapter.sh` in a disposable full clone — the relay reserves this gate for the harness.

### Round 2 · Reviewer · agy

swept file: yes
gate run: no — harness gate

Reviewed all three scoped artifacts in full (`utils/py/jog_run.py` lines 1–3557, `test/gh280-jog-marathon-adapter.sh` lines 1–1753, `test/_setup.sh` lines 1–177) and ran non-mutating probes in `$TMPDIR` (`$PWD/.relay-scratch/tmp`).

#### Verified passing
- Core GH-1671 11-second pause exclusion holds under live two-process replay: `jog_resume` paused 11s immediately before `open(lock/pid, "w")` while an unsupervised `jog_run_main` wake started after 11s (`exit 0`; `B refused: driver lock owner is initializing`; `11s-pause: resume entered=True exit=0; wake entered=False exit=2; lock_exists=False`).
- Simultaneous-contender probes with 4 processes synchronized on a barrier confirmed exactly 1 protected entry for both an aged empty lock directory (`entries=1`, exits `0/2/2/2`) and a dead-PID lock directory (`entries=1`, exits `0/2/2/2`).
- Injected `OSError` on PID write cleanly removes `lock_dir` and exits 4 (`rc=4 lock_exists=False`).
- Preflight contract `fix_probes` regex in `PROJECT/2-WORKING/GH-1671-JOG-SUPERVISOR-LOCK.md` now evaluates absent (`matched=False`), confirming the two-step unlocked pattern is gone.
- Full-file sweep of `utils/py/jog_run.py` outside `JogSupervisorLock`, `test/gh280-jog-marathon-adapter.sh`, and `test/_setup.sh` found no additional in-scope defects or broken test assumptions.

#### Findings

1. **[Should] `JogSupervisorLock._publish_owner` treats `PermissionError` (`EPERM`) from `os.kill(pid, 0)` as dead, reclaiming a live holder's lock, and mishandles non-ASCII digits / `"0"` (`utils/py/jog_run.py:1775, 1787-1792`)**
   - **Observed input:** (Form 1) `PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" PYTHONPATH="$PWD/utils/py" python3 -` probing `JogSupervisorLock(td, conservative=False).acquire()` against `relay-driver.lock/pid` containing `"1\n"` (live root-owned PID 1 on macOS) exited 0 with:
     `os.kill(1, 0): PermissionError ([Errno 1] Operation not permitted)`
     `jog: reclaiming stale relay-driver.lock (holder pid 1 not running).`
     `PID=1 live-owner test: ACQUIRED (RECLAIMED LIVE PID 1!) new_pid=5744`
     (Same failure path applies to `conservative=True` because `"1".isdigit()` and `int("1") > 0` pass line 1775.)
     In the same probe, `pid` containing `"²\n"` raised unhandled `ValueError: invalid literal for int() with base 10: '²'` for both `conservative=True` (`jog_run.py:1775`) and `conservative=False` (`jog_run.py:1789`), and `pid` containing `"0\n"` with `conservative=False` called `os.kill(0, 0)` (signaling the caller's own process group) and exited 4 claiming `pid 0` is active. Note `_jog_supervise_recover` in the same file (`utils/py/jog_run.py:3113-3118`) already catches only `ProcessLookupError` so `PermissionError` is treated as live.
   - **Affected scope:** `utils/py/jog_run.py:1775-1793` (`JogSupervisorLock._publish_owner`, shared by all 7 lock call sites). Directly impacts Acceptance Criterion 2 ("A visible live holder still excludes another entrant").
   - **Falsifier:** Parse `holder` as a strict positive ASCII integer (`holder.isascii() and holder.isdigit() and int(holder) > 0`, or explicit `int` conversion with `ValueError` handling) and catch `ProcessLookupError` (not `OSError`) on `os.kill(pid, 0)` so `PermissionError` keeps `is_running = True`. Against `pid="1\n"`, `acquire()` must exit 4 (`another driver is active`) without removing `lock_dir`; against `pid="²\n"`, `conservative=True` must raise `ContractError` and `conservative=False` must reclaim without raising `ValueError`; against `pid="0\n"`, `os.kill(0, 0)` must not be called.

2. **[Should] `JogSupervisorLock.release` neither holds the parent `flock` nor checks PID ownership before `shutil.rmtree(self.lock_dir)` (`utils/py/jog_run.py:1816-1823`)**
   - **Observed input:** (Form 1) Two-process probe (`PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" PYTHONPATH="$PWD/utils/py" python3 -`) pausing Owner A inside `release()` between `os.unlink(lock/pid)` and `os.rmdir(lock)` while Contender B runs `jog_run_main` (`acquire()`), then completing `rmdir` after B's `os.path.isfile(pid)` check. Exited 0 with:
     `jog: reclaiming stale relay-driver.lock (holder pid none not running).`
     `jog: could not acquire relay-driver.lock: [Errno 2] No such file or directory: '.../relay-driver.lock'`
     `Release/Acquire race: A_exit=0 B_result=('SystemExit', 4) lock_exists=False`
     Additionally, because `release()` unconditionally runs `shutil.rmtree(self.lock_dir)` without verifying `lock_dir/pid == str(os.getpid())`, a delayed `release()` after an external replacement would delete the new owner's live lock.
   - **Affected scope:** `utils/py/jog_run.py:1816-1823` (`JogSupervisorLock.release`, used by every lock holder on exit).
   - **Falsifier:** Have `release()` acquire the same parent directory `flock` (`fcntl.LOCK_EX`), verify `lock_dir/pid` still equals `str(os.getpid())`, and remove `self.lock_dir` under that lock before closing the parent fd. Under the same release/acquire interleaving probe, Contender B must never observe a half-removed `lock_dir` or fail with `[Errno 2]` during stale reclaim (it either sees A's live PID and exits 4 cleanly or acquires cleanly after A releases), and calling `release()` after another PID owns `lock_dir/pid` must leave the new lock intact.

3. **[Should] `JogSupervisorLock._publish_owner` cleans up the newly created empty `lock_dir` only on `OSError`, leaking an empty lock directory on `KeyboardInterrupt` / `BaseException` (`utils/py/jog_run.py:1809-1814`)**
   - **Observed input:** (Form 1) `PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" PYTHONPATH="$PWD/utils/py" python3 -` injecting `KeyboardInterrupt` when `open(lock/pid, "w")` is called (matching `SIGINT` during `acquire()` in `jog_resume`, `jog_retry_gate`, `jog_retry_build`, and in `jog_run_main` before line 3304 installs `_signal_handler`). Exited 0 with:
     `C. KeyboardInterrupt before PID write: lock_exists=True pid_exists=False`
     After `finally: os.close(fd)` drops the parent `flock`, the leaked empty `relay-driver.lock/` blocks all conservative entries with `ContractError("driver lock owner is unknown or initializing")`.
   - **Affected scope:** `utils/py/jog_run.py:1809-1814` (`JogSupervisorLock._publish_owner`).
   - **Falsifier:** Widen `except OSError:` at line 1812 to `except BaseException:` (safe because this process just created `self.lock_dir` exclusively under the parent `flock`). Re-running the `KeyboardInterrupt` probe must yield `lock_exists=False`.

**Verdict:** Changes requested
