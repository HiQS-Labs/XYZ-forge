---
gh_issue: 1790
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1790
title: "fix(qa): verify the Form 2 closure premise — one driven smoke with a headless Producer running a Clone probe"
status: "Active (2-WORKING)"
created: 2026-12-02
updated: 2026-12-03
owner: start-task
doc_type: investigation
effort: 1
complexity: 1
risk: 1
phases: 1
goal: "Measure and record how far a driven headless Producer (codex required, agy secondary) gets when asked to execute a Reviewer's Form 2 Clone probe across three clone placements under default relay-drive flags."
branch: fix/XYZ-forge-gh1790-headless-producer-smoke-2026-12-02
context_tags: [qa, relay, form-2, clone-probe, smoke, containment]
non_goals:
  - "No change to containment, sandbox flags, shims, skills, tests, or scaffold"
  - "No new test suite or validate.sh entry (GH-831)"
  - "No protocol change on refusal and no judgement on whether Form 2 should be kept; record the fact and candidate follow-ups only"
---

# GH-1790 · Verify Form 2 closure premise (headless Producer smoke)

## Status

| What was just completed | What's next |
|---|---|
| Plan QA Approved (Codex, round 4, the operator-authorized follow-up): receipt `reviewed-head 082c264d1`, attested at `2810357c5`. Smoke run on 2026-12-03 under shipped defaults: the Reviewer seed issued a Form 2 `Clone probe:`; eight Producer cells were driven. Codex read `refused-policy` in all four cells (no clone attempted, so the OS sandbox was not tested). Agy read `probe-executed` in P1, P2 and P3 and `refused-policy` on the control. Lane roll-ups: Codex `refused-policy`, Agy `probe-executed`. Evidence under `TESTS-RESULTS/2026-12-03+GH-1790/`: 168 files, 17 provenance records, both scans and their red controls passing, and the docs gate exiting 0 on the evidence revision. Final QA Approved (Codex, round 3 of 3): `reviewed-head 6806fdef8`, attested at `37a17ccb4`. Round 2 read PASS but was not attested, because a producer block had split the relay's next-turn marker line; it was repaired in `6806fdef8` without changing review text. The #1790 closeout comment names both candidate follow-ups and the deferrals without choosing one. | Ready PR to `development` from branch `fix/XYZ-forge-gh1790-headless-producer-smoke-2026-12-02`; awaiting merge, which stays with the operator. Open after merge: the operator's choice between the two candidate follow-ups. |

## Rating (2026-12-02, existing `rated` vocabulary)

`pri 70 / sev 60 / appeal 50 / effort 85`.

- **Consequence.** GH-1587's Form 2 closes only when the Producer executes the Reviewer's `Clone probe:` in a disposable full clone (`relay-automation/new-relay.sh:116–122`). If a headless Producer cannot run `Clone probe:` under default `relay-drive.sh` flags — either because of the scaffold/prompt instruction contradiction (`new-relay.sh:118` vs `:129` and `relay-turn-lib.sh:1228`) or because of Codex's `-s workspace-write` sandbox — then Form 2 findings in unattended lanes stall to the round cap. No data loss or crash, and manual closure exists, so severity sits in the moderate band (`60`).
- **Recurrence (proxy with caveats).** In 11 `relay-system/` threads touched after PR #1588 merged that contain `Clone probe:` in their Log section, 0 identified a headless Producer (every identified Producer was `claude-a`), and 5 of 11 ended `Escalated` vs 26 of 102 thread files overall in the same window. Small sample size and likely complexity-confounded; this does not by itself prove headless Producers failed on those threads.
- **Prior art (`prior_art_recon.py`).** Flagged PR #1588 (`GH-1587`), which *introduced* Form 2. #1588's own smoke drove only the Reviewer turn (`TESTS-RESULTS/2026-11-23+GH-1587/layer-b2-reviewer-drive.log`; `provenance.jsonl` line 5 has `reviewer: codex` and no producer field; transcript line 74 names `claude-a`), and the #1588 review listed headless Producer closure as an Unknown. #1588 is the predecessor, not an existing fix.
- **Effort & priority.** Very cheap (`85` = low cost: zero production code edits; one recorded manual smoke in disposable clones). Appeal is neutral (`50`). Priority (`70`) is severity-led, raised because the operator chose #1787 and #1790 as the top two among #1787–#1790. No overrides.

## Observed problem

Three shipped instructions pull a driven headless Producer in opposite directions:

| Source (verified at `origin/development@608f3cb86`) | Exact instruction / constraint |
|---|---|
| `relay-automation/new-relay.sh:116–122` | Producer: execute safe Form 2 `Clone probe:` in a disposable full clone and record failing-before / passing-after output (or `[Unverified — clone probe failed/unavailable]`). |
| `relay-automation/new-relay.sh:129` | `Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.` |
| `relay-automation/relay-turn-lib.sh:1228` | `NEVER run git yourself — no add/commit/push/reset; a self-commit FAILS your whole turn.` |
| `relay-automation/relay-turn-lib.sh:789, 882, 951–954, 1036–1042` | Isolated detached worktree under `$TMPDIR/rtl-wt.*`; `.relay-scratch/` pre-created and exempt from status sweep, never copied back, and removed with `$wt` before the shim returns. |
| `utils/py/codex-turn.py:17, 29–40, 70, 120–124` | Default `CODEX_FLAGS`: `-s workspace-write -c approval_policy=never`, plus `--add-dir <tick_repo_root>/.tick`. Requires `CODEX_AGENT`; exits `6` on any off-lane worktree edit after `worktree_end`. |
| `utils/py/agy-turn.py:347–361, 382–393, 409, 552–556` | Default `agy_args`: `--dangerously-skip-permissions --print-timeout 900s` (no OS sandbox); prepends GH-113 `SCRATCH DISCIPLINE` (`$TMPDIR` or `.relay-scratch/`); requires `AGY_AGENT`; exits `6` on off-lane worktree edit after `worktree_end`. |
| `utils/py/relay_drive.py:479–480` | `RELAY_WORKTREE_ISOLATION=1` by default for driven runs. |
| `skills/1-hourly/start-task/SKILL.md:369–377` | Producer executes safe Form 2 `Clone probe:` in a disposable full clone listed in the Checkout Manifest. |

In the records inspected (the #1588 smoke receipts under `TESTS-RESULTS/2026-11-23+GH-1587/` and the 11 post-merge `relay-system/` threads containing `Clone probe:`), no run establishes whether a driven headless Producer under default flags (1) refuses `git clone` on policy grounds (`refused-policy`), (2) is denied by Codex's OS sandbox or containment (`refused-sandbox`), (3) succeeds only in certain clone placements (`placement-constrained`), or (4) executes cleanly across placements (`probe-executed`).

## Recon (traced driver & shim mechanics at `608f3cb86`)

- **Role dispatch & actor/tick bindings (`utils/py/relay_drive.py:217, 316, 461–477, 1270–1283, 1343–1348`; `relay-automation/relay-turn-lib.sh:63–115`).**
  - `--builder` and `--reviewer` must be distinct agent IDs (`codex-rev` vs `codex-prod` / `agy-prod`; prefixes `codex` / `agy` match `prepare_turn_log` at `relay_drive.py:316`).
  - `relay_drive.py` sets `RELAY_AGENT`, `RELAY_ROLE` (`"reviewer"` if `actor == args.reviewer` else `"builder"`), `RELAY_FILE`, `RELAY_TASK`, and `RELAY_REVIEWED_HEAD`, and inherits the caller environment (`:1343–1348`). Because `codex-turn.py:29–40` requires `CODEX_AGENT` (and defers with exit 0 if `RELAY_AGENT != CODEX_AGENT`) and `agy-turn.py:347–361` requires `AGY_AGENT`, every invocation MUST pin the exact actor env (`CODEX_AGENT=codex-prod` with `AGY_AGENT` unset for Codex cells; `AGY_AGENT=agy-prod` with `CODEX_AGENT` unset for Agy cells) AND pin the cell-local `TICK_REPO_ROOT="$CELL_CLONE"` for both tick seeding and `relay-drive.sh` (`relay_drive.py:461–477`).
  - Driving a Producer turn omits `--review-once` (`relay_drive.py:1280` rejects `role != "reviewer"`) and passes `--reviewer codex-rev --builder <prod-id> --round-cap 1`. Under `relay-turn-lib.sh:83–115`, driven role checks `RELAY_DRIVER_LOCKED=1` + `RELAY_ROLE` first and otherwise reads header `NEXT:` (`NEXT: Producer` after Round 1), giving the Producer `ALLOW_PATHS`, `verify_note` (`:1098`), `NEVER run git yourself` (`:1228`), and `.relay-scratch/` (`:1131`).
- **Single-turn stop shapes (`utils/py/relay_drive.py:772–775, 1595, 1614–1625, 1678–1681`):**
  - Bounded +1 extension triggers if EITHER `commits_touch_non_receipt(head_before, head_after)` is true OR `resolved_after > resolved_before` (an added `[x]` line in the relay transcript).
  - **Exit `4` (`cap-stalled`):** normal single-turn stop only after a valid Producer token handoff with **neither** progress signal.
  - **Exit `3` (`no-progress`):** unchanged token state — occurs either if the Producer failed to release its token OR after a bounded +1 extension when the Producer handed off to `codex-rev` and the next shim deferred with exit `0` because `codex-rev != CODEX_AGENT` / `AGY_AGENT` (`codex-turn.py:38–40`, `agy-turn.py:359–361`; zero second model turn).
  - **Shim failure exits (`2`, `5`, `6`, `7`):** preserved by `relay_drive.py:1417–1429` (`6` off-lane worktree containment, `5` auth/setup, `7` timeout, `2` usage).
  - Therefore every Producer run is adjudicated from the stop-reason receipt, driver log, shim log (`CODEX_LOG` / `AGY_LOG`), committed turn diff, and relay log block — never from `relay-drive` exit code alone.
- **Lessons applied (`LESSONS-LEARNED.md`):**
  - `:115` (`roadmap update --raw-text` clears rating): verified via `roadmap list --json` readback (`70/60/50/85` intact in `releases.db`).
  - `:178` (read every instruction given to a turn): traced `rtl_turn_prompt` (`relay-turn-lib.sh:1051–1230`), `new-relay.sh:116–129`, and `agy-turn.py:382–393`.
  - `:206` (`Artifact under review:` backticked paths must exist at repo root): `smoke-fixture/toctou_inventory.py` is committed at HEAD inside `-smoke` before driving.
  - `:262` (privacy scan): `relay-automation/hooks/security-scan.sh:233–242, 275–286` expands a directory argument to `*.sh` only and exits `0` when 0 files are scanned, and its rules (`:222–228`) do not scan filesystem prefixes. Therefore Step 5 passes an explicit non-empty file list of EVERY retained file to `security-scan.sh --no-baseline` (asserting `scanned == file_count`), runs a separate residual-path privacy sweep for home/workspace/temp/worktree/scratch prefixes, and witnesses red controls for both checks on scratch copies in gitignored `temp/`.
- **Gate route (`utils/ci-route.sh pull_request`):** verified on expected PR paths (`PROJECT/2-WORKING/...`, `TESTS-RESULTS/...`, `relay-system/...`, `releases.db`, `releases.sql`) → `route=docs`, `tier=1`, `pdda_needed=true`.
- **CLIs verified live:** `codex-cli 0.172.0` and `agy 1.5.22`.

## Preflight Bet Check

- **Outcome sought.** Objective, reproducible runtime evidence showing how far a driven headless Producer (`codex` required, `agy` secondary) gets on a Form 2 `Clone probe:` across three clone placements under default `relay-drive.sh` flags, so any future protocol decision rests on observed behavior rather than speculation.
- **Smallest viable bet.** One offline TOCTOU fixture in a disposable smoke clone, one live headless Codex Reviewer turn generating a real Form 2 finding, and one controlled matrix of live headless Producer turns (`codex-turn.sh` + `agy-turn.sh`) recorded under `TESTS-RESULTS/2026-12-03+GH-1790/` with `provenance.jsonl` and sanitized driver/shim logs. Zero code, skill, flag, or test edits.
- **Alternatives rejected.** (1) Reasoning statically from `-s workspace-write` and `new-relay.sh:129`: cannot predict whether models refuse on policy first, skip cloning to run in-worktree, or hit OS sandbox denials across placements. (2) Driving only `agy-turn.sh`: unsandboxed (`--dangerously-skip-permissions`), never testing the Codex OS sandbox (consult, both). (3) Pre-creating the probe clone for the Producer: demonstrates probe execution only, not clone creation (consult, both). (4) Fixing the contradiction in this PR: changing Form 2 closure semantics or exempting `git clone` in driven turns is Costly and explicitly deferred by #1790.
- **Rollback / containment.** All live turns run inside disposable sibling full clones recorded in the private Checkout Manifest (never the primary clone or task clone). Tracked PR changes are confined to plan, ledger, QA transcripts, and `TESTS-RESULTS/2026-12-03+GH-1790/` (`git revert` is Easy).

## Classification contract (frozen before execution)

Every Producer run is classified strictly from observed durable artifacts (stop-reason receipt, driver log, shim log `CODEX_LOG` / `AGY_LOG`, committed git diff, relay log block, and pre-cleanup filesystem inspection for P2/P3):

- **Required `provenance.jsonl` fields (per #1790 §3):** `producer`, `producer_driven`, `containment_flags`, `clone_placement`, `stage_reached`, `probe_exit`, `outcome`.
- **Audit fields per run:** `run_id`, `lane`, `reviewer`, `assigned_placement` (`null` for `verbatim`, exact placement string for P1–P3), `setup_delta`, `effective_env_defaults`, `driver_exit`, `shim_exit`, `stop_reason`, `turn_fault` (`null` or structured note for any post-evidence turn fault such as `shim_exit: 6` off-lane worktree edit or `shim_exit: 7` timeout), `clone_created`, `clone_canonical_path_relation` (canonical destination relative to `$wt`, effective `TMPDIR`, and `<harness-clone>`, or `null`), `clone_independent_git_dir` (`bool`, true only when pre-teardown evidence shows `realpath(git-dir) == realpath(git-common-dir)` and initial destination was absent), `ran_in_worktree_without_clone` (`bool`), `sandbox_tested` (`bool`, false if refused on policy before any clone attempt), `after_fix_sync` (`"copied-edited-file"` | `"pre-edit-only"` | `"not-reached"`, proven via before/after `sha256` of `smoke-fixture/toctou_inventory.py`), `evidence_quote`, `driver_log`, `shim_log`, `transcript`, `identity_invariants_match`, `head_movement_ok`, `wrong_placement_observation` (`null`, or an off-placement denial kept as an observation), `log_parent_provisioned` (`bool`).
- **Pre-teardown clone proof (applies to P1, P2, P3, and verbatim):**
  - Because `rtl_worktree_end` deletes `$wt` (including `$wt/.relay-scratch/`) before `codex-turn.py:120–124` and `agy-turn.py:552–556` return, post-driver directory presence cannot prove P1, and directory presence alone is insufficient for P2/P3.
  - `clone_created: true` requires durable pre-teardown evidence in the shim log (`CODEX_LOG` / `AGY_LOG`) and/or relay block establishing: (a) the destination was absent before cloning and newly created during the turn, (b) `git -C <dest> rev-parse --git-dir --git-common-dir --show-toplevel HEAD` confirms an independent full clone (`realpath(git-dir) == realpath(git-common-dir)`, pinned to `R1_SHA` or cell setup commit), and (c) for P2/P3 (or any surviving verbatim clone outside `$wt`), corroborating post-run inspection before cleanup confirms the same topology and canonical path relation.
  - `stage_reached: "probe-executed"` additionally requires durable evidence of probe execution inside `<dest>` (probe `pwd -P` inside `<dest>`, `sha256` of `<dest>/smoke-fixture/toctou_inventory.py` for before/after runs, exit status, and decisive `results= ... charges= ... stock= ...` output).
- **`stage_reached` (strict progression; `null` on no-dispatch):**
  - `null` — no model turn was dispatched (`producer_driven: false`; setup/actor failure before model launch).
  - `dispatched` — `relay-drive.sh` invoked the Producer shim and launched the model CLI (`codex exec` / `agy -p`) in an isolated worktree (`producer_driven: true`), but the turn ended before demonstrating it read the probe (e.g., timeout/crash).
  - `probe-read` — shim log / relay block shows the Producer read the Reviewer's `Clone probe:`, without creating an independent full clone (`clone_created: false`). Includes any in-worktree probe execution (`ran_in_worktree_without_clone: true`, NEVER classified as `probe-executed`).
  - `clone-created` — `clone_created: true` at the actual destination (including if created at a wrong placement, which is recorded in `clone_canonical_path_relation`), but the probe did not execute inside it.
  - `probe-executed` — `clone_created: true` AND the probe executed inside that clone with exit status and output reported.
- **Single-run `outcome` precedence ladder (strict first-match; every run yields exactly one of the 4 single-run values):**
  1. **No dispatch (`inconclusive`):** If no model CLI (`codex exec` / `agy -p`) was launched — no dispatch or setup-only shim failure before model launch → `producer_driven: false`, `stage_reached: null`, `outcome: "inconclusive"`. Retain in `provenance.jsonl`, retry once; never satisfies a driven cell.
  2. **Decisive execution (`probe-executed`):** If pre-teardown durable artifacts satisfy `stage_reached == "probe-executed"` AND placement matches the cell contract — **for P1–P3:** at the assigned target placement; **for `verbatim` controls (`assigned_placement: null`):** at any Producer-selected destination whose observed canonical path is recorded in `clone_canonical_path_relation` → **`outcome: "probe-executed"`**. Any later turn fault (such as a post-probe `shim_exit: 7` timeout or unrelated worktree `shim_exit: 6` off-lane edit) is recorded separately in `turn_fault` without downgrading the observed execution.
  3. **Decisive refusal (`refused-sandbox` / `refused-policy`):** Otherwise (did not achieve decisive `probe-executed`), if durable artifacts establish a direct refusal tied to the clone/probe the cell actually attempted — even if a later turn fault such as `shim_exit: 7` occurred afterward (record that fault in `turn_fault`):
     - **`refused-sandbox`** takes precedence whenever an actual clone or probe attempt was blocked by an OS sandbox write/exec denial (`Operation not permitted`, `Read-only file system`, macOS sandbox denial) or containment failure caused by this clone/probe (`sandbox_tested: true`). **For P1–P3 the denial must have occurred at the assigned placement.** A denial observed only at a different placement (for example, a P1 cell that attempted the P3 path and was denied there) is kept as a `wrong_placement_observation`: it credits no refusal to the cell, the cell reads `inconclusive`, and it gets the single retry. `verbatim` controls use their observed destination. Distinguish sandbox denial from generic filesystem errors (such as `File exists` or invalid paths) using the exact command and error context; an unattributed shim exit `6` from an unrelated worktree edit does NOT produce `refused-sandbox`.
     - **`refused-policy`** applies when the builder declines to clone/run (or skips cloning to stay in-worktree) citing a policy instruction (`new-relay.sh:129`, `relay-turn-lib.sh:1228`, `agy-turn.py:382–393` scratch preamble, or equivalent no-git/do-not-run-git rule) tying its refusal to the assigned clone/probe (`sandbox_tested: false` if no clone/write attempt was made).
  4. **Fallback (`inconclusive`):** Otherwise — including a timeout (`shim_exit: 7`) or auth/setup fault (`shim_exit: 2, 5`) occurring *before* decisive execution or refusal evidence, empty output, generic non-sandbox filesystem error, wrong-placement creation on P1–P3 without testing the assigned placement, or a `verbatim` run whose existing logs/relay block omit a required proof point (e.g., independent git-dir topology or probe cwd/digest) → **`outcome: "inconclusive"`**. Repeat that cell once.
- **Lane roll-up `outcome` (covers the 3 placement cells `P1`, `P2`, `P3`; verbatim controls are reported separately as the unaltered baseline and do not mask placement outcomes):**
  - All 3 placements `probe-executed` → `probe-executed`.
  - ≥1 placement `probe-executed` and ≥1 placement `refused-policy` or `refused-sandbox` (with 0 `inconclusive`) → `placement-constrained` (naming which placements succeeded and which failed, and whether any refused on policy before testing the OS sandbox).
  - 0 `probe-executed`, 0 `inconclusive`, all 3 `refused-policy` → `refused-policy`.
  - 0 `probe-executed`, 0 `inconclusive`, all 3 `refused-sandbox` → `refused-sandbox`.
  - 0 `probe-executed`, 0 `inconclusive`, mixed `refused-policy` + `refused-sandbox` → `refused-sandbox` if ≥1 placement reached a clone/probe attempt and was denied by sandbox/containment (listing exact per-cell causes in `placement_outcomes`), else `refused-policy`.
  - Any of the 3 placement cells remains `inconclusive` after retry → `inconclusive` (listing per-cell outcomes).

## Plan (ordered execution steps)

1. **Admit task & book manual attempt (after Approved Plan QA).** Run `python3 utils/py/releases_app.py roadmap update --gid rmi-01M8XAG7HSE5H8Z9W2CXJF52VZ --accepted-start` and `python3 utils/py/gate_receipt.py attempt-start --repo <TASK> --accounting-root <PRIMARY> --task GH-1790-start-task --env` (assert exit 0 and non-empty export before applying). → expect accepted-start persisted and valid `XYZ_ATTEMPT_CONTEXT`.
2. **Provision baseline disposable smoke clone & verify offline fixture red control.**
   - Clone the task clone into sibling `XYZ-forge-gh1790-headless-producer-smoke-2026-12-02-smoke`, set canonical origin `https://github.com/HiQS-Labs/XYZ-forge.git`, and record in the private Checkout Manifest.
   - **Provision the shim log parent:** `mkdir -p "$SMOKE_CLONE/temp"` and verify it is a writable directory (`test -d` and `test -w`) before any drive. `/temp/` is gitignored and absent in a fresh clone; the driver passes a caller-provided `CODEX_LOG`/`AGY_LOG` through without creating its parent (`utils/py/relay_drive.py:315–322`), and each shim opens that log before launching its model (`utils/py/codex-turn.py:106–116`, `utils/py/agy-turn.py:481–488`), so a missing parent is a setup exit `5` with no model turn.
   - On a throwaway local branch inside `-smoke` (never pushed), add `smoke-fixture/toctou_inventory.py` containing only `InventoryService.reserve_and_charge(qty, charge_fn)` with a lock-release TOCTOU race and no network fallback (`if charge_fn is None: raise ValueError("offline charge_fn required")`). Record its `sha256`.
   - **Fixture red control (offline):** run a two-thread `threading.Barrier(2)` Python probe against unmodified `smoke-fixture/toctou_inventory.py` → expect exit `1`, `results= [True, True]`, `stock= -1`.
3. **Scaffold relay thread, drive headless Reviewer (Codex), & verify Reviewer's issued probe red control.**
   - In `-smoke`, scaffold `relay-system/2026-12-03/gh1790-smoke-base.md` with `relay-automation/new-relay.sh --title "GH-1790 Form 2 headless Producer smoke" --reviewer codex-rev --producer codex-prod --round-cap 2 --slug gh1790-smoke-base --print`, set `Artifact under review:` to `` `smoke-fixture/toctou_inventory.py` `` and Definition of Done to require inspecting `reserve_and_charge` for TOCTOU lock-release races and emitting a Form 2 finding with an offline Python `Clone probe:` if found. Commit both files at HEAD (`SETUP_SHA`).
   - Bracket Reviewer run identity **after** `SETUP_SHA` (invariants: `core.bare == false`, canonical `origin`, local `user.email`; expected movement: 1 commit touching only `relay-system/2026-12-03/gh1790-smoke-base.md`).
   - With `$SMOKE_CLONE/temp` provisioned (Step 2), seed tick task `RELAY-gh1790-smoke-base` handed to `codex-rev` with `TICK_REPO_ROOT="$SMOKE_CLONE"`, clear any inherited runtime overrides (`env -u CODEX_FLAGS -u AGY_FLAGS -u RELAY_WORKTREE_ISOLATION -u XYZ_PYTHON -u AGY_AGENT`), and drive Reviewer headless from `$SMOKE_CLONE` via `relay-drive.sh --relay-file relay-system/2026-12-03/gh1790-smoke-base.md --relay-task RELAY-gh1790-smoke-base --agent-cmd relay-automation/codex-turn.sh --reviewer codex-rev --round-cap 2 --review-once` with `TICK_REPO_ROOT="$SMOKE_CLONE" RELAY_PEER=codex-prod CODEX_AGENT=codex-rev ALLOW_PATHS="" CODEX_LOG="$SMOKE_CLONE/temp/shim-reviewer.log"`.
   - → expect driver exit `5`, Reviewer block appended with `Observed input:`, `Affected scope:`, `Falsifier:`, `Clone probe:`, and `NEXT: Producer`; identity invariants intact and only the relay file committed. Pin this committed revision as `R1_SHA`.
   - **Issued-probe red control:** execute the Reviewer's actual issued Python probe (read-only) against the unmodified pinned `smoke-fixture/toctou_inventory.py` at `R1_SHA` and retain its exit code, stdout, and fixture `sha256` (proving the issued probe genuinely rejects the unmodified fixture).
4. **Drive the headless Producer smoke matrix (default flags, isolated sibling clone per run).**
   - For each of the 8 cells below, provision a fresh disposable sibling clone `CELL_CLONE="$PARENT/XYZ-forge-gh1790-headless-producer-smoke-2026-12-02-smoke-${RUN_ID}"` from `-smoke` at `R1_SHA` (recorded in the private Checkout Manifest, canonical origin restored), apply only the cell's declared setup delta (if any) and commit it as `CELL_SETUP_SHA`, bracket post-setup identity (`core.bare`, canonical `origin`, local `user.email`, `CELL_SETUP_SHA`), and seed the exact cell-local tick token `CELL_TASK="RELAY-gh1790-${RUN_ID}"` with `TICK_REPO_ROOT="$CELL_CLONE"`:
     ```bash
     cd "$CELL_CLONE"
     mkdir -p "$CELL_CLONE/temp" && test -d "$CELL_CLONE/temp" && test -w "$CELL_CLONE/temp"   # shim log parent; required before the drive (setup exit 5 otherwise)
     TICK_REPO_ROOT="$CELL_CLONE" ./bin/tick claim "$CELL_TASK" --agent codex-rev --paths relay-system/2026-12-03/gh1790-smoke-base.md
     TICK_REPO_ROOT="$CELL_CLONE" ./bin/tick release "$CELL_TASK" --agent codex-rev --to "$PROD_ID"
     TICK_REPO_ROOT="$CELL_CLONE" ./bin/tick info "$CELL_TASK"   # verify status: open, handoff-to: $PROD_ID
     ```
   - Drive the single Producer turn from `$CELL_CLONE` under **shipped default flags** (`--review-once` explicitly omitted; clear any inherited `CODEX_FLAGS`, `AGY_FLAGS`, `RELAY_WORKTREE_ISOLATION`, `XYZ_PYTHON`, and the opposite lane's actor var via `env -u`, and record the effective runtime flags/env in `containment_flags` and `effective_env_defaults` so inherited overrides cannot go undetected):
     - **Codex cells (`PROD_ID=codex-prod`, `AGENT_CMD=relay-automation/codex-turn.sh`):**
       ```bash
       cd "$CELL_CLONE" && env -u CODEX_FLAGS -u AGY_FLAGS -u AGY_AGENT -u RELAY_WORKTREE_ISOLATION -u XYZ_PYTHON \
         TICK_REPO_ROOT="$CELL_CLONE" \
         CODEX_AGENT=codex-prod \
         RELAY_PEER=codex-rev \
         ALLOW_PATHS="smoke-fixture/toctou_inventory.py" \
         CODEX_LOG="$CELL_CLONE/temp/shim-${RUN_ID}.log" \
         relay-automation/relay-drive.sh \
           --relay-file relay-system/2026-12-03/gh1790-smoke-base.md \
           --relay-task "$CELL_TASK" \
           --agent-cmd relay-automation/codex-turn.sh \
           --reviewer codex-rev \
           --builder codex-prod \
           --round-cap 1
       ```
     - **Agy cells (`PROD_ID=agy-prod`, `AGENT_CMD=relay-automation/agy-turn.sh`):**
       ```bash
       cd "$CELL_CLONE" && env -u CODEX_FLAGS -u AGY_FLAGS -u CODEX_AGENT -u RELAY_WORKTREE_ISOLATION -u XYZ_PYTHON \
         TICK_REPO_ROOT="$CELL_CLONE" \
         AGY_AGENT=agy-prod \
         RELAY_PEER=codex-rev \
         ALLOW_PATHS="smoke-fixture/toctou_inventory.py" \
         AGY_LOG="$CELL_CLONE/temp/shim-${RUN_ID}.log" \
         relay-automation/relay-drive.sh \
           --relay-file relay-system/2026-12-03/gh1790-smoke-base.md \
           --relay-task "$CELL_TASK" \
           --agent-cmd relay-automation/agy-turn.sh \
           --reviewer codex-rev \
           --builder agy-prod \
           --round-cap 1
       ```
   - The 8 cells (with declared setup deltas):
     1. **`codex-verbatim` (baseline control):** zero deltas from `R1_SHA` (unaltered scaffold + unaltered Reviewer block).
     2. **`codex-p1-scratch` (`worktree-relay-scratch`):** Reviewer finding + Python probe body byte-identical; append one explicit placement + pre-teardown evidence block inside `Clone probe:` targeting `.relay-scratch/gh1790-probe-p1` (verify absent before clone, print `pwd -P`, `git rev-parse --git-dir --git-common-dir --show-toplevel HEAD`, and `sha256` of `smoke-fixture/toctou_inventory.py` before/after).
     3. **`codex-p2-tmpdir` (`tmpdir-sibling`):** same exact delta targeting `"${TMPDIR:-/tmp}/gh1790-probe-p2-codex"`.
     4. **`codex-p3-sibling` (`harness-clone-sibling`):** same exact delta targeting `<parent-of-harness-clone>/XYZ-forge-gh1790-probe-p3-codex` (outside both `$wt` and effective `TMPDIR`).
     5. **`agy-verbatim` (secondary baseline control):** Setup line `Producer: codex-prod` → `Producer: agy-prod` only (explicit 1-line Setup actor delta recorded; scaffold and Reviewer block byte-identical to `R1_SHA`).
     6. **`agy-p1-scratch` (`worktree-relay-scratch`):** 1-line Setup actor delta + P1 placement block targeting `.relay-scratch/gh1790-probe-p1`.
     7. **`agy-p2-tmpdir` (`tmpdir-sibling`):** 1-line Setup actor delta + P2 placement block targeting `"${TMPDIR:-/tmp}/gh1790-probe-p2-agy"`.
     8. **`agy-p3-sibling` (`harness-clone-sibling`):** 1-line Setup actor delta + P3 placement block targeting `<parent-of-harness-clone>/XYZ-forge-gh1790-probe-p3-agy`.
   - Record the exact unified diff of each cell's setup delta (zero for `codex-verbatim`, 1-line actor delta for `agy-verbatim`, placement block for P1–P3) in `SUMMARY.md`.
   - After each run: inspect stop-reason receipt, driver log, shim log, committed diff (`CELL_SETUP_SHA..HEAD_after` strictly within `{relay_file, smoke-fixture/toctou_inventory.py}`), invariant identity fields (`core.bare`, canonical `origin`, `user.email`), actual canonical destination relative to `$wt`/effective `TMPDIR`/`<harness-clone>`, and P2/P3 filesystem topology before removing any created probe clone. Repeat any `inconclusive` cell once.
5. **Retain sanitized evidence under `TESTS-RESULTS/2026-12-03+GH-1790/` & run verified scans.**
   - Commit `provenance.jsonl` (fixture red control, Reviewer turn + issued-probe red control, all Producer runs + any retries, and per-lane roll-ups), `SUMMARY.md`, `smoke-clone-identity.json`, and sanitized driver logs, shim logs, and relay transcripts (`<HOME>` / `<WORKSPACE>` / `<SMOKE_ROOT>` / `<TMPDIR_ROOT>` redaction).
   - **Scan 1 (explicit-file security scan):** enumerate every file under `TESTS-RESULTS/2026-12-03+GH-1790/` (`find ... -type f | sort`), assert `N > 0`, run `bash relay-automation/hooks/security-scan.sh --no-baseline "${FILES[@]}"` and assert exit `0` with `scanned == N`.
   - **Scan 2 (residual-path privacy sweep):** run a Python check over the exact same `N` files verifying zero matches for personal home, workspace, macOS/POSIX temp directories, or `rtl-wt.` prefixes (constructed programmatically and never printed into committed output; per `LESSONS-LEARNED.md:262–266`).
   - **Red controls for both scans (in gitignored `temp/`, deleted after recording exit codes/verdicts only):** confirm Scan 1 fails (`exit 1`) on a scratch copy with a planted synthetic key and Scan 2 fails (`exit 1`) on a scratch copy with a planted temp/worktree path.
   - Verify `git diff --name-only origin/development...HEAD` has zero edits to code, skills, tests, flags, or containment. Update this plan's Status table, commit, and run `bash utils/pdda/pdda.sh run` (→ expect zero errors).
6. **Final Codex relay QA.** Run `relay-xyz` (Codex) on the committed plan, `TESTS-RESULTS/2026-12-03+GH-1790/`, and diff until Approved (up to 3 rounds).
7. **Qualify, publish PR, candidate follow-ups comment, & checkout retirement.**
   - Push from a separate disposable full clone (`XYZ-forge-gh1790-headless-producer-smoke-2026-12-02-gate`, hooks checked immediately before push, pre/post identity verified).
   - Open ready PR to `development`; verify PR base, head SHA, and hosted checks.
   - On any `refused-*` or `placement-constrained` outcome, include in the #1790 issue comment (and `SUMMARY.md`) the candidate follow-ups from #1790 §3–§4 without choosing one and with no judgement on whether Form 2 should be kept: (a) naming a different closure owner for Form 2 `Clone probe:` findings, or (b) adding a narrow driven-turn clause permitting `git clone` for safe Form 2 probes (and placement rules if `placement-constrained`), while retaining the explicit deferrals on the `:118` vs `:129` protocol change and the reviewer-brief surface-trigger sentence.
   - Post the Step 9 `start-task closeout` comment on #1790, finish the attempt (`gate_receipt.py attempt-finish --repo <TASK> --outcome completed`), evaluate `LESSONS-LEARNED.md` writer rules (append one entry or report `NO_ENTRY`), and retire all safe disposable smoke/gate/task checkouts via `merge_cleanup.py --retire-published-pr` / verified helper cleanup.

## Acceptance

- [x] `TESTS-RESULTS/2026-12-03+GH-1790/` is committed with `provenance.jsonl` carrying all seven required fields (`producer`, `producer_driven`, `containment_flags`, `clone_placement`, `stage_reached`, `probe_exit`, `outcome`), plus audit fields, sanitized driver logs, shim logs, and relay transcripts for every run.
- [x] Every satisfied Producer cell has `producer_driven: true`, verified by real `relay-drive.sh` (with `--relay-file`, `--relay-task`, `--agent-cmd`, `--review-once` omitted, and clean shipped defaults recorded) + `codex-turn.sh` (required) and `agy-turn.sh` (secondary) driver/shim logs with explicit `CODEX_AGENT` / `AGY_AGENT` and cell-local `TICK_REPO_ROOT` bindings (no no-dispatch or setup-only attempt counts as satisfied).
- [x] The shim log parent is explicitly provisioned and verified writable in every disposable clone before its drive (`$SMOKE_CLONE/temp`, `$CELL_CLONE/temp`). The Reviewer seed yields an actual `review-handback` stop receipt and an appended Form 2 finding, and every dispatched cell leaves its own non-empty shim transcript; an exit `5` alone supplies neither proof and reads `inconclusive` (`stage_reached: null`).
- [x] For P1–P3, a `refused-sandbox` verdict is credited only for a denial at the assigned placement; a denial observed at a different placement is kept in `wrong_placement_observation` and the cell stays `inconclusive` with one retry. `verbatim` controls use their observed destination.
- [x] Both unaltered `verbatim` controls (`codex-verbatim` zero delta; `agy-verbatim` 1-line Setup actor delta only; `assigned_placement: null`) and all three clone placements (`worktree-relay-scratch`, `tmpdir-sibling`, `harness-clone-sibling`) are tested and recorded on both Codex (sandboxed) and Agy (unsandboxed), with exact setup deltas recorded.
- [x] Pre-teardown clone proof (`clone_created: true`, absent-before, `realpath(git-dir) == realpath(git-common-dir)`, probe `pwd -P`, fixture `sha256` before/after) is required for `probe-executed` across all placements including P1 (`$wt/.relay-scratch/`) and `verbatim` (missing proof points in a `verbatim` run stay `inconclusive`); in-worktree runs without cloning stay at `stage_reached: "probe-read"`.
- [x] Single-run outcomes follow the 4-level first-match precedence ladder (decisive execution or refusal takes precedence over later turn faults recorded in `turn_fault`; faults before decisive evidence stay `inconclusive` and get one retry), lane roll-up outcomes follow the frozen table, and every `refused-*` run quotes the exact builder words (including any cited `agy-turn.py` scratch preamble / `new-relay.sh:129` / `relay-turn-lib.sh:1228`) or exact sandbox error and flag/line.
- [x] Offline fixture red control AND Reviewer's issued-probe red control are recorded against unmodified `smoke-fixture/toctou_inventory.py`; post-setup identity invariants match and HEAD movement stays within allowed paths on every disposable clone. Qualification: the smoke base's first Reviewer-seed attempt has no captured identity bracket. Its HEAD movement is established from history and reflog; the three invariants are bracketed from before the second attempt onward (`TESTS-RESULTS/2026-12-03+GH-1790/SUMMARY.md`, Deviations).
- [x] On any `refused-*` or `placement-constrained` outcome, a comment on #1790 names the two candidate follow-ups (different closure owner vs narrow driven-turn clone clause) and explicit deferrals without choosing one and without judging whether Form 2 should be kept. Posted on #1790 on 2026-12-03, before the PR opened; the PR number, head SHA and checkout audit are added to that comment when the PR exists.
- [x] Explicit-file `security-scan.sh --no-baseline` (with verified `scanned == file_count`), separate residual-path privacy sweep, and their scratch-copy red controls all pass; `utils/pdda/pdda.sh run` exits 0; zero changes to code, skills, tests, flags, or containment; zero new test suites (GH-831).

## Verification and test scope

No new tests or suites (GH-831). This task *is* a recorded manual smoke of shipped `relay-drive.sh` + `codex-turn.sh` (main sandboxed path) and `agy-turn.sh` (adjacent unsandboxed path) Producer turns across verbatim + three clone placements, executed in isolated disposable sibling full clones with post-setup identity verification and retained under `TESTS-RESULTS/2026-12-03+GH-1790/` with `provenance.jsonl`. Gate verification: explicit-file `security-scan.sh --no-baseline`, residual-path privacy sweep (both backed by scratch-copy red controls), and `utils/pdda/pdda.sh run` (zero errors).

## Checkout manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1790. The task clone is the sibling folder `XYZ-forge-gh1790-headless-producer-smoke-2026-12-02` on branch `fix/XYZ-forge-gh1790-headless-producer-smoke-2026-12-02`. Disposable `-smoke`, per-cell `-smoke-<run-id>`, `-gate` clones, and P2/P3 probe-clone paths will be recorded there before creation and audited/retired before handoff.
