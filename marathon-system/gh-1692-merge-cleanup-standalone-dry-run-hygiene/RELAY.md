# Marathon Phase gh-1692-merge-cleanup-standalone-dry-run-hygiene
STATUS: Approved
NEXT: agy (Reviewer)

<!-- marathon-drive: task=MARATHON-GH-1692-MERGE-CLEANUP-STANDALONE-DRY-RUN-HYGIENE-TURN builder=codex reviewer=agy round-cap=9 -->

## Phase Brief

# Marathon preflight packet — gh-1692-merge-cleanup-standalone-dry-run-hygiene

- Generated: 2026-11-29T06:20:36Z
- Mode: gh-bundle
- Sources: /Users/noelsaw/flywheel-runC-exec/PROJECT/2-WORKING/GH-1692-MERGE-CLEANUP-STANDALONE-DRY-RUN-HYGIENE.md 
- Target root: /Users/noelsaw/flywheel-runC-exec (development @ 99d99edc0)
- Suggested branch: `marathon/gh-1692-merge-cleanup-standalone-dry-run-hygiene-2026-11-29` (branch_ready=false — carve-out: risk=1/independent zone, proceed on the current branch without asking)
- Verdict: ready
- Source issue state: OPEN.
- Gate: `bash test/gh436-merge-cleanup.sh`

- Artifacts: skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,test/gh436-merge-cleanup.py,test/gh549-work-events.sh
- Suggested turn budget: `turn_timeout_s: 1800` in this phase's MARATHON.yaml entry (≈ 5302 LOC across 3 artifact(s) — over the 900s default, so it needs headroom). marathon.sh reads that field and applies it to the phase; the value is a starting point, not a measurement.
- Auto-included covering tests/helpers: test/gh549-work-events.sh

This packet is the producer's output. The orchestrator launches the run; the planner does not
(GUIDING-PRINCIPLES.md §8).

## Acceptance criteria — the build is DONE when these hold
*Inlined verbatim from `/Users/noelsaw/flywheel-runC-exec/PROJECT/2-WORKING/GH-1692-MERGE-CLEANUP-STANDALONE-DRY-RUN-HYGIENE.md` (its `## Acceptance` section, 3 criterion(a)). Continuation lines included; if a
criterion here reads as a fragment, that is the source text, not a truncation.*
*Verified against [issue #1692](https://github.com/HiQS-Labs/XYZ-forge/issues/1692) — 3/3 criteria copied verbatim from issue #1692.*
- [ ] A standalone dry run leaves `.git/info/exclude` byte-identical.
- [ ] `--execute` still adds the entry once, idempotently.
- [ ] The red-then-green proof is in `test/gh436-merge-cleanup.sh`, with no new suite.

## Scope lock — builder, do exactly this and nothing else
- Edit ONLY: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,test/gh436-merge-cleanup.py,test/gh549-work-events.sh` (plus the relay file). Any other edit is reverted and FAILS the turn.
- Do NOT run ANY test or gate yourself — not `bash test/gh436-merge-cleanup.sh`, and NOT `test/gh549-work-events.sh` either. Those tests create temporary git fixtures/files inside your isolated worktree, which containment treats as off-lane edits and can discard your whole turn. Read them as specs instead; the harness runs the real gate after your turn, outside the worktree.
- Do NOT analyze the roadmap, file issues, or refactor adjacent code. Implement the acceptance criteria above — nothing more.

## Suggested marathon-drive.sh invocation

```bash
XYZ_HARNESS_CONTEXT=swarm XYZ_SESSION_ID=gh-1692-merge-cleanup-standalone-dry-run-hygiene RELAY_WORKTREE_ISOLATION=1 relay-automation/marathon-drive.sh \
  --phase-brief <packet>/packet.md \
  --reviewer agy \
  --builder codex \
  --artifact skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,test/gh436-merge-cleanup.py,test/gh549-work-events.sh \
  --pre-advance-cmd 'bash test/gh436-merge-cleanup.sh' \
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
1. Implement the brief by creating/editing the artifact file(s): skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,test/gh436-merge-cleanup.py,test/gh549-work-events.sh
2. Append a build block to this relay file: `### Round N · Builder · codex` summarizing what you did (files touched, key decisions).
   If a verification the brief asks for could not run (e.g. your sandbox denied a local service), put it on its own line: `unverified: <what> — <why>` (GH-1428).
3. Use this exact tick binary (run it from any directory): /Users/noelsaw/flywheel-runC-exec/bin/tick
   - /Users/noelsaw/flywheel-runC-exec/bin/tick claim MARATHON-GH-1692-MERGE-CLEANUP-STANDALONE-DRY-RUN-HYGIENE-TURN --agent codex --paths "marathon-system/gh-1692-merge-cleanup-standalone-dry-run-hygiene/RELAY.md,skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,test/gh436-merge-cleanup.py,test/gh549-work-events.sh"
   - /Users/noelsaw/flywheel-runC-exec/bin/tick ping MARATHON-GH-1692-MERGE-CLEANUP-STANDALONE-DRY-RUN-HYGIENE-TURN --agent codex
   - /Users/noelsaw/flywheel-runC-exec/bin/tick release MARATHON-GH-1692-MERGE-CLEANUP-STANDALONE-DRY-RUN-HYGIENE-TURN --agent codex --to agy
4. Edit ONLY these paths: marathon-system/gh-1692-merge-cleanup-standalone-dry-run-hygiene/RELAY.md and skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,test/gh436-merge-cleanup.py,test/gh549-work-events.sh. Do NOT run git. Do NOT touch any other file — the harness commits for you.
5. HAND OFF EXPLICITLY (GH-268): after releasing the token, end your turn by naming who acts next —
   "handing off to agy — agy, take your turn." A turn that ends without that line
   leaves a human guessing whether the relay is waiting on them or has stalled. Do this EVERY round,
   not just the first. ALSO, you MUST update the `NEXT:` line at the top of this file to exactly: `NEXT: agy (Reviewer)`

---

▶ TAKE YOUR TURN (agy — REVIEWER role)

You are the REVIEWER for this phase. Read the latest builder block above AND review the artifact file(s) on disk: skills/2-daily/merge-cleanup/scripts/merge_cleanup.py,test/gh436-merge-cleanup.py,test/gh549-work-events.sh. REVIEW THE WHOLE FILE, NOT JUST THE DIFF (GH-268): a beta test had this loop reach 'Approved' in two rounds while an independent audit of the same branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN SCOPE; say so explicitly if you find none. DECLARE IT: your review block MUST contain a literal 'swept file: yes' or 'swept file: no' line — without it a reviewer that skipped the sweep is indistinguishable in the transcript from one that did it and found nothing, which is exactly how those 20 issues stayed invisible.
APPEND-ONLY FILE (GH-529 attestation): add your block at the END and never delete, reorder, or rewrite any existing content — the terminal attestation refuses the approval if any byte above your block changed, even a tidy-up.
1. Append a review block: `### Round N · Reviewer · agy` followed by your assessment.
2. If changes needed: add `**Verdict:** Changes requested`, update the `NEXT:` line to exactly `NEXT: codex (Builder)`, then: /Users/noelsaw/flywheel-runC-exec/bin/tick release MARATHON-GH-1692-MERGE-CLEANUP-STANDALONE-DRY-RUN-HYGIENE-TURN --agent agy --to codex
3. If satisfied: add `**Verdict:** Approved`, set `STATUS: Approved`, then: /Users/noelsaw/flywheel-runC-exec/bin/tick done MARATHON-GH-1692-MERGE-CLEANUP-STANDALONE-DRY-RUN-HYGIENE-TURN --agent agy
3a. GATE EVIDENCE (GH-1428): this phase's gate (`bash test/gh436-merge-cleanup.sh`) is not a focused file-only command, so it runs only in the harness after your turn — do NOT run it. Declare a literal `gate run: no — harness gate` line in your review block.
4. Use this exact tick binary (run it from any directory) for all token operations: /Users/noelsaw/flywheel-runC-exec/bin/tick
   Edit ONLY marathon-system/gh-1692-merge-cleanup-standalone-dry-run-hygiene/RELAY.md (your review block + STATUS). Do NOT edit the artifact yourself — request changes instead. Do NOT run git.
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

- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` passes the existing dry-run flag to the standalone ignore preflight. The preflight still checks for tracked records, checks existing ignore rules and resolves the exclude path. A dry run logs the proposed addition and returns before creating directories or opening the file for writing. Execute retains the append and post-write ignore check.
- `test/gh436-merge-cleanup.py` exercises the CLI entry point with a temporary repo and a seeded exclude file without a final newline. The dry-run byte comparison is the regression assertion against the old unconditional append. Two execute invocations check that exactly one ignore entry is added.
- Verified that both edited Python files parse. Inspected the merge-cleanup assertions in `test/gh549-work-events.sh`; they cover work-event emission and ordering and required no edit.

unverified: `bash test/gh436-merge-cleanup.sh` and the runtime red/green result — this relay reserves test execution for the harness.

### Round 1 · Reviewer · agy

swept file: yes
gate run: no — harness gate

Reviewed all three artifact files in full (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` 3695 lines, `test/gh436-merge-cleanup.py` 1637 lines, `test/gh549-work-events.sh` 1515 lines) against the three GH-1692 acceptance criteria:

1. **Standalone dry-run preserves `.git/info/exclude` byte-identically:** `main()` passes `dry_run=dry_run` (`not args.execute`, `:3058`) into `ensure_tick_ignored(primary_repo, dry_run=dry_run)` (`:3080`). Inside `ensure_tick_ignored` (`:1642-1676`), tracked-record refusal (`ls-files`), existing-ignore detection (`check-ignore`), and exclude-path resolution (`rev-parse --git-path info/exclude`) still execute; when `dry_run` is `True`, it logs `"standalone: would add /.tick/ to {path} ..."` and returns `None` (`:1663-1665`) before creating directories or opening the file. No other path in `merge_cleanup.py` writes `info/exclude`, and no other active caller invokes `ensure_tick_ignored`.
2. **`--execute` adds `/.tick/` once, idempotently:** Under `dry_run=False`, `ensure_tick_ignored` preserves existing bytes (adding a leading newline only when the file is non-empty and lacks one), appends `/.tick/\n`, and re-verifies `git check-ignore -q .tick/merge-cleanup/` (`:1666-1676`). On repeat `--execute` runs, `check-ignore` returns `0` at `:1655` and returns `None` without reopening or mutating the file.
3. **Regression coverage in `test/gh436-merge-cleanup.sh` (no new suite):** `test/gh436-merge-cleanup.sh` execs `test/gh436-merge-cleanup.py`, where `TestMergeCleanupOrchestration.test_standalone_preview_preserves_exclude_and_execute_adds_rule_once` (`:415-439`) isolates `core.excludesFile` to `os.devnull`, seeds `.git/info/exclude` with `b"*.local"` (no trailing newline), drives `merge_cleanup.main()` with real `ensure_tick_ignored` and `run_git`, verifies byte-identity and the `"would add /.tick/"` log on `--standalone --prs 42` dry run (which fails on pre-fix unconditional append), and runs `--scan-only --execute` twice to assert `b"*.local\n/.tick/\n"` both times.
4. **Read-only probes & whole-file sweep:** Verified `ast.parse(..., feature_version=(3, 9))` passes on both edited Python files and the AST ordering assertions in `test/gh549-work-events.sh:622-655` still hold (`execute_pr_merge:2732 < landing_fast_forward:2749 < run_post_merge_reconcile:2757 < emit_pr_merged:2766 < commit_and_push_phase5_writes:2767`). No blocking or actionable pre-existing defects found in the swept files within scope. Runtime execution of `bash test/gh436-merge-cleanup.sh` is deferred to the harness gate.

**Verdict:** Approved

### Attestation · relay-drive — 2026-11-29T06:27:56Z
task: MARATHON-GH-1692-MERGE-CLEANUP-STANDALONE-DRY-RUN-HYGIENE-TURN
reviewer: agy
status: Approved
reviewed-head: 45276494fa5396e9568af8563376279023c2b240
added-range: 12530+2668
added-sha256: 24a3525c9fd1c9e71fa073edd9f55381ce197839cdf1f10f63048bec77aa92d6
config-sha256: 6ae52d3d48d8cc375774babcc10a8548a8d8b952b5ea439a12a96f6844b4e54f
gate-run: no
