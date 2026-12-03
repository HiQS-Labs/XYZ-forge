---
gh_issue: 1751
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1751
title: "OL-15: Event-identity admission in jog resume"
status: Active — Plan QA (shrunk spec, Round 1)
created: 2026-12-02
updated: 2026-12-03
owner: start-task
doc_type: feature
effort: 1
complexity: 1
risk: 1
phases: 1
goal: "Add minimal event-identity admission (--head-sha, --live-head-sha, --event-id) to jog resume in existing state.json and prove stale/duplicate refusal offline and on private HiQS-Labs/xyz-forge-testbed."
---

# GH-1751 · OL-15 Event-Identity Admission in `jog resume`

## Status

| What was just completed | What's next |
|---|---|
| Per operator decision (Dec 3, 2026: "Shrink and re-review OL-15"), replaced the prior plan with this minimal ~40-line spec (3 flags, stale/duplicate refusal in existing `state.json`, explicit non-goals) synced to `origin/development` (`608f3cb86`). | Pass fresh Codex Plan QA (`relay-system/2026-12-03/gh1751-ol15-shrunk-plan-qa.codex.md`), admit `--accepted-start`, implement (~30 lines), run offline + private testbed proofs, run Final QA, qualify, and open PR (`Refs #1751`). |

## Rating (2026-12-02)

`rated 75/60/50/75` (`pri 75 / sev 60 / appeal 50 / effort 75`, no operator `ovr`; persisted in `releases.db` at row `rmi-01M8X7TQ0JV6APRQAMJ8E0W3NK`). Critical-path Day 8 item moving `#1400` from 16/20 to 17/20; recoverable gap (`sev 60`), 0 standalone duplicate-resume incidents in the prior 14-day windows (`#1751` tracks the OL-15 gap; `#1770` noted org-wide bot noise on the testbed), neutral appeal `50`, small effort `75`.

## OL-15 Event-Admission Spec (Minimal Design)

**1. Corrected premise (recon at `608f3cb86`).** `jog_resume(root, gh_num, args=None)` (`utils/py/jog_run.py:778-884`) is already idempotent reconciliation and never fires Marathon; its only callers are `cmd_jog_resume` (`utils/py/releases_app.py:5256`) and `_jog_supervise_recover` (`utils/py/jog_run.py:3199`). The real gap is that a woken owner (Kickstart §6 Step 7 native PR/check watch, `skills/1-hourly/kickstart/SKILL.md:860-866`) cannot record or check CI event identity in Jog so stale or duplicate check completions are deterministically refused with a recorded reason.

**2. CLI & pre-lock validation (`utils/py/releases_app.py:7135`, `utils/py/jog_run.py:778`).**
- Add three optional flags to `releases jog resume <target>`:
  - `--head-sha`: 40-hex commit SHA (`^[0-9a-fA-F]{40}$`, stripped, lowercased).
  - `--live-head-sha`: 40-hex commit SHA (`^[0-9a-fA-F]{40}$`, stripped, lowercased), independently observed by the caller for the watched PR (e.g. `gh pr view <pr> --json headRefOid`), never copied from the event payload or guessed from a lagging local checkout/receipt.
  - `--event-id`: canonical GitHub check-run identity (`^check_run:[1-9][0-9]*$`).
- Bare `jog resume <GH>` (all three flags `None`) stays **100% unchanged**.
- If ANY of the three flags `is not None` (presence checked separately from truthiness), all three are mandatory and validated **before** `JogSupervisorLock` is acquired; missing, empty, or malformed input raises `ContractError` -> exit `2` with zero writes.

**3. Admission under lock (`utils/py/jog_run.py:788-884`).**
- Under existing `JogSupervisorLock(root, conservative=True)`, query `jog_queue` (`SELECT global_id, status FROM jog_queue WHERE gh_number = ? LIMIT 2`): require a unique row with `status in ("pending", "running", "parked")`, else raise `ContractError` (exit `2`, zero writes). Bind directly to that row's `global_id` (preventing cross-repo orphan ledger reuse), load `<root>/.tick/jog/<gid>/state.json` via `jog_load_state` (`jog_run.py:317`), and stamp `state.setdefault("gh_number", gh_num)` before saving. Validate optional `state["resume_events"]` in `jog_load_state` (each entry must have canonical `event_id`, 40-hex lowercase `head_sha`, `decision in ("accepted", "refused")`, non-empty `reason`; malformed raises `ContractError` -> exit `2`). Map `sqlite3.Error` / `OSError` in event mode to `ContractError` (exit `2`).
- Check in order:
  1. `head_sha != live_head_sha` -> refuse `reason="stale_head"`.
  2. `(head_sha, event_id)` already in `state["resume_events"]` with `decision == "accepted"` -> refuse `reason="duplicate_event"`.
- **Refusal (exit `3`):** Append `{event_id, head_sha, live_head_sha, decision: "refused", reason, recorded_at}` to `state["resume_events"]`, persist via atomic `jog_save_state` (`jog_run.py:338`), print `jog: resume GH-<N> refused (<reason>): ...`, return `3` with zero other writes (zero `jog_queue` writes, zero hold/deadline changes, zero execution changes, zero dispatch).
- **Admission:** Append `{event_id, head_sha, live_head_sha, decision: "accepted", reason: "admitted", recorded_at}`, persist via `jog_save_state`, print `jog: resume GH-<N> admitted event <event_id> at <head_sha[:12]>`, then run existing `_jog_resume_locked` reconciliation unchanged (empty `executions` returns `0` with holds/queue untouched).
- **Docs seam:** Add one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7 instructing woken owners to filter third-party noise (e.g. CodeRabbit/Blacksmith) to the watched GitHub Actions check, observe the live PR head independently, and invoke `releases jog resume <GH> --head-sha ... --live-head-sha ... --event-id check_run:<id>` (exit `3` = refused stale/duplicate, take no action with holds/deadline intact).

**4. Explicit non-goals (operator-decided, `/ponytail`).**
- No app or check-name filtering in `jog resume` (the calling owner filters CodeRabbit/Blacksmith noise before calling).
- No pre-existing `cold-start-paused` hold repair.
- No `jog drop` / `jog clear` vs `jog resume` cross-lock race handling.
- No five-way exit-code matrix or fault-injection matrix.
- No new file, store, schema version, daemon, queue, skill, or test file/registry entry (GH-831).
- No merge/landing, no hosted `wave-reconcile` dispatch, no LTVera/BinoidCBD touches; PR uses `Refs #1751` only and leaves `#1751` open.

**5. Reversibility, Preflight Bet & Verification.**
- **Reversibility:** **Easy** — three optional flags and an optional `resume_events` list in existing `state.json`; one revert PR restores prior behavior.
- **Preflight bet:** Smallest viable bet is ~30 lines of admission code in `utils/py/jog_run.py` + 3 flags in `utils/py/releases_app.py` + 1 sentence in Kickstart Step 7. Rejected: in-Jog app/check filtering (caller already inspects the check object), cross-verb lock redesign, and new stores.
- **Existing suites (untouched):** `test/gh280-jog-marathon-adapter.sh`, `test/jog-queue.sh`, `test/gh291-contract-goldens.sh`, `utils/pdda/pdda.sh run`, `test/gh308-frozen-twin-guard.sh`, `mypy`.
- **Offline red-control & candidate checks (`TESTS-RESULTS/2026-12-03+GH-1751/` + `provenance.jsonl`):** (a) Red control on base `608f3cb86`: event flags fail argparse (exit `2`) and bare `jog resume` records no event refusal; (b) Candidate checks: bad/partial/short-SHA/non-`check_run:` input fails before lock (exit `2`, zero writes); archived/missing/ambiguous queue row fails (exit `2`, zero writes) and orphan cross-repo ledger is not reused; valid `(H1, check_run:1001)` admitted once (exit `0`), duplicate replay & uppercase SHA refused (`duplicate_event`, exit `3`, queue/hold intact), stale `H1` against live `H2` refused (`stale_head`, exit `3`, queue/hold intact), corrupt `resume_events` refused by `jog_load_state` (exit `2`).
- **Controlled proof (`HiQS-Labs/xyz-forge-testbed`, private, Ubuntu `vendored smoke gate` only, no spend, no `wave-reconcile`):** Open docs-only PR at `H1` -> wait for real `vendored smoke gate` completion `E1` (`check_run:<id>`) while caller filters any org-wide bot checks (recorded if present, or noted as unobserved) -> admit `(H1, E1)` once against live `H1` (exit `0`) -> replay `(H1, E1)` (exit `3`, `duplicate_event`, hold intact) -> push `H2` -> observe live `H2` independently -> replay real `(H1, E1)` against live `H2` (exit `3`, `stale_head`, hold intact) -> wait for real `H2` completion `E2` -> admit `(H2, E2)` (exit `0`) and replay `(H2, E2)` (exit `3`, `duplicate_event`) -> close PR unmerged & delete branch (bounded 5-min wait, cleanup on success or failure).

## Ordered Execution Steps

1. **Plan QA:** Run fresh Codex relay (`relay-system/2026-12-03/gh1751-ol15-shrunk-plan-qa.codex.md`, 3-round cap, `/ponytail` adjudication rejecting out-of-scope non-goal asks). -> expect `STATUS: Approved`.
2. **Admit start:** Run `python3 utils/py/releases_app.py roadmap update --gid rmi-01M8X7TQ0JV6APRQAMJ8E0W3NK --accepted-start`. -> expect `roadmap list --json` confirms admission.
3. **Implement (~30 lines):** Edit `utils/py/jog_run.py`, `utils/py/releases_app.py`, and one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7. -> expect `mypy` and `test/gh308-frozen-twin-guard.sh` green, zero new files in `test/`.
4. **Offline proof & existing suites (disposable `-verify` clone):** Run `test/gh280-jog-marathon-adapter.sh`, `test/jog-queue.sh`, `test/gh291-contract-goldens.sh`, plus red-control and candidate manual checks; commit receipts + `provenance.jsonl` under `TESTS-RESULTS/2026-12-03+GH-1751/`.
5. **Controlled proof (`HiQS-Labs/xyz-forge-testbed`):** Run the Ubuntu-only PR sequence (`H1` admit + duplicate -> push `H2` -> stale `H1` -> `H2` admit + duplicate -> close unmerged & delete branch); commit sanitized receipt + `provenance.jsonl`.
6. **Final QA, gate & PR:** Run Codex Final QA (3-round cap), book `gate_receipt.py attempt-start --task GH-1751-ol15-admission`, push from disposable `-gate` clone with installed hook, open PR against `development` (`Refs #1751` only, premise-correction paragraph), retire safe checkouts, post closeout comment on `#1751`.

## Lessons Learned (For Future Agents)

*(Pending implementation and controlled proof completion.)*
