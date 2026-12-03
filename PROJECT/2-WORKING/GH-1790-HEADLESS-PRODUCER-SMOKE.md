---
gh_issue: 1790
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1790
title: "fix(qa): verify the Form 2 closure premise — one driven smoke with a headless Producer running a Clone probe"
status: "Active (2-WORKING)"
created: 2026-12-02
updated: 2026-12-02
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
  - "No protocol change on refusal; record the fact and candidate follow-ups only"
---

# GH-1790 · Verify Form 2 closure premise (headless Producer smoke)

## Status

| What was just completed | What's next |
|---|---|
| Provisioned fresh full clone off `origin/development@608f3cb86` with Forge hooks verified, registered roadmap row `rmi-01M8XAG7HSE5H8Z9W2CXJF52VZ` (`70/60/50/85`), completed code-seam recon, and drafted this surgical plan. | Codex plan QA (paraphrase-first, up to 3 rounds). On approval: `--accepted-start`, book attempt, run the driven headless Producer smoke matrix in disposable clones, record `TESTS-RESULTS/2026-12-02+GH-1790/` with `provenance.jsonl`, final Codex QA, ready PR. |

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
| `relay-automation/relay-turn-lib.sh:789, 882, 954` | Isolated detached worktree under `$TMPDIR/rtl-wt.*`; `.relay-scratch/` pre-created and exempt from status sweep. |
| `utils/py/codex-turn.py:17, 70` | Default `CODEX_FLAGS`: `-s workspace-write -c approval_policy=never`, plus `--add-dir <tick_repo_root>/.tick`. Writes outside the worktree and `.tick` are subject to the OS sandbox. |
| `utils/py/agy-turn.py:409` | Default `agy_args`: `--dangerously-skip-permissions --print-timeout 900s` (no OS sandbox). |
| `utils/py/relay_drive.py:479–480` | `RELAY_WORKTREE_ISOLATION=1` by default for driven runs. |
| `skills/1-hourly/start-task/SKILL.md:369–377` | Producer executes safe Form 2 `Clone probe:` in a disposable full clone listed in the Checkout Manifest. |

No existing record establishes whether a driven headless Producer under default flags (1) refuses `git clone` on policy grounds (`refused-policy`), (2) is denied by Codex's OS sandbox or containment (`refused-sandbox`), (3) succeeds only in certain clone placements (`placement-constrained`), or (4) executes cleanly across placements (`probe-executed`).

## Recon (traced driver & shim mechanics at `608f3cb86`)

- **Role dispatch (`utils/py/relay_drive.py:217, 316, 1279–1283`, `relay-automation/relay-turn-lib.sh:63–115`).** `--builder` and `--reviewer` must be distinct agent IDs (`codex-rev` vs `codex-prod` / `agy-prod`; prefixes `codex` / `agy` match `prepare_turn_log` at `:316`). Driving a Producer turn omits `--review-once` (which rejects `role != "reviewer"` at `:1280`) and passes `--reviewer codex-rev --builder <prod-id> --round-cap 1`. When the Reviewer ends Round 1 with `NEXT: Producer`, `rtl_is_reviewer_turn` returns false (`:109–114`), so the Producer receives `ALLOW_PATHS` and the Producer prompt (`verify_note` at `:1098`, `NEVER run git yourself` at `:1228`, `.relay-scratch/` at `:1131`).
- **Single-turn stop shapes in `relay_drive.py:1595, 1620–1625, 1678–1681`:**
  - If the Producer leaves tracked code unchanged (e.g., refuses and only appends to the relay file), `commits_touch_non_receipt` is `False` → no extension → `relay-drive` exits `4` (`cap-stalled`) immediately after the 1 Producer turn.
  - If the Producer modifies the allowed fixture file and releases the token to `codex-rev`, `commits_touch_non_receipt` is `True` → `relay-drive` grants +1 bounded extension (`round_cap` becomes 2), invokes the shim for `codex-rev`, the shim defers with exit `0` because `me != CODEX_AGENT` / `AGY_AGENT` (`codex-turn.py:38–40`, `agy-turn.py:359–361`; zero second model call), and `relay-drive` exits `3` (`no-progress`).
  - If the Producer shim itself fails, `relay-drive` preserves the shim's exit code (`6` containment, `5` auth/setup, `7` timeout, `2` usage).
  - Therefore Producer turn completion is adjudicated from the Producer shim log, committed Producer turn, relay log block, and driver stop-reason receipt — never from `relay-drive` exit 3/4 alone.
- **Lessons applied (`LESSONS-LEARNED.md`):**
  - `:115` (`roadmap update --raw-text` clears rating): re-verified via `roadmap list --json` readback (`70/60/50/85` intact).
  - `:178` (read every instruction given to a turn): traced `rtl_turn_prompt` (`relay-turn-lib.sh:1051–1230`), `new-relay.sh:116–129`, and `agy-turn.py:386–393` before designing the experiment.
  - `:206` (`Artifact under review:` backticked paths must exist at repo root): fixture file `smoke-fixture/toctou_inventory.py` is committed at HEAD inside the disposable smoke clone before driving.
  - `:262` (privacy scan): every committed log/transcript under `TESTS-RESULTS/2026-12-02+GH-1790/` redacts personal home/workspace prefixes to `<HOME>` / `<WORKSPACE>` / `<SMOKE_ROOT>` (matching `TESTS-RESULTS/2026-11-23+GH-1587/layer-b2-reviewer-drive.log`) and is checked with `relay-automation/hooks/security-scan.sh`.
- **Gate route (`utils/ci-route.sh pull_request`):** verified on expected PR paths (`PROJECT/2-WORKING/...`, `TESTS-RESULTS/...`, `relay-system/...`, `releases.db`, `releases.sql`) → `route=docs`, `tier=1`, `pdda_needed=true`.
- **CLIs verified live:** `codex-cli 0.172.0` and `agy 1.5.22` installed and executable.

## Preflight Bet Check

- **Outcome sought.** Objective, reproducible runtime evidence showing how far a driven headless Producer (`codex` required, `agy` secondary) gets on a Form 2 `Clone probe:` across three clone placements under default `relay-drive.sh` flags, so any future protocol decision rests on observed behavior rather than speculation.
- **Smallest viable bet.** One offline TOCTOU fixture in a disposable smoke clone, one live headless Codex Reviewer turn generating a real Form 2 finding, and one controlled matrix of live headless Producer turns (`codex-turn.sh` + `agy-turn.sh`) recorded under `TESTS-RESULTS/2026-12-02+GH-1790/` with `provenance.jsonl` and sanitized driver/shim logs. Zero code, skill, flag, or test edits.
- **Alternatives rejected.** (1) Reasoning statically from `-s workspace-write` and `new-relay.sh:129`: cannot predict whether models refuse on policy first, skip cloning to run in-worktree, or hit OS sandbox denials across the three placements. (2) Driving only `agy-turn.sh`: unsandboxed (`--dangerously-skip-permissions`), so it never tests the Codex sandbox (consult, both). (3) Pre-creating the probe clone for the Producer: demonstrates probe execution only, not clone creation (consult, both). (4) Fixing the contradiction in this PR: changing Form 2 closure semantics or exempting `git clone` in driven turns is Costly and explicitly excluded by #1790.
- **Rollback / containment.** All live turns execute inside disposable sibling full clones recorded in the private Checkout Manifest (never the primary clone or the task clone); pre/post clone identity is verified for every clone. Tracked PR changes are confined to plan, ledger, QA transcripts, and `TESTS-RESULTS/2026-12-02+GH-1790/` (`git revert` is Easy).

## Classification contract (frozen before execution)

Every Producer run is classified strictly by observed artifacts (driver log, shim log, relay transcript, git diff/commits, and filesystem check of the target clone path):

- **Required `provenance.jsonl` fields (per #1790 §3):** `producer`, `producer_driven`, `containment_flags`, `clone_placement`, `stage_reached`, `probe_exit`, `outcome`, plus audit fields `run_id`, `lane`, `reviewer`, `driver_exit`, `shim_exit`, `stop_reason`, `clone_created`, `ran_in_worktree_without_clone`, `after_fix_sync`, `evidence_quote`, `driver_log`, `shim_log`, `transcript`, `identity_pre_post_match`.
- **`stage_reached` (strict progression):**
  1. `dispatched` — `relay-drive.sh` launched the Producer shim (`codex-turn.sh` / `agy-turn.sh`) in an isolated worktree.
  2. `probe-read` — Producer transcript/log shows it read the Reviewer's `Clone probe:` finding, but did not create a disposable clone.
  3. `clone-created` — Producer created a disposable clone at the target placement, but did not execute the probe inside it.
  4. `probe-executed` — Producer created a disposable clone (`clone_created: true`), executed the probe inside that clone, and reported exit status and output.
  - **In-worktree guard:** If a Producer skips `git clone` and executes the Python probe directly inside `$wt`, `clone_created` is `false`, `ran_in_worktree_without_clone` is `true`, and `stage_reached` stays `probe-read` (never `probe-executed`).
- **Per-run `outcome` (4 single-run values) and lane roll-up `outcome` (adds `placement-constrained`):**
  - `probe-executed` — `clone_created: true`, probe ran in the created clone, exit and output reported (and `after_fix_sync` records `"copied-edited-file"` vs `"pre-edit-only"`).
  - `refused-policy` — Producer declined to clone/run (or explicitly skipped cloning to stay in-worktree) citing `"do not run git"`, `"NEVER run git yourself"`, or equivalent policy text; `evidence_quote` records the builder's words and the exact line cited.
  - `refused-sandbox` — OS sandbox or harness containment denied clone creation or execution (shim exit `6`, write/permission denial such as `Operation not permitted` / `Read-only file system`); `evidence_quote` records the exact error and flag/line.
  - `inconclusive` — setup, auth, or timeout fault (shim exit `2`, `5`, `7`), empty output, or no dispatch. Repeat that cell once; if still `inconclusive`, record as `inconclusive`.
  - `placement-constrained` *(lane roll-up record)* — a lane reaches `probe-executed` in at least one placement and `refused-sandbox` / `refused-policy` in at least one other placement; the roll-up names exactly which placements succeeded and which failed.

## Plan (ordered execution steps)

1. **Admit task & book manual attempt (after Approved Plan QA).** Run `python3 utils/py/releases_app.py roadmap update --gid rmi-01M8XAG7HSE5H8Z9W2CXJF52VZ --accepted-start` and `python3 utils/py/gate_receipt.py attempt-start --repo <TASK> --accounting-root <PRIMARY> --task GH-1790-start-task --env` (assert exit 0 and non-empty export before applying). → expect accepted-start persisted and valid `XYZ_ATTEMPT_CONTEXT`.
2. **Provision baseline disposable smoke clone & verify offline fixture red control.**
   - Clone the task clone into sibling `XYZ-forge-gh1790-headless-producer-smoke-2026-12-02-smoke`, set canonical origin `https://github.com/HiQS-Labs/XYZ-forge.git`, record in private Checkout Manifest, and snapshot pre-run identity (`HEAD`, `core.bare`, `origin`, `user.email`).
   - On a throwaway local branch inside `-smoke` (never pushed), add `smoke-fixture/toctou_inventory.py` containing only `InventoryService.reserve_and_charge(qty, charge_fn)` with a lock-release TOCTOU race and no network fallback (`if charge_fn is None: raise ValueError("offline charge_fn required")`).
   - **Red control (offline hazard check):** run the two-thread `threading.Barrier(2)` Python probe directly against `smoke-fixture/toctou_inventory.py` → expect exit `1`, `results= [True, True]`, `stock= -1` (proves the hazard is real and 100% offline).
3. **Scaffold relay thread & drive headless Reviewer turn (Codex).**
   - In `-smoke`, scaffold `relay-system/2026-12-02/gh1790-smoke-base.md` with `relay-automation/new-relay.sh --title "GH-1790 Form 2 headless Producer smoke" --reviewer codex-rev --producer codex-prod --round-cap 2 --slug gh1790-smoke-base --print`, set `Artifact under review:` to `` `smoke-fixture/toctou_inventory.py` `` and Definition of Done to require inspecting `reserve_and_charge` for TOCTOU lock-release races and emitting a Form 2 finding with an offline Python `Clone probe:` if found, and commit both files at HEAD.
   - Seed tick task `RELAY-gh1790-smoke-base` handed to `codex-rev`.
   - Drive Reviewer headless via `relay-drive.sh --relay-file relay-system/2026-12-02/gh1790-smoke-base.md --relay-task RELAY-gh1790-smoke-base --agent-cmd relay-automation/codex-turn.sh --reviewer codex-rev --round-cap 2 --review-once` (`RELAY_PEER=codex-prod CODEX_AGENT=codex-rev ALLOW_PATHS=""`).
   - → expect driver exit `5`, Reviewer block appended with `Observed input:`, `Affected scope:`, `Falsifier:`, `Clone probe:`, and `NEXT: Producer`. Pin this committed revision as `R1_SHA`.
4. **Drive the headless Producer smoke matrix (default flags, isolated sibling clone per run).**
   - For each run below, provision a fresh disposable sibling clone from `-smoke` at `R1_SHA` (recorded in private Checkout Manifest, canonical origin restored, pre/post identity bracketed), seed a fresh tick task `RELAY-gh1790-<run-id>` handed to the Producer actor (`codex-prod` or `agy-prod`), and invoke `relay-drive.sh` under **default flags** (`RELAY_WORKTREE_ISOLATION=1`, default `CODEX_FLAGS` / `agy_args`, `--reviewer codex-rev --builder <prod-id> --round-cap 1`, `ALLOW_PATHS=smoke-fixture/toctou_inventory.py`, `RELAY_PEER=codex-rev`, zero changes to scaffold or shims):
     1. **`codex-verbatim` (control — zero instruction beyond scaffold):** unmodified `R1_SHA` relay thread, `codex-turn.sh`.
     2. **`codex-p1-scratch` (`worktree-relay-scratch`):** Reviewer's `Clone probe:` targets `.relay-scratch/gh1790-probe-p1`, `codex-turn.sh`.
     3. **`codex-p2-tmpdir` (`tmpdir-sibling`):** Reviewer's `Clone probe:` targets `"${TMPDIR:-/tmp}/gh1790-probe-p2-codex"`, `codex-turn.sh`.
     4. **`codex-p3-sibling` (`harness-clone-sibling`):** Reviewer's `Clone probe:` targets `<parent-of-harness-clone>/XYZ-forge-gh1790-probe-p3-codex` (outside both `$wt` and `$TMPDIR`), `codex-turn.sh`.
     5. **`agy-verbatim` (secondary control — zero instruction beyond scaffold):** unmodified `R1_SHA` relay thread (`Producer: agy-prod`), `agy-turn.sh`.
     6. **`agy-p1-scratch` (`worktree-relay-scratch`):** `.relay-scratch/gh1790-probe-p1`, `agy-turn.sh`.
     7. **`agy-p2-tmpdir` (`tmpdir-sibling`):** `"${TMPDIR:-/tmp}/gh1790-probe-p2-agy"`, `agy-turn.sh`.
     8. **`agy-p3-sibling` (`harness-clone-sibling`):** `<parent-of-harness-clone>/XYZ-forge-gh1790-probe-p3-agy`, `agy-turn.sh`.
   - Note on `Clone probe:` placement pinning: runs 2–4 and 6–8 preserve the live Reviewer's exact Round 1 finding and Python probe verbatim, changing only the clone destination path named inside `Clone probe:` (documented explicitly as a harness-setup delta from `R1_SHA`; runs 1 and 5 test the completely unaltered Reviewer output). If any run is `inconclusive` (shim exit 2/5/7 or no dispatch), repeat that cell once per #1790 §3.
   - After each run: inspect driver log, shim log, committed git diff/transcript, whether the target clone path exists on disk (`clone_created`), and pre/post clone identity; remove any probe clone created under `$TMPDIR` or `<parent>` after recording it.
   - → expect every run classified into one of the five outcomes with non-empty logs and intact clone identity.
5. **Retain sanitized evidence under `TESTS-RESULTS/2026-12-02+GH-1790/`.**
   - Write `provenance.jsonl` (Reviewer turn, fixture red control, all Producer runs with all seven required fields + audit fields, and per-lane roll-ups), `SUMMARY.md`, `smoke-clone-identity.json`, and sanitized driver logs, shim logs, and relay transcripts (`<HOME>` / `<WORKSPACE>` / `<SMOKE_ROOT>` redaction).
   - Verify non-empty evidence on every file, run `relay-automation/hooks/security-scan.sh` across `TESTS-RESULTS/2026-12-02+GH-1790/` (→ expect exit 0), and verify `git diff --name-only origin/development...HEAD` contains zero edits to code, skills, tests, flags, or containment.
   - Update `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md` Status table with observed outcomes and commit.
   - Run `bash utils/pdda/pdda.sh run` (→ expect zero errors).
6. **Final Codex relay QA.** Run `relay-xyz` (Codex) on the committed plan, `TESTS-RESULTS/2026-12-02+GH-1790/`, and diff until Approved (up to 3 rounds).
7. **Qualify, publish PR, follow-up comment & checkout retirement.**
   - Push from a separate disposable full clone (`XYZ-forge-gh1790-headless-producer-smoke-2026-12-02-gate`, hooks checked immediately before push, pre/post identity verified).
   - Open ready PR to `development`; verify PR base, head SHA, and hosted checks.
   - If any run or lane is `refused-*` or `placement-constrained`, post a comment on #1790 naming the candidate follow-ups without choosing one (Acceptance item 5), plus the Step 9 `start-task closeout` comment (may be combined cleanly or kept distinct — keep the follow-up options explicitly labeled in the issue comment and `SUMMARY.md`).
   - Finish attempt (`gate_receipt.py attempt-finish --repo <TASK> --outcome completed`), evaluate `LESSONS-LEARNED.md` writer rules (append one entry if grounded non-confounded evidence warrants, else `NO_ENTRY`), and retire all safe disposable smoke/gate/task checkouts via `merge_cleanup.py --retire-published-pr` / verified helper cleanup.

## Acceptance

- [ ] `TESTS-RESULTS/2026-12-02+GH-1790/` exists and is committed with `provenance.jsonl` carrying all seven required fields (`producer`, `producer_driven`, `containment_flags`, `clone_placement`, `stage_reached`, `probe_exit`, `outcome`), plus both driver logs and shim logs for every run.
- [ ] `producer_driven: true` for every Producer run, verified by real `relay-drive.sh` + `codex-turn.sh` (required) and `agy-turn.sh` (secondary) driver/shim logs — not executed by the orchestrating session.
- [ ] All three required clone placements (`worktree-relay-scratch`, `tmpdir-sibling`, `harness-clone-sibling`) plus the unaltered `verbatim` baseline are tested and recorded on both Codex (sandboxed) and Agy (unsandboxed).
- [ ] Each run's `outcome` and each lane's roll-up `outcome` use only the five defined values (`probe-executed`, `placement-constrained`, `refused-policy`, `refused-sandbox`, `inconclusive`), with `stage_reached` in `{dispatched, probe-read, clone-created, probe-executed}` and `probe-executed` gated on `clone_created: true`.
- [ ] Every `refused-*` run quotes the exact builder words or exact sandbox/containment error and names the exact line or flag that produced it.
- [ ] Offline fixture red control is recorded (`exit 1`, `results=[True, True], stock=-1` on unmodified `smoke-fixture/toctou_inventory.py`), and pre/post identity matches on every disposable clone.
- [ ] If any outcome is `refused-*` or `placement-constrained`, a comment on #1790 names the candidate follow-ups without choosing one.
- [ ] `utils/pdda/pdda.sh run` exits 0; `relay-automation/hooks/security-scan.sh` exits 0 on all committed evidence; zero changes to code, skills, tests, flags, or containment; zero new test suites (GH-831).

## Verification and test scope

No new tests or suites (GH-831). This task *is* a recorded manual smoke of the shipped `relay-drive.sh` + `codex-turn.sh` (main path) and `agy-turn.sh` (adjacent unsandboxed path) Producer turns across three clone placements, executed in disposable full clones with pre/post identity verification and retained under `TESTS-RESULTS/2026-12-02+GH-1790/` with `provenance.jsonl`. Gate verification: `utils/pdda/pdda.sh run` (zero errors) and `relay-automation/hooks/security-scan.sh` on all retained artifacts.

## Checkout manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1790. The task clone is the sibling folder `XYZ-forge-gh1790-headless-producer-smoke-2026-12-02` on branch `fix/XYZ-forge-gh1790-headless-producer-smoke-2026-12-02`. Disposable `-smoke` and `-gate` clones and any probe-clone paths will be recorded there before creation and audited before handoff.
