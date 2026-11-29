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
| #1688 verified: no code gap. Plan QA hit the 3-round cap (`Escalated`); the parent accepted all four Round 3 findings as corrections (decision below). Recipe section written in `skills/1-hourly/kickstart/SKILL.md`. | Parent final QA, then the PR (closes #1688) |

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
- A moved `development` is reconciled at publication (`_reconcile` `:2710`, `_replay` `:2761-2813`). The guarantee is for the owner's successful push and ordinary fast-forward movement of `development`; a force-rewrite of published history is outside it (the recipe forbids force pushes; Round 1 `[Should]` Form 2 declined as out of scope, below). `_replay` replays only the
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

Also: replace the stale `merge_cleanup.py:2502-2515` cite at kickstart `LANDING_CLONE` section with `merge_cleanup.py:2997-3012` (the `--primary differs from the pinned Jog primary` check, which the existing text calls exit 2), and reconcile section 1's deferred-only exit 4 instructions (record `deferred` only when the promotion policy explicitly defers the full sweep to promotion, which ends the batch's QA-pending state) with the three landing outcomes in step 7.

## Recipe content map (commands and their cites, re-read at base `50c426ce2`)

Paths are repo-relative; `JR` = `utils/py/jog_run.py`, `JS` = `skills/2-daily/jog/SKILL.md`, `MC` =
`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `MS` = `skills/2-daily/merge-cleanup/SKILL.md`,
`BQ` = `skills/1-hourly/kickstart/scripts/build_queue.py`, `RR` = `skills/1-hourly/kickstart/scripts/run_record.py`,
`GR` = `utils/py/gate_receipt.py`, `HP` = `utils/py/harness_paths.py`, `FS` = `skills/2-daily/flywheel/SKILL.md`.

| Step | Command or rule | Cite |
|---|---|---|
| 1 Run clone = Jog primary = `LANDING_CLONE`, on `development` | `key=$(PYTHONPATH=utils/py python3 -c 'from harness_paths import primary_config_key; print(primary_config_key("."))'); git config "$key" "$PWD"` (clone-local; `--global` also resolves) | JS:276-279; HP:156,165-170 (`git -C <root> config --get` reads local or global); HP:177 `require_primary` |
| 1 Exec clone | `jog run --target-root <clone>`: separate full clone, same origin, no ledger delta | JR:542-553, 2833-2834; JS:286-288 |
| 1 Publication clone | `jog run --checkpoint-root <clone>`: separate full clone, same origin, distinct from the exec clone, on `development`, clean, gate installed, with `--max-tasks N` and the real Marathon executor | JR:2525-2529, 2575-2580, 1187-1204, 2825-2834, 3130 |
| 1 Run-record checkpoint clone | `run_record.py checkpoint --record --clone --primary --branch --dest [--push]`; branch is non-integration | RR:49, 706-714; RR:430-441 (`--push` refuses a clone with no gate) |
| 1 Hooks | `bash githooks/install.sh` then `bash githooks/install.sh --check` in every clone that pushes | `githooks/install.sh:62-85` |
| 2 Queue build, run record | New run only: `build_queue.py --repo-root . --out <queue file> [--daily-goals N] [--other-session ..] [--needs-operator ..]`, then create the run record as the two v1 headers followed by that output (`{ printf 'RUN-RECORD-VERSION: 1\nLANDING_CLONE: %s\n\n' "$LANDING_CLONE"; cat <queue file>; } > <record>`) and `run_record.py validate <record> --require-landing-clone`. `--out` overwrites its target, so a resume never rebuilds over an existing record | BQ:386-399, 541-544; RR:7-8, 54-55; kickstart section 1a |
| 2 CLOSED targets | Issue list is open-only; a CLOSED daily-goals issue exits; a CLOSED referenced issue is skipped silently, not listed under `Not queued` | BQ:429, 458-459, 472-481 |
| 2 Unclassified, mislabelled, daily-goals refs | First match wins, in order: docs (`documentation` label or `.md` in the title) before bug (`bug` label or a `.py/.sh/.txt/.json/.yml` name in the title) before `Arc/Plan/Research/Spike/Umbrella/Radar/Daily goals` titles (`Not queued`), so `Plan: revise deploy.py` queues as a bug; no match goes to Needs-operator as `unclassified; operator picks scope`. Remedies already in the tool: `--needs-operator`, `--other-session`, an `--owner` `Operator decision:` comment. Compare the daily-goals selections with the OPEN targets actually queued before admission | BQ:90-92, 153, 322-336 |
| 3 Admission, holds last | `releases jog add <GH-NUM>` appends at the end (`--pos N` inserts); a hold (`status:held`, `HELD:`, `Blocked by #N`) is parked by the wake before any lease, spends a `--max-tasks` slot, and with `--checkpoint-root` ends the wake (`break`), so each hold row costs one later wake: add work rows first and hold rows last. `jog retry` re-queues at the end (#1685, open), so follow it with `jog bump` and publish again | JS:156,162,168; releases_app.py:4785-4792, 4857, 4938-4966; JR:1850, 3337-3344 |
| 3 Publish admission before any wake | Commit only the owned ledger paths, `git add -- releases.db releases.sql` (and adopted views), then normal push of `development`; `begin()` refuses a dirty ledger or unpublished commits | JS:301-308; JR:2541-2544, 2604, 2609; rehearsal R1, R3 |
| 4 Wake | `releases jog run --target-root <exec> --builder codex --reviewer agy --max-tasks N --supervise-until <epoch> --checkpoint-root <pub>`; between-wake `retry`/`bump` are committed and pushed first | JS:13-15; JR:3130-3132; rehearsal R2 |
| 4 Checkpoint stops | Only `jog: checkpoint held: <message>` exit 2 is a checkpoint stop; a moved `development` is reconciled automatically | JS:311-350 |
| 5 Record-checkpoint reservation | In the checkpoint clone, first put the clean clone on the dedicated checkpoint branch (`git switch -c <branch> origin/development`, or `git switch <branch>` on a resume), because the reservation records the current branch and the push gate refuses a different one. Then in ONE shell: `env_code=$(python3 utils/py/gate_receipt.py attempt-start --repo <ckpt clone> --accounting-root <LANDING_CLONE> --task <run>-checkpoint-publish --env); rc=$?`; stop unless `rc` is 0 and `env_code` is nonempty (a plain assignment keeps the exit code; `eval "$(...)"` masks it, and exit 3 is an exhausted budget that prints no export); `eval "$env_code"`; `python3 skills/1-hourly/kickstart/scripts/run_record.py checkpoint ... --push`; capture the command's JSON and exit status (`cp_json=$(...); crc=$?`); `completed` only when `crc` is 0, `push_status` is `pushed` or `up-to-date`, and its `head_sha` equals the SHA on `git -C <ckpt clone> ls-remote origin refs/heads/<branch>`; else `attempt-finish --outcome failed` (a resumed clone with an unrelated untracked file makes the command exit 1 while an older SHA still matches) (the consumed count stays); then `unset XYZ_ATTEMPT_CONTEXT` before any unrelated administrative work. Without a reservation the gate refuses `task qualification has no attempt reservation` | RR:558-560, 569-576, 590-625, 795-797; `utils/py/rtl.py:19,104`; GR:129, 179-184, 199, 342-349, 360-375; `skills/1-hourly/start-task/SKILL.md:279-292`; #1673 (open) |
| 6 `LANDING_CLONE` pin | every `merge_cleanup.py` call passes `--primary <LANDING_CLONE>`; a `--primary` that differs from the Jog pin exits 2; `jog_land` calls `_require_jog_primary` | MC:2997-3012; JR:1558-1565; MC:1674-1690 |
| 7 Landing authority | operator approves exact heads; dry run pins `--prs N@<sha>,...`; `--execute` in the background. Under `.merge-cleanup.json` (`full_suite: promotion`, hosted `sweep_command`) the sweep outcome depends on the batch: (a) a Small-gate batch gets a local sweep that auto-runs and can record `clean` before any hosted run. For a hosted sweep (the Run C requirement) add `--no-auto-sweep` to the `--execute` so the batch stays QA-pending; (b) a full-gate batch of 2+ PRs exits 4 by design and stays pending. **Do not record `deferred` while waiting: a `deferred` verdict covers the landed PRs and removes the batch from `--record-sweep`'s newest-pending selection, so a later `clean` has nothing to attach to.** Instead: dispatch `gh workflow run wave-reconcile.yml --ref development`; take the run id from `gh run list --workflow wave-reconcile.yml --limit 1`; write the run id, the landed PRs and `pending` into the run record as a `PARENT_NOTE:`; wait natively (`gh run watch` in the background); apply `AGENTS.md` Promotion step 3 in full (the receipt whose `run_url` ends in the run id, `gate == validate.sh --parallel 4`, `result == pass`, no `deferred` line in `gh run view <id> --log`, `tested_commit` an ancestor of the tip, every commit in `<tested_commit>..origin/development` bot-authored with declared paths); before recording, check the pending batch's landed PRs are this run's (`merge-cleanup`'s batch issue URL) and leave any unrelated older pending batch alone; then one `--record-sweep <file>` with `verdict: clean` naming the run id and tested commit. A failed, deferred, stale or mismatched run is never `clean`. It is recorded as `GATE: wave-reconcile head <sha> full red` in the run record (`run_record.py append --kind gate`) and in a batch-issue comment while the owner fixes and redispatches; `verdict: findings` is only a terminal handoff, because it covers the landed PRs exactly as `deferred` does and so removes the batch from `--record-sweep` selection; (c) a single-PR queue opens no batch, so `--record-sweep` has nothing to attach to (and may surface unrelated older pending debt): verify the hosted run the same way and record it in the run record as a `GATE:` line | `.merge-cleanup.json:3-6`; MC:2983, 3521-3529, 3536-3550, 3555-3578, 3652-3658; `skills/2-daily/merge-cleanup/scripts/batch_record.py:245-247, 539-555, 567-585`; `.github/workflows/wave-reconcile.yml:3-9`; MS:454-462, 565-577; AGENTS.md:206-207, 329-338; kickstart section 1 Exit 4 |
| 8 Daily goals | Start here, before the queue build: `build_queue.py --daily-goals <N>`: open issue only, unchecked `- [ ]` lines admit their first `#N` only, prose lists every `#N`; Conveyor prepares first | BQ:259-285, 398-399, 440-480; kickstart section "Daily-Goals Queue Scoping", section 2 |
| 9 Subscription routes | builder `codex`, reviewer `agy`, Claude Code is orchestrator and final reviewer, never a default headless builder; reviewer-seat quota fallback is `agy` only on a verbatim quota stop; shims run outside the Bash sandbox | JS:13; `HARNESS-MODELS-REGISTRY.md:29-30,126`; kickstart section 1 Parent step 2 (Quota fallback); `skills/1-hourly/relay-xyz/SKILL.md:462-467` |
| 9 Observer ownership and delegation | one child, parent observes, no competing writers; unsupported host halts with `missing_host_delegation_capability` | kickstart sections 1, 3 |
| 9 Bounded native waits | native watch or delegate completion event; record awaited identity, hard deadline and subscription/job identity in the handoff; end the subscription when the wait ends; no `sleep`, `Monitor`, `ScheduleWakeup`, `task_status` loops; `merge-cleanup --execute` and full gates only in native background | FS:154-165; kickstart section 1 Parent step 4, KS-07 |
| 10 Resume under the original deadline | one replacement observer (never two) re-reads the run record, proves writers stopped (child, builders, lock, sessions) before any redispatch, runs `run_record.py check-amendments` and `kickstart_status.py --record <rec> ...`. If a checkpoint wake left a journal, re-invoke the same `jog run ... --supervise-until <same epoch> --checkpoint-root` command: it recovers and publishes first and refuses new edits to a committed journal; an expired deadline refuses before any work. A deliberate standalone `jog resume <GH>` may change the ledger (re-projects a saved result or parks a dispatched row without one), so inspect it and publish the owned ledger delta before the next checkpoint wake, exactly as for `retry`/`bump`; it is not a required first command. KS-08 covers a killed landing; never retry an unknown outcome | JS:44; JR:850-877, 2582-2600, 2636-2641, 3142-3150, 3254-3275; releases_app.py:5245; kickstart Transition 4, KS-08, section 1a, `kickstart_status.py` section |

## Round 1 dispositions (Codex plan QA, 3-round cap)

| Finding | Disposition |
|---|---|
| [Blocker] reservation on the actual checkpoint branch, one shell, finish outcome | Implemented in step 5 (branch first; `attempt-start`, push and `attempt-finish` in one shell; `completed` only on success) |
| [Blocker] explicit resume branches | Implemented in step 10 (journal re-invocation vs standalone `jog resume`; publish its ledger delta first) |
| [Blocker] real sweep branch and receipt | Implemented in step 7; Round 2 found `deferred` then `clean` is wrong (a deferred verdict covers the PRs), so step 7 now keeps the batch pending, uses `--no-auto-sweep` for a hosted Small batch, and records one `clean` after the full Promotion step 3 checks |
| [Should] run-record initialisation, daily-goals first, per-hold wake boundary | Implemented in steps 2, 3, 8 |
| [Should] R2 sensitive to a lost bump | Implemented: rehearsal R2 adds a pending sentinel and asserts positions after retry, after bump and in the fresh clone |
| [Should] Form 2 remote history rewrite | Declined (Out of Scope / Ponytail): a non-fast-forward rewrite of `development` is a force-push, which the repo's rules forbid; the guarantee is qualified to ordinary fast-forward movement instead, with no code change requested |
| [Should] Form 2 stale-lock double reclaim | Implemented as recipe wording only (one named replacement observer, never two); Declined (Out of Scope / Ponytail) as a code change: the supervisor lock is the existing owner and the recipe forbids concurrent replacements |
| [Nit] source pointers | Implemented (rows 2, 8, 1, 3 re-cited) |

## Round 2 dispositions

| Finding | Disposition |
|---|---|
| [Blocker] leave the batch pending until the hosted result can be recorded | Implemented in step 7: no `deferred` while waiting; `--no-auto-sweep` for a hosted Small batch; dispatch id in a `PARENT_NOTE:`; batch identity check; one `clean`; full Promotion step 3 retained |
| [Blocker] check the booking result before evaluating its export | Implemented in step 5: plain assignment, exit and nonempty check, then `eval`; exact-commit confirmation before `completed`; `unset XYZ_ATTEMPT_CONTEXT` after |
| [Should] two Form 2 clone probes | Run in a disposable full clone, both Reproduced (`TESTS-RESULTS/2026-11-28+GH-1688/probes/RESULTS.md`). Recipe preconditions added (one named replacement observer; never rewrite `development`); filed as #1696 (supervisor lock double reclaim) and #1697 (rewritten development drops an earlier row). No code change here: out of #1694's approved scope |

## Round 3 (cap reached, STATUS: Escalated): open findings, not yet applied

Codex Round 3 verdict FAIL. All four are corrections to the recipe text, each grounded in the cited source. Not applied: the 3-round cap is a binding budget.

1. [Blocker] Step 5 completion: decide `completed` from the `run_record.py checkpoint` exit status and its JSON `head_sha` compared with the remote ref's SHA, not from "remote branch SHA equals local HEAD" alone. A resumed clone with an unrelated untracked file makes the command exit 1 (`run_record.py:558-560`, `795-797`) while the old SHAs still match. On a nonzero status, stop or `attempt-finish --outcome failed`.
2. [Blocker] Step 7 failed hosted attempts: do not offer `verdict: findings` for a failed, deferred, stale or mismatched run. `findings` covers the landed PRs exactly as `deferred` does (`batch_record.py:578-584`, `245-247`), so the batch stops being selectable by `--record-sweep` (`merge_cleanup.py:3652-3658`). Record such attempts in the run record or batch issue while redispatching; reserve `--record-sweep` for a covering `clean` receipt or an explicitly terminal handoff with findings.
3. [Blocker] Step 7 and 10 resume gate: a `PARENT_NOTE:` for the pending hosted run is an unresolved amendment, so `check-amendments` exits 2 on resume (`kickstart/SKILL.md:262-283`, `run_record.py:304-312,737-764`). Show the matching `APPLIED: <ID> -> applied <action>` when the replacement observer adopts that run and wait, reconcile the run id and live state, then apply the Promotion step 3 checks and record the verdict.
4. [Should] Startup step: the existing parent step at `kickstart/SKILL.md:33-37` says `build_queue.py --out <run record>`, which overwrites the record and emits no v1 headers (`build_queue.py:340-345,541-544`). Point it at the single initialization sequence in step 2.

**Decision (parent, 2026-11-28):** accept all four findings as corrections and write the recipe now. No fourth Codex round; the parent's final QA covers them, as on #1690. Applied exactly: (1) step 5 completion comes from the `run_record.py checkpoint` exit status plus its JSON `head_sha` and `push_status`; (2) step 7 treats a failed hosted run as a `findings` verdict that also leaves `--record-sweep` selection, and says where a failed run is recorded instead (a `GATE: ... red` line in the run record, plus the batch issue); (3) steps 7 and 10 give every `PARENT_NOTE:` its matching `APPLIED:`; (4) the startup instruction at `kickstart/SKILL.md:33-37` now builds the queue to a separate file and composes the record from the v1 headers plus that output.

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
