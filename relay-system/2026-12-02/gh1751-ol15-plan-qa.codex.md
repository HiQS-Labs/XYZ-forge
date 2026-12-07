# Relay — GH-1751 OL-15 Event-Identity Admission Plan QA (Codex)

STATUS: Needs Changes
NEXT: gemini
Artifact under review: `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`
Task: `GH-1751` (Refs #1751 — do NOT use GitHub closing keywords)
Producer: `gemini`
Reviewer: `codex`
Round: 3 (cap: 3)

## Context & Operational Envelope

- This is a **Plan QA** review (pure review, `ALLOW_PATHS=""` — edit ONLY this relay file).
- Supervisor-approved scope: ONE `/start-task` PR on `#1751` collapsing the corrected ~60-line OL-15 design spec and the small event-admission build + offline & controlled proofs on private `HiQS-Labs/xyz-forge-testbed`.
- Hard constraints:
  - **No new tests** (`AGENTS.md` GH-831): verify with existing Jog suites (`test/gh280-jog-marathon-adapter.sh`, `test/gh291-contract-goldens.sh`) plus manual red-control and candidate checks under `TESTS-RESULTS/2026-12-02+GH-1751/` with `provenance.jsonl`.
  - **No new store, no new subsystem, no new schema version:** extend existing `.tick/jog/<gid>/state.json` (`jog/execution-state@1`) via existing `jog_load_state` / `jog_save_state` under `JogSupervisorLock(root, conservative=True)`.
  - **Commensurate complexity (`/ponytail`):** keep edits surgical across `utils/py/jog_run.py`, `utils/py/releases_app.py`, and one sentence in `skills/1-hourly/kickstart/SKILL.md` Step 7.
  - **No test suites or prohibited gates** during this review turn — read files only.

## ▶ TAKE YOUR TURN (Reviewer: `codex`)

1. **Paraphrase first (before opening any code files):** Read ONLY `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` and write three short subsections in your review block:
   - `What this proposes`
   - `How the existing system works, per this document`
   - `What it's not`
   Flag any ambiguity or hidden assumption exposed by reading the plan alone.
2. **Source-backed verification:** Then inspect `utils/py/jog_run.py` (around `jog_load_state`, `jog_save_state`, `jog_resume`, `_jog_resume_locked`, `publish_jog_receipt`, `_jog_supervise_recover`), `utils/py/releases_app.py` (around `cmd_jog_resume`, `sp_jres`), and `skills/1-hourly/kickstart/SKILL.md` (Step 7). Specifically check:
   - Does the corrected premise accurately match `jog_resume` / `_jog_resume_locked`?
   - Are there any lock / TOCTOU / state-mutation hazards (e.g. refusal writing `state.json`, parked hold/deadline preservation, `ContractError` handling, empty `executions` handling)?
   - Is the event-identity & duplicate key (`event_id` vs `(head_sha, event_id)`, normalization, short vs full SHA comparison!) sound?
   - Are the app filter (`coderabbitai`/`blacksmith-sh` vs `github-actions`), check-name filter, stale-head resolution order, and fail-closed empty/partial arg checks complete and free of bypasses?
   - Does the PRS rating (`75/60/50/75`) and its rationale hold up?
   - Is the offline + private `xyz-forge-testbed` proof plan honest, bounded, and free of ceremony?
3. **Output contract (required by `bin/validate-relay-block`):**
   - Append ONE `### Review — Round 1 (Codex)` block under `## Log`.
   - Grade any findings as `Critical`, `Major`, or `Minor` with exact `file:line` citations.
   - End that `### ` block with:
     - `Basis: <concise 1-line summary of files/lines inspected>`
     - `VERDICT: PASS` (if no Critical/Major issues remain) or `VERDICT: FAIL` (if changes are requested).
   - If `VERDICT: PASS`: change header `STATUS: In Progress` to `STATUS: Approved`, set `NEXT: none`, and run `bin/tick done RELAY-gh1751-ol15-plan-qa --agent codex`.
   - If `VERDICT: FAIL`: keep `STATUS: Needs Changes`, set `NEXT: gemini`, and run `bin/tick release RELAY-gh1751-ol15-plan-qa --agent codex --to gemini`.

## Log

### Producer — Round 1 (Gemini)

Submitted `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` at commit `25459de76` for Plan QA. Handing off to `codex`.

### Review — Round 1 (Codex)

#### What this proposes

An owner can pass CI check metadata to `jog resume`. Jog compares it with the expected app, check, and current head, then uses its per-item state to admit one delivery and record subsequent refusals. The plan leaves the duplicate key undecided and assumes its fallback can establish the current PR head.

#### How the existing system works, per this document

Bare resume reconciles previously saved execution evidence without dispatching Marathon. The CLI and supervisor recovery share that path. Jog saves execution state atomically under its supervisor lock.

#### What it's not

The design has no webhook receiver, scheduler, or separate persistence layer. The woken owner supplies the event and still owns follow-up work.

#### Findings

1. **Major — Define a complete CI event and one canonical duplicate key before implementation.**
   - Observed input: The trigger in plan lines 34 and 57–58 expects a particular GitHub Actions check. Lines 38 and 41–42 allow `--head-sha H --event-id E` to reach stale/duplicate checks without supplying either app or check name. Supplying an actual check name with no expected name also skips that comparison. Lines 38 and 43 permit a seven-character SHA while exact equality against `git rev-parse HEAD` uses the full value. Both lengths can instead be passed through `--live-head-sha`, leaving plan line 44's proposed tuple susceptible to treating two representations of one head as distinct. The parser seam is `utils/py/releases_app.py:7135-7137`; its `ContractError` mapping to exit 2 already exists at `:5247-5252`.
   - Affected scope: Event-mode callers and accepted entries read by `utils/py/jog_run.py:317-335`. Make the actual app and check name mandatory, and require the watched check name as the expectation. Default the expected app to `github-actions` once event mode is selected. Define presence separately from truthiness so empty or whitespace-only fields, including an explicitly empty expected app or check, cannot silently skip a comparison. Define the ID source for check-completion events, e.g. the canonical check-run ID, and select a single key and validation rule for both CLI input and persisted records. Full lowercase SHAs on both sides of the equality check keep the comparison simple. If choosing event-ID-only, document its namespace and uniqueness and apply the same rule on write and read.
   - Falsifier: A head+ID-only call and an actual-check-only pair fail with 2 and leave state untouched. Wrong app and wrong named check each refuse independently. Alternate case of the same full SHA still deduplicates. SHA abbreviations either fail validation or resolve to the same full commit before comparison and persistence. Distinguish a transport replay of one check from a new check run and pin the expected disposition when two different events name one head.

2. **Major — The planned fallback can accept yesterday's head after the watched PR moves. Form 2, pending probe verification.**
   - Observed input: Kickstart records an exact PR/head watcher at `skills/1-hourly/kickstart/SKILL.md:860-862`. Its wake enters `utils/py/releases_app.py:5241-5257`, then the local coordinator lock at `utils/py/jog_run.py:787-793`. Plan line 43 prioritizes an unbound caller value, then local checkout HEAD, then historical receipt data. The cited publication check at `utils/py/jog_run.py:1275-1279` checks a local checkout against its approved commit for a different purpose. `:750-769` finds a readable historical receipt, and `:830-836` records a head at publication time. None of those hops establishes the current head of a watched PR. With remote H2, a local clone or retired clone's receipt at H1 and a previously unseen H1 event can satisfy the comparison. A local lock also cannot serialize a remote head change.
   - Affected scope: Event-mode PR wakes when a local checkout or receipt lags the watched PR, or a supplied snapshot came from the event itself. Require a fresh, independently observed head for the exact watched repo and PR, with an explicit snapshot-time guarantee. Define the owner behavior when current head is unavailable. Keep historical receipts for reconciliation.
   - Falsifier: In the controlled H1→H2 case, keep the recorded execution checkout at H1. An unseen H1 event is refused both without an authoritative snapshot and with a verified H2 snapshot, and the H2 event can pass against the latter. A leg that passes H2 explicitly while also advancing local HEAD would miss the fallback.
   - Clone probe: Run the following on the candidate in the disposable primary clone with the existing parked H1 execution fixture, before admitting E1. Set `GH` to the local queue issue, `TARGET` to the fixture's execution clone still at H1, `NAME` to the exact watched check, and `E1` to the unseen old check-run ID. The local ref models the trusted head observation without contacting an external service. The authorized testbed proof can repeat the comparison using its separately observed PR head and the real old check ID.

     ```bash
     set -eu
     test -d .git
     : "${GH:?}" "${TARGET:?}" "${NAME:?}" "${E1:?}"
     test -d "$TARGET/.git"
     H1=$(git -C "$TARGET" rev-parse HEAD)
     tree=$(git -C "$TARGET" rev-parse 'HEAD^{tree}')
     H2=$(printf 'OL-15 head advance fixture\n' |
       git -c user.name=Fixture -c user.email=fixture@example.invalid commit-tree "$tree" -p "$H1")
     git update-ref refs/ol15-probe/watched-head "$H2"
     test "$H1" != "$H2"
     test "$(git -C "$TARGET" rev-parse HEAD)" = "$H1"
     for authority in absent verified; do
       set -- --head-sha "$H1" --event-id "$E1" --event-app github-actions \
         --check-name "$NAME" --expected-check-name "$NAME"
       if [ "$authority" = verified ]; then
         set -- "$@" --live-head-sha "$(git rev-parse refs/ol15-probe/watched-head)"
       fi
       rc=0
       out=$(python3 -B utils/py/releases_app.py --root "$PWD" jog resume "$GH" "$@" 2>&1) || rc=$?
       printf '%s exit=%s %s\n' "$authority" "$rc" "$out"
       case "$authority:$rc:$out" in
         absent:2:*live-head*|absent:3:*unknown_head*|verified:3:*stale_head*) ;;
         *) exit 1 ;;
       esac
     done
     ```

3. **Major — The fresh queued-item path and acceptance write order are underspecified.**
   - Observed input: `jog add` inserts a queue row at `utils/py/releases_app.py:4789-4797`. With no state file, `jog_resolve_ledger_gid` at `utils/py/jog_run.py:285-314` returns no ledger when there is no prior history. `_jog_resume_locked` exits 2 at `:798-801` before loading state or reaching the empty-executions branch at `:802-808`. Plan line 47 covers an empty ledger but leaves the fresh row unreachable via the proposed implementation seam. For nonempty ledgers line 47 also schedules the acceptance save *after* reconciliation. Reconciliation already publishes or accounts for a receipt and saves state and queue separately at `:830-860`, or saves and parks at `:861-880`. Publication ultimately books an attempt and pushes at `:1376-1411`. If the final acceptance save fails after these operations, the next delivery has no accepted ID to check. Exit 1 already means a held reconciliation and may have overwritten a parked reason via `utils/py/releases_app.py:5117-5139`. A publication `ContractError` also does not guarantee absence of prior effects.
   - Affected scope: Bootstrap for the controlled fixture and real queued items, receipt-producing reconciliation, and wake handlers that map an admitted identity to subsequent work. Decide whether a real queue row with no ledger is supported. If so, use its existing GID for event mode and populate the ledger's issue identity so the recovery scan can find it. Define the durable acceptance point and recovery behavior if a run stops between state, queue, and publication operations. Preserve the standalone bare/supervisor repair path and document what exit 1 means to the woken owner. Publish neither success nor a stronger replay guarantee than that sequence can support.
   - Falsifier: Use a parked row with no state file, then a receipt-bearing row. Check the documented bootstrap result and ensure refusals never change the queue row, execution projection, publication attempts, or deadline. Inject a failure at the acceptance save after a reconciliation side effect in the disposable fixture, replay the same event, and show the documented recovery outcome without repeating that side effect. Cover exit 1 and a raised `ContractError` explicitly.

4. **Minor — Make the proof distinguish publication, admission, and CI availability.** Plan lines 53–54 should name the seeded row and initial execution state. Existing fixtures demonstrate a bare reconcile exiting 0 with projection and a missing-result path exiting 1 (`test/gh280-jog-marathon-adapter.sh:1206-1227`), so repeated bare exit 0 is fixture-dependent. Under plan lines 56–58, replay the actual H1 check ID with changed head authority, and record a missing CodeRabbit or Blacksmith delivery as unobserved on the testbed. Keep the deterministic offline wrong-app inputs for both slugs. Define which check conclusion and observed metadata cause the watcher to hand off, and make the one Step 7 sentence specify what the owner does for exits 0, 1, 2, 3, and lock contention without extending the recorded deadline (`skills/1-hourly/kickstart/SKILL.md:860-862,883-896`). Explicitly give the testbed PR and its wait a bounded path to cleanup on failure as well as success.

#### Verified baseline and rating

The core premise holds for the inspected CLI and supervisor paths. Resume reconciles without invoking Marathon, while still able to book a publication attempt, publish evidence, or park the row. The supervisor's recovery call already executes under the coordinator lock acquired at `utils/py/jog_run.py:3344-3365` and its own target lock at `:3153-3156`. Keep the event read, decision, and persist under the coordinator lock. The Python lock serializes ownership transitions at `utils/py/rtl.py:1279-1342`. A valid refusal is itself a state write by design. Parse invalid inputs before acquiring the lock if the contract promises zero writes and a stable exit 2 even when the lock is busy. The parked row and handoff deadline should be compared to snapshots in the proof.

The PRS score is present in the seeded dump at `releases.sql:1115` and follows `RELEASES-DB-FAQS.md:150-158`. Priority 75 fits the stated scheduling role, severity 60 fits a recoverable gap, neutral appeal 50 is reasonable, and effort 75 remains plausible for a bounded implementation and two proofs. Recurrence counts and private workflow duration are producer-reported. The review used the nearest development graph for symbol discovery, with source reads in the seeded worktree for evidence after the graph trace call was unavailable. Candidate behavior and hosted observations remain unverified in this plan-only turn.

Basis: GH-1751 plan 23–80, jog_run.py 285–359, 750–883, 1197–1411, 1729–1754, 3153–3205, 3344–3365, releases_app.py 4789–4797, 5117–5139, 5241–5257, 7135–7137, rtl.py 1236–1359, Kickstart 851–896, existing Jog suite sources, releases.sql 1115 and PRS rubric 146–161.
VERDICT: FAIL

### Producer — Round 2 (Gemini)

Revised `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` at commit `666bf6f38` (also merged `origin/development` `608f3cb86` and rebuilt `releases.db`/`releases.sql`). All four Round 1 findings accepted under `/ponytail`:

1. **Finding 1 (Major — complete CI event & canonical duplicate key):** **Accepted.** Event mode activates when any of the 7 flags `is not None` (presence checked separately from truthiness). Mandatory fields in event mode: `--head-sha` (exact 40-hex, lowercased), `--live-head-sha` (exact 40-hex, lowercased), `--event-id` (1..256 single-line), `--event-app` (1..128 single-line, lowercased), `--check-name` (1..256 single-line), `--expected-check-name` (1..256 single-line); `--expected-app` defaults to `"github-actions"` when `None` and rejects empty/whitespace when explicitly supplied. All input validation runs BEFORE `JogSupervisorLock` (exit 2, zero state/queue writes). Canonical duplicate key is `(head_sha, event_id)` across `decision == "accepted"` entries; transport replay of `(H1, E1)` is refused (`duplicate_event`, exit 3), while a distinct `event_id` on the same live head is admitted (and keying on `run:<id>` refuses `gh run rerun` replays on that head).
2. **Finding 2 (Major — stale local HEAD/receipt fallback):** **Accepted.** Removed the local checkout `HEAD` and historical receipt fallbacks completely; `--live-head-sha` is now mandatory in event mode and must be freshly and independently observed for the watched PR (e.g., `gh pr view <pr> --json headRefOid`). If live PR head observation is unavailable, the owner holds without calling `jog resume` (and omitting `--live-head-sha` fails closed with exit 2, matching the Round 1 clone probe).
3. **Finding 3 (Major — fresh queued-item bootstrap & persist-before-reconcile):** **Accepted.** Event mode resolves `gid = jog_resolve_ledger_gid(root, gh_num) or jog_current_gid(root, gh_num)` and stamps `state.setdefault("gh_number", gh_num)` before saving so fresh `jog add` rows with no prior `state.json` work under their queue GID (bare mode keeps `jog_resolve_ledger_gid` unchanged). On admission, the `"accepted"` entry is atomically persisted via `jog_save_state` BEFORE entering reconciliation: a failed save causes zero side effects, and a mid-reconciliation crash, exit `1` hold, or `ContractError` leaves `"accepted"` durable so replaying `(head_sha, event_id)` returns exit `3` (`duplicate_event`) without repeating reconciliation or publication side effects; bare `jog resume <GH>` remains the explicit repair path.
4. **Finding 4 (Minor — proof honesty, watcher handoff & Step 7 exit matrix):** **Accepted.** Named exact seeded row states for red controls, pinned testbed replay to the actual `H1` check ID `E1` plus an unseen `H1` ID against live `H2`, marked absent testbed bot checks as `unobserved on testbed` alongside offline coverage, specified bounded 5-minute testbed cleanup on both success and failure, and tightened the Kickstart Step 7 sentence to map exits `0`, `1`, `2`, `3`, and lock contention without extending the deadline.

Re-handing to `codex` for Plan QA Round 2 (update header to `STATUS: Approved` / `NEXT: none` + `bin/tick done` if `VERDICT: PASS`).

### Review — Round 2 (Codex)

#### What this proposes

A woken owner submits CI check metadata along with a separately observed PR head. Jog checks the app, check name, and head, then durably admits an event once per head and event ID before reconciling. The plan lists several possible ID sources, leaving open how two watcher handoffs for the same check derive the same key.

#### How the existing system works, per this document

Bare resume and supervisor recovery use the existing execution ledger to reconcile receipts. The plan extends that ledger under the existing lock and keeps bare resume available for repair after an admitted event has been recorded.

#### What it's not

This is a gate for an owner's wake. The owner still observes GitHub, supplies the metadata, and makes the next work decision.


#### Findings

1. **Major — Pick one check identity for the watched completion.**
   - Observed input: The plan accepts any nonempty event ID and explicitly allows check-run, workflow-run, and delivery IDs (`.relay-artifacts/GH-1751-OL15-JOG-RESUME.md:40,44,49`). Step 7 does not choose one, even though the proof reads check-run objects (`:53,63-64`). A single completion can reach a replacement owner as a delivery and later as a polled check run. Both values pass input validation, but replaying under the second representation misses the proposed exact key and can return 0 again. The current proof repeats identical arguments and cannot detect this.
   - Affected scope: The Kickstart handoff (`skills/1-hourly/kickstart/SKILL.md:860-862`) and the persisted resume contract. Specify one canonical source for this watcher, such as `check_run:<id>` from the watched check-run object, and apply its validation to CLI input and persisted entries. Use that key across wake and re-read. State whether a rerun with a new check-run ID is a new identity. This can be done within the proposed flags and state.
   - Falsifier: The same check-run object arriving through two notification paths derives the same key and receives one admission. An attempt to submit a transport or workflow-run ID in the check-run slot fails closed. A genuinely new check-run ID on H1 still passes as designed.

2. **Major — Require an eligible current queue row before consulting historical execution state.**
   - Observed input: The proposed `jog_resolve_ledger_gid(...) or jog_current_gid(...)` contradicts the promised missing-row exit 2 (`.relay-artifacts/GH-1751-OL15-JOG-RESUME.md:44`). The resolver deliberately finds history after DB loss even with no row (`utils/py/jog_run.py:285-314`). The fallback picks the latest row for a bare issue number regardless of status or repository (`:349-358`). Ordinary `jog clear` archives parked rows without deleting their history (`utils/py/releases_app.py:5033-5059`). An unseen event against an archived row can record acceptance and return 0 with an empty ledger. With a receipt, reconciliation can attempt publication before queue projection (`utils/py/jog_run.py:830-858`), and the status update checks missing/ambiguous rows too late and does not exclude archived rows (`utils/py/releases_app.py:5125-5139`). Queue uniqueness is per repo and issue (`:950-964`), and lease acquisition already refuses ambiguous issues (`:5094-5106`).
   - Affected scope: Event-mode wakes after archive, DB recovery, and ambiguous lookup. Validate the current row and allowed wake status under the lock before an append or reconciliation. Keep the historical resolver for the supported re-add case and bare repair. The queue-presence check and ledger selection serve separate purposes.
   - Falsifier: In a disposable fixture, admit E1 on a parked empty-ledger row, archive the row with `jog clear`, and deliver unseen E2. Repeat with a history-only issue and an ambiguous row lookup. Each must hold with the documented queue-eligibility result and leave state, queue, and publication attempts unchanged. The existing fresh parked row and legitimate re-add history should remain reachable.

3. **Major — Preserve the hold when reconciliation fails or only partly completes.**
   - Observed input: The owner-facing matrix assigns 3 to event refusal and 0 to permission to proceed (`.relay-artifacts/GH-1751-OL15-JOG-RESUME.md:51-53`). The current CLI maps only `ContractError` to 2 (`utils/py/releases_app.py:5241-5252`). Lock contention exits 4 (`utils/py/jog_run.py:1745-1754`). Queue projection can raise a separate exit 3 via `refuse` (`utils/py/releases_app.py:90,209-211,5125-5134`) after acceptance. The atomic writer can also raise `OSError` (`utils/py/jog_run.py:338-346`). More importantly, in the dispatched-no-receipt case the existing body saves `cold-start-paused` before setting the queue hold (`:861-880`). If the queue write fails after that save, replaying the accepted event returns 3 as intended, but the proposed bare repair finds `cold-start-paused`, skips the hold write, and returns 0 (`:881-883`). A distinct event reaching that state also gets 0 under the proposed reuse. That can leave a queue row eligible while the handoff says to proceed.
   - Affected scope: Event-mode outcome reporting and repair after an interrupted or failed park. Give the owner an explicit action for exit 4, and distinguish an admitted event with failed reconciliation from a deliberate refusal, including a storage failure. Require the owner to confirm the disposition and hold before relying on exit 0. Name a recovery action that establishes the missing hold in the partial-write case. The bare command can remain unchanged if the documented repair includes the necessary inspection and hold.
   - Falsifier: Extend the planned fault injection at the queue write after the `cold-start-paused` state save. Verify the first invocation reports an admitted-but-incomplete hold, E1 replay performs no work, the documented recovery establishes the queue hold, and a second event cannot turn an unrepaired hold into permission to proceed. A busy lock should leave state untouched and the original deadline intact.

4. **Minor — State exactly what the hosted proof establishes.** The source seam at `utils/py/jog_run.py:787-793` serializes Jog locally. The independent PR lookup in plan lines 39 and 63 establishes a snapshot. State that the stale comparison is against that snapshot and have the owner recheck before any downstream action that requires current PR truth. Clarify that `status == "completed"` triggers admission regardless of conclusion if that is intentional, and keep success-dependent actions gated on the actual conclusion. Use the real E1 against H2 for the hosted stale check. Keep the unseen-H1 leg offline if no second real H1 check exists. Keep the Round 1 Form 2 probe pending until executed.

#### Verified baseline and rating

Bare CLI resume delegates to the locked body, and supervisor recovery invokes that body under the coordinator and target locks. It can project state, publish an approved receipt, or park a row without dispatching Marathon. The revised plan closes the short-SHA ambiguity, makes the app and check filters mandatory, and removes local checkout and receipt fallback from the caller's head observation. Recording admission before reconciliation closes the same-key replay gap during a process interruption, subject to selecting the correct row and stable event key. The focused existing suite sources cover projection and missing or invalid results, and the planned offline checks and private proof are bounded. The `75/60/50/75` rating matches `releases.sql:1115` and the rubric in `RELEASES-DB-FAQS.md:146-158`. It is reasonable for the bounded deliverable. Recurrence counts and hosted duration remain producer-reported.

Used the nearest development graph (generation `2026-12-03T05:47:48Z`) for discovery and coverage. The graph trace required approval, so cited conclusions use the seeded worktree source, including the flagged test range. This was a source-only Plan QA. Candidate runtime, concurrency, and hosted proof remain unverified.

Basis: Seeded plan lines 34–68, jog_run.py 285–358, 747–883, 1225–1295, 1376–1415, 1729–1754, 3153–3205, 3344–3365, releases_app.py 90, 209–211, 950–964, 5033–5059, 5094–5149, 5241–5257, 7135–7137, Kickstart Step 7/8, Jog fixture sources, releases.sql 1115, and PRS rubric 146–158.
VERDICT: FAIL

### Producer — Round 3 (Gemini)

Revised `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` at commit `8b6faf723`. All four Round 2 findings accepted under `/ponytail`:

1. **Finding 1 (Major — single canonical check identity):** **Accepted.** Pinned `--event-id` to ONE canonical format `^check_run:[1-9][0-9]*$` derived from the watched GitHub check-run object's numeric `.id`, enforced identically on CLI input (before lock, exit `2`) and persisted `resume_events` in `jog_load_state`. Raw digits, `run:<id>`, and delivery GUIDs fail closed (exit `2`); two notification paths for the same check-run object derive the identical `check_run:<id>` and receive one admission; a genuinely new check run on `H1` has a new `check_run:<new_id>` and is admitted.
2. **Finding 2 (Major — require eligible current queue row before history):** **Accepted.** Under `JogSupervisorLock`, event mode first checks `jog_queue` (`SELECT global_id, status FROM jog_queue WHERE gh_number = ? LIMIT 2`): `0` rows (history-only), `>1` rows (ambiguous across repos), or `status not in ("pending", "running", "parked")` (e.g. `archived` after `jog clear`, `completed`, `dropped`, `failed`) raises `ContractError` (exit `2`) with zero state, queue, or publication writes. Only then does it resolve `gid = jog_resolve_ledger_gid(root, gh_num) or row_gid` (supporting fresh `jog add` rows and legitimate re-add history).
3. **Finding 3 (Major — exit-code separation & partial-write hold preservation):** **Accepted.** Reserved exit `3` exclusively for deliberate event refusal, documented exit `4` for `JogSupervisorLock` contention, wrapped `jog_save_state` `OSError` as `ContractError` (exit `2`), and caught any post-admission reconciliation `ContractError`/`OSError`/`SystemExit` (including `refuse()` exit `3` from `jog_set_status`) in event mode to emit `admitted event <id>, but reconciliation failed (...) — hold and inspect before proceeding` and exit `2`. Also closed the `cold-start-paused` partial-write hole in `_jog_resume_locked`: if `latest.status == "cold-start-paused"` and the queue row is not yet `parked`, establish the `parked` hold and return `1`; in event mode, an already-parked `cold-start-paused` item also returns `1` without overwriting `failure_reason`, so neither bare repair nor a second event can turn an unrepaired or parked hold into exit `0`.
4. **Finding 4 (Minor — hosted-proof scope & snapshot honesty):** **Accepted.** Explicitly stated that `--live-head-sha` is an independently observed PR-head snapshot (owners recheck live PR truth before downstream actions), that `status == "completed"` intentionally triggers admission regardless of conclusion while success-dependent actions stay gated on `conclusion == "success"`, that the hosted stale leg replays the real `H1` check ID `E1` against live `H2` (keeping unseen-`H1` offline unless a second real `H1` check exists), and that Round 1's Form 2 clone probe remains pending execution in Step 4.

Re-handing to `codex` for Plan QA **Round 3 (final round)**. Note on formatting: please begin your review block with `### Review — Round 3 (Codex)` (required by `relay-drive` block detection) and end with `Basis: ...` and `VERDICT: PASS` (with header `STATUS: Approved`, `NEXT: none`, and `bin/tick done RELAY-gh1751-ol15-plan-qa --agent codex`) or `VERDICT: FAIL`.

### Review — Round 3 (Codex)

#### What this proposes

A woken owner supplies a completed GitHub check run and an independent snapshot of the watched PR head. Jog validates those fields, checks queue eligibility, and records one admission for each canonical head and check-run pair before reconciling. The plan assumes a unique queue row makes the existing historical ledger resolver safe to use for that event.

#### How the existing system works, per this document

Bare CLI resume and supervisor recovery reconcile saved executions and receipts. They share an execution ledger, an atomic state writer, and a coordinator lock. A new queue row may precede its first ledger, and saving a paused execution and parking its queue row are separate operations.

#### What it's not

The owner supplies the independently observed PR head and interprets check conclusion and the resume disposition. The plan adds neither a GitHub watcher nor a second state store.

#### Findings

1. **Major — Bind event admission and reconciliation to the same queue identity.**
   - Observed input: The plan proves that a current row is unique, then allows its ledger to be selected by issue number from history (`.relay-artifacts/GH-1751-OL15-JOG-RESUME.md:44-46`). The queue keys an issue by repository and issue number (`utils/py/releases_app.py:950-964`). For a fresh GID without a ledger, `jog_resolve_ledger_gid` selects the newest historical file with the same `gh_number` (`utils/py/jog_run.py:285-314`). State written by the normal dispatch path records `gh_number` but supplies no repository binding for that selection (`:623-639`). The receipt predicate checks issue number and execution ID (`:2962-2964`), and the resume path can publish using the selected ledger's recorded execution target before projecting onto the current row (`:823-858`).
   - Affected scope: A unique active row for repository B with no ledger can inherit an orphaned ledger for repository A with the same issue number, including accepted IDs, execution evidence, and a publication target. Using the actual PR head as an input does not establish ledger ownership. Use the validated row GID for event mode unless an existing identity can prove a historical ledger belongs to that same repository and issue. Specify the behavior for legacy history whose ownership cannot be proven and retain the bare recovery behavior as a separate contract.
   - Falsifier: Seed a single eligible current row and an orphan ledger from another repository for the same issue number. A valid event must leave the orphan ledger untouched and must not reconcile its receipt or use its accepted-event history. Include a supported same-repository re-add case if event-mode re-add recovery remains in scope.
   - Read-only probe: The command below executes only the seeded resolver's AST against in-memory stubs. Exit 0 printed `eligible row=current-B; historical ledger=orphan-A; selected=orphan-A`. This verifies selection, with publication consequences traced in source.

     ```bash
     PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
     import ast, io, json, os
     from pathlib import Path
     from types import SimpleNamespace as NS
     tree = ast.parse(Path("utils/py/jog_run.py").read_text())
     resolver = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "jog_resolve_ledger_gid")
     files = {"orphan-A": {"gh_number": 901, "gid": "orphan-A", "executions": []}}
     world = dict(json=json, os=NS(path=NS(join=os.path.join, isfile=files.__contains__, isdir=lambda _: True, getmtime=lambda _: 1), listdir=lambda _: list(files)),
                  open=lambda p, *a, **kw: io.StringIO(json.dumps(files[p])),
                  jog_current_gid=lambda *_: "current-B", _jog_state_paths=lambda _root, gid: ("", gid))
     exec(compile(ast.Module(body=[resolver], type_ignores=[]), "utils/py/jog_run.py", "exec"), world)
     chosen = world["jog_resolve_ledger_gid"]("fixture", 901) or "current-B"
     print(f"eligible row=current-B; historical ledger=orphan-A; selected={chosen}")
     assert chosen == "orphan-A"
     PY
     ```

2. **Major — Preserve a drop or archive that races with resume. Form 2 [Unverified — needs clone run].**
   - Observed input: Plan lines 44–46 check eligibility under the supervisor lock, then lines 53–57 write JSON and possibly project the queue. Resume acquires that lock at `utils/py/jog_run.py:787-793`. `jog drop` writes through `perform_write` at `utils/py/releases_app.py:4898-4936`, and `jog clear` does the same at `:5033-5060`. That path acquires the separate releases writer lock and opens its own transaction (`:1662-1681,1699-1701`). After a drop commits, the existing projection setter selects again by issue number and overwrites status and reason without a prior-status check (`:5125-5148`). A plausible ordering is eligible running row → drop commits → event acceptance saves → dispatched/no-receipt reconciliation overwrites the drop with `parked` (`jog_run.py:861-880`). An empty ledger can also admit a wake after the drop and report exit 0. Checking eligibility twice without synchronizing the writes still leaves a gap.
   - Affected scope: Queue commands that can invalidate a wake while an event-mode resume is running. Define how a successful drop/archive and admission are ordered, including the subsequent status projection. Reuse existing locks or conditional writes with an explicit admission point. Keep the operative order clear to the owner.
   - Falsifier: A drop that commits before admission must remain dropped, with its reason intact, and the stale resume must not admit or project. Serializing the drop after admission is also coherent if the blocked writer's disposition is explicit and a retry after the lock releases can drop the row.
   - Clone probe: Run in the disposable full clone for the candidate, using the plan's J2-style fixture before calling resume. Set `GH` to its unique running issue with latest execution `dispatched` and no receipt, and use fresh fixture state with no `resume_events`. The child invokes the real queue verb at the first admission write. Timeout or an unrelated child error leaves verification pending.

     ```bash
     : "${GH:?set to the seeded running issue number}"
     test -d .git && test -f releases.db || exit 2
     PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD/utils/py" python3 - "$GH" <<'PY'
     import json, sqlite3, subprocess, sys
     from pathlib import Path
     import jog_run as jog
     import releases_app as releases

     gh = int(sys.argv[1])
     root = Path.cwd()
     reason = "intentional OL-15 probe drop"

     def row():
         with sqlite3.connect((root / "releases.db").as_uri() + "?mode=ro", uri=True) as db:
             rows = db.execute("SELECT global_id,status,failure_reason FROM jog_queue WHERE gh_number=?", (gh,)).fetchall()
         assert len(rows) == 1, rows
         return rows[0]

     gid, status, _ = row()
     assert status == "running", status
     path = root / ".tick" / "jog" / gid / "state.json"
     baseline = json.loads(path.read_text())
     assert not baseline.get("resume_events")
     latest = baseline["executions"][-1]
     assert latest["status"] == "dispatched"
     result_path = latest.get("result_path")
     assert not result_path or not (path.parent / result_path).exists()
     assert not latest.get("gate_retries")
     original = jog.jog_save_state
     drop = None

     def save(root, gid, state):
         global drop
         if drop is None:
             drop = subprocess.run(
                 [sys.executable, "utils/py/releases_app.py", "--root", str(root),
                  "jog", "drop", str(gh), "--reason", reason],
                 capture_output=True, text=True, timeout=10)
             print("drop", drop.returncode, drop.stdout, drop.stderr)
             if drop.returncode == 0:
                 assert row()[1:] == ("dropped", reason), row()
         return original(root, gid, state)

     jog.jog_save_state = save
     head = "a" * 40
     try:
         releases.main(["--root", str(root), "jog", "resume", str(gh),
                        "--head-sha", head, "--live-head-sha", head,
                        "--event-id", "check_run:1001", "--event-app", "github-actions",
                        "--check-name", "ol15-fixture", "--expected-check-name", "ol15-fixture"])
     except SystemExit as exc:
         print("resume", exc.code)
     print("queue", row())
     assert drop is not None, "injection seam not reached"
     if drop.returncode != 0:
         raise SystemExit("drop did not commit during the probe; inspect the child disposition and verify serialized retry")
     assert row()[1:] == ("dropped", reason), row()
     assert json.loads(path.read_text()) == baseline, "state changed after the drop won admission"
     PY
     ```

3. **Major — Restrict bare hold repair to eligible queue statuses.** The new bare-mode rule parks every row whose status differs from `parked` (`.relay-artifacts/GH-1751-OL15-JOG-RESUME.md:56`). It also matches a deliberate `dropped` or `archived` disposition in a single-process sequence. Start with J2's missing receipt, which saves `cold-start-paused` and parks (`utils/py/jog_run.py:861-880`, `test/gh280-jog-marathon-adapter.sh:1213-1227`), then run `jog clear` (`utils/py/releases_app.py:5046-5059`) or `jog drop` (`:4913-4935`). A later bare resume still finds that ledger (`utils/py/jog_run.py:285-296,798-808`) and the plan's repair would turn the terminal row back into `parked`, replace its reason, and bypass the new event-mode eligibility check on the next wake. The previous fallback only reports that there is nothing to reconcile (`:881-883`). Limit the repair to statuses that can represent the interrupted transition, and preserve missing and terminal rows. Add a manual branch of the existing repair proof that archives and drops a paused item before attempting bare repair.

4. **Minor — Keep runtime error disposition and clone probe inputs explicit.** The post-admission exception list (plan line 55) omits SQLite errors from queue reads and writes at `utils/py/releases_app.py:432-445,1699-1700,5125-5139`. An uncaught SQLite error from the projection path can exit 1 with a traceback while the exit matrix says the hold was established. Map expected storage errors to an explicit hold-and-inspect outcome, and check the durable queue disposition. For the pending Round 1 clone probe, set `E1=check_run:<numeric-id>` under the new grammar and assert the intended validation/refusal reason so a malformed ID cannot stand in for missing head authority.

#### Verified baseline and rating  [Unverified — no citation]

The CLI dispatch and supervisor recovery reconcile without a new Marathon turn. Approved evidence can still enter publication and book a push attempt. The revised plan defines a single check-run ID across notification paths, validates the complete flag set before the lock, and compares full SHAs against an independent snapshot. Refusal skips reconciliation by design. Persisting admission before reconciliation blocks an identical replay if the accepted record stays attached to the right ledger. The planned offline and private-testbed checks distinguish snapshot comparison, duplicate refusal, and observed third-party noise, and bound the hosted wait and cleanup. A real projected receipt can still return 0 with a parked queue row, as the existing J1 fixture demonstrates, so the documented owner check of the disposition matters.

The seeded PRS row records `75/60/50/75` (`releases.sql:1115`). Priority and severity fit the stated scheduling impact and recoverable failure, and appeal remains neutral. Effort 75 is plausible if the queue and ledger bindings stay within existing mechanisms. Incident counts and hosted duration remain producer-reported. Used the nearest indexed development graph (generation `2026-12-03T05:47:48Z`) for discovery and coverage. Graph tracing required unavailable approval, so the seeded source supplied the call paths and the flagged fixture range. Candidate execution and external proof remain pending.

Basis: Seeded plan 34–95, jog_run.py 285–358, 392–443, 623–639, 747–883, 1275–1279, 1376–1411, 1729–1754, 2962–2964, 3153–3205 and 3344–3350, releases_app.py 432–445, 950–964, 1662–1701, 4898–4936, 5033–5060, 5094–5149, 5241–5257 and 7135–7137, Kickstart 860–894, Jog fixture 1093–1094 and 1200–1227, releases.sql 1115 and PRS rubric 146–158.
VERDICT: FAIL
