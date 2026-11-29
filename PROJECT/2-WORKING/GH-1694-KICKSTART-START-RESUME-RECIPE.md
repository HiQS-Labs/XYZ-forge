---
title: "GH-1694: Day 5 engineering batch: #1688 publish-path verification + Kickstart start/resume recipe (OL-16/OL-17)"
status: In progress
created: 2026-11-28
updated: 2026-11-28
owner: operator (via /start-task)
gh_issue: 1694
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1694
doc_type: feature
complexity: 3
risk: 2
effort: 3
ratings_provisional: false
goal: >
  Remove the two blockers for Run C: verify that the existing JogCheckpoint publishes a run's Jog rows
  with no hand copy (#1688), and write the OL-17 start/resume recipe into the existing Kickstart doc.
---

# GH-1694 — #1688 publish-path verification + Kickstart start/resume recipe

## Status

| What was just completed | What's next |
|---|---|
| Recon and #1688 rehearsal done: no code gap (see Group 1). Plan written; branch `docs/XYZ-forge-gh1694-kickstart-recipe-2026-11-28`. | Plan QA (Codex relay, 3-round cap), then write the recipe into `skills/1-hourly/kickstart/SKILL.md` |

Scope is the approved scope of #1694 (operator, 2026-11-28). It is not widened here. One branch and one PR carry both
items, because Group 1 produced no code: its record is a manual check and its procedure is written into Group 2. The PR
closes #1688.

## Per-issue map

| Issue | Requirement | Where it is met | Acceptance check (what it observes) |
|---|---|---|---|
| #1688 | A fresh landing clone sees the run's exact scoped rows, states and attempts, holds included, with no hand copy | Existing `JogCheckpoint` (`utils/py/jog_run.py:2501`), used by `jog run --checkpoint-root` (`:3130`). No code change | `TESTS-RESULTS/2026-11-28+GH-1688/` R1 compares a fresh clone's `jog_queue` to the primary's, row by row (position, status, attempts, reason). R3 is the red control: the Run A/B shape is refused by name and the fresh clone sees no rows |
| #1694 item 2 (OL-17) | A fresh reader can start and resume a run with no missing step | New section 6 of `skills/1-hourly/kickstart/SKILL.md` | `utils/pdda/pdda.sh run` green; every command cited `file:line` and re-read at its cited line; independent reader walk-through in plan QA and final QA |

## Group 1 recon (#1688): verify first

Observed (base `50c426ce2`):

- `JogCheckpoint.begin()` refuses a dirty ledger (`:2604`, "pre-existing ledger changes without an active journal") and
  unpublished local commits (`:2609`). So everything before a wake, `jog add` rows, `retry`, `bump`, must already be
  on `origin/development` when the wake starts. The wake's own journal then records `anchor` (last op receipt) and `queue`.
- A moved `development` is reconciled at publication (`_reconcile` `:2710`, `_replay` `:2761-2813`). `_replay` replays only the
  wake's own receipts after the anchor (`:2781`), and stops on a same-row overlap (`:2799`). Between-wake edits are before the anchor and, by `begin()`, already
  in the remote ledger. So the "between-wake `retry`/`bump` excluded from replay" suspicion in #1694 is not a gap: those
  edits are published first, by the run owner.
- #1694 says the existing `test/gh280-jog-marathon-adapter.sh` checkpoint cases may cover this. They do not: neither
  gh280 nor `jog-queue.sh` mentions `--checkpoint-root` (GH-1453 `SUMMARY.md`: "Neither suite exercises `--checkpoint-root`").
  Coverage is manual: GH-1453 `fixture-checks.py.txt` (A1-A16). Those checks never admit rows through `jog add`
  or put hold rows in the queue.

Decision: no code change. Rehearse the procedure with the GH-1453 fixture method as a manual check
(`rehearsal-gh1688.py.txt`), record it under `TESTS-RESULTS/2026-11-28+GH-1688/`, and write the procedure into Group 2.
A suite is not added (GH-831). A defect found by the rehearsal would be fixed inside `JogCheckpoint` only; no second
ledger writer, `run_record.py` is out (it forbids `development`, `skills/1-hourly/kickstart/scripts/run_record.py:49`).

## Group 2 plan (OL-17): docs only

Existing subsystem and writer extended: `skills/1-hourly/kickstart/SKILL.md` (no new skill, no new script).
New `## 6. Start and Resume Recipe (OL-17)` after section 5. Ordered content, each command cited `file:line`:

1. Clones and pins: run clone (= Jog primary = `LANDING_CLONE`), exec clone (`--target-root`), publication clone
   (`--checkpoint-root`), run-record checkpoint clone; clone-local primary pin; `githooks/install.sh` in each pushing clone.
2. Queue build, CLOSED and unclassified targets: what `build_queue.py` omits or mislabels, and the existing remedies
   (`--needs-operator`, `--other-session`, `Operator decision:` comment).
3. Admission, hold rows last; commit and push the admission through the gated path, before any wake.
4. Wake with `--checkpoint-root`; between-wake edits are committed and pushed first (cites the rehearsal).
5. Record-checkpoint reservation (`gate_receipt.py attempt-start`/`attempt-finish`) before `run_record.py checkpoint --push`.
6. `LANDING_CLONE` as the Jog primary; the exit 2 if it is not.
7. Landing authority: merge-cleanup, exit 4 by design for a hosted `sweep_command`, hosted `wave-reconcile` dispatched by
   the owner, verdict file, `--record-sweep`.
8. Starting from a daily-goals issue.
9. Subscription routes, observer ownership, delegation, bounded native waits.
10. Resuming under the original deadline, replacement observer verifies stopped writers.

Also: replace the stale `merge_cleanup.py:2502-2515` cite in section 1 with the current line.

## Recipe content map (commands and their cites, re-read at base `50c426ce2`)

Paths are repo-relative; `JR` = `utils/py/jog_run.py`, `JS` = `skills/2-daily/jog/SKILL.md`, `MC` =
`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `MS` = `skills/2-daily/merge-cleanup/SKILL.md`,
`BQ` = `skills/1-hourly/kickstart/scripts/build_queue.py`, `RR` = `skills/1-hourly/kickstart/scripts/run_record.py`,
`GR` = `utils/py/gate_receipt.py`, `HP` = `utils/py/harness_paths.py`, `FS` = `skills/2-daily/flywheel/SKILL.md`.

| Step | Command or rule | Cite |
|---|---|---|
| 1 Run clone = Jog primary = `LANDING_CLONE`, on `development` | `key=$(PYTHONPATH=utils/py python3 -c 'from harness_paths import primary_config_key; print(primary_config_key("."))'); git config "$key" "$PWD"` (clone-local; `--global` also resolves) | JS:276-279; HP:156,165-170 (`git -C <root> config --get` reads local or global); HP:177 `require_primary` |
| 1 Exec clone | `jog run --target-root <clone>`: separate full clone, same origin, no ledger delta | JR:542-553; JS:286-288 |
| 1 Publication clone | `jog run --checkpoint-root <clone>`: separate full clone, same origin, on `development`, clean, gate installed, with `--max-tasks N` and the real Marathon executor | JR:2525-2529, 2575-2580, 1187-1204, 2825-2832, 3130 |
| 1 Run-record checkpoint clone | `run_record.py checkpoint --record --clone --primary --branch --dest [--push]`; branch is non-integration | RR:49, 706-714; RR:430-441 (`--push` refuses a clone with no gate) |
| 1 Hooks | `bash githooks/install.sh` then `bash githooks/install.sh --check` in every clone that pushes | `githooks/install.sh:62-85` |
| 2 Queue build | `build_queue.py --repo-root . --out <run record> [--daily-goals N] [--other-session ..] [--needs-operator ..]` | BQ:386-399 |
| 2 CLOSED targets | Issue list is open-only; a CLOSED daily-goals issue exits; a CLOSED referenced issue is skipped silently, not listed under `Not queued` | BQ:429, 458-459, 472-481 |
| 2 Unclassified and mislabelled | No label match goes to Needs-operator as `unclassified; operator picks scope`; a `.md` or `.py/.sh/.txt/.json/.yml` filename in a title decides docs vs bug; `Arc/Plan/Research/Spike/Umbrella/Radar/Daily goals` titles drop to `Not queued`. Remedies already in the tool: `--needs-operator`, `--other-session`, an `--owner` `Operator decision:` comment | BQ:90-92, 153, 326-336 |
| 3 Admission, holds last | `releases jog add <GH-NUM>` appends at the end (`--pos N` inserts); a hold (`status:held`, `HELD:`, `Blocked by #N`) is parked by the wake before any lease and still spends a `--max-tasks` slot, so add work rows first and hold rows last. `jog retry` re-queues at the end (#1685, open), so follow it with `jog bump` and publish again | JS:156,162,168; releases_app.py:4726-4770, 4938-4966, 4857; JR:1850, 3332-3342 |
| 3 Publish admission before any wake | Commit only the owned ledger paths, `git add -- releases.db releases.sql` (and adopted views), then normal push of `development`; `begin()` refuses a dirty ledger or unpublished commits | JS:301-308; JR:2541-2544, 2604, 2609; rehearsal R1, R3 |
| 4 Wake | `releases jog run --target-root <exec> --builder codex --reviewer agy --max-tasks N --supervise-until <epoch> --checkpoint-root <pub>`; between-wake `retry`/`bump` are committed and pushed first | JS:13-15; JR:3130-3132; rehearsal R2 |
| 4 Checkpoint stops | Only `jog: checkpoint held: <message>` exit 2 is a checkpoint stop; a moved `development` is reconciled automatically | JS:311-350 |
| 5 Record-checkpoint reservation | before `run_record.py checkpoint --push`: `python3 utils/py/gate_receipt.py attempt-start --repo <checkpoint clone> --accounting-root <LANDING_CLONE> --task <run>-checkpoint-publish --env`, source the printed export in the same shell command as the push; after: `attempt-finish --repo <checkpoint clone> --outcome completed`. Without it the push gate refuses `task qualification has no attempt reservation` | GR:129, 199, 342-349, 360-375; #1673 (open) |
| 6 `LANDING_CLONE` pin | every `merge_cleanup.py` call passes `--primary <LANDING_CLONE>`; a `--primary` that differs from the Jog pin exits 2; `jog_land` calls `_require_jog_primary` | MC:2997-3012; JR:1558-1565; MC:1674-1690 |
| 7 Landing authority | operator approves exact heads; dry run pins `--prs N@<sha>,...`; `--execute` in the background; `sweep_command` is the hosted `gh workflow run wave-reconcile.yml --ref development`, so merge-cleanup exits 4 by design; the owner dispatches the workflow on `development`, waits natively, reads the actual hosted run and its commit SHA, writes a verdict file (`verdict: clean` naming the run that covered the tip), then `--record-sweep <file>` | `.merge-cleanup.json:3-6`; MC:3536-3550; `.github/workflows/wave-reconcile.yml:3-9`; MS:454-462, 565-577; AGENTS.md:206-207; `skills/2-daily/merge-cleanup/scripts/batch_record.py:567-585`; MC:2982, 3653 |
| 8 Daily goals | `build_queue.py --daily-goals <N>`: open issue only, unchecked `- [ ]` lines, first `#N` per line; Conveyor prepares first | BQ:398-399, 440-480; kickstart section "Daily-Goals Queue Scoping", section 2 |
| 9 Subscription routes | builder `codex`, reviewer `agy`, Claude Code is orchestrator and final reviewer, never a default headless builder; reviewer-seat quota fallback is `agy` only on a verbatim quota stop; shims run outside the Bash sandbox | JS:13; `HARNESS-MODELS-REGISTRY.md:29-30,126`; kickstart section 1 Parent step 2 (Quota fallback); `skills/1-hourly/relay-xyz/SKILL.md:462-467` |
| 9 Observer ownership and delegation | one child, parent observes, no competing writers; unsupported host halts with `missing_host_delegation_capability` | kickstart sections 1, 3 |
| 9 Bounded native waits | native watch or delegate completion event; record awaited identity, hard deadline and subscription/job identity in the handoff; end the subscription when the wait ends; no `sleep`, `Monitor`, `ScheduleWakeup`, `task_status` loops; `merge-cleanup --execute` and full gates only in native background | FS:154-165; kickstart section 1 Parent step 4, KS-07 |
| 10 Resume under the original deadline | replacement observer re-reads the run record, proves writers stopped (child, builders, lock, sessions) before any redispatch, runs `run_record.py check-amendments` and `kickstart_status.py --record <rec> ...`, re-invokes `jog run` with the same absolute `--supervise-until` (an expired deadline refuses), uses `jog resume` and the KS-08 landing recovery; never retries an unknown outcome | JS:44; kickstart Transition 4, KS-08, section 1a (`check-amendments`), `kickstart_status.py` section; releases_app.py:5245 |

## Non-goals

No code change unless the rehearsal demonstrates a gap; no new suite, script, skill, queue, daemon or scheduler; no
change to #1673, #1685, #1684, #1692 (they stay open); no live run; no merge or deployment.

## Preflight bet check

- Outcome sought: Run C can earn OL-16 and OL-17 unassisted.
- Smallest viable bet: one docs section plus one manual check. Not built: any code, suite or skill.
- Alternative rejected: a new publish step or `run_record.py` writer (rejected in #1694: second ledger writer, and it
  forbids `development`). A new skill (rejected by OL-17 itself).
- Rollback: revert the docs commit; the manual check is evidence only.

## Risks

- A cited line moves when its file changes. Mitigation: cites are re-read against the final tree at Step 7.
- The rehearsal's pre-push stub (local bare origin only) does not exercise the real gate. Stated in its record.

## Acceptance Criteria

- [ ] `utils/pdda/pdda.sh run` is green on the final tree.
- [ ] Every item in #1694 item 2 is covered by section 6, each command cited `file:line` and matching the source at that line.
- [ ] `TESTS-RESULTS/2026-11-28+GH-1688/` has the rehearsal script, log, SUMMARY and provenance; R1-R3 pass; R3 shows the red shape.
- [ ] Independent reviewer walk-through finds no missing step.
- [ ] No new test file or registry entry (GH-831).

## PRS proposal

Recurrence: two distinct runs hit the same gap (Day 3 #1611, Run A #1658), none in the preceding window known. Windows
limited to issue history; older trend unknown.

- pri 75: blocks OL-16/OL-17 for Run C; operator-approved arc batch
- sev 40: documentation and verification gap; no data loss; work was assisted, not lost
- appeal 50: neutral (no user score)
- effort 65: one docs section and one manual check

## Lessons Learned (For Future Agents)

- NO_ENTRY at plan time.
