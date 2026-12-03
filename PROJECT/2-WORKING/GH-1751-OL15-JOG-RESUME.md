---
gh_issue: 1751
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1751
title: "OL-15: Event-identity admission in jog resume"
status: Active — Plan QA pending
created: 2026-12-02
updated: 2026-12-02
owner: start-task
doc_type: feature
effort: 2
complexity: 2
risk: 2
phases: 1
goal: "Add durable event-identity admission (head SHA, event id, app/check filter) to jog resume in existing state.json and prove duplicate/stale/noise refusal offline and on private HiQS-Labs/xyz-forge-testbed."
---

# GH-1751 · OL-15 Event-Identity Admission in `jog resume`

## Status

| What was just completed | What's next |
|---|---|
| Recon verified `jog_resume` (`utils/py/jog_run.py:778-884`) at `34d478c84`, corrected the #1751 premise, and wrote this one-page spec + implementation plan with PRS rating persisted (`75/60/50/75`). | Run Codex relay Plan QA, admit `--accepted-start`, implement event admission, run offline + testbed proofs, run Final QA, qualify, and open PR (`Refs #1751`). |

## Rating (2026-12-02)

`rated 75/60/50/75` (`pri 75 / sev 60 / appeal 50 / effort 75`, no operator `ovr`).
- **Consequence & reach:** Critical-path Day 8 item moving `#1400` from 16/20 to 17/20 (operator-decided 2026-12-02: implement small + controlled proof). Without durable event admission, woken owners lack a deterministic Jog gate to refuse duplicate, stale, or third-party-app CI events without risking double action or losing holds; recoverable, not data-corrupting (`sev 60`).
- **Recurrence (2026-11-18..2026-12-02 vs 2026-11-04..2026-11-18):** 0 standalone duplicate-resume incident issues in either window; `#1751` tracks the open `#1400` OL-15 capability gap, and `#1770` observed org-wide CodeRabbit/Blacksmith check noise on `xyz-forge-testbed` PR #1.
- **Appeal & effort:** Appeal stays neutral `50` (`#1328` G5). Effort `75` (small, contained edit in `utils/py/jog_run.py`, `utils/py/releases_app.py`, and one line in `skills/1-hourly/kickstart/SKILL.md`).

## OL-15 Event-Admission Spec (One-Page Design)

**1. Corrected problem (recon at `34d478c84`).** `jog_resume(root, gh_num, args=None)` (`utils/py/jog_run.py:778-884`) is already idempotent reconciliation and never fires Marathon; its only callers are `cmd_jog_resume` (`utils/py/releases_app.py:5252`) and `_jog_supervise_recover` (`utils/py/jog_run.py:3199`). The original `#1751` framing ("re-runs work") was inaccurate. The actual gap is that a woken owner session (Kickstart §6 Step 7 native PR/check watch) has no durable event-admission gate in Jog: it cannot pass a CI event's `(head_sha, event_id, app, check_name)` so Jog deterministically refuses duplicate deliveries, stale-head events after a new commit push, or org-wide bot noise (CodeRabbit `coderabbitai` / Blacksmith `blacksmith-sh`, `#1770`) with a recorded reason while leaving holds and deadlines untouched.

**2. Smallest design (extend existing store & writer; no new store or subsystem).**
- **CLI surface (`utils/py/releases_app.py:7131`):** Add optional flags to `releases jog resume <target>`: `--head-sha`, `--event-id`, `--event-app`, `--expected-app`, `--check-name`, `--expected-check-name`, `--live-head-sha`. Bare `jog resume <GH>` (no event flags) keeps identical behavior and exit codes.
- **Fail-closed input validation (exit 2, zero writes):** If any event flag is supplied, both `--head-sha` (`^[0-9a-fA-F]{7,40}$`, lowercased) and `--event-id` (non-empty single-line string, ≤256 chars) are required; `--live-head-sha`, if passed, must also match `^[0-9a-fA-F]{7,40}$`. Empty or partial event flags raise `ContractError` without mutating `state.json` or `jog_queue`.
- **Canonical state writer:** Reuse `jog_load_state` (`utils/py/jog_run.py:317`) and atomic `jog_save_state` (`utils/py/jog_run.py:338`) on `<root>/.tick/jog/<gid>/state.json` (`jog/execution-state@1`, schema unchanged) under `JogSupervisorLock(root, conservative=True)` (`utils/py/jog_run.py:788`). Store an optional append-only `resume_events` list (validated by `jog_load_state` when present).
- **Admission order under the lock:**
  1. **App filter:** If `--expected-app` is set, or `--event-app` is set (default expected app `"github-actions"`), require case-insensitive exact match; else refuse `reason="ignored_app"`.
  2. **Check-name filter:** If `--expected-check-name` is set, require exact match with `--check-name`; else refuse `reason="ignored_check"`.
  3. **Stale-head check:** Resolve `expected_head` from `--live-head-sha`, else local `target_root` `git rev-parse HEAD` (reusing the `live_head` vs receipt `head_sha` check pattern at `utils/py/jog_run.py:1276-1279`), else latest valid receipt's `published_head`/`head_sha`. Missing `expected_head` refuses `reason="unknown_head"`; `head_sha != expected_head` refuses `reason="stale_head"`.
  4. **Duplicate check:** If any prior `resume_events` entry with `decision=="accepted"` has the same `event_id` (or `(head_sha, event_id)`), refuse `reason="duplicate_event"`.
- **Refusal vs admission outcomes:**
  - **Refused (exit 3):** Append `{event_id, head_sha, expected_head, event_app, check_name, decision: "refused", reason, detail, recorded_at}` to `state["resume_events"]`, persist via `jog_save_state`, print `jog: resume GH-<N> refused (<reason>): <detail>`. Zero `jog_queue` writes, zero hold/deadline changes, zero receipt publication, zero Marathon dispatch.
  - **Admitted (reconciliation exit 0 or 1):** Run existing `_jog_resume_locked` reconciliation (or no-op if `executions` is empty, preserving queue status/holds), append `decision: "accepted", reason: "admitted"` to `state["resume_events"]`, save via `jog_save_state`, print `jog: resume GH-<N> admitted event <event_id> at <head_sha[:12]>`. If reconciliation raises `ContractError`, do not record `"accepted"`.
- **Docs seam:** Add one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7 naming this CLI admission check for woken owners.

**3. Acceptance checks & red controls (no new tests, AGENTS.md GH-831).**
- Existing suites untouched: `test/gh280-jog-marathon-adapter.sh`, `test/gh291-contract-goldens.sh`, `utils/pdda/pdda.sh run`, `test/gh308-frozen-twin-guard.sh`, `mypy`.
- Offline manual checks + red controls under `TESTS-RESULTS/2026-12-02+GH-1751/` with `provenance.jsonl`:
  - **Red control (base `34d478c84`):** event flags fail unrecognized, and bare `jog resume` exits 0 repeatedly with zero refusal record on duplicate/stale/noise triggers.
  - **Candidate checks:** (1) valid event admitted once (exit 0, `accepted`); (2) duplicate replay refused (exit 3, `duplicate_event`, parked hold/row intact, `executions` unchanged); (3) stale head via `--live-head-sha` and via moved local `target_root` `HEAD` refused (exit 3, `stale_head`, hold intact); (4) `coderabbitai`/`blacksmith-sh` refused (`ignored_app`, exit 3) and mismatched check name refused (`ignored_check`, exit 3); (5) empty/partial event flags fail closed (exit 2, zero state mutation); (6) malformed `resume_events` in `state.json` refused by `jog_load_state` (`ContractError`).

**4. Controlled proof plan on private `HiQS-Labs/xyz-forge-testbed`.**
- Constraints: Ubuntu checks only (`vendored smoke gate (blocking on development + main)` via `ci.yml`, ~34s), no spend, no hosted `wave-reconcile` dispatch, keep repo PRIVATE, no LTVera/BinoidCBD touches.
- Proof sequence on a disposable docs-only testbed PR: push commit `H1` → wait for real `vendored smoke gate` check completion `E1` (app `github-actions`) and observe any org-wide bot check (`coderabbitai`/`blacksmith-sh`) → exercise `jog resume` on real event metadata: bot noise refused (`ignored_app`, exit 3), `(H1, E1)` admitted once (exit 0), duplicate `(H1, E1)` refused (`duplicate_event`, exit 3, hold intact) → push commit `H2` to the PR → replay old head `(H1, E1_stale)` against live `H2` → refused (`stale_head`, exit 3, hold intact) → wait for `H2`'s real `vendored smoke gate` `E2` → admitted once (exit 0) and duplicate `(H2, E2)` refused (exit 3) → close testbed PR unmerged and delete its branch. Retain sanitized commands, check-run URLs, outputs, and `provenance.jsonl` under `TESTS-RESULTS/2026-12-02+GH-1751/`.

**5. Non-goals, reversibility & rollback.**
- **Non-goals:** No new daemon, webhook receiver, queue, store, skill, or test file/registry entry (GH-831); no landing, merge-up, or hosted `wave-reconcile` dispatch; no LTVera/BinoidCBD touches; PR uses `Refs #1751` only and leaves `#1751` open for operator `#1400` credit.
- **Reversibility:** **Easy** — additive optional flags and an optional `resume_events` list in `state.json`; one revert PR restores prior behavior; testbed PR is closed unmerged and its branch deleted.

## Preflight Bet Check

- **Outcome sought:** A woken owner has one durable, deterministic Jog admission check so duplicate, stale, and bot-noise CI check completions cannot cause a second action or disturb holds/deadlines.
- **Smallest viable bet:** Optional event-admission flags on `releases jog resume` backed by `resume_events` in existing `.tick/jog/<gid>/state.json` via `jog_load_state`/`jog_save_state`, plus one Kickstart §6 sentence. Explicitly NOT building a webhook listener, new SQLite table, new schema version, or new test suite.
- **Alternatives rejected:** (1) Separate doc-only PR first — rejected via `/triangulate` as double-relay ceremony under `#1328` Gate 1/R5; (2) Head-SHA-only check — rejected by operator decision on `#1751` because OL-15 requires both duplicate and stale refusal; (3) New state file — rejected under DRY/Ponytail because `state.json` already owns per-issue Jog execution state under `JogSupervisorLock`.
- **Rollback / containment:** Revert PR cleanly removes the optional flags and `resume_events` checks; existing `state.json` records remain readable under `jog/execution-state@1`.

## Blast Radius & Ordered Implementation Plan

**Affected surface:** `utils/py/jog_run.py`, `utils/py/releases_app.py`, `skills/1-hourly/kickstart/SKILL.md`, `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`, `TESTS-RESULTS/2026-12-02+GH-1751/`, `relay-system/2026-12-02/`.

1. **Plan QA (Codex relay):** Review this plan via `relay-xyz` (paraphrase-first, 3-round cap, `/ponytail` adjudication). -> expect `STATUS: Approved` receipt committed.
2. **Admit start:** Run `releases_app.py roadmap update --gid <OWNED_ROW> --accepted-start` after Plan QA approval. -> expect `roadmap list --json` confirms admission and rating `75/60/50/75`.
3. **Implement event admission:** Update `jog_load_state`, add `_parse_resume_event_args`, `_resolve_expected_resume_head`, and event-admission gate inside `_jog_resume_locked` in `utils/py/jog_run.py`; register optional flags on `sp_jres` in `utils/py/releases_app.py`; add one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7. -> expect `mypy` clean, `test/gh308-frozen-twin-guard.sh` clean, and zero new files in `test/`.
4. **Offline proof & existing suites (disposable clone):** Run `test/gh280-jog-marathon-adapter.sh` and `test/gh291-contract-goldens.sh`, plus red-control (base `34d478c84`) and green-candidate manual checks covering admission, duplicate, stale (`--live-head-sha` and moved local `HEAD`), bot noise (`coderabbitai`/`blacksmith-sh`), check-name mismatch, empty/partial args, and corrupt `resume_events`. -> expect all green and committed under `TESTS-RESULTS/2026-12-02+GH-1751/` with `provenance.jsonl`.
5. **Controlled proof (`HiQS-Labs/xyz-forge-testbed`):** Run the Ubuntu-only disposable PR sequence (`H1` smoke completion → noise refusal, admit once, duplicate refusal → push `H2` → stale `H1` refusal → `H2` smoke completion admit + duplicate refusal → close PR unmerged & delete branch). -> expect real check-run IDs/URLs and sanitized transcript committed under `TESTS-RESULTS/2026-12-02+GH-1751/`.
6. **Final QA, gate qualification & PR:** Run Codex relay Final QA (3-round cap), book `gate_receipt.py attempt-start --task GH-1751-ol15-design-page`, push from disposable `-gate` full clone with installed hook, open PR against `development` (`Refs #1751` only, premise-correction paragraph), retire safe checkouts, post closeout comment on `#1751`. -> expect ready PR + handoff manifest.

## Lessons Learned (For Future Agents)

*(Pending implementation and controlled proof completion.)*
