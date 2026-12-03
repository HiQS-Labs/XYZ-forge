---
gh_issue: 1751
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1751
title: "OL-15: Event-identity admission in jog resume"
status: Active — Plan QA (shrunk spec, Round 2)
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
| Updated the shrunk OL-15 spec after Codex Plan QA Round 1: kept `jog_load_state` untouched (event-mode-only `resume_events` validation), preserved legacy execution fallback in `jog_resolve_ledger_gid` across event-only state files, aligned write/error guarantees with `JogSupervisorLock` + read-only `connect(...)`, added per-predicate red controls, and made the controlled-proof fixture explicit. | Pass Codex Plan QA Round 2 (`relay-system/2026-12-03/gh1751-ol15-shrunk-plan-qa.codex.md`), admit `--accepted-start`, implement, run offline + private testbed proofs, run Final QA, qualify, and open PR (`Refs #1751`). |

## Rating (2026-12-02)

`rated 75/60/50/75` (`pri 75 / sev 60 / appeal 50 / effort 75`, no operator `ovr`; persisted in `releases.db` at row `rmi-01M8X7TQ0JV6APRQAMJ8E0W3NK`). Critical-path Day 8 item moving `#1400` from 16/20 to 17/20; recoverable gap (`sev 60`), 0 standalone duplicate-resume incidents in the prior 14-day windows (`#1751` tracks the OL-15 gap; `#1770` noted org-wide bot noise on the testbed), neutral appeal `50`, small effort `75`.

## OL-15 Event-Admission Spec (Minimal Design)

**1. Corrected premise (recon at `608f3cb86`).** `jog_resume(root, gh_num, args=None)` (`utils/py/jog_run.py:778-884`) is already idempotent reconciliation and never fires Marathon; the CLI invokes `jog_resume` via `_jog_verb_dispatch` / `cmd_jog_resume` (`utils/py/releases_app.py:5241-5257`), while supervisor recovery calls `_jog_resume_locked` directly (`utils/py/jog_run.py:3199`). The real gap is that a woken owner (Kickstart §6 Step 7 native PR/check watch, `skills/1-hourly/kickstart/SKILL.md:860-866`) cannot record or check CI event identity in Jog so stale or duplicate check completions are deterministically refused with a recorded reason.

**2. CLI & pre-lock validation (`utils/py/releases_app.py:7135`, `utils/py/jog_run.py:778`).**
- Add three optional flags to `releases jog resume <target>`:
  - `--head-sha`: 40-hex commit SHA (`^[0-9a-fA-F]{40}$`, stripped, lowercased).
  - `--live-head-sha`: 40-hex commit SHA (`^[0-9a-fA-F]{40}$`, stripped, lowercased), independently observed by the caller for the watched PR (e.g. `gh pr view <pr> --json headRefOid`), never copied from the event payload or guessed from a lagging local checkout/receipt.
  - `--event-id`: canonical GitHub check-run identity (`^check_run:[1-9][0-9]*$`).
- Bare `jog resume <GH>` (all three flags `None`) and `_jog_supervise_recover` stay **100% unchanged**.
- If ANY of the three flags `is not None` (presence checked separately from truthiness), all three are mandatory and validated **before** `JogSupervisorLock` is acquired; missing, empty, or malformed input raises `ContractError` -> exit `2` with zero filesystem writes (lock untouched).

**3. Admission under lock & legacy-ledger preservation (`utils/py/jog_run.py:285-336, 788-884`).**
- **Lock boundary unchanged:** `JogSupervisorLock(root, conservative=True)` retains its existing PID-marker lifecycle and exit-`4` contention/`OSError` policy (`jog_run.py:1729-1754`).
- **Row lookup & validation (event mode only):** Under the lock, query `jog_queue` via the existing read-only DB helper `connect(os.path.join(root, "releases.db"), readonly=True)` (`releases_app.py:432-446`): `SELECT global_id, status FROM jog_queue WHERE gh_number = ? LIMIT 2`. Require a unique row with `status in ("pending", "running", "parked")`, else raise `ContractError` (exit `2`, zero application-state writes — queue, holds/deadlines, execution state, and `state.json` untouched). Bind directly to that row's `global_id` (preventing cross-repo orphan ledger reuse and never falling back to an older ledger in event mode), load `<root>/.tick/jog/<gid>/state.json` via unchanged `jog_load_state` (`jog_run.py:317-335`), and validate optional `state.get("resume_events")` **only in event mode** (must be a list of dicts with canonical `event_id`, 40-hex lowercase `head_sha`, `decision in ("accepted", "refused")`, non-empty `reason`; malformed raises `ContractError` -> exit `2` with zero application-state writes). Keep `jog_load_state` itself untouched so bare `jog resume` and `_jog_supervise_recover` still work on a valid execution ledger even if `resume_events` is malformed. Map `sqlite3.Error` and `OSError` raised by event-mode admission I/O under the lock to `ContractError` (exit `2`). Stamp `state.setdefault("gh_number", gh_num)` before saving.
- **Legacy-ledger preservation (`jog_resolve_ledger_gid`, `jog_run.py:285-314`):** When the current row's `gid` has an existing `state.json` whose `executions` is `[]` (e.g., an event-only decision file written before any execution under `gid`), fall through to the existing `.tick/jog/*/state.json` scan for any other ledger matching `gh_number == gh_num` with non-empty `executions` (returning `gid` if none is found; still returning `gid` immediately if `gid`'s `state.json` is unreadable or has non-empty/non-list `executions`). Thus a refused or admitted event on a re-added row never masks a historical execution ledger on subsequent bare `jog resume` or `_jog_supervise_recover`, while flagged event mode stays pinned exclusively to the active row's `gid`.
- **Decision order:**
  1. `head_sha != live_head_sha` -> refuse `reason="stale_head"`.
  2. `(head_sha, event_id)` already in `state["resume_events"]` with `decision == "accepted"` -> refuse `reason="duplicate_event"`.
- **Refusal (exit `3`):** Append `{event_id, head_sha, live_head_sha, decision: "refused", reason, recorded_at}` to `state["resume_events"]`, persist via atomic `jog_save_state` (`jog_run.py:338`), print `jog: resume GH-<N> refused (<reason>): ...`, return `3` with zero other application-state writes (zero `jog_queue`, hold/deadline, or execution-record writes; zero dispatch).
- **Admission:** Append `{event_id, head_sha, live_head_sha, decision: "accepted", reason: "admitted", recorded_at}`, persist via `jog_save_state`, print `jog: resume GH-<N> admitted event <event_id> at <head_sha[:12]>`, then run existing `_jog_resume_locked` reconciliation on that validated `gid`/`state` unchanged (empty `executions` hits `jog_run.py:804-808` and returns `0` with holds/queue untouched).
- **Docs seam:** Add one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7 instructing woken owners to filter third-party noise (e.g. CodeRabbit/Blacksmith) to the watched GitHub Actions check, observe the live PR head independently, and invoke `releases jog resume <GH> --head-sha ... --live-head-sha ... --event-id check_run:<id>` (exit `3` = refused stale/duplicate, take no action with holds/deadline intact).

**4. Explicit non-goals (operator-decided, `/ponytail`).**
- No app or check-name filtering in `jog resume` (the calling owner filters CodeRabbit/Blacksmith noise before calling).
- No pre-existing `cold-start-paused` hold repair.
- No `jog drop` / `jog clear` vs `jog resume` cross-lock race handling.
- No five-way exit-code matrix or fault-injection matrix.
- No new file, store, schema version, daemon, queue, skill, or test file/registry entry (GH-831).
- No merge/landing, no hosted `wave-reconcile` dispatch, no LTVera/BinoidCBD touches; PR uses `Refs #1751` only and leaves `#1751` open.

**5. Reversibility, Preflight Bet & Verification.**
- **Reversibility:** **Easy** — three optional flags, optional `resume_events` list in existing `state.json`, and an empty-executions fallback guard in `jog_resolve_ledger_gid`; one revert PR restores prior behavior.
- **Preflight bet:** Smallest viable bet is ~35 lines in `utils/py/jog_run.py` + 3 flags in `utils/py/releases_app.py` + 1 sentence in Kickstart Step 7. Rejected: in-Jog app/check filtering (caller already inspects the check object), cross-verb lock redesign, and new stores.
- **Existing suites (untouched):** `test/gh280-jog-marathon-adapter.sh`, `test/jog-queue.sh`, `test/gh291-contract-goldens.sh`, `utils/pdda/pdda.sh run`, `test/gh308-frozen-twin-guard.sh`, `mypy`.
- **Offline red-control & candidate checks (`TESTS-RESULTS/2026-12-03+GH-1751/` + `provenance.jsonl`, zero new test files):**
  - *Witnessed red controls (`AGENTS.md:126-132`):* (a) Base `608f3cb86` argparse rejects the new flags (exit `2`); (b) throwaway candidate copy with the `head_sha != live_head_sha` check bypassed FAILS the stale-HEAD exit-`3` / `stale_head` assertion; (c) throwaway candidate copy with the accepted-event lookup bypassed FAILS the duplicate-replay exit-`3` / `duplicate_event` assertion. Both assertions PASS on the intact candidate.
  - *Candidate matrix:* bad/partial/short-SHA/non-`check_run:` input fails before lock (exit `2`, lock & app state untouched); archived/missing/ambiguous queue row fails under lock (exit `2`, zero app-state writes) and orphan cross-repo ledger is not reused; valid `(H1, check_run:1001)` admitted once (exit `0`), duplicate replay & uppercase SHA refused (`duplicate_event`, exit `3`, queue/hold intact), stale `H1` against live `H2` refused (`stale_head`, exit `3`, queue/hold intact); malformed `resume_events: [null]` lets bare `jog resume` return `0` and `jog_load_state` succeed while flagged `jog resume` exits `2` with zero writes; re-added `gid_new` + historical `gid_old` (non-empty `executions`): stale flagged call writes only under `gid_new` (exit `3`), bare `jog resume` still resolves `gid_old`, and fresh flagged admission writes/reconciles only `gid_new`.
- **Controlled proof (`HiQS-Labs/xyz-forge-testbed`, private, Ubuntu `vendored smoke gate` only, no spend, no `wave-reconcile`):**
  - *Local fixture:* disposable candidate checkout seeded with one active `jog_queue` row (with a recorded hold/deadline metadata fields intact) and empty `executions` so admitted `jog resume` hits `jog_run.py:804-808` and exits `0`. Snapshot the `jog_queue` row and hold/deadline before and after every refusal to prove zero mutation.
  - *Live sequence (bounded 5-min wait per check, cleanup on success or failure):* Open docs-only PR at `H1` -> Kickstart Step 7 caller queries `gh api .../commits/<sha>/check-runs`, filters any org-wide bot checks (CodeRabbit/Blacksmith recorded if present, or explicitly noted as unobserved) to `github-actions` / `vendored smoke gate (blocking on development + main)` completion `E1` (`check_run:<id>`), independently queries `gh pr view <pr> --json headRefOid` (`H1`), and calls `releases jog resume` -> admit `(H1, E1)` (exit `0`) -> replay `(H1, E1)` (exit `3`, `duplicate_event`, queue/hold snapshot unchanged) -> push `H2` -> independently observe live `H2` -> replay real `(H1, E1)` against live `H2` (exit `3`, `stale_head`, queue/hold snapshot unchanged) -> wait for real `H2` check completion `E2` -> admit `(H2, E2)` (exit `0`) and replay `(H2, E2)` (exit `3`, `duplicate_event`, snapshot unchanged) -> close PR unmerged & delete remote branch.

## Ordered Execution Steps

1. **Plan QA:** Pass Codex relay (`relay-system/2026-12-03/gh1751-ol15-shrunk-plan-qa.codex.md`, 3-round cap, `/ponytail` adjudication). -> expect `STATUS: Approved`.
2. **Admit start:** Run `python3 utils/py/releases_app.py roadmap update --gid rmi-01M8X7TQ0JV6APRQAMJ8E0W3NK --accepted-start`. -> expect `roadmap list --json` confirms admission.
3. **Implement (~35 lines):** Edit `utils/py/jog_run.py`, `utils/py/releases_app.py`, and one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7. -> expect `mypy` and `test/gh308-frozen-twin-guard.sh` green, zero new files in `test/`.
4. **Offline proof & existing suites (disposable `-verify` clone):** Run `test/gh280-jog-marathon-adapter.sh`, `test/jog-queue.sh`, `test/gh291-contract-goldens.sh`, plus per-predicate red controls and candidate manual checks; commit receipts + `provenance.jsonl` under `TESTS-RESULTS/2026-12-03+GH-1751/`.
5. **Controlled proof (`HiQS-Labs/xyz-forge-testbed`):** Run the Ubuntu-only PR sequence against the disposable local candidate fixture (`H1` admit + duplicate -> push `H2` -> stale `H1` -> `H2` admit + duplicate -> close unmerged & delete branch); commit sanitized receipt + `provenance.jsonl`.
6. **Final QA, gate & PR:** Run Codex Final QA (3-round cap), book `gate_receipt.py attempt-start --task GH-1751-ol15-admission`, push from disposable `-gate` clone with installed hook, open PR against `development` (`Refs #1751` only, premise-correction paragraph), retire safe checkouts, post closeout comment on `#1751`.

## Lessons Learned (For Future Agents)

*(Pending implementation and controlled proof completion.)*
