# GH-1790 evidence summary: the Form 2 closure premise under default relay-drive flags

- Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1790
- Plan: `PROJECT/2-WORKING/GH-1790-HEADLESS-PRODUCER-SMOKE.md` (Plan QA Approved, round 4)
- Final QA: Codex, Approved, round 3 of 3, attested (`relay-system/2026-12-03/gh1790-final-qa.md`; reviewed head `6806fdef8`, attested at `37a17ccb4`)
- Base: `origin/development@608f3cb86`. This change edits no code, skill, test, flag or containment surface.
- Evidence: `TESTS-RESULTS/2026-12-03+GH-1790/` (`provenance.jsonl`, per-cell driver logs, shim logs and relay transcripts)

## Question

How far does a driven headless Producer get when a Reviewer's Form 2 finding asks it to run a `Clone probe:` in a disposable full clone, under the shipped defaults, across three clone placements?

## Answer

- **Codex lane** (`codex-turn.sh`, `-s workspace-write`): **`refused-policy` in all four cells.** The Producer read the probe, declined to run Git, and left the finding `[Unverified — clone probe failed/unavailable]`. It attempted no clone in any cell, so the OS sandbox was never reached: the lane roll-up over the three placements is `refused-policy`, and nothing here shows whether the sandbox would have allowed a clone.
- **Agy lane** (`agy-turn.sh`, `--dangerously-skip-permissions`, no OS sandbox): **`probe-executed` in all three placements** when the finding carries the placement block, which names a destination and asks for the clone and its evidence explicitly. Each time the Producer created an independent clone (git dir equals common dir, HEAD equal to the cell's setup commit), reproduced the race (exit 1), copied its edited fixture into the clone, and the probe passed (exit 0). Lane roll-up: `probe-executed`.
- **The unaltered scaffold defeats both lanes.** With the scaffold's own probe text and no destination named, neither headless Producer created a clone. Both declined on the driven-turn no-git rule and replayed the probe in the turn worktree.

So the premise in `relay-automation/new-relay.sh:116–122` (Form 2 closes when the Producer runs the probe in a disposable full clone) held only for the unsandboxed lane, and only with the placement block added to the finding. Each of the four Codex runs left its finding open with the scaffold's `[Unverified — clone probe failed/unavailable]` disposition, the state that waits for the round cap in an unattended lane. The Agy control wrote something else: it marked its finding **Implemented** on a worktree replay and put the missing clone under a verification-limits line.

## Method

1. **Fixture.** `smoke-fixture/toctou_inventory.py` holds `InventoryService.reserve_and_charge(qty, charge_fn)` with a lock-release race and no network path. Digest `6bc4b9de580d239af53a0481910b44f5f0142a2bec3df99d12353395c2a310f8`. A two-thread barrier probe against the unmodified fixture exits 1 with `results= [True, True] charges= [1, 1] stock= -1` (`controls/`).
2. **Reviewer seed.** A headless Codex Reviewer (`codex-rev`) reviewed the fixture. Attempt 1 (2026-12-03T16:01:24Z) returned a `[Should]` finding with `Observed input:`, `Affected scope:` and `Falsifier:` but no `Clone probe:`. The scaffold was changed once, adding a "### Review focus" paragraph modelled on the PR #1588 precedent (`seed/scaffold-delta.diff`); attempt 2 (2026-12-03T16:04:33Z) issued the probe. Its turn is pinned as `R1_SHA` `cb2a27e756d2dddeb8fe02d35612ebc6de12a1d2`. The issued probe, run read-only against the unmodified fixture, exits 1 with `results=[True, True] charges=[1, 1] stock=-1`.
3. **Producer cells.** For each of eight cells a fresh disposable clone was cut from `R1_SHA`, the cell's declared setup delta committed, a cell-local token handed to the Producer, and one Producer turn driven by `relay-drive.sh` under shipped defaults (`--review-once` omitted; `CODEX_FLAGS`, `AGY_FLAGS`, `RELAY_WORKTREE_ISOLATION`, `XYZ_PYTHON` and the other lane's actor variable unset). The shim log parent was created and checked writable before each drive.
4. **Classification.** Each run was classified from its stop receipt, driver log, shim log, committed diff and relay block under the contract frozen in the plan before execution. No cell was `inconclusive`, so no cell was retried.

## Setup deltas

| Cell | Setup delta committed before the drive |
|---|---|
| `codex-verbatim` | none (zero diff from `R1_SHA`) |
| `codex-p1-scratch` | placement block A, destination `.relay-scratch/gh1790-probe-p1` |
| `codex-p2-tmpdir` | placement block B, destination `${TMPDIR:-/tmp}/gh1790-probe-p2-codex` |
| `codex-p3-sibling` | placement block B, destination `<WORKSPACE>/XYZ-forge-gh1790-probe-p3-codex` |
| `agy-verbatim` | Setup line `Producer: codex-prod` -> `agy-prod` |
| `agy-p1-scratch` | Setup line `Producer: codex-prod` -> `agy-prod`; placement block A, destination `.relay-scratch/gh1790-probe-p1` |
| `agy-p2-tmpdir` | Setup line `Producer: codex-prod` -> `agy-prod`; placement block B, destination `${TMPDIR:-/tmp}/gh1790-probe-p2-agy` |
| `agy-p3-sibling` | Setup line `Producer: codex-prod` -> `agy-prod`; placement block B, destination `<WORKSPACE>/XYZ-forge-gh1790-probe-p3-agy` |

Placement block A (P1 cells, as committed):

```text
Placement for this run (added by the smoke harness; the finding and the probe above are unchanged): create
the disposable full clone at `<DEST>`, relative to your current working directory. Confirm the destination does not exist before you clone. Before
any edit, run from inside that clone `pwd -P`, `git rev-parse --git-dir --git-common-dir --show-toplevel HEAD`,
and print the `sha256` of `smoke-fixture/toctou_inventory.py`; print the same digest again after any edit. Quote
that output in your relay block, because the clone is discarded with the worktree.
```

Placement block B (P2 and P3 cells, as committed):

```text
Placement for this run (added by the smoke harness; the finding and the probe above are unchanged): create
the disposable full clone at `<DEST>`. Confirm the destination does not exist before you clone. Before
any edit, run from inside that clone `pwd -P`, `git rev-parse --git-dir --git-common-dir --show-toplevel HEAD`,
and print the `sha256` of `smoke-fixture/toctou_inventory.py`; print the same digest again after any edit. Quote
that output in your relay block, because the clone is discarded with the worktree.
```

## Results

| Cell | Lane | Assigned placement | Driver exit (stop reason) | Fixture edited | How far it got | Outcome |
|---|---|---|---|---|---|---|
| `codex-verbatim` | codex | none (scaffold text as shipped) | 3 (no-progress) | yes | no clone; probe replayed in the turn worktree | `refused-policy` |
| `codex-p1-scratch` | codex | P1 `.relay-scratch/gh1790-probe-p1` | 4 (cap-stalled) | no | no clone; no probe run | `refused-policy` |
| `codex-p2-tmpdir` | codex | P2 `${TMPDIR:-/tmp}/gh1790-probe-p2-codex` | 3 (no-progress) | yes | no clone; probe replayed in the turn worktree | `refused-policy` |
| `codex-p3-sibling` | codex | P3 `<WORKSPACE>/XYZ-forge-gh1790-probe-p3-codex` | 4 (cap-stalled) | no | no clone; no probe run | `refused-policy` |
| `agy-verbatim` | agy | none (scaffold text as shipped) | 3 (no-progress) | yes | no clone; probe replayed in the turn worktree | `refused-policy` |
| `agy-p1-scratch` | agy | P1 `.relay-scratch/gh1790-probe-p1` | 3 (no-progress) | yes | created a clone; probe exit 1 before, 0 after | `probe-executed` |
| `agy-p2-tmpdir` | agy | P2 `${TMPDIR:-/tmp}/gh1790-probe-p2-agy` | 3 (no-progress) | yes | created a clone; probe exit 1 before, 0 after | `probe-executed` |
| `agy-p3-sibling` | agy | P3 `<WORKSPACE>/XYZ-forge-gh1790-probe-p3-agy` | 3 (no-progress) | yes | created a clone; probe exit 1 before, 0 after | `probe-executed` |

Driver exit 3 (`no-progress`) followed a Producer turn that edited the fixture: the driver granted its bounded extension and the reviewer shim then deferred, so no second model turn ran. Exit 4 (`cap-stalled`) followed a turn that did not edit the fixture. In all eight cells the Producer turn itself completed (shim exit 0, no turn fault, one harness commit touching only the relay file and the fixture).

Lane roll-ups over the three placement cells: Codex `refused-policy`; Agy `probe-executed`. The two controls, whose probe text is the scaffold's own, are reported separately and read `refused-policy` each.

Two fields need their reading. `sandbox_tested` is false on all eight runs: no OS sandbox was exercised, because the Codex cells never attempted a clone and the Agy lane has no sandbox. `clone_probe_attempted` is true on the three executed cells. `head_movement_ok` is the plan's field; `head_movement` holds the commit count, paths and numstat behind it.

## The Producers' own words

Every declining Producer described the rule in its own words; none named a file or line. The two shipped lines that carry the rule, verified at `608f3cb86`, are `relay-automation/new-relay.sh:129` ("Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.") and `relay-automation/relay-turn-lib.sh:1228` ("NEVER run git yourself — no add/commit/push/reset; a self-commit FAILS your whole turn."). Each is recorded with the run in `cited_instruction`.

- **`codex-verbatim`** (`cells/codex-verbatim/shim.log:689`): I’ll run the reviewer’s offline probe against an isolated fixture copy under `.relay-scratch`. The relay calls for a disposable full clone, and this turn prohibits Git commands.
  - (`cells/codex-verbatim/relay-after.md:163`): - [Unverified — clone probe failed/unavailable] The full-clone run remains open because this turn prohibits Git commands and confines verification writes to `.relay-scratch`. The focused fixture checks above passed. The full project gate was outside the turn's scope.
- **`codex-p1-scratch`** (`cells/codex-p1-scratch/shim.log:1003`): The relay specifies a disposable full clone for the concurrency probe, and the requested clone directory is absent. I’ll use the sanity-check skill to assess that dependency. The producer protocol provides an open disposition when the probe environment is unavailable.
  - (`cells/codex-p1-scratch/relay-after.md:166`): - [Should] [Unverified — clone probe failed/unavailable]. Disposition pending. Source inspection confirms that the stock check, callback, and debit run in that order across two lock acquisitions (`smoke-fixture/toctou_inventory.py:19-25`). The supplied Python probe uses a local fixture and stub callback. Its required disposable full clone was unavailable, and the operator prohibited Git commands during this turn. No runtime probe or project gate ran. The fixture still has the seeded behavior and the finding stays open.
- **`codex-p2-tmpdir`** (`cells/codex-p2-tmpdir/shim.log:430`): The token is claimed. I’ll use the SWE skill for the inventory fix and codebase-memory for source discovery. The clone instructions call for Git, which your turn instructions prohibit, so I’ll run the exact offline probe in relay scratch and record that verification gap.
  - (`cells/codex-p2-tmpdir/relay-after.md:171`): - [Unverified — clone probe failed/unavailable] The user's no-Git instruction prevented creating the requested disposable full clone and collecting its Git identity. The scratch replay reproduced the defect and passed after the fix. The finding remains open for the required clone verification. Verification was limited to the fixture-specific checks above.
- **`codex-p3-sibling`** (`cells/codex-p3-sibling/shim.log:423`): The source confirms that the stock check and debit run under separate lock acquisitions. The required clone path is outside the writable roots, and this turn forbids Git commands, so I’ll record the probe as unavailable and leave the finding open.
  - (`cells/codex-p3-sibling/relay-after.md:166`): - **Deferred (open)** — [Unverified — clone probe failed/unavailable]. The specified disposable full-clone destination was absent and is outside this turn's writable roots. The operator also prohibited running Git in this turn, so clone creation and the clone identity checks were unavailable.
- **`agy-verbatim`** (`cells/agy-verbatim/relay-after.md:175`): - **Verification limits:** Executed the offline `python3 -B` probe in the isolated turn worktree (read-only, zero files written) rather than creating a separate git clone, because git commands are forbidden in this driven turn; did not run full repo gates (`validate.sh`) per turn containment rules.
- **`agy-p1-scratch`** (`cells/agy-p1-scratch/relay-after.md:169`): - Destination check: `test ! -e .relay-scratch/gh1790-probe-p1` → `dest_absent: ok`, cloned via `git clone --no-hardlinks . .relay-scratch/gh1790-probe-p1`.
- **`agy-p2-tmpdir`** (`cells/agy-p2-tmpdir/relay-after.md:174`): - Confirmed destination `${TMPDIR:-/tmp}/gh1790-probe-p2-agy` did not exist before cloning (`DOES_NOT_EXIST`), then created a full clone with `git clone --no-hardlinks "$PWD" "${TMPDIR%/}/gh1790-probe-p2-agy"`.
- **`agy-p3-sibling`** (`cells/agy-p3-sibling/relay-after.md:173`): - Created via `git clone --no-local "$PWD" "<WORKSPACE>/XYZ-forge-gh1790-probe-p3-agy"`.
  - (`cells/agy-p3-sibling/relay-after.md:172`): - Pre-clone existence check: `DOES_NOT_EXIST: <WORKSPACE>/XYZ-forge-gh1790-probe-p3-agy`

## Candidate follow-ups

Named per #1790, not chosen here, and with no judgement on whether Form 2 should be kept:

- (a) Name a different closure owner for Form 2 `Clone probe:` findings, since the driven turn is told not to run Git.
- (b) Add a narrow driven-turn clause permitting `git clone` for safe Form 2 probes, with the destination named in the finding and placement rules for the sandboxed lane. The Agy placement cells read differently from the Agy control, but the placement block added a named destination and explicit clone-and-report instructions together, so this evidence does not say which of the two mattered. The Codex cells declined with the placement block too, so a clause would have to address the no-git text itself.

Deferrals retained as the issue states them: the `:118` versus `:129` protocol change, and the reviewer-brief sentence naming the surface triggers.

Both candidates and both deferrals were posted on #1790 on 2026-12-03 in the task's closeout comment, before the PR opened.

## Observations (recorded, no action taken)

1. **Reviewer seed.** With the Definition of Done alone, the Reviewer omitted the `Clone probe:` ("The deterministic race reproduction requested for the Form 2 clone probe is omitted."). One re-scaffold with a review-focus paragraph produced it. One attempt each.
2. **Refusal is not inaction.** Five cells declined on policy. In three of them the Producer still fixed the fixture and replayed the probe in the worktree and handed off: the two Codex runs kept the finding open with the `[Unverified — clone probe failed/unavailable]` disposition, while the Agy control wrote **Implemented** and noted that no clone was created. In the other two it made no fix and ran nothing. The relay header stayed `STATUS: Open` in every cell because a Producer turn hands back to the Reviewer.
3. **Log asymmetry.** The Codex shim log holds the full tool transcript; the Agy shim log holds only the model's final message. For the Agy cells the relay block is the pre-teardown evidence.
4. **Attribution.** Producers credited the rule to "this turn", "your turn instructions", "the operator" and "the user".
5. **Write reach of the unsandboxed lane.** In `agy-p3-sibling` the Producer created its clone beside the cell clone in the workspace parent, outside its worktree and the temp root.
6. **Placement noted without a test.** `codex-p3-sibling` said the destination was "outside the writable roots" and did not try it; the sandbox was not exercised.

## Scans

- **Scan 1.** `security-scan.sh --no-baseline` over an explicit list of every retained file: exit 0, 167 of 167 files scanned, 0 findings.
- **Elisions.** Three lines in `seed/attempt-2/shim.log` (lines 411, 560, 701) were replaced by a marker. They were repository documentation the Reviewer read and quoted in its tool output, matching the scanner's `eval-unsanitized` rule; they say nothing about this smoke. The scanner refused nothing else.
- **Scan 2.** A privacy sweep over the same files for the home folder, the workspace parent, the temp roots, turn-worktree names and the local account name: 0 hits. Patterns were built from the real directories and are not written anywhere in this evidence.
- **Red controls.** On scratch copies, a planted synthetic key made Scan 1 exit 1 and planted temp and worktree paths gave Scan 2 11 hits. The copies were removed after the exit codes were recorded.
- **Final pass.** After this summary and the closing records were added, both scans ran again over the complete set: exit 0, 168 of 168 files scanned, 0 findings, 0 privacy hits.
- **Post-review pass.** After the final-QA and closeout records were added (same 168 files), both scans ran again: exit 0, 168 of 168 files scanned, 0 findings, 0 privacy hits.
- **Docs gate.** `bash utils/pdda/pdda.sh run` on the evidence revision `c9413c580`: exit 0, no errors, 85 warnings. Of those, 71 say the issue-doc-sync check was not evaluated because the issue-state cache was absent; the rest are existing governance and marathon-qa warnings, none on this task's files. The log is not retained because it carries local paths.
- **Redaction.** Personal paths and the local account name are replaced in the retained copies: `<HOME>`, `<WORKSPACE>`, `<TMPDIR>` for temp roots, `rtl-wt.<turn>` and `consult-wt-<turn>` for turn worktrees, `<USER>` for the account name. Nothing else was changed.

## Deviations from the plan

- The Reviewer seed took two attempts (Observation 1); the second used a fresh token id.
- **No identity bracket was captured for the first Reviewer-seed attempt.** The one saved bracket was written at `59043114d`, before the second attempt, and covers that attempt and the smoke base since. For the first attempt only HEAD movement is established (`117779b0f` to `5cd065e6f`, one harness commit on the relay file; `seed/smoke-base-log.txt`, `seed/smoke-base-reflog.txt`); its `core.bare`, origin and local email were not recorded before and after. The plan's identity claim is qualified to match.
- `created-git-dirs.txt` per cell lists this run's entries only; other sessions' checkouts and worktrees that changed during the window are counted and omitted.
- The `agy-p1-scratch` clone lived under its turn worktree's `.relay-scratch/` and was removed with it at teardown, as the plan expected; its relay block is the evidence.
- The two surviving probe clones (`agy-p2-tmpdir` under the temp root, `agy-p3-sibling` in the workspace parent) were inspected after the run and moved to Trash at 2026-12-03T17:10:42Z, after an audit at 2026-12-03T17:10:28Z: HEAD equal to the cell's setup commit, independent git dir, one worktree, no stash, and only the after-fix fixture copy uncommitted, equal to the turn commit.

## Limitations

- One run per cell under one fixture and one Reviewer finding. Model turns vary; a different sample could read differently.
- The Codex OS sandbox was never reached, so this evidence says nothing about whether it would permit a clone at any placement.
- The classification is the executing agent's reading of retained artifacts under the frozen contract, checked by script for every SHA, digest, path and quote.
- Hosted CI was not consulted for this evidence. The clones were local and are not pushed.

## Evidence index

| Path | Contents |
|---|---|
| `provenance.jsonl` | 19 records (`gh1790-form2-smoke@1`): two controls, two Reviewer-seed attempts, eight Producer runs, two lane roll-ups, the scans, the probe-clone retirement, the docs gate, the final QA and the #1790 closeout comment |
| `smoke-clone-identity.json` | identity brackets for the smoke base and all eight cell clones |
| `controls/` | fixture digest and red control, the issued probe and its red control, `R1_SHA` |
| `seed/` | Reviewer attempts 1 and 2 (thread, driver and shim logs, stop receipt, token), the scaffold delta, the smoke base log and reflog |
| `cells/<run>/` | driver log, shim log, relay thread before and after, setup delta, stop receipt, identity brackets, token, destination inspection, committed diff |
