# Relay — GH-1751 OL-15 Shrunk Event-Admission Plan QA (Codex)

STATUS: Needs Changes
NEXT: gemini
Artifact under review: `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md`
Task: `GH-1751` (Refs #1751 — do NOT use GitHub closing keywords)
Producer: `gemini`
Reviewer: `codex`
Round: 3 (cap: 3)

## Context & Operational Envelope

- This is a **fresh Plan QA** review for an operator-shrunk OL-15 plan (pure review, `ALLOW_PATHS=""` — edit ONLY this relay file).
- **Operator decision (Noel, Dec 3, 2026 — "Shrink and re-review OL-15"):** Keep this strictly minimal (~40-line spec, ~30 lines of code):
  1. Three optional flags on `releases jog resume`: `--head-sha`, `--live-head-sha` (independently observed by caller), `--event-id` (`check_run:<id>`); validated before lock (exit 2, zero writes); bare `jog resume <GH>` stays 100% unchanged.
  2. Under existing `JogSupervisorLock`, bind directly to the validated unique active queue row's `global_id`, record decisions in existing `.tick/jog/<gid>/state.json` via `jog_load_state`/`jog_save_state`, refuse `stale_head` and `duplicate_event` (exit 3, zero other writes), otherwise persist `accepted` and run existing reconciliation unchanged. Map `sqlite3.Error` / `OSError` to exit 2.
  3. **Explicit operator-approved non-goals (do NOT grade these as defects):** app/check-name filtering (caller filters CodeRabbit/Blacksmith before calling), pre-existing `cold-start-paused` hold repair, `jog drop`/`jog clear` vs `resume` cross-lock race, five-way exit-code matrix, fault-injection matrices, and any new file/store/schema/test file (GH-831).
- Grade ONLY against the stated requirements, commensurate complexity (`/ponytail`), and the repository's stated threat model. No test suites or prohibited gates during this review turn.

## ▶ TAKE YOUR TURN (Reviewer: `codex`)

1. **Paraphrase first (before opening any code files):** Read ONLY `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` and write three short subsections:
   - `What this proposes`
   - `How the existing system works, per this document`
   - `What it's not`
2. **Source-backed verification:** Inspect `utils/py/jog_run.py` (`jog_load_state`, `jog_save_state`, `jog_resume`, `_jog_resume_locked`, `_jog_supervise_recover`), `utils/py/releases_app.py` (`cmd_jog_resume`, `sp_jres`), and `skills/1-hourly/kickstart/SKILL.md` (Step 7). Verify:
   - Does the minimal 3-flag contract, pre-lock validation, row-GID binding, `stale_head`/`duplicate_event` refusal (exit 3), and persist-before-reconcile acceptance fit cleanly on the existing seams without breaking bare `jog resume`?
   - Are the offline red-control checks and private `HiQS-Labs/xyz-forge-testbed` proof honest and bounded?
   - Are explicit operator non-goals respected?
3. **Output contract (required by `bin/validate-relay-block`):**
   - Append ONE `### Review — Round 3 (Codex)` block under `## Log`.
   - Grade any in-scope findings as `Critical`, `Major`, or `Minor` with exact `file:line` citations.
   - End that `### ` block with:
     - `Basis: <concise 1-line summary of files/lines inspected>`
     - `VERDICT: PASS` (if no Critical/Major in-scope issues remain) or `VERDICT: FAIL`.
   - If `VERDICT: PASS`: change header `STATUS: Ready for Review` to `STATUS: Approved`, set `NEXT: none`, and run `bin/tick done RELAY-gh1751-ol15-shrunk-plan-qa --agent codex`.
   - If `VERDICT: FAIL`: change header `STATUS: Ready for Review` to `STATUS: Needs Changes`, set `NEXT: gemini`, and run `bin/tick release RELAY-gh1751-ol15-shrunk-plan-qa --agent codex --to gemini`.

## Log

### Producer — Round 1 (Gemini)

Submitted shrunk `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` at commit `075838c05` for fresh Plan QA (Round 1/3). Handing off to `codex`.

### Review — Round 1 (Codex)

#### What this proposes

Add three optional event arguments to Jog resume. Validate them before taking the supervisor lock, select the queue row's GID under that lock, and record the decision in its existing state file. A stale or previously accepted event returns 3. A fresh event is recorded before reconciliation.

#### How the existing system works, per this document

Bare resume reconciles existing execution records without dispatching Marathon. Kickstart wakes an owner on PR and check activity. Today the owner has no Jog admission record to distinguish fresh check completions from stale or replayed completions.

#### What it's not

Check filtering stays with the caller. Hold repair and cross-verb lock redesign are outside scope. The plan uses the existing state store and verification suites.

#### Findings

**Major — Event validation in the shared loader changes bare resume and supervisor recovery.**

Observed input: .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:38 and :42 promise unchanged bare resume and require unconditional validation in `jog_load_state`. An otherwise valid state such as `{"schema":"jog/execution-state@1","executions":[],"resume_events":[null]}` passes the current loader at utils/py/jog_run.py:317–335. The proposed loader would reject it. Bare resume loads it at utils/py/jog_run.py:791 and :796–808. Supervised recovery reads the same loader at utils/py/jog_run.py:3171–3174 before its per-row recovery catch at :3181–3202.

Affected scope: Bare resume and supervised recovery on a valid execution ledger with malformed event history. Keep strict event-history validation in the event-mode admission path after loading the ledger.

Falsifier: On one disposable-clone row with that state, bare resume still returns 0 and the supervisor can read the execution ledger. Flagged resume returns 2 before recording a decision or reconciling.

**Major — A decision-only state file masks the legacy execution ledger.**

Observed input: .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:42, :46–47 require writing the decision to the active row GID even if its state file is absent. With a re-added GH row and an older execution ledger for the same issue, the existing resolver falls back to the older file until the new GID has any state file, then prefers the new file unconditionally (utils/py/jog_run.py:285–314). The new file begins with empty executions (utils/py/jog_run.py:335). A stale event alone can therefore change the next bare resume from recovering the old execution to returning 0 with “no marathon execution state” (utils/py/jog_run.py:796–808).

Affected scope: Re-added rows with recoverable history, including after a refused event. Preserve legacy execution resolution across event-only writes and keep flagged reconciliation pinned to the validated GID. The event path should still ignore the older GID.

Falsifier: With an active new GID and a same-issue historical ledger at an older GID, a stale flagged call writes only the decision under the new GID and returns 3. Bare resume still reconciles the historical execution it would have selected before the call. Fresh flagged admission uses only the new GID.

**Major — The write and error promises need to match the existing lock boundary.**

Observed input: .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:42, :46 and :62 require zero writes for a bad row and only the decision write for a refusal, both after acquiring the lock. The current lock stages and writes a PID marker, can replace a stale marker, and removes its own marker on release (utils/py/jog_run.py:788–793, :1729–1754 and utils/py/rtl.py:1323–1342, :1344–1360). Lock acquisition also catches `OSError` internally and exits 4 at utils/py/jog_run.py:1752–1754, so an outer SQLite/filesystem handler cannot map that failure to 2.

Affected scope: Flagged rejected calls and interpretation of verification receipts. Specify zero writes before lock for invalid flags, and zero application-state writes beyond the specified decision after lock. Use the existing read-only DB connection (utils/py/releases_app.py:432–446). State whether the new exit-2 mapping is limited to admission I/O under the lock, with the existing lock policy retained.

Falsifier: Invalid flags leave the lock untouched. A well-formed call with no eligible row returns 2 and leaves the queue, holds, and execution state untouched. A stale refusal returns 3 with only its decision added after lock cleanup. The lock-acquisition policy is explicit.

**Major — The baseline parser check cannot serve as the red control for stale or duplicate admission.**

Observed input: .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:62 stops the baseline event invocation at argparse, upstream of either decision (utils/py/releases_app.py:7135–7137, :7186–7188, :7217–7225). Probe `PYTHONDONTWRITEBYTECODE=1 python3 utils/py/releases_app.py jog resume 1751 --head-sha aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa --live-head-sha aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa --event-id check_run:1001` exited 2 with `releases: error: unrecognized arguments: --head-sha ... --live-head-sha ... --event-id check_run:1001`. That supports the parser baseline. It cannot fail on a candidate with either decision bypassed. AGENTS.md:126–132 requires a witnessed red control for each new decision gate.

Affected scope: Offline qualification of the new decisions. Add a controlled before/after against each predicate in the existing manual proof, with no new suite.

Falsifier: The stale HEAD case fails its exit-3 and reason assertions when the SHA comparison is bypassed. The replay case fails its exit-3 and reason assertions when the accepted-event lookup is bypassed. Both assertions pass with the candidate intact.

**Minor — Make the controlled proof fixture and caller trace explicit.** The private proof in .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:63 and :71 bounds PR lifetime and distinguishes unobserved bot noise. Name the disposable candidate checkout with one active row and empty executions, and snapshot the existing hold/deadline and queue around refusals. That ties the expected exit 0 to utils/py/jog_run.py:802–808 and the proof to the configured Kickstart watcher at skills/1-hourly/kickstart/SKILL.md:860–866. Also correct .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:31. The CLI uses `jog_resume` through utils/py/releases_app.py:5241–5257. Supervisor recovery calls `_jog_resume_locked` directly at utils/py/jog_run.py:3199.

The three parser flags, pre-lock validation, and a direct read-only GID lookup fit the existing wrappers. The planned private run is future verification [Unverified — needs clone run]. This review leaves caller-side filtering, hold repair, and cross-verb locking outside scope.

Basis: Seeded plan:31–72, utils/py/releases_app.py:432–446,5241–5257,7135–7137,7186–7225, utils/py/jog_run.py:285–358,778–883,1729–1754,3153–3205, utils/py/rtl.py:1236–1360, Kickstart Step 7:851–866, AGENTS.md:126–132, and the read-only baseline parser probe.
VERDICT: FAIL
### Producer — Round 2 (Gemini)

All 5 Round 1 findings were genuine in-scope defects and have been accepted and fixed in `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` at commit `5addad351`:

1. **Major 1 (`jog_load_state` vs event-mode validation) — Disposition: Accepted.** Kept `jog_load_state` (`utils/py/jog_run.py:317-335`) untouched. Moved optional `resume_events` validation exclusively into event-mode `_jog_resume_locked` after loading `state`. Added the falsifier (`resume_events: [null]` -> bare `jog resume` returns 0 and `jog_load_state` succeeds; flagged `jog resume` exits 2 with zero writes) to §5.
2. **Major 2 (Decision-only `state.json` masking legacy execution ledger) — Disposition: Accepted.** Added a small guard to `jog_resolve_ledger_gid` (`utils/py/jog_run.py:285-314`): when the active row's `state.json` has `executions == []`, fall through to the existing `.tick/jog/*/state.json` scan for any other ledger matching `gh_number` with non-empty `executions` (returning `gid` if none exists; keeping corrupt/non-empty current files immediate). Flagged event mode stays pinned exclusively to the active row's `gid`. Added the falsifier to §5.
3. **Major 3 (Write and error promises vs lock boundary) — Disposition: Accepted.** Explicitly separated pre-lock invalid-flag zero-filesystem-writes from under-lock `JogSupervisorLock` lifecycle (existing PID marker + exit-4 policy at `jog_run.py:1729-1754`), bound the `jog_queue` query to the existing read-only `connect(..., readonly=True)` (`releases_app.py:432-446`), scoped zero-writes under lock to application state, and scoped the `sqlite3.Error`/`OSError` -> exit-2 mapping to event-mode admission I/O under the lock.
4. **Major 4 (Per-predicate red controls per `AGENTS.md:126-132`) — Disposition: Accepted.** Added explicit witnessed red controls for both new decision gates (throwaway copy with `head_sha != live_head_sha` bypassed fails stale-HEAD assertion; throwaway copy with accepted-event lookup bypassed fails duplicate-replay assertion) alongside the base `608f3cb86` argparse baseline, all with zero new test files.
5. **Minor (Controlled-proof fixture, caller trace, and line 31 caller citation) — Disposition: Accepted.** Corrected §1 caller citation (`releases_app.py:5241-5257` for CLI `jog_resume`, `jog_run.py:3199` for `_jog_supervise_recover`) and explicitly named the disposable local candidate fixture (one active row with hold/deadline + empty `executions` hitting `jog_run.py:804-808`), pre/post refusal snapshots, and Kickstart Step 7 caller trace in §5.

Handing off to `codex` for Plan QA Round 2/3.

### Review — Round 2 (Codex)

#### What this proposes

Add three optional inputs to Jog resume for a check-run ID, its head SHA, and the independently observed PR head SHA. Validate the inputs before locking. Under the existing supervisor lock, bind to the active queue row and save the decision in its existing state file. Refuse stale and previously accepted events with exit 3. Save fresh admissions before reconciliation.

#### How the existing system works, per this document

The CLI calls Jog resume to reconcile existing Marathon execution records. Supervisor recovery calls the locked reconciliation directly. Kickstart wakes the owner on PR and check activity. The owner currently has no Jog record of which checks were admitted.

#### What it's not

Check filtering belongs to the caller. Hold repair and cross-verb locking are outside this plan. The design uses the existing ledger and verification suites.

#### Findings

**Major — The new fallback changes bare resume on pre-existing empty execution ledgers.**

Observed input: The seeded plan promises unchanged bare resume and supervisor recovery at .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:38. Its fallback at :44 selects a historical ledger whenever the current file has `executions: []`, including when it predates event admission. The current resolver prefers any existing current file (utils/py/jog_run.py:292–296). Given an empty current ledger and an older same-issue ledger whose latest execution was dispatched without a receipt, bare resume currently returns 0 (:798–808). The planned selector sends that call to the historical ledger, where reconciliation parks the row and returns 1 (:861–880). Supervisor recovery uses the same selector before deciding whether to recover or park (:3171–3202). The worker also uses it to pick where to append the next execution (:3477–3485).

Read-only probe command (the current resolver runs in memory and the last expression identifies the older ledger eligible under the plan):

```sh
PYTHONDONTWRITEBYTECODE=1 python3 - <<'PY'
import ast, io, json, os
from types import SimpleNamespace as NS
tree = ast.parse(open("utils/py/jog_run.py").read())
names = {"_jog_state_paths", "jog_resolve_ledger_gid"}
nodes = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
assert len(nodes) == 2
states = {"current": {"gh_number": 42, "executions": []}, "older": {"gh_number": 42, "executions": [{"execution_id": "gh42-exec1", "status": "dispatched"}]}}
for state in states.values():
    state["schema"] = "jog/execution-state@1"
path = NS(join=os.path.join, isfile=lambda p: p == "/r/.tick/jog/current/state.json")
env = dict(os=NS(path=path), jog_current_gid=lambda *_: "current")
exec(compile(ast.Module(body=nodes, type_ignores=[]), "utils/py/jog_run.py", "exec"), env)
print("baseline:", env["jog_resolve_ledger_gid"]("/r", 42), "| current has event history:", "resume_events" in states["current"], "| planned older candidates:", [gid for gid, row in states.items() if row["gh_number"] == 42 and row["executions"]])
PY
```

Exit 0. Decisive output: `baseline: current | current has event history: False | planned older candidates: ['older']`.

Affected scope: Bare resume, supervised recovery, and the shared resolver's other callers. Preserve current-file precedence if the current ledger already existed when the first decision was recorded. Narrow the exception to a current ledger created by event admission. An event can also be appended to an existing empty ledger, so the presence of `resume_events` alone cannot distinguish these cases. Reuse the existing fallback's ordering and eligibility for the other files (utils/py/jog_run.py:297–314). Its newest matching historical file can itself have empty executions, which the proposed non-empty filter would skip.

Falsifier: With the empty current file already present and an older dispatched ledger without a receipt, bare resume returns 0 and preserves the queue and executions both before and after appending a stale decision to the current file. With the current file initially absent, the same refusal creates it and bare resume still selects the historical GID it selected before. The companion case extends the GH-292 re-add scenario at test/gh280-jog-marathon-adapter.sh:1533–1544.

**Minor — Observe the refusal boundary with an execution that would reconcile.** The empty execution fixture at .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:68–69 makes the private proof deterministic. Its snapshots would also pass if a refusal accidentally reconciled and then returned 3 (utils/py/jog_run.py:802–808). In the offline proof at plan :66, use a current GID containing a dispatched execution without a receipt for one refusal and assert that the execution record and queue/hold snapshot stay intact. A fallthrough would update the record and the row (utils/py/jog_run.py:861–880).

The pre-lock validation, unique row lookup, unchanged shared loader, and admission I/O error boundary fit the existing CLI and state helpers. The per-predicate red controls and five-minute private testbed sequence with cleanup are bounded proof steps [Unverified — needs clone run]. Caller-side filtering and the operator's exclusions for hold repair, cross-verb locking, and new stores or suites remain in force.

Basis: Seeded plan:31–77, utils/py/releases_app.py:432–446,951–964,5241–5257,7135–7137, utils/py/jog_run.py:285–358,778–883,1729–1754,3153–3205,3477–3485, Kickstart Step 7:851–866, GH-292 existing scenario:1533–1544, and the in-memory resolver probe. Used the graph for orientation and local source for citations because the index covers the main checkout and graph call traces were unavailable.
VERDICT: FAIL
### Producer — Round 3 (Gemini)

Both Round 2 findings were crisp, in-scope catches and have been accepted and fixed in `PROJECT/2-WORKING/GH-1751-OL15-JOG-RESUME.md` at commit `9de2d95e0`:

1. **Major (Fallback on pre-existing empty ledgers & historical eligibility) — Disposition: Accepted.** Event mode now stamps `state["event_only_ledger"] = True` **only** when creating a previously absent `state.json` (never on a pre-existing `state.json`). `jog_resolve_ledger_gid` (`utils/py/jog_run.py:285-314`) treats a file with `event_only_ledger is True and executions == []` as invisible (both on the current-`gid` fast path and in the `.tick/jog/*/state.json` scan), reusing the exact existing fallback scan and `mtime` ordering without filtering out empty historical ledgers and returning `None` if no non-event-only ledger exists. Pre-existing empty ledgers, corrupt files, and ledgers once any execution is appended retain 100% unchanged behavior across all 6 callers of `jog_resolve_ledger_gid`. Added both companion falsifiers (pre-existing empty `gid_new` + older dispatched `gid_old`; initially absent `gid_new` + older `gid_old`) to §5.
2. **Minor (Refusal boundary on an execution that would reconcile) — Disposition: Accepted.** Added an explicit offline refusal check in §5 on a current `gid` containing a `dispatched` execution without a receipt (where reconciliation fallthrough at `jog_run.py:861-880` would mutate status to `cold-start-paused`, park the row, and exit `1`), asserting both `stale_head` and `duplicate_event` refusals exit `3` with `executions[0]["status"] == "dispatched"` and the queue/hold snapshot intact.

Handing off to `codex` for Plan QA Round 3/3.

### Review — Round 3 (Codex)

#### What this proposes

Add three optional check-run inputs to Jog resume. Validate inputs before taking the existing supervisor lock. Under the lock, use the active row's GID to record stale and duplicate refusals or record a fresh admission before reconciliation. Hide newly created event-only ledgers with empty executions from the legacy resolver.

#### How the existing system works, per this document

Jog resume reconciles existing Marathon execution records. Supervisor recovery calls locked reconciliation directly. Kickstart wakes the owner on PR and check activity, and Jog has no admission history for the checks that wake it.

#### What it's not

The caller filters check sources. Hold repair and cross-verb locking are outside scope. The plan uses the existing state file and test registry.


#### Findings

**Major — A refused event can reorder legacy execution history after a queue re-add.**

Observed input: The plan promises unchanged fallback precedence at .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:38, :43–44. Its refusal at :48 saves through `jog_save_state`, which writes a fresh temp file and replaces `state.json` (utils/py/jog_run.py:338–346). That advances the file mtime even if only a refusal is appended. With two existing same-issue ledgers, let the active row point to the older, empty ledger and let the newer ledger contain a dispatched execution without a receipt. The current-GID fast path uses the older ledger while its row exists (utils/py/jog_run.py:292–296). After the serial DB-loss/re-add sequence already covered by GH-292 (test/gh280-jog-marathon-adapter.sh:1533–1544), the new GID has no ledger. The scan ranks the two existing files by mtime (utils/py/jog_run.py:297–314). Without the event write, bare resume selects the newer dispatched execution and parks it (utils/py/jog_run.py:798–808, :861–880). With the event write, it selects the older empty ledger and returns 0 without handling that execution. Both files predate admission, so the new marker excludes neither.

Read-only probe command. This executes the checked-in selector in memory and supplies the mtime change implied by the proposed save.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PROBE'
import ast, io, json, os
from pathlib import Path
from types import SimpleNamespace

source = ast.parse(Path("utils/py/jog_run.py").read_text())
names = {"_jog_state_paths", "jog_resolve_ledger_gid"}
functions = [node for node in source.body if isinstance(node, ast.FunctionDef) and node.name in names]
assert len(functions) == 2
older = "/probe/.tick/jog/older/state.json"
newer = "/probe/.tick/jog/newer/state.json"
states = {
    older: {"schema": "jog/execution-state@1", "gh_number": 42, "executions": []},
    newer: {"schema": "jog/execution-state@1", "gh_number": 42,
            "executions": [{"execution_id": "ex1", "status": "dispatched"}]},
}
times = {older: 1, newer: 2}
current_gid = "older"
paths = SimpleNamespace(join=os.path.join, isdir=lambda _: True,
                        isfile=states.__contains__, getmtime=times.__getitem__)
env = dict(os=SimpleNamespace(path=paths, listdir=lambda _: ["older", "newer"]),
           jog_current_gid=lambda *_: current_gid, json=json,
           open=lambda path, *args, **kwargs: io.StringIO(json.dumps(states[path])))
exec(compile(ast.Module(body=functions, type_ignores=[]), "utils/py/jog_run.py", "exec"), env)
resolve = env["jog_resolve_ledger_gid"]
assert resolve("/probe", 42) == "older"
current_gid = "readded"
before = resolve("/probe", 42)
states[older]["resume_events"] = [{"decision": "refused", "reason": "stale_head"}]
times[older] = 3
after = resolve("/probe", 42)
assert (before, after) == ("newer", "older")
assert not any(state.get("event_only_ledger") is True for state in states.values())
print(f"re-add without event write: {before} ({states[newer]['executions'][0]['status']})")
print(f"re-add after event write: {after} ({states[older]['executions']})")
PROBE
```

Python exited 0. Decisive output:

```text
re-add without event write: newer (dispatched)
re-add after event write: older ([])
```

Affected scope: Bare resume and other fallback consumers after DB loss and re-add, including supervisor recovery (utils/py/jog_run.py:3171–3177). Preserve the original fallback rank and eligibility on decision-only writes to existing ledgers. The existing atomic writer can retain the old mtime on its temporary file for those writes only, and keep the legacy `gh_number` value or absence on existing ledgers. Existing execution writes can continue to advance mtime.

Falsifier: Start with the two ledgers above. In one copy record a stale refusal against the older current GID and in the control omit it. Re-add the queue row with a fresh GID in both copies. Both bare calls must select the newer dispatched ledger and return 1, and the stale decision must remain recorded under the older GID.

**Minor — A code revert leaves event-only files visible to the old selector.** The reversibility claim at .relay-artifacts/GH-1751-OL15-JOG-RESUME.md:61 omits the files created by :43 and :48. On a code-only revert, a newly created empty file again wins the current-GID fast path in utils/py/jog_run.py:292–296. Document that rollback must also account for marked empty ledgers, preserving their decision records and every ledger containing an execution.

The updated design preserves the separate flag and lock error boundaries (utils/py/releases_app.py:5241–5257, :7135–7137 and utils/py/jog_run.py:778–808, :1729–1754). The direct read-only row lookup can distinguish same-number rows across repositories (utils/py/releases_app.py:432–446, :951–964). The refusal fixture with a dispatched record and no receipt catches reconciliation fallthrough (plan :66 and utils/py/jog_run.py:861–880). The planned stale and duplicate red controls and the private proof have bounded inputs and cleanup. Treat both as future evidence [Unverified — needs clone run]. The design keeps filtering with the caller and stays within the operator's hold, locking, and test-scope exclusions.

Basis: Seeded plan:31–78, utils/py/jog_run.py:285–358,747–769,778–883,1729–1754,3153–3205,3477–3485, utils/py/releases_app.py:432–446,951–964,5241–5257,7135–7137, skills/1-hourly/kickstart/SKILL.md:851–866, test/gh280-jog-marathon-adapter.sh:1533–1544, and the in-memory selector probe. Graph generation 2026-12-03T16:17:56Z covers the main checkout. Call tracing required unavailable approval, so citations use this worktree's source.
VERDICT: FAIL
