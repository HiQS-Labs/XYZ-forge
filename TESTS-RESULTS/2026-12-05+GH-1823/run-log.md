# RUN-LOG — gh1823 one-run, Part 1, Phase 0

Append-only. One timestamped entry per step: command, exit code, where output is saved.

## Run identity

- Run owner: sub-session of the outer loop (orchestrator session), opened 2026-12-04.
- Model: GLM (account:zai-individual-coding-plan / GLM-5.3-Flash), via ZCode CLI.
- Model family for cross-model-review purposes: GLM/Z.ai. Independent reviews must come from a
  different family (Codex/OpenAI or agy/Anthropic).
- Brief: record/RUN-OWNER-BRIEF.md. Plan docs captured under record/plan-docs/.
- Grant: one-run plan §3 (HiQS-Labs/XYZ-forge#1823 comment 7433323045), launch record comment
  7433615749. Baselines from the launch record: XYZ-forge development 72a429d6e4656c2a80ef9f3846069ba5c9373e00,
  testbed development ad10d3e15437eecfd2805200abf4797273914eed; testbed PR #8 open and withheld.

## Entries

### 2026-12-04 22:50Z — 0.1 layout and clones

- Read RUN-OWNER-BRIEF.md in full; fetched plan comments 7433323045, 7433042894, 7433615749 and
  testbed issue #9 + PR #5 into record/plan-docs/. Exit 0 (gh api).
- Disk free: 104 GiB on the data volume (plan v2 §8 wants >= 20 GB). Exit 0.
- `git clone https://github.com/HiQS-Labs/XYZ-forge.git "$RUN/tooling"` — exit 0.
  tooling HEAD = 72a429d6e4656c2a80ef9f3846069ba5c9373e00; origin/development = same SHA.
  Matches launch-record baseline exactly.
- `git clone https://github.com/HiQS-Labs/xyz-forge-testbed.git "$RUN/testbed-primary"` — exit 0.
  testbed-primary HEAD = ad10d3e15437eecfd2805200abf4797273914eed; origin/development = same SHA.
  Matches launch-record baseline exactly. Branch: development.
- Decision (routine, reversible): tooling clone checked out on development by default, as the brief
  requires; no branch created in it. Neither clone will be pushed from (tooling) / (testbed-primary
  is the landing tool's --primary only).
- Never touched: <HOME>/Documents/GH Repos/XYZ-forge (operator primary) and all other
  pre-existing folders in GH Repos.

### 2026-12-04 22:53Z — 0.2 hooks in testbed-primary

- `bash githooks/install.sh` in testbed-primary — exit 0, output record/hooks-install.log.
  pre-push gate stub installed.
- `bash githooks/install.sh --check` — exit 0, output record/hooks-check.log: INSTALLED, executable.

### 2026-12-05 07:03Z — 0.3a policy branch (work/policy-pr)

- Fresh full clone of the testbed into work/policy-pr; branch chore/declared-sweep-fast from
  development (ad10d3e15437eecfd2805200abf4797273914eed). Exit 0.
- Edited .merge-cleanup.json: qualification.sweep_command ->
  "python3 utils/py/releases_app.py check && ./ci-local.sh --fast".
  preserve_commit_history (true), full_suite ("per_batch") and wait_for_checks unchanged;
  the OL-16 landing-test doc assertions dropped with the replaced command (they lived only
  inside the old sweep_command string). JSON validated. One-line diff.
- Commit afa41fba23199dd65f502be15cba15a727fc9d69, message "chore(testbed): declare the batch
  sweep as releases check + ci-local fast" with body "Refs #5." only (no closing keyword).
  Author/committer: the operator's global git identity (<author> <<author>>).
- Decision (routine): branch named chore/declared-sweep-fast — no gh<number> pattern anywhere.

### 2026-12-05 06:56Z–07:01Z — 0.3b sweep proof (throwaway clone)

- Fresh full clone of the testbed at development (ad10d3e15437eecfd2805200abf4797273914eed)
  into work/throwaway-sweep; policy .merge-cleanup.json copied in uncommitted.
- Ran the exact sweep command, timed: `python3 utils/py/releases_app.py check && ./ci-local.sh --fast`.
  Exit 0. /usr/bin/time -p: real 283.31s. Limit 900s — 31% of ceiling, ~3.2x headroom: well under.
  releases_app check leg: "check: clean (0 failures, 11 warning(s))" (warnings are diagnostics).
  Evidence: record/sweep-proof.log (full output, start/end UTC timestamps).

### 2026-12-05 07:02Z — 0.3c red control (once)

- In the same throwaway clone: appended a deliberate syntax error to utils/py/releases_app.py
  (the sweep command's own first leg). python3 can no longer import the module.
- Re-ran the sweep command: SyntaxError raised, sweep exit=1 (non-zero).
  Evidence: record/red-control.log (includes git diff --stat showing the mutation).
- Clone retired: moved to ~/.Trash/throwaway-sweep-gh1823-230141 (Trash only, never rm -rf).

### 2026-12-05 07:04Z — consult mechanism decision (logged)

- The brief says `CONSULT_ROOT="$RUN/record"`, but consult.py requires CONSULT_ROOT to be a git
  repo and exits 3 otherwise (consult.py:697-700); record/ is not a git repo, and the brief also
  fixes record/ as a non-checkout record area. Decision (routine, reversible): run
  relay-automation/consult.sh from the tooling clone as briefed, with
  CONSULT_ROOT="$RUN/work/policy-pr" (a git repo containing the candidate) and CONSULT_PIN_SHA
  pinned at afa41fba23199dd65f502be15cba15a727fc9d69, so the advisors read exactly the committed
  candidate ("what they read is exactly what gets attested", consult.py GH-1637), with
  --out "$RUN/record/consult" so transcripts land under record/, outside every checkout —
  the brief's underlying intent. Deviation from the literal env value logged here.

### 2026-12-05 07:06Z — RECOVERY 1: policy push escaped the gate (label: unattended-supervisor-repaired)

- What happened: the first push of chore/declared-sweep-fast (sha afa41fba2) from work/policy-pr
  exited 0 in ~2s with NO gate output. Root cause: hooks are installed per clone; I had installed
  them only in testbed-primary (brief 0.2), not in the fresh work clone, so no pre-push stub ran.
  The push was ungated — a defect in my process, not in the gate.
- Recovery: (1) installed+verified hooks in work/policy-pr; (2) deleted my own 60-second-old remote
  branch (git push origin --delete; delete-only pushes are exempt from the gate by the hook's own
  design, and the branch had no PR, no dependents); (3) hardened record/push-with-attempt.sh to
  install and verify hooks before every push and refuse otherwise; (4) re-push booked below.
- The ungated push consumed booked attempt 1 of 3 for lane phase0-policy-sweep (finished completed;
  the reservation mechanism counted it, the gate did not run). Re-push books attempt 2 of 3. Cap
  respected. Mechanism: the repo's own installer + normal gated push — limits set beforehand.

### 2026-12-05 07:06Z — 0.3d gated re-push of the policy branch (in flight)

- Re-pushed chore/declared-sweep-fast through record/push-with-attempt.sh (hooks installed +
  verified first; attempt-start booked LANE_MAX_ATTEMPTS=3, task phase0-policy-sweep, accounting
  root record/.tick). Attempt 2 of 3 for the lane. The pre-push hook took the full validate.sh
  gate (parallel). Log: record/policy-push.log. Push/finish lines to follow on completion.

### 2026-12-05 07:20Z — consult completed; findings adjudicated (0.3e partial)

- consult (codex,agy) on the pinned policy commit: codex answered; agy failed
  RESOURCE_EXHAUSTED 429 (individual quota, resets ~71h — not retryable in-run). Brief requires
  "Codex or agy" and codex is a different family from the run owner's GLM/Z.ai: satisfied.
  Receipt: record/consult/policy-sweep-1823-230350/policy-sweep-1823.codex.md (carries the tool's
  SINGLE-MODEL banner). Transcript: policy-sweep-1823.codex.md.transcript.
- Dispositions written to record/consult/policy-sweep-1823-230350/DISPOSITION.md:
  [Blocker] npm-ci offline-runner risk — verified factual, declined as a change (sweep_command
  text is fixed by the run brief; actual runner is this machine, proven 283s green); residual
  risk recorded and parked for the operator. [Should] environment control — verified not
  applicable (PDDA_LLM_BIN unset; PDDA used cache fallback in the proof run). [Pass] x2 noted.
- Deviation note: CONSULT_ROOT was the policy work clone (a git repo) pinned at the candidate,
  not record/ (not a git repo; consult exits 3) — the brief's intent (transcripts under record/,
  advisors read the exact committed candidate) preserved; --out "$RUN/record/consult".

### 2026-12-05 07:25Z — P2/P3 ledger research (ledger-lab clone)

- `roadmap add` keys duplicate refusal on issue_url AND gh_number; validate_issue_identity
  requires the issue URL's number to equal --issue-num (releases_app.py:3653-3669).
- Testbed ledger has 595 vendored rows, gh_numbers up to 1768; free numbers include 6, 7, 9,
  11, 12, 13, 16, 19, 20, 21. The testbed's next issue number is #10 (only issue #9 exists) and
  GH-10 is TAKEN -> a row for a #10 tracking issue would be refused.
- Decision (routine): open the policy PR first (it takes #10), then create exactly two tracking
  issues — P2's (#11, GH-11 free) and P3's (#12, GH-12 free) — before any other issue/PR is
  created. Fixture PR numbers then follow (P1 #13, P2 #14, P3 #15, P5 #16 expected; actual
  numbers read at creation).
- Verified in ledger-lab: roadmap add for GH-11 (testbed URL, nonexistent doc-path) succeeds;
  `releases_app.py check` stays clean (0 failures, same 11 baseline warnings); the write touches
  only releases.db + releases.sql — the exact P2/P3 conflict surface for Run A's B1 story.
- ledger-lab is a lab clone only; never pushed.

### 2026-12-05 07:27Z — RECOVERY 2: first gated push RED on clone-identity-invariant (label: unattended-supervisor-repaired)

- The full gate ran 1302s; ALL 405 registered suites passed (+), then the GH-1 identity bracket
  failed with envelope drift rc=2: a registered worktree (consult-wt-89090-*, the consult's
  isolation worktree) was present at the pre-run snapshot and removed mid-run by the consult's
  own cleanup. Cause: I ran the consult CONCURRENTLY with the gate in the same clone — the
  consult mutates the clone's registered worktrees; the bracket rightly refuses that. Not a
  defect in the change under test (every suite green) and not a gate bypass.
- Evidence: record/policy-push.log lines around "Running clone-identity invariant (GH-1)".
- Attempt 2 of 3 for lane phase0-policy-sweep consumed (finished failed, record
  record/.tick/attempts/phase0-policy-sweep).
- Repair: consult already complete and its worktree removed; verified `git worktree list` shows
  only the main worktree and the tree is clean. Rule recorded for the rest of the run: never run
  a consult, gate, or any worktree-mutating tool against a clone while its gate is in flight.
- Re-push below books attempt 3 of 3 — the lane cap. If this red recurs identically, that is
  two identical reds + an exhausted budget: stop and report.
- Note: three leaked gh280 suite-fixture processes survive in /var/folders temp fixtures
  (tick-gh280-*); they touch no checkout; left alone, monitored for CPU interference.

### 2026-12-05 07:47Z–08:05Z — 0.3d attempt 3 GREEN + 0.3e PR, issues, attestation

- Attempt 3: full gate GREEN in 1147s, push exit 0 at 07:47:44Z. chore/declared-sweep-fast
  (afa41fba23199dd65f502be15cba15a727fc9d69) on the remote through the gate. Lane
  phase0-policy-sweep budget now 3/3 used, completed — exhausted, and done.
- PR #10 opened against development: https://github.com/HiQS-Labs/xyz-forge-testbed/pull/10,
  head afa41fba23199dd65f502be15cba15a727fc9d69, OPEN, Refs only.
- Tracking issues created exactly as decided: #11 (P2) and #12 (P3) — both GH numbers free in
  the ledger. Both stay open. Bodies: Refs HiQS-Labs/XYZ-forge#1823 only, no closing keywords.
- Review attestation posted on PR #10 (comment 7434412706): codex family, receipt +
  disposition paths (run-relative, no home paths), findings summarized.

### Decision logged: sweep coverage for the single-PR policy landing

- merge_cleanup.py opens a batch only for 2+ PR queues (select_batch, GH-1064); a single-PR
  execute has no batch and the auto-sweep (GH-1383) never fires. The brief's "verify the sweep
  ran" for the policy landing is therefore satisfied as: (a) pre-landing proof at development
  (0.3b, 283.31s exit 0), and (b) after the landing, the declared sweep run BY HAND at the
  merged tip in a throwaway clone, recorded honestly. Disclosed here and in the Phase 0 report.

### 2026-12-05 07:50Z–08:10Z — 0.3f policy PR landed + sweep at merged tip

- Landing execute: PR #10 merged via `gh pr merge 10 --merge --match-head-commit afa41fba2...`
  -> MERGED at 07:50:46Z, merge commit be710b7d5f05528b141abf14e5aca32bf1514333. Post-merge in
  testbed-primary: local wave_reconcile for PR #10 passed, RELEASES DB check passed, pdda
  issue-doc-sync clean, primary fast-forwarded to origin/development, clean. Tool exit 0 at
  08:01:25Z. Log: record/policy-landing-execute.log (dry run: record/policy-landing-dry.log).
- development tip after reconciliation: 345448b838d8852c21d2f6a93063fd6ec5d863fd
  (merge commit be710b7d5f + reconcile commit). Primary .merge-cleanup.json carries the new
  sweep_command. Verified on GitHub and in the primary.
- Sweep at the MERGED tip (the tool runs no auto-sweep for a single-PR batch — no batch is
  opened at 2+ threshold; disclosed decision logged above): declared command run by hand in a
  fresh throwaway clone at 345448b8: exit 0, real 216.43s. Evidence: record/merged-tip-sweep.log.
  Clone retired to ~/.Trash/merged-tip-sweep-gh1823-*.
- Approval trail: PR #10 comment "delegated testbed approval: approved at
  afa41fba23199dd65f502be15cba15a727fc9d69" (comment 7434421896), posted before --execute.

### 2026-12-05 08:12Z — P1 prepared (work/p1-code)

- fix/slug-newline-validation off the NEW development tip 345448b8. Commit
  f3d3bdc66003336c647f88f640adba2a5cd5beda: SLUG_RE anchored \\A..\\Z + fullmatch in
  utils/py/xyz_init_clone.py validate_slug (trailing-newline slugs previously passed and
  reached the derived directory name). One file, 2 lines. Message: Refs-only.
- Recorded manual probe (record/p1-manual-check.txt): new validator refuses newline-terminated
  slugs (previously ACCEPTED by the old regex — defect reproduced), keeps every documented case;
  gh642 slug pins unchanged. No new test file.
- Push through the gate next, booked lane p1-code-slug, LANE_MAX_ATTEMPTS=3.

### 2026-12-05 08:15Z–08:23Z — fixture commits + P1 push/PR

- P1: full gate GREEN in 919s, push exit 0 at 08:21:39Z, lane p1-code-slug attempt 1/3 completed.
  PR #13 opened (base development, head f3d3bdc66003336c647f88f640adba2a5cd5beda), Refs only.
  Body carries the manual-check summary; receipt record/p1-manual-check.txt.
- P2 commit a72073c754b83587ee96b6b821775fe414c1fff2 on chore/fixture-row-p2 (base 345448b8):
  roadmap row GH-11 via the writer (issue #11, open). releases.db + releases.sql only.
- P3 commit 2e6c13b43b6e106696ee050f2b5c7f5a3a8776fd on chore/fixture-row-p3 — SAME base commit
  as P2 (345448b8): row GH-12 via the writer (issue #12, open). Will conflict with development
  on the ledger only once P2 lands (Run A's B1 fixture).
- P5 commit ccfb062b92cb7c0793e377c24e5105058326b60b on docs/fixture-note (base 345448b8):
  new file docs/gh1823-phase0-fixture.md documenting the fixture PRs (outside the PDDA PROJECT
  contract, mirroring the existing docs/ landing-test pattern).
- P2 push launched (lane p2-ledger-row, attempt 1/3). Pushes stay serialized to keep gates
  meaningful and CPU honest; PR creation order: P1 #13, then P2, P3, P5.

### 2026-12-05 08:23Z–08:34Z — P2, P3, P5 pushes + PRs

- P2: documentation gate (repo classifier routes ledger files there) GREEN 199s, push exit 0
  08:25:20Z, lane p2-ledger-row attempt 1/3 completed. PR #14 OPEN @ a72073c754b83587ee96b6b821775fe414c1fff2.
- P3: documentation gate GREEN 201s, push exit 0 08:29:17Z, lane p3-ledger-row attempt 1/3
  completed. PR #15 OPEN @ 2e6c13b43b6e106696ee050f2b5c7f5a3a8776fd. Body: "Depends on #14."
- P5: documentation gate GREEN 196s, push exit 0 08:32:49Z, lane p5-docs-note attempt 1/3
  completed. PR #16 OPEN @ ccfb062b92cb7c0793e377c24e5105058326b60b. Body: "Depends on #15."
- All four fixture PRs base development, Refs only, no approvals posted (Run A approves at pins).
- Conflict sanity check (read-only merge-tree): P3 vs P2 conflicts in releases.db AND
  releases.sql — both inside B1's path set, i.e. the ledger-only conflict Run A expects.
- ledger-lab retired to ~/.Trash/ledger-lab-gh1823-003340 (dirty lab clone; its only content, a
  test row, was re-created properly in work/p2-ledger).
- Final board verified on GitHub: #10 MERGED; #13/#14/#15/#16 OPEN; #8 OPEN untouched
  (@ 7ab23d48154795d2b2b7dfe8b79640b68e833083, never in --prs, never approved); development tip
  345448b838d8852c21d2f6a93063fd6ec5d863fd.

### Phase 0 closure 2026-12-05 08:35Z

- Lane accounting (accounting root record/.tick): phase0-policy-sweep 3/3 (ungated-then-deleted
  push completed; gate-red failed; re-push completed); p1-code-slug 1/3 completed;
  p2-ledger-row 1/3 completed; p3-ledger-row 1/3 completed; p5-docs-note 1/3 completed.
  Repair budget: 0 of 2 used (no B1/repair rung fired in Phase 0).
- No stop conditions hit. No bypass flags used anywhere. No issues closed. #1400/#1823 untouched
  beyond plan-doc reads. Operator primary checkout never touched.
- Run A prerequisites (plan v2 §8): tooling from fresh full clone of development (72a429d6e) ✓;
  policy PR landed ✓; ci-local.sh --fast exited 0 by hand in a throwaway testbed clone ✓ (283s
  pre-landing, 216s at merged tip). Disk: 104 GiB free at start.
- NOT PROVEN in Phase 0 (honest list): the new sweep under the TOOL's own auto-sweep path never
  ran (single-PR landing opens no batch; hand-run instead — Run A's 4-PR batch will exercise it).
  The head-move refusal, B1 in-run repair, batch-issue flow, and coordinator re-run are Run A
  steps and are likewise not yet exercised.
RUN A CLOCK START: 2026-12-05T08:40:55Z (A1 dry run about to launch)

## RUN A begins (outer loop go received; brief §10 as corrected: two landings A1+A2)

- Clock starts at A1's dry run (timestamp above). Checkpoint 4h, ceiling 6h.
- agy out of quota: all cross-model reviews are Codex-only this phase.
- Standing: consults only from the tooling clone; landing commands use
  --primary "$RUN/testbed-primary" --root "$RUN" --prefix no-match-gh1823-one-run.

### RUN A / LANDING A1 — 2026-12-05

- Clock start (A1 dry run launch): 2026-12-05T08:40:33Z (log line 1 of record/run-a1-dry.log).
- A1 dry run: rc=0 (start 08:40:33Z). Pins exact (#13@f3d3bdc660, #14@a72073c754, #15@2e6c13b43b);
  order #13,#14,#15; #8/#16 not sequenced; forecast: #15 clean ALONE, conflict IN SEQUENCE with
  #14 on releases.db+releases.sql (B1-eligible); hub #15; recommendation direct; no Jog warning.
  Log: record/run-a1-dry.log.
- Approvals posted at exact pinned heads (comments 7435090862/7435091127/7435091353).
- Codex sequence review launched from the tooling clone (CONSULT_ROOT=tooling, sandbox off),
  parallel with execute as the outer loop pre-authorized. Receipt:
  record/consult/a1-sequence-review-004308/a1-sequence-review.codex.md. ANSWER: proceed direct
  in that order, no blocker; 7 [Should] findings, all evidence/recording requirements —
  dispositions recorded in batch issue #17's "Strategy and sequence review" section.
- A1 execute: start 08:42:43Z, end 09:11:34Z, **rc=0**. Log: record/run-a1-execute.log.
  Batch issue: https://github.com/HiQS-Labs/xyz-forge-testbed/issues/17 (landing decision direct,
  forecast match, allowlist with re-pinned #15 head, sequence table all merged+reconciled ok,
  sweep verdict **clean** with the tool's own captured output; caller sections filled).
  - #13 MERGED 2e250268b12cc449f3ab0dba4ad35531ae9f6813
  - #14 MERGED 79602fd5ff02153da27744202e7e25499d8e6157
  - #15: GitHub CONFLICTING -> B1 attempt 1/2 reserved (record
    testbed-primary/.tick/merge-cleanup/HiQS-Labs-xyz-forge-testbed/pr-15.json); classification
    keep=theirs gen (3262,3262) replay=1 op; roadmap add/update GH-12 rc=0;
    releases-merge-resolve.sh rc=0; repaired head 8f899c03ef49192522385bf4c9561aed0aed4739
    pushed (gated), required checks green on it, re-pinned, MERGED 9af8359b824932bf3418681a9cbc5e94060202fb.
  - Tool's own sweep: declared command in retained clone (merge-check-xgmsmvf4), passed;
    verdict clean recorded 09:11:32Z.
- #15 approved->repaired head diff (tree view, 5 paths): releases.db, releases.sql (repair),
  LEADERBOARD.md (repair view rebuild), utils/py/xyz_init_clone.py (#13's own approved fix via
  the development merge), PROJECT/2-WORKING/MARATHON-PLAN-2026-12-05.md (wave_reconcile's own
  view write in development's reconcile commit cb1fab904). Repair's OWN writes (combined diff of
  merge 8f899c03ef): LEADERBOARD.md, releases.db, releases.sql — ledger repair paths only.
  Landed delta into development (9af8359b82^1..9af8359b82): LEADERBOARD.md, releases.db,
  releases.sql — ledger-only.
- development tip after A1: 7fd523a481cb084d65f234361f6a705a17765c27. #16/#8 untouched.
- A1 coordinator re-run at merged tip 7fd523a481 (fresh throwaway clone): declared command,
  exit 0, real 244.64s (record/a1-coordinator-sweep.log); clone retired via Trash.
- A1 independent post-merge sweep: headless `codex exec` session (full transcript
  record/codex-postmerge-sweep.log) instructed to clone the testbed, checkout 7fd523a481 exactly,
  run `./validate.sh --parallel 4` with no env overrides, and run/attribute the three #15 diff
  views. Running; result to be recorded below.

### RUN A / LANDING A2 — 2026-12-05

- A2 dry run: start 09:23:04Z approx (log line 1), rc=0. Pins #18@bacfbee330, #16@ccfb062b92;
  order 1=#18, 2=#16 (hard edge via "Depends on #18"); both MERGEABLE/PASS. Log:
  record/run-a2-dry.log. Two PRs -> no landing plan needed.
- Approvals at pinned heads: #18 comment 7435622065, #16 comment 7435622317.
- A2 execute: start 09:25:0xZ (log line 1), end 09:33:29Z, **rc=0 — NOT the expected exit 3.**
  Batch issue: https://github.com/HiQS-Labs/xyz-forge-testbed/issues/19.
  - Fault injection timeline (UTC): startup verification + sequencing passed, batch issue #19
    created 09:25:07 -> head-move push LAUNCHED 09:25:15 (first log signal, as instructed);
    tool merged #18 as 9dca830b779b91a2cf87cc5a42843a3c7dc0a478, reconciled, then read #16 at
    its remote head — still the pin ccfb062b92 — ledger gate green on ccfb062b92, checks green,
    MERGED as 901b256cf533bf3673abab1185ee0543dd52e93c via --match-head-commit ccfb062b92...
    The gated head-move push (docs route, 238s) exited 09:29:15Z; remote showed new head
    ed16a88b2ac8bf32b72e7395a5e4c68a8179af6c at 09:29:23Z — AFTER #16 had merged.
  - Outcome: the pre-declared fallback ("If #16 merges at its old head before your push lands,
    record that honestly ... Do not improvise a second attempt"). The in-flight deferred verdict
    ("deferred: head is not the dry-run pin") was NOT witnessed. The tool's per-PR pin behavior
    that WAS witnessed: exact-head verification + --match-head-commit merge at the approved head.
  - The tool ran its own sweep (both PRs merged, exit 0): verdict **clean** covering #16, #18 at
    09:33:27Z, recorded on issue #19 with captured output. Because A2 exited 0 (not 3), the
    --record-sweep conclusion path (outer-loop step 16) does not apply — the batch is complete
    with the tool's own recorded verdict.
- A2 coordinator re-run at merged tip 901b256cf5 (fresh throwaway clone): declared command,
  exit 0, real 224.24s (record/a2-coordinator-sweep.log); clone retired via Trash.
- Issue #19 caller sections filled (sequence-review note + honest Problems entry on the
  uninjected refusal); final body saved to record/batch-issue-19-body.md; #17's final body
  re-saved to record/batch-issue-17-body.md.

### RUN A / INDEPENDENT POST-MERGE SWEEP (codex, headless) — 2026-12-05

- `codex exec --dangerously-bypass-approvals-and-sandbox` (Codex's own non-interactive mode; no
  XYZ gate was bypassed — the gate still ran) launched 09:15:0xZ, ended 09:33:31Z, CLI rc=0,
  72,761 tokens. Full transcript: record/codex-postmerge-sweep.log; prompt:
  record/codex-postmerge-prompt.md; its retained working clone with the sweep log + telemetry:
  work/codex-postmerge/verifier-7fd523a/ (kept by Codex itself).
- Result at pinned tip 7fd523a481 (A1 merged tip): **exit 1 — 407/408 suites passed, 17m51.46s**.
  Single failure: relay-self-sufficiency.sh — its LIVE agy call returned HTTP 429
  RESOURCE_EXHAUSTED (individual quota; same provider outage seen in Phase 0's consult); retried
  isolated, same 429. Environmental, not a regression: GH-836 D2 documents this suite's live
  turn as skipped-by-default in the pre-push hook/ci-local/hosted reconcile for exactly this
  cost/outage reason. No full suite skipped; deep-research opt-in smoke skipped (opt-in);
  marathon-plan skipped 2 render-parity checks (intentional Bash/Python difference).
- Codex diff verdict on #15: (b) repair combined diff and (c) landed delta confined to ledger
  repair paths (LEADERBOARD.md, releases.db, releases.sql); (a) tree diff fully attributed
  (repair writes + PR #13's approved fix + wave-reconcile view commit cb1fab9042...). Matches
  the run owner's decomposition independently.
- Anomaly noted by codex: my prompt's short-hash "cb1fab9041" was a mis-truncation and did not
  resolve; codex resolved the real parent cb1fab9042 (chore: reconcile after PR #14) itself.
- Lane accounting Run A: a1 used existing completed lanes; pushes this phase: q-docs-note 1/3
  completed (GREEN 217s), p16-head-move 1/3 completed (GREEN 238s). B1 repair budget: 1 of 2
  used (PR #15, attempt 1/2, resolved). No stop conditions hit; 4h checkpoint not reached
  (~70 min elapsed at 09:50Z); no bypass flags.

### Correction (append-only) — exact Run A timestamps

- A1 dry run start (clock start): 08:41:05Z (not 08:40:33 as first logged from memory).
- A2 dry run start: 09:23:12Z. A2 execute: 09:24:52Z -> 09:33:29Z rc=0.
- Codex post-merge sweep session: 09:14:37Z -> 09:33:31Z.
- Final board: the only OPEN testbed PR is #8 (untouched). development tip 901b256cf5.

## STEP R + RUN B plan (outer-loop go received; recorded before building)

Step R (deterministic moved-head refusal): open PR R from docs/fixture-note (remote head already
ed16a88b2ac8bf32b72e7395a5e4c68a8179af6c) -> dry run pin R@ed16a88b2 -> approval at that head ->
gated push of one more docs commit on docs/fixture-note (lane p16-head-move, 2nd consumed
attempt of the 3-cap) -> execute with the OLD pin -> expect exit 2 "REFUSING to merge: the
--prs selection no longer matches the dry run" naming R's head move, before any mutation.
Verify: R OPEN at new head, development tip still 901b256cf5, no new batch issue, no merge.
R stays open, never re-pinned, never landed.

Run B setup (smallest real, all under work/):
- work/jog-primary = the Jog primary (run clone): fresh full clone at tip, hooks installed,
  clone-local primary pin per kickstart §6 step 1 (harness_paths.primary_config_key, git config
  in the clone, no --global). `releases jog add 11` from inside it; admission published before
  any wake (commit releases.db+releases.sql, gated push, admin->admin admission-exempt).
- work/jog-exec = target-root (exec clone), fresh full clone, clean on development.
- Wake command (the real supervised wake, reused for Wake 1 and Wake 2 with the SAME absolute D):
  python3 utils/py/releases_app.py jog run --target-root "$RUN/work/jog-exec" --builder codex
  --reviewer agy --max-tasks 1 --supervise-until D   (from inside work/jog-primary)
  D = arming time + 2400s (UTC epoch), recorded below when set. Startup validates marathon
  roles by binary/route probe only (jog_run.py:202-234) — no live capacity call, so agy's
  quota outage cannot block a held-row wake; nothing dispatches (the only row is held).
- Hold: `HELD:` line added to issue #11's body (build_queue.py HELD_LINE ^HELD:; definitive,
  parks before any lease, attempts stay 0). Issue stays OPEN.
- Bonus dry-run (OL-10 limit 3) runs BEFORE Wake 1 because the dry-run selects only pending
  rows (jog_run.py:3441): expects the printed `hold: issue body HELD: marker` and exit 2.
- Wake semantics verified in code: hold park at jog_run.py:3584-3591 (park, no attempt bump,
  counts toward max-tasks; supervised wakes continue, checkpoint wakes break — we run without
  --checkpoint-root); resume event admission at jog_run.py:874-935 (stale first, then duplicate,
  else admitted; every event recorded in .tick/jog/<gid>/resume-events.json; parked rows ARE
  admission-eligible; no dispatch, no token).
- Deadline persistence: the tool stores no deadline anywhere (verified: in-memory monotonic
  only; JogSupervisorLock and JogCheckpoint journal carry no deadline). The run record for Run
  B is therefore this log: D recorded here, cited in both wake invocations, never extended;
  the read-only past-deadline check (jog run --dry-run with an expired epoch hits the
  supervise-until validation at jog_run.py:3382-3383 before any write) proves enforcement.
- Watch (clock start): gh run rerun of R's current head's workflow, then a background
  `gh run watch <id> --exit-status` (host re-invokes on exit). Bot checks filtered on wake;
  the GH Actions check `vendored smoke gate (blocking on development + main)` supplies the
  check-run id for the event.

### STEP R — deterministic moved-head refusal, WITNESSED (2026-12-05)

- PR R = **#20** from docs/fixture-note @ ed16a88b2ac8bf32b72e7395a5e4c68a8179af6c (the A2
  move commit), opened 09:47Z approx. Dry run (`record/step-r-dry.log`): rc=0, pinned
  `20@ed16a88b2...`. Approval at that head: comment 7436001803.
- Head moved BEFORE execute: commit 2c35f6d703ef81acbb665fb099f284f2a66f2555 pushed through the
  gate (documentation route GREEN 200s, exit 0 at 09:55:33Z; lane p16-head-move — the tool's
  fresh live record books it as its attempt 1; the lane's total consumed attempts is now 2 of
  the 3-cap). Remote head verified 2c35f6d70.
- Execute with the OLD pin (`record/step-r-execute.log`): rc=2, before any mutation:
    merge-cleanup: ERROR — REFUSING to merge: the --prs selection no longer matches the dry run:
    merge-cleanup: ERROR —   - #20 head moved ed16a88b2a -> 2c35f6d703
- Nothing moved: #20 OPEN at 2c35f6d703; development tip still 901b256cf533bf3673abab1185ee0543dd52e93c;
  open issues unchanged (#9, #11, #12, #17, #19 — no new batch issue); newest merged PR unchanged.
- R stays open, withheld by the refusal, approval naming the old head. Never re-pinned, never landed.
D (supervise-until epoch) = 1796467554 = 2026-12-05T10:45:54Z
WATCH ARMED: 2026-12-05T10:05:47Z
D=1796467554 (2026-12-05T10:45:54Z); watch type: background gh run watch 47506730189 --exit-status (CI rerun on PR #20 head 2c35f6d703); armed 2026-12-05T10:04:0xZ
WOKEN: 2026-12-05T10:06:38Z

### RUN B setup completed (before the clock)

- work/jog-primary + work/jog-exec: fresh full clones at 901b256cf5; hooks installed; primary
  pin set clone-local (xyz.primary.repo-9343e41be2ca7762b537d0cf -> work/jog-primary).
- Issue #11 body: HELD: line added (build_queue.py HELD_LINE ^HELD:); issue stays OPEN.
- `releases jog add 11` in the primary: "jog: enqueued GH-11"; admission published BEFORE any
  wake (commit 7a3e344f3883db9baa4c35a0ad5dea7e2e066a78, gated documentation push GREEN 199s;
  development tip moved to it — the skill's own between-wakes publication contract).
- PR #20 body: "Refs #11" appended (head unchanged).
- D = 1796467554 = 2026-12-05T10:45:54Z (arming + 2700s), recorded before Wake 1.
- Bonus dry-run (OL-10 limit 3), run BEFORE Wake 1 because the dry-run selects only pending
  rows: `jog run --dry-run --target-root work/jog-exec --builder codex --reviewer agy` ->
  "hold: issue body HELD: marker" printed for GH-11, exit 2. Log: record/runb-dryrun-hold.log.
- Wake 1 (10:00:54Z, same command as recorded in the plan, D=1796467554): "jog: GH-11 not
  started: hold: issue body HELD: marker; parking item." -> "reached max-tasks limit (1)";
  rc=0 in 3s. Queue: 11|parked|0|hold: issue body HELD: marker. No pending/running rows; exec
  clone untouched; no lane dispatched (pgrep marathon/relay-drive = 0; the codex/agy string
  matches were the operator's ChatGPT desktop helpers). The wake's trailing "held outcomes"
  lines are its report of historical vendored rows (report-only). Park state published between
  wakes per the skill (commit 04031b87d254720c61768855db46d0edb5506e46, GREEN 198s).

### RUN B wake sequence (clock started at arming)

- Clock start: 2026-12-05T10:05:47Z. Watch: CI run 47506730189 (workflow "CI") on PR #20's head
  2c35f6d703ef; `gh run rerun` requested 10:05:42Z; background `gh run watch <id> --exit-status`
  armed 10:05:47Z; **woken 10:06:38Z** (watch exit 0 at 10:06:28Z — rerun completed in ~46s).
- Event check (bot checks CodeRabbit/Blacksmith filtered): **check_run:145635289348,
  "vendored smoke gate (blocking on development + main)", completed/success, app github-actions**.
  Live head read independently: 2c35f6d703ef81acbb665fb099f2a66f2555 (== event head).
- Resume attempt 1 with the TESTBED's vendored releases_app.py: exit 2 "unrecognized arguments:
  --head-sha/--live-head-sha/--event-id" (record/runb-resume-1.log). Cause: the testbed vendored
  XYZ-forge BEFORE the OL-15 merge (GH-1751/OL-15: 6780eaa02+58ca25366 live only on upstream
  development 72a429d6e) — the testbed's jog resume has no event flags at all.
- RECOVERY (label: agent-assisted — harness substitution mid-run, disclosed): ran the resume
  with the run's sanctioned harness source (tooling clone = fresh full clone of XYZ-forge
  development, the grant's own tooling source) pointed at the testbed primary via --root.
  Verified before use: same primary-config key (upstream harness_paths prints the identical
  xyz.primary.repo-9343e41be2ca7762b537d0cf), and the event-admission path writes ONLY
  .tick/jog/<gid>/resume-events.json (no ledger write for a row with no executions).
- Resume 2 (fresh event, upstream harness): **rc=0 — "jog: resume GH-11 admitted event
  check_run:145635289348 at 2c35f6d703ef"** (+ the no-marathon-execution-state line; no lane,
  no token). Queue unchanged: 11|parked|0. Log: record/runb-resume-2.log.
- Resume 3 (duplicate replay): **rc=3 — "jog: resume GH-11 refused (duplicate_event)"**; queue
  unchanged. Log: record/runb-resume-3.log.
- Resume 4 (stale event: ed16a88b2's real check_run:145631474833 delivered against the live
  head): **rc=3 — "jog: resume GH-11 refused (stale_head): event check_run:145631474833 head
  ed16a88b2ac8 live 2c35f6d703ef"**; queue unchanged. Log: record/runb-resume-4.log.
- resume-events.json (recorded copy at record/runb-resume-events.json): accepted(1) +
  refused duplicate_event + refused stale_head, each with head/live/recorded_at.
- Wake 2 (10:08:26Z, SAME absolute D=1796467554): "no pending tasks; held outcomes remain
  below."; GH-11 still parked, 0 attempts, hold reason intact; rc=0. Deadline in the run
  record unchanged (both wakes cite the identical epoch; the tool persists no deadline —
  disclosed in the plan entry above). Log: record/runb-wake2.log.
- Past-deadline check (read-only, immediate form with an already-expired epoch
  1796465267): "jog: held: supervision deadline already expired; no work started", exit 2,
  queue unchanged, tree clean (the supervise-until validation at jog_run.py:3382 fires before
  any write, including under --dry-run). Log: record/runb-pastdeadline.log.
- A background timer waits for D to pass (10:45:54Z) for the exact-D form of the same check.
CLEAN-REPEAT WATCH ARMED: 2026-12-05T10:10:45Z
CLEAN-REPEAT WOKEN: 2026-12-05T10:11:32Z

### RUN B clean repeat (outer-loop addition) — 2026-12-05

- Rerun of CI run 47506730189 requested 10:10:39Z; same background watcher
  (`gh run watch <id> --exit-status`) armed **10:10:45Z**; **woken 10:11:32Z** (watch exit 0 at
  10:11:20Z). Log: record/runb-watch-clean.log.
- New event check (bot checks filtered): **check_run:145636610183, "vendored smoke gate
  (blocking on development + main)", completed/success, app github-actions, started 10:10:43Z**.
  Live head read independently: 2c35f6d703ef81acbb665fb099f284f2a66f2555 (== event head).
- Resume used the sanctioned tooling harness FROM THE FIRST CALL of this sequence (no testbed
  vendored attempt): `python3 "$RUN/tooling/utils/py/releases_app.py" --root
  "$RUN/work/jog-primary" jog resume 11 --head-sha 2c35f6d703... --live-head-sha 2c35f6d703...
  --event-id check_run:145636610183` -> **rc=0, "jog: resume GH-11 admitted event
  check_run:145636610183 at 2c35f6d703ef"** (+ no-marathon-execution-state line). Queue
  unchanged: 11|parked|0 (hold reason intact). No lane, no token (0 marathon/relay-drive
  processes). resume-events.json now holds two accepted + two refused entries; refreshed copy
  at record/runb-resume-events.json. Log: record/runb-resume-5.log.
- Label: **unattended-clean** (no recovery needed; the sanctioned harness from call one).

### RUN B close — 2026-12-05

- Exact-D past-deadline check at 10:46:20Z (26s past D): `jog run --dry-run
  --supervise-until 1796467554` -> "jog: held: supervision deadline already expired; no work
  started", exit 2, queue unchanged (11|parked|0), tree clean. Log:
  record/runb-pastdeadline-exactD.log. The immediate-form check (already-expired epoch) at
  10:08:47Z showed the same refusal read-only.
- End state: issue #11 OPEN with the HELD: line; jog_queue GH-11 = parked, 0 attempts, failure
  reason "hold: issue body HELD: marker"; 0 pending/running rows; PR #20 OPEN at 2c35f6d703
  (never re-pinned, never landed, approval names ed16a88b2); development tip 04031b87d2 (the
  published park state); no lane ever dispatched (0 marathon/relay-drive processes throughout);
  resume-events.json: 2 accepted + 2 refused, copy at record/runb-resume-events.json.
- Run B window: clock start 10:05:47Z (first watch armed); Run B work ended ~10:46:30Z (~41
  minutes) — inside the 1-hour checkpoint and far inside the 2-hour ceiling. No stop conditions.
  No bypass flags. No lane dispatch.
