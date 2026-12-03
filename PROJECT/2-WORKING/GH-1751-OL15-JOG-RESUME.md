---
gh_issue: 1751
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1751
title: "OL-15: Event-identity admission in jog resume"
status: Active — Plan QA Round 2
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
| Merged `origin/development` (`608f3cb86`), adjudicated Codex Plan QA Round 1 (all 4 findings accepted), and tightened the one-page OL-15 spec (mandatory complete CI event + authoritative `--live-head-sha`, single `(head_sha, event_id)` key, fresh `jog add` bootstrap, persist-before-reconcile write order). | Complete Codex Plan QA Round 2, admit `--accepted-start`, implement event admission, run offline + testbed proofs, run Final QA, qualify, and open PR (`Refs #1751`). |

## Rating (2026-12-02)

`rated 75/60/50/75` (`pri 75 / sev 60 / appeal 50 / effort 75`, no operator `ovr`).
- **Consequence & reach:** Critical-path Day 8 item moving `#1400` from 16/20 to 17/20 (operator-decided 2026-12-02: implement small + controlled proof). Without durable event admission, woken owners lack a deterministic Jog gate to refuse duplicate, stale, or third-party-app CI events without risking double action or losing holds; recoverable, not data-corrupting (`sev 60`).
- **Recurrence (2026-11-18..2026-12-02 vs 2026-11-04..2026-11-18):** 0 standalone duplicate-resume incident issues in either window; `#1751` tracks the open `#1400` OL-15 capability gap, and `#1770` observed org-wide CodeRabbit/Blacksmith check noise on `xyz-forge-testbed` PR #1.
- **Appeal & effort:** Appeal stays neutral `50` (`#1328` G5). Effort `75` (small, contained edit in `utils/py/jog_run.py`, `utils/py/releases_app.py`, and one sentence in `skills/1-hourly/kickstart/SKILL.md`).

## OL-15 Event-Admission Spec (One-Page Design)

**1. Corrected problem (recon at `608f3cb86`).** `jog_resume(root, gh_num, args=None)` (`utils/py/jog_run.py:778-884`) is already idempotent reconciliation and never fires Marathon; its only callers are `cmd_jog_resume` (`utils/py/releases_app.py:5256`) and `_jog_supervise_recover` (`utils/py/jog_run.py:3199`). The original `#1751` premise ("resume re-runs work") was inaccurate. The real gap: a woken owner (Kickstart §6 Step 7 native PR/check watch, `skills/1-hourly/kickstart/SKILL.md:860-866`) has no durable event-admission check in Jog to refuse duplicate deliveries, stale-head events after a PR head move, or third-party app noise (`coderabbitai`/`blacksmith-sh`, `#1770`) with a recorded reason while keeping holds and deadlines intact.

**2. Smallest design (extend existing store & writer; no new store, subsystem, or schema version).**
- **CLI surface (`utils/py/releases_app.py:7135`):** Add optional flags on `releases jog resume <target>`: `--head-sha`, `--live-head-sha`, `--event-id`, `--event-app`, `--expected-app`, `--check-name`, `--expected-check-name`. Bare `jog resume <GH>` (all 7 flags `None`) preserves exact existing behavior, lookup (`jog_resolve_ledger_gid`), and exit codes (keeping standalone repair and `_jog_supervise_recover` unchanged).
- **Fail-closed validation BEFORE lock (exit 2, zero writes):** Event mode activates if ANY of the 7 flags `is not None` (presence checked separately from truthiness so `""` or whitespace never skips a check). In event mode, all of these are mandatory (else `ContractError` -> exit 2 before `JogSupervisorLock` is acquired, zero state/queue writes):
  - `--head-sha` and `--live-head-sha`: exact 40-hex commit SHA (`^[0-9a-fA-F]{40}$`), stripped and lowercased (no short-SHA ambiguity). `--live-head-sha` MUST be freshly and independently observed for the exact watched repo/PR (e.g. `gh pr view <pr> --json headRefOid`), never copied from the event payload and never guessed from a lagging local checkout or historical receipt (unlike `jog_run.py:1276-1279`, which verifies local checkout `HEAD` against an approved receipt at publication time). If live PR head lookup is unavailable, the owner holds without calling `jog resume` (and calling without `--live-head-sha` fails closed with exit 2).
  - `--event-id`: non-empty single-line string (stripped, `1..256` chars, no `\r`/`\n`), e.g. canonical GitHub `check_run:<id>` or `run:<id>` / delivery ID.
  - `--event-app`: non-empty single-line string (stripped, lowercased, `1..128` chars), e.g. `github-actions`, `coderabbitai`, `blacksmith-sh`.
  - `--check-name` and `--expected-check-name`: non-empty single-line strings (stripped, `1..256` chars).
  - `--expected-app`: defaults to `"github-actions"` when omitted (`None`); if explicitly supplied (including `""`/whitespace), must be non-empty single-line string (stripped, lowercased, `1..128` chars).
- **Canonical store, fresh queued-item bootstrap & validation:** Reuse `jog_load_state` (`utils/py/jog_run.py:317`) and atomic `jog_save_state` (`utils/py/jog_run.py:338`) on `<root>/.tick/jog/<gid>/state.json` (`jog/execution-state@1`) under `JogSupervisorLock(root, conservative=True)` (`utils/py/jog_run.py:788`). In event mode, resolve `gid = jog_resolve_ledger_gid(root, gh_num) or jog_current_gid(root, gh_num)` so a fresh `jog add` row with no prior `state.json` is reachable under its queue GID (still exit 2 if absent from `jog_queue`); stamp `state.setdefault("gh_number", gh_num)` before saving so recovery scans find it. Store optional append-only `resume_events` list; `jog_load_state` validates every entry when present (dict with non-empty `event_id`, 40-hex lowercase `head_sha`, `decision in ("accepted", "refused")`, non-empty `reason`), raising `ContractError` (exit 2) on malformed entries.
- **Admission order & single canonical duplicate key (under lock):**
  1. **App filter:** `event_app != expected_app` -> refuse `reason="ignored_app"`.
  2. **Check-name filter:** `check_name != expected_check_name` -> refuse `reason="ignored_check"`.
  3. **Stale-head check:** `head_sha != live_head_sha` -> refuse `reason="stale_head"`.
  4. **Duplicate check:** Canonical key = `(head_sha, event_id)` (exact normalized pair) across prior `resume_events` entries with `decision == "accepted"`. Match -> refuse `reason="duplicate_event"`. Transport replay of one check `(H1, E1)` is refused; a distinct `event_id` on the same live head (e.g. a new `check_run` ID) is a new identity and is admitted (while keying on `run:<workflow_run_id>` refuses `gh run rerun` replays on that head).
- **Refusal vs persist-before-reconcile acceptance:**
  - **Refused (exit 3):** Append `{event_id, head_sha, live_head_sha, event_app, expected_app, check_name, expected_check_name, decision: "refused", reason, detail, recorded_at}` to `state["resume_events"]`, persist via atomic `jog_save_state`, print `jog: resume GH-<N> refused (<reason>): <detail>`, return `3`. Never enters reconciliation: zero `jog_queue` writes, zero `executions` changes, zero publication attempts, zero hold/deadline changes, zero Marathon dispatch.
  - **Admitted (persist-before-reconcile):** Append `{..., decision: "accepted", reason: "admitted", detail, recorded_at}` to `state["resume_events"]` and **persist atomically via `jog_save_state` BEFORE running reconciliation**. If that save fails, zero reconciliation/publication side effects happen. Once saved, run existing reconciliation on the same `state` dict (empty `executions` prints admitted + returns `0` with `jog_queue`/holds untouched; valid receipt re-projects idempotently -> `0`; missing/invalid receipt parks -> `1`; `ContractError` -> `2`). Because `accepted` is durable before reconciliation starts, a crash, exit `1`, or mid-publication `ContractError` cannot allow a replay of `(head_sha, event_id)` to repeat reconciliation or publication side effects — replay returns exit `3` (`duplicate_event`); bare `jog resume <GH>` remains the explicit recovery/repair path.
- **Docs seam (`skills/1-hourly/kickstart/SKILL.md` Step 7, one sentence):** Woken owners pass completed watched-check metadata plus independently observed `--live-head-sha` to `releases jog resume <GH> ...` and handle exits without extending the deadline (`0` = admitted/reconciled, proceed once; `1` = admitted/held, record hold without redispatch; `2` = invalid input/missing head/lock or contract failure, hold until cause clears; `3` = refused noise/stale/duplicate, take no action and keep waiting with holds intact).

**3. Acceptance checks & red controls (no new tests, AGENTS.md GH-831).**
- Existing suites untouched: `test/gh280-jog-marathon-adapter.sh`, `test/jog-queue.sh`, `test/gh291-contract-goldens.sh`, `utils/pdda/pdda.sh run`, `test/gh308-frozen-twin-guard.sh`, `mypy`.
- Offline manual checks & red controls committed under `TESTS-RESULTS/2026-12-02+GH-1751/` with `provenance.jsonl`:
  - **Red control (base `608f3cb86`):** Seeded rows: (a) parked `jog add` row with no `state.json` -> bare `jog resume` exits 2 (`not in the jog queue`); (b) projected-receipt row -> bare `jog resume` exits 0 repeatedly with zero refusal record and event flags fail argparse (exit 2); (c) dispatched-no-receipt row -> bare `jog resume` parks and exits 1.
  - **Candidate offline checks:** (1) Fail-closed validation before lock (exit 2, zero writes): head+id-only, check-name without expected-check-name, empty/whitespace `--expected-app ""`, short 7-char SHA, and Codex's H1->H2 Form 2 clone probe (`absent` `--live-head-sha` -> exit 2 even with local checkout at H1; `verified` H2 -> exit 3 `stale_head`); (2) Fresh `jog add` parked row (no prior `state.json`): `coderabbitai`/`blacksmith-sh` refused (`ignored_app`, exit 3), wrong check name refused (`ignored_check`, exit 3), stale head refused (`stale_head`, exit 3), `(H1, E1)` admitted once (exit 0, `gh_number` stamped), replay `(H1, E1)` and uppercase `H1.upper()` refused (`duplicate_event`, exit 3), distinct `(H1, E2)` admitted (exit 0), with `jog_queue` row & deadline snapshots proven identical across refusals and empty-execution admission; (3) Receipt-bearing & dispatched rows with fault injection: `jog_save_state` failure on admission causes zero reconciliation/queue/publication side effects; `ContractError` after admission save keeps `accepted` durable so replay exits 3 without repeating reconciliation; dispatched-no-receipt row exits 1 on first admission and replay exits 3 without altering the parked `failure_reason`; (4) Corrupt `resume_events` in `state.json` refused by `jog_load_state` (exit 2).

**4. Controlled proof plan on private `HiQS-Labs/xyz-forge-testbed`.**
- Constraints: Ubuntu checks only (`vendored smoke gate (blocking on development + main)` via `ci.yml`, ~34s), no spend, keep repo PRIVATE, no hosted `wave-reconcile` dispatch, no LTVera/BinoidCBD touches. Bounded wait (5 min cap per check) and explicit cleanup (close PR unmerged + delete remote branch) on both success and failure/timeout.
- Watcher handoff metadata: completed check run (`status == "completed"`) from `gh api repos/HiQS-Labs/xyz-forge-testbed/commits/<sha>/check-runs`, paired with independently observed live PR head from `gh pr view <pr> --json headRefOid`.
- Proof sequence on a disposable docs-only PR: push `H1` -> wait for real `vendored smoke gate` completion `E1` (`github-actions`) and check whether org-wide `coderabbitai`/`blacksmith-sh` checks ran (if present, assert `ignored_app` exit 3 on real metadata; if absent, record honestly as `unobserved on testbed` alongside offline coverage) -> admit `(H1, E1)` once against live `H1` (exit 0) -> replay `(H1, E1)` against live `H1` (exit 3, `duplicate_event`, parked row & deadline snapshot intact) -> push `H2` (keeping local execution checkout at `H1`) -> independently observe live PR head `H2` -> replay actual `H1` check ID `E1` (and an unseen `H1` check ID) against live `H2` -> refused (`stale_head`, exit 3, hold & deadline intact) -> wait for real `H2` `vendored smoke gate` completion `E2` -> admit `(H2, E2)` once (exit 0) and replay `(H2, E2)` (exit 3, `duplicate_event`) -> close PR unmerged and delete branch. Retain sanitized commands, check-run URLs, outputs, and `provenance.jsonl` under `TESTS-RESULTS/2026-12-02+GH-1751/`.

**5. Non-goals, reversibility & rollback.**
- **Non-goals:** No new daemon, webhook receiver, queue, store, skill, or test file/registry entry (GH-831); no landing, merge-up, or hosted `wave-reconcile` dispatch; no LTVera/BinoidCBD touches; PR uses `Refs #1751` only and leaves `#1751` open for operator `#1400` credit.
- **Reversibility:** **Easy** — additive optional flags and an optional `resume_events` list in `state.json`; one revert PR restores prior behavior; testbed PR is closed unmerged and its branch deleted.

## Preflight Bet Check

- **Outcome sought:** A woken owner has one durable, deterministic Jog admission check so duplicate, stale, and third-party-app CI check completions cannot cause a second action or disturb holds/deadlines.
- **Smallest viable bet:** Optional event-admission flags (requiring a complete event + authoritative `--live-head-sha`) on `releases jog resume` backed by `resume_events` in existing `.tick/jog/<gid>/state.json` via `jog_load_state`/`jog_save_state` (persist-before-reconcile), plus one Kickstart Step 7 sentence. Explicitly NOT building a webhook listener, new SQLite table, new schema version, or new test suite.
- **Alternatives rejected:** (1) Separate doc-only PR first — rejected as double-relay ceremony under `#1328` Gate 1/R5; (2) Head-SHA-only check — rejected by operator decision on `#1751` because OL-15 requires both duplicate and stale refusal; (3) Local `HEAD`/receipt fallback for `live_head_sha` — rejected in Plan QA R1 because a lagging local checkout at `H1` would falsely admit stale `H1` events after the PR moved to `H2`; (4) New state file — rejected under DRY/Ponytail because `state.json` already owns per-issue Jog execution state under `JogSupervisorLock`.
- **Rollback / containment:** Revert PR cleanly removes the optional flags and `resume_events` checks; existing `state.json` records remain readable under `jog/execution-state@1`.

## Blast Radius & Ordered Implementation Plan

**Affected surface:** `utils/py/jog_run.py`, `utils/py/releases_app.py`, `skills/1-hourly/kickstart/SKILL.md`, `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`, `TESTS-RESULTS/2026-12-02+GH-1751/`, `relay-system/2026-12-02/`.

1. **Plan QA (Codex relay):** Review this revised plan via `relay-xyz` (3-round cap, `/ponytail` adjudication). -> expect `STATUS: Approved` receipt committed.
2. **Admit start:** Run `releases_app.py roadmap update --gid rmi-01M8X7TQ0JV6APRQAMJ8E0W3NK --accepted-start` after Plan QA approval. -> expect `roadmap list --json` confirms admission and rating `75/60/50/75`.
3. **Implement event admission:** Update `jog_load_state`, add `_parse_resume_event_args` (validated before lock) and event-admission gate with persist-before-reconcile inside `_jog_resume_locked` in `utils/py/jog_run.py`; register optional flags on `sp_jres` in `utils/py/releases_app.py`; add one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7. -> expect `mypy` clean, `test/gh308-frozen-twin-guard.sh` clean, and zero new files in `test/`.
4. **Offline proof & existing suites (disposable clone):** Run `test/gh280-jog-marathon-adapter.sh`, `test/jog-queue.sh`, and `test/gh291-contract-goldens.sh`, plus red-control (base `608f3cb86`) and candidate manual checks (including Codex's H1->H2 Form 2 clone probe and fault-injection checks). -> expect all green and committed under `TESTS-RESULTS/2026-12-02+GH-1751/` with `provenance.jsonl`.
5. **Controlled proof (`HiQS-Labs/xyz-forge-testbed`):** Run the Ubuntu-only disposable PR sequence (`H1` smoke completion -> noise check/status, admit once, duplicate refusal -> push `H2` -> stale `H1` refusal using actual `E1` + unseen `H1` ID against live `H2` -> `H2` smoke completion admit + duplicate refusal -> close PR unmerged & delete branch). -> expect real check-run IDs/URLs and sanitized transcript committed under `TESTS-RESULTS/2026-12-02+GH-1751/`.
6. **Final QA, gate qualification & PR:** Run Codex relay Final QA (3-round cap), book `gate_receipt.py attempt-start --task GH-1751-ol15-admission --accounting-root "<PRIMARY_REPO>"`, push from disposable `-gate` full clone with installed hook, open PR against `development` (`Refs #1751` only, premise-correction paragraph), retire safe checkouts, post closeout comment on `#1751`. -> expect ready PR + handoff manifest.

## Lessons Learned (For Future Agents)

*(Pending implementation and controlled proof completion.)*
