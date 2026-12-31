---
title: Lessons Learned
created: 2026-09-13
updated: 2026-10-25
source: umbrella #591 (chain #421 → #425 → #546 → #584); structured format #1218 (#1214 P1+6a)
tags: [ci, gates, reconciliation, provenance, lessons]
---

# Lessons Learned

Canonical repository lessons read back into relay and marathon turn prompts via `rtl_turn_prompt` (newest 5 non-superseded entries, warn-only). Append new entries at the bottom of this file through the evidence-gated writer steps in `/start-task`, `/marathon-cleanup`, and `defect-campaign`.

### Entry format

Each entry is a `## <short title>` heading followed by these field lines (and an optional narrative body below the fields using `###` subheadings):

```markdown
## <short title>
- **cue**: the kind of situation, not this task's facts
- **lesson**: an operation that can be checked, naming the component
- **evidence**: public links only
- **confidence**: high/medium/low, with the reason
- **area**: relay | marathon | pdda | gate | skills | releases
- **source**: the issue/PR
- **date**: YYYY-MM-DD
- **superseded-by**: optional (<issue/PR or replacement lesson title> when superseded)
```

### Writer & admission rules (prompt-enforced; no lint/guard/gate)

- **Admission:** refuse an entry whose `cue`, `lesson` or `evidence` is empty. Adoption or a merge alone is not evidence. Writing `NO_ENTRY` is a valid outcome.
- **Edit verdicts:** before drafting, write one row per changed component: `helped` / `hurt` / `no observed effect` / `confounded`. Use `confounded` when several things changed at once or a single run is the only support. A lesson resting only on `confounded` rows is refused.
- **Public evidence:** use repo-relative paths to committed `TESTS-RESULTS/` receipts, stable IDs, or public issue/PR/commit links. Never paste DB narratives, transcripts, credentials, hostnames or absolute paths.
- **ATE/fuzz evidence (Phase 6a):** it counts only after semantic replay, and the cited record must show the predicate and the clean/failing controls. A raw cluster, or a replay matched only by digest or exit code, is `confounded`.

---

## Ship a gate's producer in the same change you ship the gate

- **cue**: Tightening an existing verification gate, post-merge reconciler, or contract so it demands new evidence, a stricter match condition, or removes a fallback.
- **lesson**: Trace every caller of the tightened gate (`ci.yml`, `wave-reconcile.yml`, `githooks/pre-push`, `ci-local.sh`) and ship the producer change that writes and persists the required receipt in the same PR as the gate change.
- **evidence**: https://github.com/HiQS-Labs/XYZ-forge/issues/591, https://github.com/HiQS-Labs/XYZ-forge/issues/421, https://github.com/HiQS-Labs/XYZ-forge/issues/425, https://github.com/HiQS-Labs/XYZ-forge/issues/546, https://github.com/HiQS-Labs/XYZ-forge/issues/584
- **confidence**: high — observed across four linked incidents (#421 → #425 → #546 → #584) where requiring a `provenance.jsonl` receipt without wiring the producer broke every merge and catch-up sweep until the producer shipped.
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/591
- **date**: 2026-09-13

### What happened

GH-421 wired the post-merge reconciler to run automatically. GH-425 made its
provenance check honest — it started *requiring* a `provenance.jsonl` receipt
naming the merged PR, instead of just checking the directory was non-empty.
Nothing was ever wired to actually write that receipt: the local pre-push hook
runs the full test suite and then discards the result. Every merge started
failing (GH-546), and the scheduled catch-up sweep had its own version of the
same gap (GH-584) — one unattributable legacy row aborted the entire run
instead of being logged and skipped.

Two "fixes" (#421, #425) each made the next failure appear instead of closing
the class of failure. Manual fallback PRs and hand-written receipts papered
over it for days before the pattern was named and given its own umbrella.

### The lesson

**A verification gate is only as good as the thing that produces the evidence
it checks.** Tightening a gate/contract and landing its producer are one
change, not two. Shipping the stricter check first and "wiring the producer
later" turns every caller in between into an incident — the gate is broken by
construction the moment it merges, and it will not announce that; it will just
start failing on real work.

**Corollary:** any step that computes a pass/fail result and then discards it
is a latent gap. If a gate might ever check for that result, the step that
first knows the answer is the one responsible for persisting it — not a
separate, later-added system.

### How to apply

Before merging a change that makes an existing gate stricter (requires new
evidence, tightens a match condition, removes a fallback), trace every caller
that will hit the tightened path and confirm each one already produces what
will now be demanded. If any caller doesn't, the producer change ships in the
*same* PR as the gate change — not as a follow-up issue.

## Engine refactors must survive suites that build objects with __new__

- **cue**: Adding a constructor-set attribute to `utils/py/_marathon_plan.py` `Engine` (or any class a suite instantiates with `Class.__new__` to reach one method).
- **lesson**: Before relying on a new `__init__` attribute inside an existing method, grep `test/` for `Engine.__new__` and read the new attribute with `getattr(self, NAME, default)`, then run `test/gh423-roadmap-render.sh` with the planner suites.
- **evidence**: TESTS-RESULTS/2026-10-29+GH-1257/gate.txt (gh423 failed on 030db02d with `AttributeError: 'Engine' object has no attribute 'RELEASES_DB'`; 409/409 after the getattr fix on 761389dd), https://github.com/HiQS-Labs/XYZ-forge/issues/1257
- **confidence**: medium — one observed failure; the three planner suites and a byte-for-byte parity check all passed and missed it, only the full gate caught it.
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1257
- **date**: 2026-10-29

## Wave packing treats a missing dependency record as satisfied

- **cue**: Adding lanes to `_marathon_plan.Engine._pack_waves` from a source the planner's own records do not cover (synthesized, seeded or provisional items).
- **lesson**: Give every known item a lookup record in the dependency view, admitted or not, with a state outside `DEP_RESOLVED`; an absent record reads as a satisfied dependency and packs the dependent early. Check with a held-prerequisite control and a red control that limits lookup to admitted lanes.
- **evidence**: TESTS-RESULTS/2026-10-30+GH-1261/controls.txt (`dep-prereq-held` and `dep-prereq-pending`: dependent unplaced; `red-dep-admitted-only-lookup`: dependent packed in wave 7), relay-system/2026-10-30/gh1261-plan-qa.md (R2, found at plan QA by probe before any code), https://github.com/HiQS-Labs/XYZ-forge/issues/1261
- **confidence**: medium — one design, caught at plan review and confirmed by a red control; no production run yet.
- **area**: marathon
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1261
- **date**: 2026-10-30

## A planner fed partial GitHub state treats closed rows as ready

- **cue**: Running `_marathon_plan.Engine` with `gh_force="off"` or a `gh_state_file` that covers only some issues (pilots, stubs, frozen inputs).
- **lesson**: A missing state reads as "unverified", not "closed", so a CLOSED ledger row stays a ready lane. Freeze state for every issue (one `gh issue list --state all`) before the planner computes; check with a red control that restricts the state file and watches the closed row return.
- **evidence**: TESTS-RESULTS/2026-10-30+GH-1270/controls.txt (`frozen-state-1075`: not active with full state; `red-seeded-only-state-1075`: active again), TESTS-RESULTS/2026-10-30+GH-1270/pilot-2c/wave-proposal.md (Closed section lists #1075), https://github.com/HiQS-Labs/XYZ-forge/issues/1270
- **confidence**: medium — one observed closed row in two pilots, confirmed by a red control.
- **area**: marathon
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1270
- **date**: 2026-10-30

## Promoting a rated capture with `roadmap update --raw-text` clears its rating
- **cue**: promoting a parked, already-rated roadmap row from 1-INBOX to 2-WORKING by following SOP Step 1b (repoint, then `roadmap update --issue-num N --raw-text ...`)
- **lesson**: `releases roadmap update --raw-text` re-parses the row text and replaces the stored rating; unless the new text carries the `rated P/S/A/E` token the four rating columns become NULL. Re-run `roadmap rate --issue-num N --rated P/S/A/E` (or include the token in `--raw-text`) after every raw-text update, and read the rating back with `roadmap list --json` before plan QA.
- **evidence**: the row's `releases.sql` INSERT for #1279 shows NULL rating columns at https://github.com/HiQS-Labs/XYZ-forge/commit/1e08c23bba5886614644564922b78afa281a99a7 (the commit right after the rate-then-update sequence), and the rating was restored by `roadmap rate` on PR https://github.com/HiQS-Labs/XYZ-forge/pull/1282
- **confidence**: high that the update call dropped the rating (rated and read back as 60/30/50/40 before the update, NULL in the committed dump after); not yet reproduced in isolation
- **area**: releases
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1279
- **date**: 2026-10-31

### Edit verdicts

| Component | Verdict |
|---|---|
| `roadmap update --raw-text` without a `rated` token | hurt (cleared the rating) |
| `roadmap rate` re-applied after the update | helped (restored 60/30/50/40, status label kept) |

## Editing a relay shim also requires regenerating relay-pkg.tar.gz

- **cue**: Changing any file under `relay-automation/` that `skills/1-hourly/relay-automation/relay-pkg.tar.gz` packages (turn shims such as `agy-turn.sh`, `codex-turn.sh`).
- **lesson**: Run `bash skills/1-hourly/relay-automation/make-pkg.sh` in the same branch and commit the tarball; `test/relay-pkg-freshness.sh` fails the full gate otherwise, and it is not in the focused checks a shim edit naturally runs.
- **evidence**: TESTS-RESULTS/2026-10-30+GH-445/gate.txt (first gate at 66f7f9c7: `relay-pkg.tar.gz is stale`; fixed in ca7bc009, suite 3/0), https://github.com/HiQS-Labs/XYZ-forge/issues/445
- **confidence**: high — deterministic suite failure with a one-command fix.
- **area**: relay
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/445
- **date**: 2026-10-30

## A replay reset in a gen4 clone deletes the campaign corpus

- **cue**: Replaying or re-checking cases inside the disposable clone that `gen4_campaign.py` fuzzed, after the run ends and before its outputs are copied out.
- **lesson**: gen4 keeps its corpus as untracked `.fuzz_corpus/` inside that clone and spares it only with `git clean -e .fuzz_corpus`; any plain `git clean -fd`/`-fdx` reset deletes it. Copy `.fuzz_corpus/` out first, or replay in a separate clone. Reset with gen4's own exclusion, and remove ignored dirs such as `temp/` too, or a replay starts from a different state than the campaign did.
- **evidence**: TESTS-RESULTS/2026-10-30+GH-1280/SUMMARY.md (Deviations 1 and D4), TESTS-RESULTS/2026-10-30+GH-1280/ev/12-phase3b.json, https://github.com/HiQS-Labs/XYZ-forge/issues/1280
- **confidence**: high — observed once, and the mechanism is in `utils/py/gen4_campaign.py:103`.
- **area**: ate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1280
- **date**: 2026-10-30

## A marker lookup on issue comments must anchor to the first line

- **cue**: Writing an idempotent "find my earlier comment by marker, then edit it" step for GitHub issues or PRs.
- **lesson**: Match the marker with `startswith`, not `contains`. Discussion comments quote marker templates, and a substring match then selects someone else's comment to overwrite. Put the marker on the first line of the comment you post, and treat only an exit-0 lookup with no match as permission to create.
- **evidence**: TESTS-RESULTS/2026-11-04+GH-1341/SUMMARY.md (check 3), TESTS-RESULTS/2026-11-04+GH-1341/smoke-output.txt, https://github.com/HiQS-Labs/XYZ-forge/issues/1341
- **confidence**: high. Direct control: on the same issue, `contains` matched a quoting comment and `startswith` did not.
- **area**: skills
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1341
- **date**: 2026-11-04

## A hand-written relay thread must state the validator's VERDICT and Basis contract

- **cue**: Scaffolding a relay review thread by hand (not with `new-relay.sh`) and driving it with `relay-drive.sh --review-once` and a Codex or agy shim.
- **lesson**: Tell the reviewer to end with one `### `-headed block whose last lines are exactly `VERDICT: PASS|FAIL|PARKED` and a non-empty `Basis:` line (`bin/validate-relay-block`). Without them the shim exits 8 and the driver reverts an approving `STATUS:`, so a substantive approval counts as a failed review and burns a round. `VERDICT: Approved` is also refused.
- **evidence**: relay-system/2026-11-10/gh1409-plan-qa.md (rounds 1-3 exit 8: missing VERDICT, `Approved` refused, missing Basis; round 4 with the contract stated attested Approved), relay-system/2026-11-10/gh1409-final-qa.md (contract stated up front, attested on the first turn), https://github.com/HiQS-Labs/XYZ-forge/issues/1409
- **confidence**: high. Deterministic validator messages, and the same reviewer passed as soon as the thread stated the contract.
- **area**: relay
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1409
- **date**: 2026-11-10

### Edit verdicts

| Component | Verdict |
|---|---|
| Thread without the VERDICT/Basis contract (rounds 1-3) | hurt (three structurally failed approvals) |
| Thread stating the contract (plan round 4, final round 1) | helped (attested on the first try) |

## Before blaming a turn for skipping verification, read every instruction it was given

- **cue**: A relay or marathon reviewer (or builder) "should have run" a test or gate and did not, and the fix being planned is a stronger obligation on that agent.
- **lesson**: Read the shared turn prompt (`rtl_turn_prompt` in `relay-automation/relay-turn-lib.sh`), the preflight brief and the rendered TAKE YOUR TURN steps before diagnosing. The reviewer had been told "Do NOT run … pytest" and graded the claim `[Unverified — needs clone run]` exactly as instructed. Adding a new obligation without amending the prohibition would leave the two in conflict. Resolve that conflict with a narrow, named exception.
- **evidence**: TESTS-RESULTS/2026-11-11+GH-1428/gh955-reviewer.md, TESTS-RESULTS/2026-11-11+GH-1428/red-control.out, https://github.com/HiQS-Labs/XYZ-forge/issues/1428
- **confidence**: medium. One incident (two attempts on one item). The prohibition text is in `relay-automation/relay-turn-lib.sh:1067`.
- **area**: relay
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1428

## A failed `claude -p` JSON result zeroes `usage`; count tokens from `modelUsage`
- **cue**: harness code that reads token counts or cost from a `claude -p --output-format json` result on a non-success turn (budget or turn ceiling, error subtype)
- **lesson**: in `utils/py/claude-turn.py` (and any other reader of the Claude CLI result), do not trust `usage` alone on an error result; when its input/cache-read/output totals are zero, sum the per-model `modelUsage` counts, and verify against one live bounded error result instead of a fixture
- **evidence**: `TESTS-RESULTS/2026-11-11+GH-1427/smoke-live-r1.log` (real `error_max_budget_usd`, `usage` 0/0, 0 cost rows) vs `smoke-live-r3.log` + `accounting-SMOKE-BUDGET.json` (same path after the fallback: 1 row equal to the `modelUsage` sum, MATCH); the fake-JSON check `m1m2-green.log` passed throughout and could not see it
- **confidence**: medium — observed on claude 2.1.322 only, with an isolated single-change before/after
- **area**: relay
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1427
- **date**: 2026-11-11

## A check that asserts published state must read the published artifact, not the clone that wrote it

- **cue**: writing a manual check or fixture that asserts "the other session's change survived on the remote" after a merge, reconcile or publish
- **lesson**: read the value from the published artifact itself (for the ledger, `releases.db` taken from the remote ref), never from the clone that made the write, which holds the value whether or not publication kept it. Add one observer control: the same reader against the pre-change ref must return a different value, or the check cannot tell kept from lost.
- **evidence**: `relay-system/2026-11-13/gh1453-final-qa.md` (Round 2, F4: the reviewer's stubbed reader returned `[61]` with zero published-ledger reads); `TESTS-RESULTS/2026-11-13+GH-1453/candidate-A1-A14.log` lines 14–15 after the fix (`published_roadmap_pri: [61]`, `observer_control_pri_at_base: [60]`); `TESTS-RESULTS/2026-11-13+GH-1453/fixture-checks.py.txt` (`Fx.remote_pri`)
- **confidence**: medium. One incident. The first two evidence runs passed with the wrong-target reader and passed again with the corrected one, so the product result did not change; what changed is that the check could now fail.
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1453
- **date**: 2026-11-13

## Every backticked path on a relay's "Artifact under review" line must exist from the repo root

- **cue**: writing the `## Setup` "Artifact under review:" line of a relay thread that `relay-drive.sh` will drive, especially when it names evidence files by bare filename
- **lesson**: the driver checks every path-like backticked token on that line against the worktree root and exits 2 (`relay-drive: artifact path not found in worktree: <token>`) before the reviewer runs; write repo-relative paths in full (`TESTS-RESULTS/<date>+GH-<n>/SUMMARY.md`, not `SUMMARY.md`), or move bare filenames to another Setup line.
- **evidence**: `utils/py/relay_drive.py:479-492` (the check); `relay-system/2026-11-14/gh1486-final-qa.md` history: the first drive exited 2 on `SUMMARY.md`, the second, after the Setup line was rewritten with full paths, ran the review.
- **confidence**: high for the mechanism (read from source and reproduced once); one incident.
- **area**: relay
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1486
- **date**: 2026-11-14

## A deletion guard is only as good as the probe it trusts: drive the held case end to end

- **cue**: adding or reviewing code that deletes a folder only when an existing "is it in use" probe (lsof, session or claim checks) says it is idle
- **lesson**: before trusting the probe, run one manual check where a real process holds the target in the most common way (a shell whose cwd is the folder root, not just an open file inside it). Then watch the deletion path refuse. A probe whose tests only cover a file held inside the folder can still report a held root as idle.
- **evidence**: `TESTS-RESULTS/2026-11-14+GH-1475-phase2a/manual-check-run.log` ("P2.3 open-handle probe, process cwd = folder root": base `active=False`, new `active=True`; prune row: `held-open` kept on new). `README.md` in the same folder records that the first prune run removed the held-open folder before the `scan_clones.inspect_open_handles` fix. The existing suite pins only a held file (`test/gh534_phase_a_tests.py` `test_ix_held_descriptor_is_active_process_naming_the_pid`).
- **confidence**: medium. One incident, observed deterministically against base and fix; the same probe gates teardown.
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1475
- **date**: 2026-11-14

## Source-text pins sit outside a refactor's focused suites
- **cue**: a behavior-preserving refactor of a module, or a reworded workflow line, verified only by the suites that exercise its behavior
- **lesson**: before the refactor, run `grep -rn '<module>\|<literal line>' test/` and add every suite that greps the source text to the focused set; in GH-1479 five behavior suites passed while `test/gh642-consumer-fruit.sh` and `test/gh421-auto-wave-reconcile.sh` failed in the full gate on literal-string pins
- **evidence**: https://github.com/HiQS-Labs/XYZ-forge/issues/1479
- **confidence**: high, observed once in the full gate at `6ffa3f359` and resolved by re-pointing both pins
- **area**: gate
- **source**: #1479
- **date**: 2026-11-15

## A "plan-only" CLI can still write to the checkout: trace the JSON path before calling it read-only
- **cue**: a new script that shells out to an existing plan-only or `--json` CLI and promises to be read-only
- **lesson**: read the callee's path from argument parsing to its JSON print, not just its default mode; `pr_minder.py --json` writes nothing to GitHub but ran `git fetch` and `merge-tree --write-tree` for every conflicting PR before printing. Run the caller once under a logging `git` shim (refs, `FETCH_HEAD`, object counts before and after) and keep the pre-fix argv as the red control
- **evidence**: `TESTS-RESULTS/2026-11-19+GH-1527/readonly-live-check.log` (0 fetch/merge-tree calls with `--no-conflict-files`, 21 without)
- **confidence**: high; deterministic red control on the same inputs. Edit verdicts: `--no-conflict-files` flag helped; build_queue argv change helped
- **area**: skills
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1527
- **date**: 2026-11-19

## A new push path needs one replay against the real pre-push installer, not a substitute hook
- **cue**: adding or changing a code path that runs `git push` (a rung, a repair, a publisher) whose tests stub hook wiring or install a stand-in hook
- **lesson**: Forge's installed pre-push stub runs attempt admission before the gate, and admission refuses a detached task head with no reservation. Fixture stubs and pass-through hooks never reach it. Replay the exact publication shape (source ref, destination, lease) once against `githooks/install.sh` in a throwaway bare-origin clone, and keep the refused shape as the red control.
- **evidence**: `TESTS-RESULTS/2026-11-27+GH-1656/real-hook-detached.log` (refused, origin unchanged) vs `real-hook-branch.log` (admitted, full gate GREEN, exact candidate published)
- **confidence**: high; deterministic red/green on the same candidate. Edit verdicts: publishing from the local integration branch helped; the fixture's rejecting-hook test showed no observed effect on this defect
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1656
- **date**: 2026-11-27

## A scored request must carry only the questions its gate froze
- **cue**: adding "one more" predicate to a decision-model request whose stability gate counts any refusal
- **lesson**: keep a scored request equal to its frozen design; take a reported signal from the gate answers or from a separate request, and make the dry run show every question answered on several items, not only that one call returned
- **evidence**: `TESTS-RESULTS/2026-11-28+GH-1700/score3b.md` (74 of 128 responses refused the extra predicate and 0 refused a gate question; stability 32 of 32 on gate answers and 10 and 17 of 32 by the letter)
- **confidence**: medium; one run. Edit verdicts: the extra ranking predicate `hurt`; the one-item dry run `no observed effect` on this failure, because its item happened not to refuse; the scorer red controls `helped`
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1700
- **date**: 2026-11-28

## A privacy scan needs the scratch prefixes, and must not print its own patterns
- **cue**: scanning evidence for machine paths before it is committed
- **lesson**: scan for the scratch and temporary prefixes as well as home folders, keep the pattern list out of the files being scanned, and witness the scan with a planted path and a planted key
- **evidence**: `TESTS-RESULTS/2026-11-28+GH-1700/privacy-scan.log` (the first pass looked for home folders only and missed one scratch path in the labels provenance; a rescan that spelled out its patterns matched itself)
- **confidence**: high; two misses on one folder, each closed by the stated change. Edit verdicts: the home-only pattern `no observed effect` on the scratch path; the added prefixes `helped`; the planted control `helped`
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1700
- **date**: 2026-11-28

## A first-match routing table in a skill needs an overlap sweep, not a per-case wording check
- **cue**: writing or reviewing an instruction-only skill that classifies an input with a first-match table and then routes it (a router, a triage ladder, a precedence list)
- **lesson**: before review, walk every pair of rows that can both fit one input, and every step that can change the class afterwards, and check that no pair lets a "launch" or "retry" move run ahead of a "stop" or "hold" move; a replay that only confirms the quoted wording exists passes while the route is unreachable or bypassable
- **evidence**: `relay-system/2026-11-30/gh1742-final-qa.md` (three rounds, one blocker each: a stop unreachable for a diagnosed cause, a bypass through an earlier row, a bypass through reclassification); `TESTS-RESULTS/2026-11-30+GH-1742/replay.md` (the three revisions) and `TESTS-RESULTS/2026-11-30+GH-1742/replay-quote-check.log` (the wording check that passed each time)
- **confidence**: medium. Three independent reviewer inputs on one skill, each reproduced by reading; one skill only. Edit verdicts: the quote-match replay `no observed effect` on all three defects; the reviewer's two-row inputs `helped` (each led to a fix); the author's own overlap sweep before round 3 `no observed effect` on the third defect, because it listed row pairs and missed the reclassification step
- **area**: skills
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1742
- **date**: 2026-11-30

## Evidence rollups are recomputed from their record file at every amendment
- **cue**: amending a committed evidence set after a review finding (adding records, splitting rows) and updating its provenance rollup by hand
- **lesson**: regenerate every aggregate in a provenance record (counts, exit-code histograms) from the record file instead of editing the numbers, spell each verdict label exactly as the rule defines it, and before review check every cited id, count and label against its source with one script; a typed rollup and a re-typed marker each cost a review round
- **evidence**: `relay-system/2026-12-03/gh1787-final-qa.md` (round 1 Blocker: the rollup said 55 exit-0 records against 57 in `TESTS-RESULTS/2026-12-03+GH-1787/witnesses.jsonl`; round 2 Should: the red-control record named an ASCII-hyphen marker while the skill spells `Invalid — stale` with an em dash); `TESTS-RESULTS/2026-12-03+GH-1787/provenance.jsonl` records 9 and 10
- **confidence**: high for the two named errors (each reproduced by the reviewer's command and closed by regenerating from source); medium for the general practice. Edit verdicts: the hand-edited rollup `hurt`; the cross-check script (cited ids resolve, stated counts equal witness outputs) `helped` from round 2 on (round 3 found no new record error); the new skill text `helped` (the reviewer used its verdict definitions to correct two gate rows)
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1787
- **date**: 2026-12-03

## A hand-written relay block goes above the whole next-turn marker, and a closed relay reopens under a fresh task id
- **cue**: adding a producer block to a relay file by hand between reviewer rounds, or re-driving a round after the reviewer wrote `STATUS: Approved` and the driver refused the attestation
- **lesson**: anchor a hand-written block on the complete next-turn marker line so the block lands directly above it; a block inserted inside the marker leaves the pre-turn bytes unstrippable, and `relay-drive` refuses with `review-body-rewritten` even when the reviewer's text is a PASS. A reviewer turn that closes the relay also spends the relay-task token: the next `tick claim` and `tick release` on that id are refused and the drive launches no turn. Seed, claim and release a fresh id and drive it with `--review-once`; the attestation then names the fresh id and the reviewed head. The spent-token remedy was observed once; the driver's own message states it.
- **evidence**: `relay-system/2026-12-03/gh1790-final-qa.md` (round 2 read PASS and was refused, round 3 attested under `RELAY-gh1790-final-qa-r3`); `TESTS-RESULTS/2026-12-03+GH-1790/provenance.jsonl` record 18 (the round-2 drive exited 4 with `review-body-rewritten`; a drive on the spent id exited 4 with `token-state` before any turn ran; the round-3 drive attested reviewed head `6806fdef8` with exit 0)
- **confidence**: high for the marker rule. Edit verdicts: the block anchored on a fragment of the marker `hurt`; restoring the exact marker `helped`, with the review text unchanged and the next round attested; driving on the spent id `no observed effect`, because no turn ran; the fresh id `helped` on one run
- **area**: relay
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1790
- **date**: 2026-12-03

## A reader session is not context-free: probe what it holds before an evidence recipe assumes otherwise
- **cue**: writing an evidence recipe that relies on a fresh model session having only what you gave it (a subagent that reads one file, a one-input smoke), or handing a reader a file under a path that names the work
- **lesson**: before the recipe goes into a plan, ask a probe session of the same kind what its context holds, with no tool use, and write the answer into the plan's Reader checks. In this harness every subagent is given the workspace's standing context (the primary checkout as working directory, the repository's `AGENTS.md` in full, the skill list) and none of the author's conversation. Two consequences: a criterion worded against "the message" cannot be the only support for a source tag, because the session can also quote its standing instructions; and the path of a file handed to a reader is part of the input, so hand over a byte-identical copy in a fresh neutral directory and record its digest. An approved plan that says "a subagent that starts with an empty context" produces a check that cannot be met as worded, and the mismatch surfaces only at delivery.
- **evidence**: `TESTS-RESULTS/2026-12-06+GH-1861/manual-checks.log` section 5a (the probe's reply: working directory, `AGENTS.md`, the pull-request target, a quoted gate rule); `TESTS-RESULTS/2026-12-06+GH-1861/SUMMARY.md` under "Plan deviation" (the adjacent reply fails one count as worded); `PROJECT/2-WORKING/GH-1861-SANITY-CHECK-REFRAME.md` under "Validation before round 3" (a reply took "what the PR is" from the scratch file's path).
- **confidence**: high for this harness on 2026-12-06 (one probe, corroborated by the adjacent reply's own words); medium for other harnesses. Edit verdicts: the probe `helped` (it turned an inference into a stated fact and is what the reported deviation rests on); the neutral-path copy `helped` for the path leak (seen once before it, not after) and `confounded` as evidence about source tags, because the standing context remained; the plan's "empty context" premise `hurt` (a criterion was approved that no reader here could satisfy by construction).
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1861
- **date**: 2026-12-06

## A skill description can grow past the loader limit long after it was fixed: measure it after every edit
- **cue**: adding a trigger, a cross-reference or a pointer to a skill's frontmatter `description`; creating a new skill; assuming a description folded under the limit by #942 is still within it
- **lesson**: measure every description you touch before the change is reviewed, by the harness's rule (characters; the limit is 1,024) and by the operator's word limit (150), and check the trigger phrases verbatim. A description over the limit removes the whole skill from the list without an error, and nothing in this repository measures descriptions. Trim wording, not triggers; move cut detail into the body only when the body lacks it.
- **evidence**: issue #942 and PR #1102 folded thirteen descriptions on 2026-10-17; commit `bd4524c2b` (GH-1484, 2026-11-14) took `dry` from 959 to 1,116 characters and created `connect-the-dots` at 1,072, and both were absent from the skill list until `TESTS-RESULTS/2026-12-06+GH-1861/desc-limit.log` (command W: the three replaced files refused, the three built files within both limits).
- **confidence**: high for the facts (one regression in four weeks, measured by command). Edit verdicts: the measuring command `helped` (it found all three over the limit and verified every trim); the trims `no observed effect` on triggering (not measured; one reader sample per input). Whether the fix holds is the operator's decision: a guard would be a new check, which GH-831 forbids without one.
- **area**: skills
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1861
- **date**: 2026-12-06

## Grouping and keying rules need an order-reversed, membership-checking probe before final review
- **cue**: writing code that assigns records to groups by references, parents or links (segment keys, thread folding, PR-to-issue attachment), especially when one record's key depends on another's
- **lesson**: before asking for final review, write a small in-memory probe that runs every rule with the input order as given and reversed. Assert which group actually holds each record, not only the set of group keys. Run the same probe against the previous revision as a red control. Each rule written as "first match" or "unique" hid an order dependence or an inherited-key case that only showed up when the inputs were reversed or chained.
- **evidence**: `relay-system/2026-12-12/gh1911-final-qa.md` (final QA rounds 1-4 raised R1, R2, R8, R9, R10 and R11, each reproduced with a few-line in-memory input); `TESTS-RESULTS/2026-12-12+GH-1911/probe-rules.py.txt` and `SUMMARY.md` (76/76 at the candidate; revisions `8543733f8`, `868d911d0`, `5d5e0db1d` and `fee287a4c` each fail exactly their open findings).
- **confidence**: medium. Edit verdicts: the reversed-order membership probe `helped` (it caught all six grouping findings as regressions and showed each fix); the live-data smoke `no observed effect` on these findings (106/106 passed while the defects were present). One task, one reviewer.
- **area**: relay
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1911
- **date**: 2026-12-12


## A smoke that stubs GitHub must keep the stub out of the suite it runs
- **cue**: an end-to-end smoke that puts a stub `gh` on `PATH` (or sets `GH_STATE`, `RELEASES_GH_BIN` or similar) and then calls code that runs `validate.sh`, the pre-push hook or another suite that shells out to `gh`
- **lesson**: only the code under test should see the stub GitHub. Hand the suite and any push (which runs the hook) a real environment: drop the stub variables and restore the original `PATH` around those calls. The leaked stub answered the suites' own `gh` calls, so two unrelated suites failed. That reads like a product regression and costs a full suite run (about 25 minutes) to find.
- **evidence**: `TESTS-RESULTS/2026-12-21+GH-1383/smoke-run1-env-leak-excerpt.log` (`gh777-start-task-prior-art.sh` got a canned dict from the stub; `gh267-express-skill.sh` read the stub state file) and `smoke-main.log` (after the isolation fix: 408/408 suites green, the landing completed).
- **confidence**: medium. Edit verdicts: isolating the stub environment around the suite and the pushes `helped` (the same tree went from 2 failing suites to 408/408); the product code `no observed effect` (unchanged between the two runs). One task, one smoke.
- **area**: gate
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/1383
- **date**: 2026-12-21

## Match Git's file list to names on disk as raw bytes, with composition off
- **cue**: using `git ls-files -z` (or `git status -z`) output to decide which files on disk to copy, hash or leave out, on macOS
- **lesson**: read the output as bytes, decode it with `os.fsdecode`, and pass `-c core.precomposeunicode=false`. Python's text mode turns a carriage return in a name into a line feed, and Git's macOS default returns a decomposed accent composed. In both cases the name no longer matches the one on disk, so an exclusion silently misses the file and it is copied.
- **evidence**: `TESTS-RESULTS/2026-12-28+GH-2011/manual-check-new-scripts.txt`, section 7: the unmodified script copies no private file, the "normalised names" mutant copies the accented one and the "text-mode names" mutant copies the carriage-return one.
- **confidence**: medium. Edit verdicts: composition off `helped` and raw bytes `helped` (each removed alone in its own mutant, with a clean control). One machine, one task.
- **area**: skills
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/2011
- **date**: 2026-12-28

## Count `error TS` lines from `claude plugin validate`; its exit code and banner do not reflect type errors
- **cue**: using `claude plugin validate` as the type check for a Claude Code mod's hooks module (`hooks/*.tsx` against `types/`)
- **lesson**: count the `error TS` lines in its output and require zero. The command typechecks the module but reports TypeScript diagnostics as warnings: it still prints "Validation passed with warnings" and exits 0 when the hooks read a field the state type no longer has.
- **evidence**: `TESTS-RESULTS/2026-12-29+GH-2017/validate.txt`: the candidate has 0 `error TS` lines; the same candidate with `found.alts.map` changed back to `found.also.map` has 4 (TS2339 plus three implicit-any), and both runs exit 0 with the same banner.
- **confidence**: medium. Edit verdicts: counting `error TS` lines `helped` (it separated the controlled mutant from the candidate, the exit code did not). One machine, Claude Code 2.1.347.
- **area**: skills
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/2017
- **date**: 2026-12-29

## Read every page of a GitHub user's event feed before filtering by time
- **cue**: using `users/LOGIN/events` to list what an account did today, and stopping at the first event older than the day
- **lesson**: read all three pages (300 events is the most the feed returns) and filter by `created_at`. The pages are not in date order, so an early stop can miss the whole day and look like "no activity".
- **evidence**: `TESTS-RESULTS/2026-12-31+GH-2019/SUMMARY.md`, section 3: page 1 opened with a Dec 30 event, the day's 190 events were spread 83/77/30 over the three pages, and stopping at the first old event found 0.
- **confidence**: medium. Edit verdicts: reading all pages `helped` (190 found against 0 on the same three responses). One account, one day.
- **area**: skills
- **source**: https://github.com/HiQS-Labs/XYZ-forge/issues/2019
- **date**: 2026-12-31
