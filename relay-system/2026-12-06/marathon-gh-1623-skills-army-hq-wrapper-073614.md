# Marathon Phase gh-1623-skills-army-hq-wrapper
STATUS: Approved
NEXT: agy (Reviewer)

<!-- marathon-drive: task=MARATHON-GH-1623-SKILLS-ARMY-HQ-WRAPPER-TURN builder=codex reviewer=agy round-cap=9 -->

## Phase Brief

# Marathon preflight packet — gh-1623-skills-army-hq-wrapper

- Generated: 2026-12-06T07:29:21Z
- Mode: gh-bundle
- Sources: /Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06/PROJECT/2-WORKING/GH-1623-SKILLS-ARMY-HQ-WRAPPER.md 
- Target root: /Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06 (development @ f64686808)
- Suggested branch: `marathon/gh-1623-skills-army-hq-wrapper-2026-12-06` (branch_ready=false — not cut yet; ask the operator before proceeding, per GUIDING-PRINCIPLES.md §8)
- Verdict: ready
- Source issue state: OPEN.
- Gate: `bash test/skills-army-hq.sh`

- Artifacts: test/skills-army-hq.sh,TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl,test/ci-route.sh,test/_setup.sh
- Suggested turn budget: `turn_timeout_s: 1800` in this phase's MARATHON.yaml entry (≈ 15 LOC across 4 artifact(s) — over the 900s default, so it needs headroom). marathon.sh reads that field and applies it to the phase; the value is a starting point, not a measurement.
- Auto-included covering tests/helpers: test/ci-route.sh,test/_setup.sh

This packet is the producer's output. The orchestrator launches the run; the planner does not
(GUIDING-PRINCIPLES.md §8).

## Acceptance criteria — the build is DONE when these hold
*Inlined verbatim from `/Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06/PROJECT/2-WORKING/GH-1623-SKILLS-ARMY-HQ-WRAPPER.md` (its `## Acceptance` section, 5 criterion(a)). Continuation lines included; if a
criterion here reads as a fragment, that is the source text, not a truncation.*
*NOT verified, and NOT verifiable as things stand — issue #1623 has no '## Acceptance' section — nothing to copy from. This list exists only in the capture doc; reading the issue will not confirm it, because the issue states no criteria. Establish the criteria on the issue before treating anything below as the definition of done.*  [Unverified — no citation]
- [ ] test/skills-army-hq.sh no longer passes without running anything when python3 cannot import pytest (issue title inverted).
- [ ] When pytest is unavailable, the wrapper fails or reports an environment fault the way the pre-push hook does, instead of printing a skip line and exiting 0.
- [ ] Alternatively, the wrapper uses the interpreter the gate already resolved (GH-1627 venv) before failing.
- [ ] When pytest is importable, the wrapper still runs python3 -m pytest test/test_deploy_skills.py (happy path unchanged).
- [ ] Verification uses existing coverage or a retained manual check with provenance.jsonl — no new test suite or gate (GH-831).

## Scope lock — builder, do exactly this and nothing else
- Edit ONLY: `test/skills-army-hq.sh,TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl,test/ci-route.sh,test/_setup.sh` (plus the relay file). Any other edit is reverted and FAILS the turn.
- Do NOT run ANY test or gate yourself — not `bash test/skills-army-hq.sh`, and NOT `test/skills-army-hq.sh,test/ci-route.sh,test/_setup.sh` either. Those tests create temporary git fixtures/files inside your isolated worktree, which containment treats as off-lane edits and can discard your whole turn. Read them as specs instead; the harness runs the real gate after your turn, outside the worktree.
- Do NOT analyze the roadmap, file issues, or refactor adjacent code. Implement the acceptance criteria above — nothing more.

## Suggested marathon-drive.sh invocation

```bash
XYZ_HARNESS_CONTEXT=swarm XYZ_SESSION_ID=gh-1623-skills-army-hq-wrapper RELAY_WORKTREE_ISOLATION=1 relay-automation/marathon-drive.sh \
  --phase-brief <packet>/packet.md \
  --reviewer agy \
  --builder codex \
  --artifact test/skills-army-hq.sh,TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl,test/ci-route.sh,test/_setup.sh \
  --pre-advance-cmd 'bash test/skills-army-hq.sh' \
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
1. Implement the brief by creating/editing the artifact file(s): test/skills-army-hq.sh,TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl,test/ci-route.sh,test/_setup.sh
2. Append a build block to this relay file: `### Round N · Builder · codex` summarizing what you did (files touched, key decisions).
   If a verification the brief asks for could not run (e.g. your sandbox denied a local service), put it on its own line: `unverified: <what> — <why>` (GH-1428).
3. Use this exact tick binary (run it from any directory): /Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06/bin/tick
   - /Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06/bin/tick claim MARATHON-GH-1623-SKILLS-ARMY-HQ-WRAPPER-TURN --agent codex --paths "marathon-system/gh-1623-skills-army-hq-wrapper/RELAY.md,test/skills-army-hq.sh,TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl,test/ci-route.sh,test/_setup.sh"
   - /Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06/bin/tick ping MARATHON-GH-1623-SKILLS-ARMY-HQ-WRAPPER-TURN --agent codex
   - /Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06/bin/tick release MARATHON-GH-1623-SKILLS-ARMY-HQ-WRAPPER-TURN --agent codex --to agy
4. Edit ONLY these paths: marathon-system/gh-1623-skills-army-hq-wrapper/RELAY.md and test/skills-army-hq.sh,TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl,test/ci-route.sh,test/_setup.sh. Do NOT run git. Do NOT touch any other file — the harness commits for you.
5. HAND OFF EXPLICITLY (GH-268): after releasing the token, end your turn by naming who acts next —
   "handing off to agy — agy, take your turn." A turn that ends without that line
   leaves a human guessing whether the relay is waiting on them or has stalled. Do this EVERY round,
   not just the first. ALSO, you MUST update the `NEXT:` line at the top of this file to exactly: `NEXT: agy (Reviewer)`

---

▶ TAKE YOUR TURN (agy — REVIEWER role)

You are the REVIEWER for this phase. Read the latest builder block above AND review the artifact file(s) on disk: test/skills-army-hq.sh,TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl,test/ci-route.sh,test/_setup.sh. REVIEW THE WHOLE FILE, NOT JUST THE DIFF (GH-268): a beta test had this loop reach 'Approved' in two rounds while an independent audit of the same branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN SCOPE; say so explicitly if you find none. DECLARE IT: your review block MUST contain a literal 'swept file: yes' or 'swept file: no' line — without it a reviewer that skipped the sweep is indistinguishable in the transcript from one that did it and found nothing, which is exactly how those 20 issues stayed invisible.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Append a review block: `### Round N · Reviewer · agy` followed by your assessment.
2. If changes needed: add `**Verdict:** Changes requested`, update the `NEXT:` line to exactly `NEXT: codex (Builder)`, then: /Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06/bin/tick release MARATHON-GH-1623-SKILLS-ARMY-HQ-WRAPPER-TURN --agent agy --to codex
3. If satisfied: add `**Verdict:** Approved`, set `STATUS: Approved`, then: /Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06/bin/tick done MARATHON-GH-1623-SKILLS-ARMY-HQ-WRAPPER-TURN --agent agy
3a. GATE EVIDENCE (GH-1428): this phase's gate (`bash test/skills-army-hq.sh`) is not a focused file-only command, so it runs only in the harness after your turn — do NOT run it. Declare a literal `gate run: no — harness gate` line in your review block.
4. Use this exact tick binary (run it from any directory) for all token operations: /Users/noelsaw/Documents/GH Repos/XYZ-forge-jog-gh1623-exec-2026-12-06/bin/tick
   Edit ONLY marathon-system/gh-1623-skills-army-hq-wrapper/RELAY.md (your review block + STATUS). Do NOT edit the artifact yourself — request changes instead. Do NOT run git.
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

- `test/skills-army-hq.sh` reports an environment fault on stderr and exits 3 when its PATH-selected `python3` cannot import pytest. The diagnostic names the interpreter and gives the dependency install command. The gate already makes its GH-1627 interpreter selection through PATH. A healthy interpreter still executes the dedicated pytest file.
- `TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl` retains the manual decision probes. The extracted baseline guard returned 0 without dispatching pytest under a `python3 -I -S` shim. The candidate returned 3 under the same conditions. A stub that accepted the import confirmed dispatch to `-m pytest test/test_deploy_skills.py` and propagation of both zero and nonzero statuses. `bash -n test/skills-army-hq.sh` passed.
- Applied the acceptance criteria in the launched relay brief, using the explicit fail-closed option.

unverified: whole-wrapper run in a disposable clone and real pytest suite execution — the relay reserves `bash test/skills-army-hq.sh` for the harness gate.
unverified: `bash test/gh251-validate-pytest-skip.sh` — the relay scope prohibits running that suite.

### Round 1 · Reviewer · agy

swept file: yes
gate run: no — harness gate

#### Whole-file sweep & verification
- **`test/skills-army-hq.sh` (lines 1–15, full file swept):**
  - Executable bit intact (`-rwxr-xr-x`); `bash -n test/skills-army-hq.sh` (exit 0) and `shellcheck test/skills-army-hq.sh` (exit 0) both pass with zero warnings.
  - Stale GH-251 named-skip comment and `exit 0` are removed; lines 10–14 fail closed with `ENVIRONMENT FAULT` on stderr naming the interpreter (`$(command -v python3 || echo unavailable)`) and `python3 -m pip install -r requirements-dev.txt` (verified `requirements-dev.txt` exists at repo root and lists `pytest`), exiting 3 (matching `validate.sh:1065`). Happy path (`exec python3 -m pytest "$PYTEST_FILE"`, line 15) and missing-file guard (line 9, exit 1) are unchanged.
  - Direct fail-closed handling satisfies the brief's acceptance criteria (the GH-1627 venv fallback is explicitly an alternative, and `validate.sh:1054-1061` already prepends `~/.cache/xyz-forge-test-venv/bin` to `PATH` before running registered suites).
  - Isolated copy probes in `$TMPDIR` (`.relay-scratch/tmp/probe.*` with copied wrapper + dummy `test_deploy_skills.py`):
    - `python3 -I -S` shim (cannot import `pytest`): `rc=3`, stdout empty, stderr `ENVIRONMENT FAULT: skills-army-hq.sh requires pytest, but python3 (<probe>/bin_nopytest/python3) cannot import it. Install the gate dependencies with: python3 -m pip install -r requirements-dev.txt`.
    - `python3` absent from `PATH` (`PATH="$PROBE/bin_nopy:/bin"` with symlinked `dirname`): `rc=3`, stdout empty, stderr `ENVIRONMENT FAULT: skills-army-hq.sh requires pytest, but python3 (unavailable) cannot import it. Install the gate dependencies with: python3 -m pip install -r requirements-dev.txt`.
    - Stub `python3` accepting `import pytest` (exit 0 and exit 7): dispatched `["-m", "pytest", "<probe>/suite/test_deploy_skills.py"]` and propagated `rc=0` and `rc=7` respectively.
    - Missing `test_deploy_skills.py`: `rc=1`, stderr `  FAIL: test_deploy_skills.py not found beside this wrapper`.
- **`TESTS-RESULTS/2026-12-05+GH-1623/provenance.jsonl` (lines 1–4, full file swept):**
  - 4 valid JSONL records parsed cleanly via `json.loads`; last record has `"result": "PASS"`.
  - Candidate SHA-256 (`cac29902b03fbb43856f04a54c75a2235cf578253ac5d03957c2498e944d8ce5`) matches `shasum -a 256 test/skills-army-hq.sh`; baseline red-control SHA-256 (`68fb0986954e38666a25d55cb7134a726fa2cce0ac21eff87170bfaace5a3aab`) matches the pre-fix wrapper text.
  - No machine paths leaked (`<scratch>/python3` and relative `test/test_deploy_skills.py` used).
  - No new test suite or gate added (GH-831 compliant).
- **`test/ci-route.sh` (lines 1–484) and `test/_setup.sh` (lines 1–177) (untouched auto-included files, full files swept):**
  - Both files are untouched by this phase and unaffected by the wrapper's fail-closed guard (`test/skills-army-hq.sh` does not source `test/_setup.sh`, and `test/ci-route.sh` tests path/subsystem routing only).
  - Pre-existing `[Nit]` (optional, out of GH-1623 scope and not approved for edit in the capture contract): `test/ci-route.sh:198-200` temporarily `mv`s the live `$ROOT/test/skills-army-hq.sh` into `$WORK/skills-army-hq.sh.stash` to simulate deletion (potential parallel-pool hazard with `skills-army-hq.sh` if run concurrently), and `test/ci-route.sh:190` duplicates `expect_tier` from line 191 rather than calling `expect_route`. No defects found in `test/_setup.sh`.
- **Unverified claims:** Live execution of `bash test/skills-army-hq.sh` against real `test/test_deploy_skills.py` (reserved for the harness gate after this turn) and `bash test/gh251-validate-pytest-skip.sh` are `[Unverified — needs clone run]`.

**Verdict:** Approved

relay closed, no further turn needed

### Attestation · relay-drive — 2026-12-06T07:35:51Z
task: MARATHON-GH-1623-SKILLS-ARMY-HQ-WRAPPER-TURN
reviewer: agy
status: Approved
reviewed-head: 7cad7ae0fd3202aefd63ad788d7329e272086fa2
added-range: 13409+3821
added-sha256: d6466e898a9672699f5ac25e7ff4cc5eeca65153cf28c7c37af3a4086aa2e071
config-sha256: f72265bb4bc8c5e8b46a865533afe172389dacff21ec1046e1ecdc3573461e5a
gate-run: no
