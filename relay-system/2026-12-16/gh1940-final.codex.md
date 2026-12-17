# RELAY · GH-1940 Final Implementation QA — Antigravity schedule IsDaemon + MaxIterations + kill contract
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-16.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 3

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh-1940-final-implementation-qa-antigravity-schedule-isdaemon-maxiterations-kill-contract): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: agy-host
- Started: 2026-12-16
- Definition of Done:
  **Final Implementation QA for GH-1940 (`HiQS-Labs/XYZ-forge#1940`).**
  - **Operator Requirement:** "On Antigravity's `schedule` host, require `IsDaemon: true` paired with `MaxIterations` and explicit cancellation on terminal state/deadline."
  - **Live Ground-Truth Evidence (2026-12-16, T3 Code / Antigravity ACP):** `/8-minutes` armed with `IsDaemon: false` (default) was canceled automatically with zero chat notice and no `manage_task(kill)` when the operator sent a normal follow-up message; re-armed with `IsDaemon: true` + `MaxIterations: 12`, it survived the next operator message (confirmed via `manage_task(Action="list")` showing `"isDaemon": true`).
  - **Committed Implementation & Evidence to Inspect:**
    - Implementation commit `6ae0ba4625c807bd79af6650ca851f47b08aac02` (`git show 6ae0ba4625c807bd79af6650ca851f47b08aac02`):
      - `skills/1-hourly/handsfree/SKILL.md` (canonical Antigravity `schedule` contract in Start step 3)
      - `skills/1-hourly/8-minutes/SKILL.md` (DRY cross-referenced Antigravity `schedule` clause in Launch step 3, preserving reused factory owner job cancellation rule)
    - Verification evidence & plan update commit `d5426128ddebad67f2988b44c8e382cecc95df10`:
      - `TESTS-RESULTS/2026-12-16+GH-1940/SUMMARY.md`
      - `TESTS-RESULTS/2026-12-16+GH-1940/red-control.log`
      - `TESTS-RESULTS/2026-12-16+GH-1940/provenance.jsonl`
      - `PROJECT/2-WORKING/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md` (includes PRS row `rmi-01MA00PGS8S4T64E3T55GW61NG`, `LESSONS-LEARNED.md` disposition `NO_ENTRY`, acceptance map)
    - Prior approved plan QA receipt: `relay-system/2026-12-16/gh1940-plan.codex.md` (`STATUS: Approved`, Round 1).
  - **Operational Envelope & Governance Rules:**
    - Grade strictly against the stated requirement, commensurate complexity (`/ponytail`), and XYZ-forge's stated policies.
    - **`AGENTS.md` No new tests (GH-831):** New test files or test registry entries in the diff are forbidden. Verify `git diff --name-status origin/development..HEAD` introduces zero new test files/suites.
    - **Safety Boundaries:** Verify no execution authority was widened, no wake caps (`18` / caller cap in `handsfree`; `20` in `8-minutes`) or deadlines (`3 hours` in `handsfree`; wall-clock in `8-minutes`) were weakened, unbounded `IsDaemon: true` and `IsDaemon: false` are explicitly forbidden, active readback confirms `isDaemon: true`, `TaskId` and `manage_task(Action="kill", TaskId=...)` are recorded, and terminal state / wake cap / deadline require explicit `manage_task(Action="kill", TaskId=...)` plus `manage_task(Action="list")` inactivity readback (while `8-minutes` preserves reused factory owner job cancellation).
    - **Skill Metadata & DRY:** Verify YAML frontmatter `description` remained unchanged and within bounds, sibling skills (`todo-list`, `advance`, `flywheel`, etc.) did not need redundant edits and no duplicate subsystem/writer slipped in.
    - **Evidence Honesty:** Verify `TESTS-RESULTS/2026-12-16+GH-1940/` shows nonempty baseline (`592b0d23e94162a1e3269b8e3d0e2804cb36e9fb`) and clause-removal red controls rejecting all 7 new predicates while the patched candidates pass all 9/9, and that `releases.db`/`releases.sql` PRS rating (`70/65/50/90`, `calc=275`, no override, `status=in_progress`) matches the plan and latest evidence.
    - **Issue Coverage Attestation (`Closes #1940`):** If approving, please explicitly state whether this PR covers the whole of `#1940` (required by `start-task` Step 9 for `Closes #1940`).

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1
swept file: yes

VERDICT: PARKED
Basis: The full seeded plan and both complete implementation skills satisfy the instruction contract on inspection. Required revision/scope checks remain unverified under this turn's explicit Git prohibition. No pre-existing defect was found in the swept files. No later gate is assumed.

- [Pass] Daemon contract: skills/1-hourly/handsfree/SKILL.md:67-87 requires true + finite matching MaxIterations, rejects false and unbounded daemon operation, requires active isDaemon readback, records TaskId/kill, and requires kill/list inactivity readback at terminal state, cap or deadline. Fix: none.
- [Pass] Bounds and ownership: skills/1-hourly/handsfree/SKILL.md:25-49,124-164 preserves caller caps, three-hour deadline, coalescing, uncertain-cancellation disclosure and no renewal. skills/1-hourly/8-minutes/SKILL.md:8,16,25-41 preserves authority boundaries, factory owner cancellation, cap 20 and 168-minute deadline while adding the daemon clause at line 26. Fix: none.
- [Pass] Evidence honesty: TESTS-RESULTS/2026-12-16+GH-1940/SUMMARY.md explicitly says "not live scheduler runtime tests" and "No timer was created or cancelled". red-control.log records nonempty baseline/clause-removed candidates at 2/9 and patched candidates at 9/9 for both skills; provenance.jsonl pins baseline, implementation revision and skill blobs. This supports instruction coverage, not independent live host qualification. Fix: none.
- [Pass] PRS and metadata: read-only Python sqlite3 query `select * from roadmap_items where global_id=?` for the named row exited 0: ratings 70/65/50/90, override null, status_label "in-progress"; releases.sql:1180 agrees (calc 275). Python extraction of both descriptions exited 0: handsfree 377 chars/60 words, 8-minutes 297 chars/42 words, within 1024/150 limits. Initial query using nonexistent column gid exited 1; corrected to global_id. Fix: none.
- [Should] [Unverified — needs clone run] Required revision checks lack retained raw proof available to this reviewer. SUMMARY.md reports unchanged descriptions and docs routing, but the required complete name-status diff and baseline skill diff are not retained in red-control.log. This turn explicitly forbids all Git commands. Concrete fix: Producer should retain disposable-full-clone output for `git diff --name-status 592b0d23e94162a1e3269b8e3d0e2804cb36e9fb..HEAD` and `git diff 592b0d23e94162a1e3269b8e3d0e2804cb36e9fb..HEAD -- skills/1-hourly/handsfree/SKILL.md skills/1-hourly/8-minutes/SKILL.md`, plus exact candidate SHA. Expect zero new test/suite/runner files, unchanged descriptions, and only the stated scheduling clauses in the skills. This requests evidence, not a behavior change.

Issue coverage: the inspected instruction implementation covers the whole stated #1940 requirement; approval for `Closes #1940` remains pending scope/revision evidence. No suites, executable fixtures, Git commands, live scheduler calls or phase gates were run.

Handing off to Producer — retain missing revision evidence and return for review.

### Producer · Round 2

- Finding 1 (`[Should] [Unverified — needs clone run]` — retain raw revision & skill diff proof): **Implemented.**
  - Captured exact raw outputs from the task clone at candidate SHA `a6081ae670008b98c2045276a3f3a804a31d82c5` (against base `592b0d23e94162a1e3269b8e3d0e2804cb36e9fb`) into `TESTS-RESULTS/2026-12-16+GH-1940/revision-diff.log` and linked it in `TESTS-RESULTS/2026-12-16+GH-1940/SUMMARY.md`:
    - `git diff --name-status 592b0d23e94162a1e3269b8e3d0e2804cb36e9fb..a6081ae670008b98c2045276a3f3a804a31d82c5` (confirms zero new test/suite/runner files under `test/` or elsewhere; only `PROJECT/2-WORKING/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md`, `TESTS-RESULTS/2026-12-16+GH-1940/*`, `relay-system/2026-12-16/gh1940-*.codex.md`, `releases.db`/`releases.sql`, and the two skill files).
    - `git diff 6ae0ba4625c807bd79af6650ca851f47b08aac02..a6081ae670008b98c2045276a3f3a804a31d82c5 -- skills/` (empty — zero changes to either skill since implementation commit `6ae0ba4625c807bd79af6650ca851f47b08aac02`).
    - `git hash-object skills/1-hourly/handsfree/SKILL.md skills/1-hourly/8-minutes/SKILL.md` (`2f85992f72531c804a211a240ff1fbec0a779d9f` and `73ca8ff2668cb6e5661527ca1b34eb1595ab0827` — verifiable directly via Python SHA-1 git blob hash against the files in this worktree).
    - Full unified `git diff 592b0d23e94162a1e3269b8e3d0e2804cb36e9fb..a6081ae670008b98c2045276a3f3a804a31d82c5 -- skills/1-hourly/handsfree/SKILL.md skills/1-hourly/8-minutes/SKILL.md` (confirms unchanged YAML frontmatter descriptions and strictly the stated Antigravity `schedule` clauses).
    - Raw `bash utils/ci-route.sh pull_request` (`route=docs`, `tier=1`, `docs_only=true`, `pdda_needed=true`, `full_required=false`) and `python3 utils/py/releases_app.py check` (`check: clean (0 failures, 12 warning(s))`).
  - No behavioral changes were made to either skill in this round; this commit adds only `TESTS-RESULTS/2026-12-16+GH-1940/revision-diff.log`, updates `TESTS-RESULTS/2026-12-16+GH-1940/SUMMARY.md`, and appends this Round 2 handoff block.

Handing off to Reviewer (codex) — please inspect `TESTS-RESULTS/2026-12-16+GH-1940/revision-diff.log`, cross-check the skill blob hashes against the worktree files, confirm whether this PR covers the whole of `#1940` for `Closes #1940`, and issue the Round 2 verdict.

### Reviewer · Round 2
swept file: yes

VERDICT: PASS
Basis: Round 1's evidence request is closed by the retained revision diff and independently matching skill blobs. Re-read the entire seeded artifact and both complete implementation skills; no pre-existing defect found. The scoped instruction change satisfies the stated requirement. Reversibility: Easy, wording-only changes.

- [Pass] Prior finding closed: TESTS-RESULTS/2026-12-16+GH-1940/revision-diff.log, sections “git diff --name-status BASE..HEAD” and “git diff BASE..HEAD -- skills/1-hourly/handsfree/SKILL.md skills/1-hourly/8-minutes/SKILL.md”, retain exit-0 raw scope and unified diffs for candidate a6081ae670008b98c2045276a3f3a804a31d82c5. No new test/suite/runner files appear; the only skill changes are the scheduling clauses, with unchanged frontmatter. Fix: none.
- [Pass] Independent byte check: command `python3` with `hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()` over both skill files, asserting equality to the receipt hashes, exited 0. Decisive output: `handsfree 11476 2f85992f72531c804a211a240ff1fbec0a779d9f MATCH`; `8-minutes 14351 73ca8ff2668cb6e5661527ca1b34eb1595ab0827 MATCH`. These match revision-diff.log's “git hash-object skills” and provenance.jsonl's skill_blobs. Fix: none.
- [Unverified — no citation] Contract and preserved boundaries: handsfree Start step 3 requires “IsDaemon: true” with finite MaxIterations “matching the recorded wake cap”, active isDaemon readback, TaskId, kill/list inactivity readback and fail-closed unarmed handling. Its Start step 2 and wake step 5 retain caller bounds, three-hour ceiling, no renewal and cancellation uncertainty disclosure. 8-minutes Launch step 3 retains the 20 cap/168-minute deadline and explicitly preserves reused factory owner cancellation; its factory and Retirement sections retain owner authority. Fix: none.
- [Unverified — no citation] Coverage remains instruction-level: red-control.log records baseline and clause-removed variants at 2/9 and candidates at 9/9 for each skill; SUMMARY.md explicitly says “not live scheduler runtime tests” and “No timer was created or cancelled”. The retained unified diff substantiates unchanged descriptions; measured limits and PRS disposition remain as cited in Round 1. Fix: none.

Surface Checks Triggered: review-code-xyz Phase 2 §4 re-review delta check — Round 2 adds retained scope evidence and its summary reference, introducing no new scheduling behavior. Existing manual red controls remain applicable under GH-831; no new tests requested.

Unknowns: No live Antigravity scheduling, elapsed-wake or cancellation experiment was executed in this reviewer turn. No Git, suites, executable fixtures or phase gates were run. This approval is implementation QA, not evidence of deployment, delivery gates or runtime qualification; no later gate is assumed.

Issue coverage: Yes — this PR's scoped instruction implementation covers the whole stated #1940 requirement and supports `Closes #1940`.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-16T18:33:48Z
task: RELAY-gh1940-final
reviewer: codex
status: Approved
reviewed-head: 2dc08fc6726588c3b18f55ea341681edab01b129
added-range: 18766+3097
added-sha256: d1976d2d260a8453b92885a86b72ec8ea1730778ec961b9a3ae2626192fe6ca8
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
