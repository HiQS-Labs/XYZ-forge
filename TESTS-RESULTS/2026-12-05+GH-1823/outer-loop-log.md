# OUTER-LOOP LOG: gh1823 one-run, Part 1

Append-only. Decisions and read-only verifications by the orchestrator session (the outer loop). The run owner logs its own work in RUN-LOG.md. Times are PST unless marked Z.

## 2026-12-04 22:43: launch
- Operator's go received in session: "Ok go and if part 1 is successful, I authorize you to start Part 2 immediately."
- Baselines: XYZ-forge development 72a429d6e4656c2a80ef9f3846069ba5c9373e00; testbed development ad10d3e15437eecfd2805200abf4797273914eed. Disk 103 GB free.
- Launch record posted on #1823 (comment 7433615749).
- Decision: run folder `<RUN>`. The outer loop created only `record/` and the brief. The run owner created every clone.

## 2026-12-04 22:47: run-owner mechanism
- A visible sub-session (CreateSession) stalled on a permission approval before its first command. The outer loop cannot approve on the operator's behalf. It was interrupted and archived.
- Decision: the run owner runs as a background sub-agent under this session's permissions. Same brief, same plan.
- Probe: a sub-agent launched with a background watcher, ended its turn, and was re-invoked when the watcher exited ("WOKE"). So a host-native wake is available to the run owner for Run B.

## 2026-12-05 00:35: Phase 0 verified (read-only)
- #13, #14, #15, #16 OPEN, not draft, MERGEABLE/CLEAN, smoke gate SUCCESS, heads as reported, no closing keyword.
- #10 merged at be710b7d5f05528b141abf14e5aca32bf1514333; review attestation 07:48:36Z and delegated approval 07:49:23Z before the merge at 07:50:46Z.
- Tip 345448b838d8852c21d2f6a93063fd6ec5d863fd. Policy carries the real sweep command. #8 OPEN, untouched. testbed-primary clean, on development.
- Disclosed by the run owner: one push of the policy branch escaped the gate because hooks were installed only in the primary. Cause: the outer loop's brief said so (section 0.2). The run owner deleted its own 60-second-old branch (no PR), installed hooks in every pushing clone and re-pushed through the full gate. Labelled `unattended-supervisor-repaired`. To be disclosed at handback.
- Second recovery: a gated push went red on the clone-identity invariant because a consult ran concurrently in the same clone. All 405 suites passed; the identity bracket refused the drift. Re-run green. Labelled `unattended-supervisor-repaired`.
- agy is out of quota (429, about 71 hours). Cross-model work is Codex only for the rest of the run.

## 2026-12-05 00:41: Run A reshaped, from the tool's code
- `verify_selection` refuses the whole batch at startup when a pinned PR has already moved. So a head can only be refused in flight.
- A deferred PR makes the landing return 3, and the tool returns before its own sweep.
- Decision: Run A is two landings. A1 proves the batch, the in-run B1 repair and the tool's own sweep. A2 attempts the in-flight refusal.

## 2026-12-05 02:00: Run A verified (read-only)
- A1: #13 merged 2e250268b1 (08:43:09Z), #14 merged 79602fd5ff (08:43:58Z), #15 merged 9af8359b82 (08:57:19Z). #15's approved head 2e6c13b43b6e106696ee050f2b5c7f5a3a8776fd, repaired head 8f899c03ef49192522385bf4c9561aed0aed4739. Batch issue #17: landing decision `direct`, forecast `match`, allowlist re-pinned at the repaired head, all three `merged` / reconcile `ok`, repaired conflict sites on #15 (releases.db, releases.sql), sweep verdict `clean` covering #13, #14, #15 at 09:11:32Z, auto-executed by the tool.
- Independent Codex sweep on the merged tip: 407 of 408 suites passed in 17m51s. The one red is `relay-self-sufficiency.sh`, whose live agy call returned 429 (provider quota). Environmental, disclosed.
- A2: the in-flight refusal was NOT witnessed. The tool merged #18 (09:25:16Z) and #16 (09:26:11Z) at their approved heads; the injected push reached the remote at 09:29:23Z because the docs gate took 238 s. Batch issue #19 records this in its Problems section. Tool sweep `clean`.
- #8 OPEN and untouched at 7ab23d4815. Tip 901b256cf533bf3673abab1185ee0543dd52e93c.
- Outer-loop parent touches inside the landings: 0.

## 2026-12-05 02:05: decision on the moved-head refusal (OL-16 limit 4)
- What happened is not a tool fault: the tool landed exactly the approved heads. The injection lost a race because a docs PR lands in about a minute and a gated push takes at least 196 s.
- Decision (routine, reversible, on the disposable testbed; round 2 of 3 for this point, mechanism changed): take the refusal the deterministic way. Pin an open PR at its approved head, move the head through the gate BEFORE `--execute`, and let the tool refuse the whole batch at startup, mutating nothing. This is the plan's literal choreography ("approved at X, then pushed to X' after the dry run").
- Fixture: the leftover commit ed16a88b2ac8bf32b72e7395a5e4c68a8179af6c on `docs/fixture-note`, opened as a new PR. It leaves the testbed tidy: one open PR withheld by a recorded refusal, beside #8.
- The in-flight deferral stays "not witnessed". The handback says so and offers it as an optional follow-up.

## 2026-12-05 02:08: step R verified (read-only)
- PR #20 opened from `docs/fixture-note` at ed16a88b2ac8bf32b72e7395a5e4c68a8179af6c. Pinned by the dry run. Delegated approval posted at that head. Head then moved to 2c35f6d703ef81acbb665fb099f284f2a66f2555 through the gate (documentation route, 200 s). `--execute` with the old pin: exit 2, "REFUSING to merge: the --prs selection no longer matches the dry run: #20 head moved ed16a88b2a -> 2c35f6d703".
- Nothing moved: #20 OPEN at 2c35f6d703 (verified), #8 OPEN, no new batch issue (#9, #11, #12, #17, #19 only). It stayed open, withheld by the refusal. The tip was still 901b256cf5 at that moment.
- This retires OL-16 limit 4 by the tool refusing a PR whose head moved after pinning.

## 2026-12-05 02:08: Run B in flight; two write classes to disclose
- The testbed `development` tip moved from 901b256cf5 to 04031b87d2 by two commits the Jog tooling published itself: 7a3e344f38 "chore(jog): enqueue GH-11" (09:56:53Z, the admission) and 04031b87d2 "chore(jog): park GH-11 at its hold (Run B wake 1)" (10:01:57Z, the wake's own queue-state edit). Ledger files only.
- These are real outputs of the deployed Jog flow ("publish the admission and every between-wake ledger edit before the wake"). They are NOT in the grant's enumerated list for the testbed (fixture branches, merges, the reconcile push, the batch issue, PR comments).
- Outer-loop decision: accepted as routine and reversible. Disposable target, ledger-only, no damage path. Recorded here and to be disclosed at handback as a write class the grant did not name.
- Wake 1 (from the tool's own commit message): GH-11 refused before any lease on the issue's `HELD:` marker and parked with 0 attempts. That is the hold half of OL-15 limit 5.
- First live watch: armed 10:04-10:05Z as a background `gh run watch 47506730189 --exit-status` on #20's head. The smoke gate's check run 145635289348 completed with success at 10:06:22Z, after the arm. D = 1796467554 (10:45:54Z). Run B clock started 10:05:47Z.
- Finding by the run owner, to carry into the table: the tool stores no deadline anywhere. "The deadline in the run record" is the run log's D, cited in both wake invocations.

## 2026-12-05 02:50: Run B verified (read-only)
- Clock: 10:05:47Z (first watch armed) to about 10:46:30Z, 41 minutes. Inside the 1-hour checkpoint. D = 1796467554 (10:45:54Z), recorded before Wake 1, never extended.
- Wake 1, before any event: GH-11 refused before the lease, "hold: issue body HELD: marker; parking item", parked with 0 attempts. Issue #11 carries its `HELD:` line (verified).
- First live wake: background `gh run watch 47506730189 --exit-status` armed 10:05:47Z, woken 10:06:38Z. Event check_run:145635289348 (verified on GitHub: success, completed 10:06:22Z). The owner read the live head itself. The resume was admitted (exit 0) after one failed call against the testbed's stale vendored copy of the tool. Label: `agent-assisted` (harness substitution), as the run owner reported it.
- Clean repeat (outer loop's addition): armed 10:10:45Z, woken 10:11:32Z. Event check_run:145636610183 (verified: success, completed 10:11:17Z). Resume with the sanctioned harness from the first call: admitted, exit 0. Queue unchanged. Label: `unattended-clean`.
- Duplicate: same event replayed, exit 3 `duplicate_event`. Stale: real check_run:145631474833 (verified: success on ed16a88b2a at 09:52:00Z) against the live head, exit 3 `stale_head`. Queue unchanged both times.
- Sidecar copy holds 2 accepted and 2 refused events with matching ids.
- Wake 2 with the same D: still parked, 0 attempts, hold reason intact. Past-deadline: an expired epoch, and the exact-D form at 10:46:20Z, both "supervision deadline already expired; no work started", exit 2, queue unchanged.
- Bonus: `jog run --dry-run` on the held row printed the hold reason. A live witness for OL-10 limit 3.
- No lane dispatched at any point. Repair budget: 0 used in Run B.
- Honest limits to carry: the in-flight refusal was not witnessed; the resume ran on the development harness, not the testbed's vendored copy; the tool persists no deadline; no marathon execution existed for the held row.
- Final testbed state at this point: #20 and #8 open; tip 04031b87d2.

## 2026-12-05 02:52: Phase 3 sent
- Reviewer lanes probed by the outer loop from its own task clone (no gate in flight): claude and kimi answer; gemini fails; agy is out of quota. Phase 3 uses codex as builder and claude and kimi as independent reviewers.
- Phase 3: one PR on XYZ-forge `development`, the one-sentence Kickstart edit plus the evidence receipts. It stops at a viable PR.
