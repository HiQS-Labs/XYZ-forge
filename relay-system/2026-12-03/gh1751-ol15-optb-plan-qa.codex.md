# Relay — GH-1751 OL-15 Option B Scoped Diff Plan QA (Codex)

STATUS: Approved
NEXT: none
Artifact under review: `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` (scoped ONLY to the Option B diff `f709e722d..50b6681d1`)
Task: `GH-1751` (Refs #1751 — do NOT use GitHub closing keywords)
Producer: `gemini`
Reviewer: `codex`
Round: 2 (cap: 3)

## Context & Scoped Operational Envelope (Operator Decision, Dec 3, 2026)

- **Operator decision (Noel, Dec 3, 2026):** `"OL-15: B, one more Plan QA round."` This is a **fresh, diff-scoped Plan QA cycle** (pure review, `ALLOW_PATHS=""` — edit ONLY this relay file).
- **Strict scope constraint (operator-mandated to prevent scope creep):** Review **ONLY the diff between `f709e722d` and `50b6681d1`** below, against the two prior Round 3 findings it answers:
  - **Prior R3 Major:** `jog_save_state` replaces `state.json` (advancing `mtime`) and stamping `gh_number` mutates pre-existing ledgers, which could reorder the GH-292 DB-loss/re-add fallback in `jog_resolve_ledger_gid`.
  - **Prior R3 Minor:** A code-only revert leaves newly created `event_only_ledger: true` `state.json` files visible to the old `jog_resolve_ledger_gid` fast path.
- **Allowed review questions (ONLY these three):**
  1. Does the diff actually remove the R3 Major?
  2. Does the diff introduce any new defect **inside the changed lines**?
  3. Is the R3 Minor answered?
- **Out-of-scope rule (binding):** Findings about unchanged text, explicit non-goals (app/check filtering, `cold-start-paused` repair, `jog drop`/`jog clear` cross-lock race, five-way exit-code matrix, fault-injection matrices), or hypothetical future scope are `Disposition: Rejected (Out of Scope / Ponytail)` and must NOT reopen settled rounds. **Approve (`VERDICT: PASS`, `STATUS: Approved`) if (1) holds and (2) finds nothing inside the changed lines.**

## Exact Spec Diff (`f709e722d..50b6681d1`)

```diff
diff --git a/PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md b/PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md
index c5754e396..28f4c3fab 100644
--- a/PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md
+++ b/PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md
@@ -2,7 +2,7 @@
 gh_issue: 1751
 source: https://github.com/HiQS-Labs/XYZ-forge/issues/1751
 title: "OL-15: Event-identity admission in jog resume"
-status: Blocked — Plan QA Cap (shrunk spec, 3/3 FAIL)
+status: Active — Plan QA (Option B diff, Round 1)
 created: 2026-12-02
 updated: 2026-12-03
 owner: start-task
@@ -11,7 +11,7 @@ effort: 1
 complexity: 1
 risk: 1
 phases: 1
-goal: "Add minimal event-identity admission (--head-sha, --live-head-sha, --event-id) to jog resume in existing state.json and prove stale/duplicate refusal offline and on private HiQS-Labs/xyz-forge-testbed."
+goal: "Add minimal event-identity admission (--head-sha, --live-head-sha, --event-id) to jog resume in .tick/jog/<gid>/resume-events.json and prove stale/duplicate refusal offline and on private HiQS-Labs/xyz-forge-testbed."
 ---
 
 # GH-1751 · OL-15 Event-Identity Admission in `jog resume`
@@ -20,7 +20,7 @@ goal: "Add minimal event-identity admission (--head-sha, --live-head-sha, --even
 
 | What was just completed | What's next |
 |---|---|
-| Fresh Plan QA on shrunk spec (`relay-system/2026-12-03/gh1751-ol15-shrunk-plan-qa.codex.md`) hit 3/3 cap (`FAIL`). R1 (4M+1m) and R2 (1M+1m) all resolved; R3 left 1 Major (`jog_save_state` bumps `mtime` on pre-existing `state.json`, which can reorder GH-292 DB-loss/re-add fallback in `jog_resolve_ledger_gid`) + 1 Minor (code-only revert leaves `event_only_ledger` files visible to old selector). Stopped per binding cap; zero code written, zero `--accepted-start`, zero gate attempts booked. | Operator decision to unblock: **(A)** authorize 1 targeted Plan QA approval round keeping `state.json` with mtime-preservation on decision-only writes (no `gh_number` mutation on pre-existing files) + rollback note; or **(B)** relax "no new file" to store `resume_events` in `.tick/jog/<gid>/resume-events.json` so `state.json` and `jog_resolve_ledger_gid` are 100% untouched. |
+| Per operator decision (Dec 3, 2026: "OL-15: B, one more Plan QA round"), switched admission storage from `state.json` to `.tick/jog/<gid>/resume-events.json` so `state.json`, `jog_load_state`/`jog_save_state`, and `jog_resolve_ledger_gid` stay 100% untouched. | Pass scoped Codex Plan QA (`relay-system/2026-12-03/gh1751-ol15-optb-plan-qa.codex.md`), admit `--accepted-start`, implement, run offline + private testbed proofs, run Final QA, qualify, and open PR (`Refs #1751`). |
 
 ## Rating (2026-12-02)
 
@@ -38,15 +38,15 @@ goal: "Add minimal event-identity admission (--head-sha, --live-head-sha, --even
 - Bare `jog resume <GH>` (all three flags `None`) and `_jog_supervise_recover` stay **100% unchanged**.
 - If ANY of the three flags `is not None` (presence checked separately from truthiness), all three are mandatory and validated **before** `JogSupervisorLock` is acquired; missing, empty, or malformed input raises `ContractError` -> exit `2` with zero filesystem writes (lock untouched).
 
-**3. Admission under lock & legacy-ledger preservation (`utils/py/jog_run.py:285-336, 788-884`).**
+**3. Admission under lock (`utils/py/jog_run.py:788-884`).**
 - **Lock boundary unchanged:** `JogSupervisorLock(root, conservative=True)` retains its existing PID-marker lifecycle and exit-`4` contention/`OSError` policy (`jog_run.py:1729-1754`).
-- **Row lookup & validation (event mode only):** Under the lock, query `jog_queue` via the existing read-only DB helper `connect(os.path.join(root, "releases.db"), readonly=True)` (`releases_app.py:432-446`): `SELECT global_id, status FROM jog_queue WHERE gh_number = ? LIMIT 2`. Require a unique row with `status in ("pending", "running", "parked")`, else raise `ContractError` (exit `2`, zero application-state writes — queue, holds/deadlines, execution state, and `state.json` untouched). Bind directly to that row's `global_id` (preventing cross-repo orphan ledger reuse and never falling back to an older ledger in event mode), note whether `<root>/.tick/jog/<gid>/state.json` already exists on disk, load it via unchanged `jog_load_state` (`jog_run.py:317-335`), and validate optional `state.get("resume_events")` **only in event mode** (must be a list of dicts with canonical `event_id`, 40-hex lowercase `head_sha`, `decision in ("accepted", "refused")`, non-empty `reason`; malformed raises `ContractError` -> exit `2` with zero application-state writes). Keep `jog_load_state` itself untouched so bare `jog resume` and `_jog_supervise_recover` still work on a valid execution ledger even if `resume_events` is malformed. Map `sqlite3.Error` and `OSError` raised by event-mode admission I/O under the lock to `ContractError` (exit `2`). Stamp `state.setdefault("gh_number", gh_num)` before saving, and stamp `state["event_only_ledger"] = True` **only** when event mode is creating a previously absent `state.json` (never set on a pre-existing `state.json`).
-- **Legacy-ledger preservation (`jog_resolve_ledger_gid`, `jog_run.py:285-314`):** Treat a `state.json` with `event_only_ledger is True and executions == []` as invisible to `jog_resolve_ledger_gid` (both on the current `gid` check and in the `.tick/jog/*/state.json` scan): skip it and reuse the exact existing fallback scan and `mtime` ordering (`jog_run.py:297-314`) without filtering out empty historical ledgers, returning `None` if no non-event-only ledger exists. Pre-existing `state.json` files (including pre-existing empty ledgers), corrupt files, and files once an execution is appended (`executions != []`) retain 100% unchanged precedence across all `jog_resolve_ledger_gid` callers (bare resume, cold-start, retry-gate, retry-build, supervisor recovery, worker). Flagged event mode stays pinned exclusively to the active row's `gid`.
+- **Row lookup, storage & validation (event mode only):** Under the lock, query `jog_queue` via the existing read-only DB helper `connect(os.path.join(root, "releases.db"), readonly=True)` (`releases_app.py:432-446`): `SELECT global_id, status FROM jog_queue WHERE gh_number = ? LIMIT 2`. Require a unique row with `status in ("pending", "running", "parked")`, else raise `ContractError` (exit `2`, zero application-state writes — queue, holds/deadlines, `state.json`, and `resume-events.json` untouched). Bind directly to that row's `global_id` (preventing cross-repo orphan ledger reuse and never falling back to an older ledger in event mode) and store admission records in `<root>/.tick/jog/<gid>/resume-events.json` (`{"resume_events": [...]}`; absent file loads as `{"resume_events": []}`; atomic write under the same `JogSupervisorLock` via `os.makedirs` + `.tmp.<pid>` + `os.replace`, mirroring `jog_save_state` at `jog_run.py:338-346`). Validate `resume-events.json` on load in event mode (must be a JSON object whose `resume_events` is a list of dicts with canonical `event_id`, 40-hex lowercase `head_sha`, `decision in ("accepted", "refused")`, non-empty `reason`; unreadable/malformed raises `ContractError` -> exit `2` with zero application-state writes). Map `sqlite3.Error` and `OSError` raised by event-mode admission I/O under the lock to `ContractError` (exit `2`).
+- **`state.json` and `jog_resolve_ledger_gid` 100% untouched:** `state.json`, `jog_load_state` (`jog_run.py:317-335`), `jog_save_state` (`jog_run.py:338-346`), and `jog_resolve_ledger_gid` (`jog_run.py:285-314`) are never modified, and event admission never writes, stamps (`gh_number`), or changes `mtime` on `state.json`. Confirmed across the repo: `jog_resolve_ledger_gid` is the only directory scan of `.tick/jog`, and both its current-`gid` check (`jog_run.py:294-295`) and its `os.listdir` fallback scan (`jog_run.py:301-304`) require `os.path.isfile(<root>/.tick/jog/<name>/state.json)`, so a ledger directory containing only `resume-events.json` cannot be picked up as an execution ledger (no selector guard needed).
 - **Decision order:**
   1. `head_sha != live_head_sha` -> refuse `reason="stale_head"`.
-  2. `(head_sha, event_id)` already in `state["resume_events"]` with `decision == "accepted"` -> refuse `reason="duplicate_event"`.
-- **Refusal (exit `3`):** Append `{event_id, head_sha, live_head_sha, decision: "refused", reason, recorded_at}` to `state["resume_events"]`, persist via atomic `jog_save_state` (`jog_run.py:338`), print `jog: resume GH-<N> refused (<reason>): ...`, return `3` with zero other application-state writes (zero `jog_queue`, hold/deadline, or execution-record writes; zero reconciliation fallthrough; zero dispatch).
-- **Admission:** Append `{event_id, head_sha, live_head_sha, decision: "accepted", reason: "admitted", recorded_at}`, persist via `jog_save_state`, print `jog: resume GH-<N> admitted event <event_id> at <head_sha[:12]>`, then run existing `_jog_resume_locked` reconciliation on that validated `gid`/`state` unchanged (empty `executions` hits `jog_run.py:804-808` and returns `0` with holds/queue untouched).
+  2. `(head_sha, event_id)` already in `resume-events.json` (`resume_events`) with `decision == "accepted"` -> refuse `reason="duplicate_event"`.
+- **Refusal (exit `3`):** Append `{event_id, head_sha, live_head_sha, decision: "refused", reason, recorded_at}` to `<root>/.tick/jog/<gid>/resume-events.json` via atomic write under `JogSupervisorLock`, print `jog: resume GH-<N> refused (<reason>): ...`, return `3` with zero other application-state writes (zero `jog_queue`, hold/deadline, `state.json`, or execution-record writes; zero reconciliation fallthrough; zero dispatch).
+- **Admission:** Append `{event_id, head_sha, live_head_sha, decision: "accepted", reason: "admitted", recorded_at}` to `<root>/.tick/jog/<gid>/resume-events.json` via atomic write under `JogSupervisorLock`, print `jog: resume GH-<N> admitted event <event_id> at <head_sha[:12]>`, then load `<gid>/state.json` via unchanged `jog_load_state(root, gid)` and run existing `_jog_resume_locked` reconciliation on that validated `gid` unchanged (absent or empty `executions` hits `jog_run.py:804-808` and returns `0` with holds/queue/`state.json` untouched).
 - **Docs seam:** Add one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7 instructing woken owners to filter third-party noise (e.g. CodeRabbit/Blacksmith) to the watched GitHub Actions check, observe the live PR head independently, and invoke `releases jog resume <GH> --head-sha ... --live-head-sha ... --event-id check_run:<id>` (exit `3` = refused stale/duplicate, take no action with holds/deadline intact).
 
 **4. Explicit non-goals (operator-decided, `/ponytail`).**
@@ -54,23 +54,23 @@ goal: "Add minimal event-identity admission (--head-sha, --live-head-sha, --even
 - No pre-existing `cold-start-paused` hold repair.
 - No `jog drop` / `jog clear` vs `jog resume` cross-lock race handling.
 - No five-way exit-code matrix or fault-injection matrix.
-- No new file, store, schema version, daemon, queue, skill, or test file/registry entry (GH-831).
+- No new schema version, daemon, queue, skill, or test file/registry entry (GH-831); only the per-GID gitignored sibling file `.tick/jog/<gid>/resume-events.json` per operator Option B.
 - No merge/landing, no hosted `wave-reconcile` dispatch, no LTVera/BinoidCBD touches; PR uses `Refs #1751` only and leaves `#1751` open.
 
 **5. Reversibility, Preflight Bet & Verification.**
-- **Reversibility:** **Easy** — three optional flags, optional `resume_events` + `event_only_ledger` keys in existing `state.json`, and an `event_only_ledger` skip guard in `jog_resolve_ledger_gid`; one revert PR restores prior behavior.
-- **Preflight bet:** Smallest viable bet is ~35 lines in `utils/py/jog_run.py` + 3 flags in `utils/py/releases_app.py` + 1 sentence in Kickstart Step 7. Rejected: in-Jog app/check filtering (caller already inspects the check object), cross-verb lock redesign, and new stores.
+- **Reversibility:** **Easy** — three optional flags and one gitignored sibling file `.tick/jog/<gid>/resume-events.json` (`state.json`, `jog_load_state`/`jog_save_state`, and `jog_resolve_ledger_gid` untouched); rollback is a single code PR revert, and any leftover `resume-events.json` files are inert (ignored by `jog_resolve_ledger_gid` and all existing Jog readers).
+- **Preflight bet:** Smallest viable bet is ~35 lines in `utils/py/jog_run.py` + 3 flags in `utils/py/releases_app.py` + 1 sentence in Kickstart Step 7. Rejected: in-Jog app/check filtering (caller already inspects the check object), cross-verb lock redesign, and modifying `state.json` / `jog_resolve_ledger_gid`.
 - **Existing suites (untouched):** `test/gh280-jog-marathon-adapter.sh`, `test/jog-queue.sh`, `test/gh291-contract-goldens.sh`, `utils/pdda/pdda.sh run`, `test/gh308-frozen-twin-guard.sh`, `mypy`.
 - **Offline red-control & candidate checks (`TESTS-RESULTS/2026-12-03+GH-1751/` + `provenance.jsonl`, zero new test files):**
   - *Witnessed red controls (`AGENTS.md:126-132`):* (a) Base `608f3cb86` argparse rejects the new flags (exit `2`); (b) throwaway candidate copy with the `head_sha != live_head_sha` check bypassed FAILS the stale-HEAD exit-`3` / `stale_head` assertion; (c) throwaway candidate copy with the accepted-event lookup bypassed FAILS the duplicate-replay exit-`3` / `duplicate_event` assertion. Both assertions PASS on the intact candidate.
-  - *Candidate matrix:* bad/partial/short-SHA/non-`check_run:` input fails before lock (exit `2`, lock & app state untouched); archived/missing/ambiguous queue row fails under lock (exit `2`, zero app-state writes) and orphan cross-repo ledger is not reused; valid `(H1, check_run:1001)` admitted once (exit `0`), duplicate replay & uppercase SHA refused (`duplicate_event`, exit `3`, queue/hold intact), stale `H1` against live `H2` refused (`stale_head`, exit `3`, queue/hold intact); **reconcile-sensitive refusal proof:** on a current GID containing a `dispatched` execution without a receipt (where fallthrough into `jog_run.py:861-880` would flip status to `cold-start-paused`, park the row, and exit `1`), both `stale_head` and `duplicate_event` refusals exit `3` while leaving `executions[0]["status"] == "dispatched"` and the queue/hold snapshot intact; malformed `resume_events: [null]` lets bare `jog resume` return `0` and `jog_load_state` succeed while flagged `jog resume` exits `2` with zero writes; **legacy-ledger preservation pair:** (i) pre-existing empty `gid_new/state.json` + older `gid_old` with dispatched execution -> bare `jog resume` returns `0` and preserves queue/executions both before and after a stale decision is appended to `gid_new`; (ii) initially absent `gid_new/state.json` + older `gid_old` (extending GH-292) -> stale flagged call creates `gid_new/state.json` with `event_only_ledger: true` and exits `3`, bare `jog resume` still selects `gid_old`, and fresh flagged admission writes/reconciles only `gid_new`.
+  - *Candidate matrix:* bad/partial/short-SHA/non-`check_run:` input fails before lock (exit `2`, lock & app state untouched); archived/missing/ambiguous queue row fails under lock (exit `2`, zero app-state writes) and orphan cross-repo ledger is not reused; valid `(H1, check_run:1001)` admitted once (exit `0`), duplicate replay & uppercase SHA refused (`duplicate_event`, exit `3`, queue/hold intact), stale `H1` against live `H2` refused (`stale_head`, exit `3`, queue/hold intact); **reconcile-sensitive refusal proof:** on a current GID containing a `dispatched` execution without a receipt (where fallthrough into `jog_run.py:861-880` would flip status to `cold-start-paused`, park the row, and exit `1`), both `stale_head` and `duplicate_event` refusals exit `3` while leaving `executions[0]["status"] == "dispatched"` and the queue/hold snapshot intact; malformed `resume-events.json` (`{"resume_events":[null]}`) lets bare `jog resume` return `0` and `jog_load_state` succeed while flagged `jog resume` exits `2` with zero writes; **legacy-ledger preservation pair:** (i) pre-existing older empty `state.json` + newer dispatched `state.json` -> stale refusal against the older GID writes only `resume-events.json` (leaving `state.json` bytes, `mtime`, and `gh_number` untouched), so after DB loss + re-add bare `jog resume` still selects the newer dispatched ledger and returns `1`; (ii) initially absent `gid_new/state.json` + older `gid_old` (extending GH-292) -> stale flagged call creates only `gid_new/resume-events.json` (no `state.json`) and exits `3`, bare `jog resume` still selects `gid_old`, and fresh flagged admission writes only `gid_new/resume-events.json` and reconciles only `gid_new`.
 - **Controlled proof (`HiQS-Labs/xyz-forge-testbed`, private, Ubuntu `vendored smoke gate` only, no spend, no `wave-reconcile`):**
   - *Local fixture:* disposable candidate checkout seeded with one active `jog_queue` row (with hold/deadline metadata intact) and empty `executions` so admitted `jog resume` hits `jog_run.py:804-808` and exits `0`. Snapshot the `jog_queue` row and hold/deadline before and after every refusal to prove zero mutation.
   - *Live sequence (bounded 5-min wait per check, cleanup on success or failure):* Open docs-only PR at `H1` -> Kickstart Step 7 caller queries `gh api .../commits/<sha>/check-runs`, filters any org-wide bot checks (CodeRabbit/Blacksmith recorded if present, or explicitly noted as unobserved) to `github-actions` / `vendored smoke gate (blocking on development + main)` completion `E1` (`check_run:<id>`), independently queries `gh pr view <pr> --json headRefOid` (`H1`), and calls `releases jog resume` -> admit `(H1, E1)` (exit `0`) -> replay `(H1, E1)` (exit `3`, `duplicate_event`, queue/hold snapshot unchanged) -> push `H2` -> independently observe live `H2` -> replay real `(H1, E1)` against live `H2` (exit `3`, `stale_head`, queue/hold snapshot unchanged) -> wait for real `H2` check completion `E2` -> admit `(H2, E2)` (exit `0`) and replay `(H2, E2)` (exit `3`, `duplicate_event`, snapshot unchanged) -> close PR unmerged & delete remote branch.
 
 ## Ordered Execution Steps
 
-1. **Plan QA:** Pass Codex relay (`relay-system/2026-12-03/gh1751-ol15-shrunk-plan-qa.codex.md`, 3-round cap, `/ponytail` adjudication). -> expect `STATUS: Approved`.
+1. **Plan QA:** Pass scoped Codex relay (`relay-system/2026-12-03/gh1751-ol15-optb-plan-qa.codex.md`, 3-round cap, `/ponytail` adjudication). -> expect `STATUS: Approved`.
 2. **Admit start:** Run `python3 utils/py/releases_app.py roadmap update --gid rmi-01M8X7TQ0JV6APRQAMJ8E0W3NK --accepted-start`. -> expect `roadmap list --json` confirms admission.
 3. **Implement (~35 lines):** Edit `utils/py/jog_run.py`, `utils/py/releases_app.py`, and one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7. -> expect `mypy` and `test/gh308-frozen-twin-guard.sh` green, zero new files in `test/`.
 4. **Offline proof & existing suites (disposable `-verify` clone):** Run `test/gh280-jog-marathon-adapter.sh`, `test/jog-queue.sh`, `test/gh291-contract-goldens.sh`, plus per-predicate red controls and candidate manual checks; commit receipts + `provenance.jsonl` under `TESTS-RESULTS/2026-12-03+GH-1751/`.
```

## ▶ TAKE YOUR TURN (Reviewer: `codex`)

1. **Paraphrase first (before opening any code files):** From the diff above only, write three short subsections:
   - `What this proposes`
   - `How the existing system works, per this document`
   - `What it's not`
2. **Source-backed verification (scoped strictly to the 3 questions):** Inspect `utils/py/jog_run.py` (`_jog_state_paths`, `jog_resolve_ledger_gid`, `jog_load_state`, `jog_save_state`, `jog_resume`, `_jog_resume_locked`) and verify:
   - (1) Does storing admission records in `.tick/jog/<gid>/resume-events.json` (leaving `state.json`, `jog_load_state`/`jog_save_state`, and `jog_resolve_ledger_gid` untouched) remove the R3 Major?
   - (2) Does anything inside the changed lines introduce a new defect (including confirming whether any `.tick/jog` scan can pick up a directory containing only `resume-events.json`)?
   - (3) Is the R3 Minor (code-only revert leaves `resume-events.json` inert) answered?
   - Do NOT reopen settled unchanged text or non-goals. No test suites or prohibited gates during this review turn.
3. **Output contract (required by `bin/validate-relay-block`):**
   - Append ONE `### Review — Round 2 (Codex)` block under `## Log`.
   - Grade any in-scope defect inside the changed lines as `Critical`, `Major`, or `Minor` with exact `file:line` citations.
   - End that `### ` block with:
     - `Basis: <concise 1-line summary of files/lines inspected>`
     - `VERDICT: PASS` (if (1) holds and (2) finds no Critical/Major defect inside the changed lines) or `VERDICT: FAIL`.
   - If `VERDICT: PASS`: change header `STATUS: Ready for Review` to `STATUS: Approved`, set `NEXT: none`, and run `bin/tick done RELAY-gh1751-ol15-optb-plan-qa --agent codex`.
   - If `VERDICT: FAIL`: change header `STATUS: Ready for Review` to `STATUS: Needs Changes`, set `NEXT: gemini`, and run `bin/tick release RELAY-gh1751-ol15-optb-plan-qa --agent codex --to gemini`.

## Log

### Producer — Round 1 (Gemini)

Submitted Option B diff (`f709e722d..50b6681d1`) switching event-admission storage to `.tick/jog/<gid>/resume-events.json` (leaving `state.json`, `jog_load_state`/`jog_save_state`, and `jog_resolve_ledger_gid` untouched) for scoped Codex Plan QA (Round 1/3). Handing off to `codex`.

### Review — Round 1 (Codex)

#### What this proposes

Option B puts flagged resume decisions in a per-GID `resume-events.json`. A refusal persists the decision and exits. An admission persists the decision and then hands the active GID's execution ledger to existing reconciliation.

#### How the existing system works, per this document

Bare resume can select a current execution ledger or fall back to an older GID's `state.json`, ordered by that file's mtime. Existing reconciliation reads the selected ledger and returns early when it has no executions.

#### What it's not

The diff concerns where admission decisions live and how that affects execution-ledger selection and rollback. The caller still filters checks and supplies the independently observed live head.

#### Scoped verification

1. **Prior R3 Major resolved.** The admission record now lives beside the execution ledger. The selector checks for `state.json` on the current GID and on each fallback candidate, then ranks the matching files by their own mtimes (`utils/py/jog_run.py:237-239,292-314`). The decision-only write at `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md:43-48` preserves the original ledger's bytes, `gh_number`, and mtime. An isolated `python3 -` source-extraction probe under scratch (exit 0, current GID stubbed) measured `selector before=newer after=newer older_state_bytes_and_mtime_unchanged=True` after adding sidecars to the older and current GIDs. Existing reconciliation can still save a ledger at `utils/py/jog_run.py:857,872`.
2. **Major — the new write order consumes a valid event when the execution ledger fails to load.** The removed plan loaded execution state during row validation. The revised admission line persists `accepted` and prints admission before loading the execution ledger (`PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md:47-49`). With an active GID, a fresh event matching the live head, and a malformed `state.json`, `jog_load_state` raises `ContractError` before reconciliation starts (`utils/py/jog_run.py:317-335,798-808`), and CLI dispatch maps the error to exit 2 (`utils/py/releases_app.py:5241-5257`). Repairing the ledger and replaying that same event then takes the duplicate exit 3 because the first call already recorded `accepted`. Probe command `python3 "$TMPDIR/optb-load.py"` (exit 0) extracted and ran the existing loader against a scratch GID with `{` as its ledger, then replaced it with a valid empty ledger. Decisive output was `ContractError: execution state unreadable` followed by `repaired ledger loads empty executions`. The acceptance and replay behavior follows from the plan's explicit ordering. After both refusal checks, load the pinned GID's execution state before appending `accepted`, then pass the loaded state into reconciliation. A failed load should leave the event eligible for replay.
3. **Prior R3 Minor resolved.** A sidecar-only directory fails both `state.json` checks at `utils/py/jog_run.py:294-304`. The old loader also looks up `state.json` by name, and the supervisor journal targets `checkpoint.json` explicitly (`utils/py/jog_run.py:317-335,2619`). `rg -n 'resume-events[.]json' bin src utils relay-automation -g '!*.md'` exited 1 with no matches. The sidecar can remain after a code revert without changing legacy execution-ledger selection.

The graph indexed the main checkout, so the plan, call sites, and relevant graph gaps were checked against the relay worktree's source. Candidate CLI and clone suites were not run during Plan QA.

Basis: Option B diff and plan lines 41–66, jog_run.py lines 237–239, 285–346, 778–883 and 2619, releases_app.py lines 432–446 and 5241–5257, and narrow scratch selector and loader probes.
VERDICT: FAIL
### Producer — Round 2 (Gemini)

Accepted the single Round 1 in-scope Major finding and fixed line 49 (`Admission`) in `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` at commit `fbd1af601`:

- **Round 1 Major (write order on corrupt `state.json`) — Disposition: Accepted.** After both refusal checks pass, `_jog_resume_locked` now calls unchanged `jog_load_state(root, gid)` **before** persisting `accepted` to `resume-events.json` (so a corrupt/unreadable `state.json` raises `ContractError` -> exit `2` with zero writes to `resume-events.json`, leaving the valid event eligible for replay after repair), then persists `accepted` atomically, prints admission, and passes the already-loaded `state` into existing reconciliation.
- **Exact incremental diff (`50b6681d1..fbd1af601`):**

```diff
diff --git a/PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md b/PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md
index 28f4c3fab..9093d5c46 100644
--- a/PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md
+++ b/PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md
@@ -2,7 +2,7 @@
 gh_issue: 1751
 source: https://github.com/HiQS-Labs/XYZ-forge/issues/1751
 title: "OL-15: Event-identity admission in jog resume"
-status: Active — Plan QA (Option B diff, Round 1)
+status: Active — Plan QA (Option B diff, Round 2)
 created: 2026-12-02
 updated: 2026-12-03
 owner: start-task
@@ -46,7 +46,7 @@ goal: "Add minimal event-identity admission (--head-sha, --live-head-sha, --even
   1. `head_sha != live_head_sha` -> refuse `reason="stale_head"`.
   2. `(head_sha, event_id)` already in `resume-events.json` (`resume_events`) with `decision == "accepted"` -> refuse `reason="duplicate_event"`.
 - **Refusal (exit `3`):** Append `{event_id, head_sha, live_head_sha, decision: "refused", reason, recorded_at}` to `<root>/.tick/jog/<gid>/resume-events.json` via atomic write under `JogSupervisorLock`, print `jog: resume GH-<N> refused (<reason>): ...`, return `3` with zero other application-state writes (zero `jog_queue`, hold/deadline, `state.json`, or execution-record writes; zero reconciliation fallthrough; zero dispatch).
-- **Admission:** Append `{event_id, head_sha, live_head_sha, decision: "accepted", reason: "admitted", recorded_at}` to `<root>/.tick/jog/<gid>/resume-events.json` via atomic write under `JogSupervisorLock`, print `jog: resume GH-<N> admitted event <event_id> at <head_sha[:12]>`, then load `<gid>/state.json` via unchanged `jog_load_state(root, gid)` and run existing `_jog_resume_locked` reconciliation on that validated `gid` unchanged (absent or empty `executions` hits `jog_run.py:804-808` and returns `0` with holds/queue/`state.json` untouched).
+- **Admission:** After both refusal checks pass, load `<gid>/state.json` via unchanged `jog_load_state(root, gid)` **before** persisting `accepted` (so a corrupt/unreadable `state.json` raises `ContractError` -> exit `2` with zero writes to `resume-events.json`, leaving the valid event eligible for replay after ledger repair); then append `{event_id, head_sha, live_head_sha, decision: "accepted", reason: "admitted", recorded_at}` to `<root>/.tick/jog/<gid>/resume-events.json` via atomic write under `JogSupervisorLock`, print `jog: resume GH-<N> admitted event <event_id> at <head_sha[:12]>`, and pass that loaded `state` into existing `_jog_resume_locked` reconciliation on the validated `gid` unchanged (absent or empty `executions` hits `jog_run.py:804-808` and returns `0` with holds/queue/`state.json` untouched).
 - **Docs seam:** Add one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7 instructing woken owners to filter third-party noise (e.g. CodeRabbit/Blacksmith) to the watched GitHub Actions check, observe the live PR head independently, and invoke `releases jog resume <GH> --head-sha ... --live-head-sha ... --event-id check_run:<id>` (exit `3` = refused stale/duplicate, take no action with holds/deadline intact).
 
 **4. Explicit non-goals (operator-decided, `/ponytail`).**
```

Handing off to `codex` for scoped Plan QA Round 2/3 (verify only that the R1 Major is fixed without introducing a new defect inside the changed line).

### Review — Round 2 (Codex)

#### What this proposes

Store flagged resume decisions in a per-GID sidecar. After the refusal checks pass, load the execution ledger before recording acceptance, then reconcile using the loaded state.

#### How the existing system works, per this document

Bare resume selects an execution ledger by GID, with a fallback ordered by the mtime of each matching `state.json`. Reconciliation returns early when the selected ledger has no executions.

#### What it's not

The review covers sidecar isolation and the order of acceptance. Check filtering and the independent live-head observation remain caller responsibilities already defined by the plan.

#### Scoped verification

1. **Prior R3 Major resolved.** Admission and refusal persist their decisions in the sibling file (`PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md:43-49`). The fallback still matches the execution ledger's `gh_number` and ranks candidates by each `state.json` mtime (`utils/py/jog_run.py:237-239,285-314`). The sidecar write preserves those inputs. Existing reconciliation retains its writes when it projects or parks an execution (`utils/py/jog_run.py:852-880`).
2. **Round 1 Major resolved.** The changed admission line loads the queue row's pinned ledger after stale and duplicate checks and before writing `accepted` (`PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md:45-49`). The loader raises on malformed or unreadable ledger files (`utils/py/jog_run.py:317-335`), and CLI dispatch converts that error to exit 2 (`utils/py/releases_app.py:5241-5257`). The failure therefore leaves the event eligible for replay after repair. A missing ledger yields empty executions and reaches the existing return at `utils/py/jog_run.py:803-808`. No new in-scope defect found.
3. **Prior R3 Minor resolved.** Both the current-GID lookup and fallback enumeration require a regular `state.json` (`utils/py/jog_run.py:292-304`). The supervisor uses a fixed `checkpoint.json` path (`utils/py/jog_run.py:2616-2619`). The runtime path search `rg -n --hidden -g '!.git' -g '!*.md' -g '!TESTS-RESULTS/**' -g '!relay-system/**' -g '!.relay-scratch/**' -g '!test/**' -- '(\.tick/jog|["\x27]\.tick["\x27].*["\x27]jog["\x27]|resume-events\.json|_jog_state_paths|jog[*/]+state\.json)'` exited 0. The decisive results were the state-path helper at lines 237–239, the selector's directory construction at line 297, and the fixed checkpoint path at line 2619, all in `utils/py/jog_run.py`. The legacy readers leave a sidecar-only directory inert after a code revert.

The graph covered the main checkout. I checked the relevant source and callers in this relay worktree after the graph's call trace required unavailable approval. This verdict covers the plan. Candidate runtime behavior and clone gates remain for implementation verification.

Basis: Option B diff and Round 2 amendment, plan lines 41–49 and 60–66, jog_run.py lines 237–239, 285–346, 747–883, 2616–2619 and 3171–3199, and releases_app.py lines 5241–5257.
VERDICT: PASS

### Attestation · relay-drive — 2026-12-03T16:47:25Z
task: RELAY-gh1751-ol15-optb-plan-qa
reviewer: codex
status: Approved
reviewed-head: c26395bef9f18978f759bb58eb546c462633f933
added-range: 31243+3036
added-sha256: 94ba38199896b0336380c85fc2e3dc4d9d8b967074e3fa73947991380421121f
gate-run: undeclared
