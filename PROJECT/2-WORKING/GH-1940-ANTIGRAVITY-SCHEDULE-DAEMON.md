---
title: "handsfree / 8-minutes: require IsDaemon: true paired with MaxIterations and explicit cancellation on Antigravity schedule host"
status: Implemented and verified — awaiting final Codex relay QA
created: 2026-12-16
updated: 2026-12-16
owner: Noel Saw
gh_issue: 1940
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1940
doc_type: bugfix
branch: fix/XYZ-forge-gh1940-antigravity-schedule-daemon-2026-12-16
goal: Require IsDaemon: true paired with finite MaxIterations and explicit manage_task cancellation plus inactivity readback on Antigravity's native schedule host.
non_goals:
  - Runtime code, harness driver, gate, or test-suite changes (GH-831)
  - Widening execution authority, weakening wake caps or hard deadlines, or loosening cancellation contracts
  - Changes to unrelated skills (Kimi/T3 scheduling in #1889, 8-minutes factory compaction wording in #1887, Claude /loop relays, or task-sync)
  - Automatic skill deployment or PR merge
---

# GH-1940 — Antigravity `schedule` host daemon contract (`IsDaemon: true` + `MaxIterations` + explicit cancellation)

## Status

| What was just completed | What's next |
|---|---|
| Plan QA attested Approved (`relay-system/2026-12-16/gh1940-plan.codex.md`, Round 1, reviewed `94336dcde`); admitted PRS row (`--accepted-start`), booked manual attempt, patched `handsfree` and `8-minutes` (`6ae0ba462`), and recorded walkthroughs + red controls in `TESTS-RESULTS/2026-12-16+GH-1940/`. | Run final independent Codex relay QA (`relay-system/2026-12-16/gh1940-final.codex.md`), qualify and push from disposable clone, open PR to `development`, audit/retire checkouts, and post #1940 closeout. |

## Requirements and preflight bet

**Observed problem (live ground truth, 2026-12-16, T3 Code via Antigravity ACP harness):**
1. `/8-minutes` armed Antigravity's native `schedule` tool with `CronExpression: "*/8 * * * *"`, `MaxIterations: 20`, and `IsDaemon: false` (the tool's default).
2. It fired twice (`08:56 PT` and `09:00 PT`) as system wakes inside the same still-open turn.
3. At `09:06:26 PT`, when the operator sent a normal follow-up steering message into the thread, the T3 Code / Antigravity ACP harness canceled the still-open waiting turn to deliver the new `USER_INPUT`. That immediately canceled the turn-scoped (`IsDaemon: false`) cron at the exact same second (`[2026-12-16T09:06:26-08:00] Cron schedule cancelled after 2 iterations.`) with zero notice in chat and no `manage_task(kill)` call.
4. When re-armed at `10:01:12 PT` with `IsDaemon: true` paired with `MaxIterations: 12`, the daemon cron survived the operator's next follow-up message at `10:02:46 PT` (verified active on `manage_task(Action="list")` with `"isDaemon": true`).

**Requirement:** On Antigravity's `schedule` host, require `IsDaemon: true` paired with finite `MaxIterations` and explicit cancellation (`manage_task(Action="kill", TaskId=...)` plus inactivity readback) on terminal state, wake cap, or hard deadline.

**Preflight bet (Solution-Fit):**
- **Outcome sought:** Recurring same-conversation wakes armed on Antigravity's `schedule` host survive normal operator follow-up steering messages while remaining strictly bounded by both a finite host-side `MaxIterations` cap and explicit skill-enforced cancellation + inactivity readback on terminal state, wake cap, or hard deadline.
- **Smallest viable bet:** Extend the existing canonical Antigravity bullet in `skills/1-hourly/handsfree/SKILL.md` (Start step 3) with the exact `schedule` / `manage_task` daemon contract, and add a tight, DRY cross-referenced requirement in `skills/1-hourly/8-minutes/SKILL.md` (Launch step 3) naming `IsDaemon: true` paired with finite `MaxIterations` (at most 20) and explicit `manage_task(Action="kill")` + readback cancellation per `handsfree`. Do **not** touch sibling callers that already delegate cleanly to `handsfree`, and do **not** add runtime code, hooks, or test suites.
- **Alternatives rejected:**
  1. *Edit only `8-minutes/SKILL.md`:* insufficient because `handsfree/SKILL.md` is the canonical owner of native same-conversation scheduling for standalone `/handsfree`, `/todo-list`, `/advance`, and `/flywheel`; leaving `handsfree` unchanged would leave standalone `/handsfree` and its other callers vulnerable to the same silent `IsDaemon: false` cancellation on Antigravity ACP.
  2. *Edit only `handsfree/SKILL.md`:* insufficient on its own because `8-minutes/SKILL.md` Launch step 3 already carries inline host-qualification checks (`*/8 * * * *`, no separate-run scheduler, busy-tick coalescing) and is the direct entry point read on `/8-minutes` invocation where the incident occurred; a concise clause in Launch step 3 closes the gap without duplicating the full host guide.
  3. *Drop `MaxIterations` and rely only on `manage_task(kill)`:* rejected because an unbounded `IsDaemon: true` cron could leak wakes across turns if cancellation fails or is missed; pairing `IsDaemon: true` with finite `MaxIterations` provides defense-in-depth alongside explicit kill + readback.
- **Reversibility & rollback/containment:** **Easy.** Wording-only change in two skill markdown files (`skills/1-hourly/handsfree/SKILL.md`, `skills/1-hourly/8-minutes/SKILL.md`); reverting the commit restores prior text cleanly with zero data or schema impact.
- **Failure modes guarded against:**
  - Unbounded daemon leak: prevented by requiring finite `MaxIterations` matching the recorded wake cap (never allowing `IsDaemon: true` without `MaxIterations`) AND explicit `manage_task(Action="kill", TaskId=...)` + `manage_task(Action="list")` inactivity readback on terminal state, cap, or deadline.
  - Silent fallback to `IsDaemon: false`: prevented by explicitly classifying `IsDaemon: false` (default) as non-qualifying and requiring fail-closed unarmed fallback (after killing any created job) if `IsDaemon: true` + finite `MaxIterations` + `manage_task` readback/kill cannot be verified.
  - Authority or cap creep: existing cadence, wake caps (`18` standalone handsfree, `20` for `/8-minutes`, or caller override), hard deadlines (`3 hours` / `168 minutes`), no-duplicate, busy-tick coalescing, and non-renewal contracts remain unchanged.

## Grounded recon and routing

Baseline: `origin/development` at `592b0d23e94162a1e3269b8e3d0e2804cb36e9fb`.

**Files and seams traced:**
- `skills/1-hourly/handsfree/SKILL.md:50-76` (Start step 3, specifically Antigravity bullet at lines 67-70): canonical native same-conversation scheduler contract. Currently mentions only `/schedule` or the Schedule UI and live capability checks for Antigravity CLI / Gemini CLI; does not address Antigravity's native `schedule` tool (`IsDaemon`, `MaxIterations`) or `manage_task` (`list`/`kill`). Lines 33-49 govern caller subroutine overrides; lines 90-104 (default prompt) and lines 125-147 (wake step 5) already enforce recording scheduler identity + cancellation method in the note and executing cancel + inactivity readback on terminal state, cap, or deadline.
- `skills/1-hourly/8-minutes/SKILL.md:8,25-27,35,41`: composes `handsfree` (line 8), records scheduler identity and cancellation method in `temp/8-minutes-...md` (line 25), specifies Launch step 3 host-qualification rules inline (line 26), re-reads the note after compaction (line 27), and cancels + verifies inactivity on terminal state, user stop, cap 20, or 168-minute deadline (lines 35, 41).
- Sibling callers inspected and verified unchanged:
  - `skills/2-daily/todo-list/SKILL.md:28,35-36,87-117`: delegates all scheduler capability checks, creation, active-job readback, and teardown to `handsfree` (lines 89-91); tier selection explicitly decides from live capability, never app name alone (line 28). Inherits the Antigravity fix automatically via `handsfree`.
  - `skills/2-daily/advance/SKILL.md:184-186`: delegates scheduling ownership to `handsfree`. Inherits automatically.
  - `skills/2-daily/flywheel/SKILL.md:163,270`: delegates bounded timer fallback to `handsfree`. Inherits automatically.
  - `skills/1-hourly/relay/SKILL.md:186-207` and `skills/1-hourly/relay-xyz/SKILL.md:569-616`: Claude Code `/loop` / `CronCreate` / `CronList` / `CronDelete` / `ScheduleWakeup` recipes only; not Antigravity `schedule`.
  - `skills/3-weekly/task-sync/SKILL.md:407-470`: desktop/cloud scheduled task + ZCode heartbeat; not Antigravity same-conversation `schedule`.
- Tests & CI routing:
  - `git grep -n '8-minutes\|handsfree' test/ utils/ validate.sh` returned zero matches; no test pins their text.
  - `utils/ci-route.sh:63-71`: `skills/1-hourly/handsfree/SKILL.md`, `skills/1-hourly/8-minutes/SKILL.md`, `PROJECT/*`, `relay-system/*`, `TESTS-RESULTS/*`, `releases.db`, and `releases.sql` classify as `route=docs` / `tier=1`.
- Prior-art scan (`utils/py/prior_art_recon.py` + `gh issue/pr list`): no existing issue or PR addresses Antigravity `schedule` `IsDaemon: true`. Open `#1887` (8-minutes factory compaction / unarmed wording) and `#1889` (Kimi/T3 scheduling) are distinct scopes and untouched here.
- `LESSONS-LEARNED.md:307`: checked frontmatter `description` loader limit cue (1,024 chars / 150 words). Neither skill's frontmatter `description` is modified; both will still be measured as part of verification.

**Triangulate card (Step 4):**
- `SUBJECT:` Require `IsDaemon: true` + finite `MaxIterations` + explicit `manage_task(kill)` & readback on Antigravity's `schedule` host in `handsfree` and `8-minutes`.
- `CELL:` reversible x crossing -> floor: `recon-lite + falsify`
- `GROUND:` `skills/1-hourly/handsfree/SKILL.md:50-76,90-147`; `skills/1-hourly/8-minutes/SKILL.md:8,25-27,35,41`; sibling callers read (`todo-list:28,35-36,87-117`, `advance:184-186`, `flywheel:163,270`, `relay:186-207`, `relay-xyz:569-616`, `task-sync:407-470`); zero test matches; `utils/ci-route.sh:63-71` (`docs/tier1`).
- `FALSIFY:` Tested two load-bearing beliefs: (1) editing only `handsfree` leaves `/8-minutes` Launch step 3 missing the Antigravity-specific guard where the live failure occurred — mitigated by adding a DRY cross-referenced clause in `8-minutes` Launch step 3; (2) `IsDaemon: true` without a host-side cap could leak if kill fails — mitigated by requiring finite `MaxIterations` paired with `IsDaemon: true`, explicit `manage_task(Action="kill")` + `manage_task(Action="list")` readback, and fail-closed unarmed fallback if unsupported.
- `SMALLEST:` Extend `handsfree/SKILL.md` Start step 3 Antigravity bullet + add one DRY clause in `8-minutes/SKILL.md` Launch step 3 — skipped: editing `todo-list`/`advance`/`flywheel` (they already delegate to `handsfree`), add when a caller introduces host-specific overrides that contradict `handsfree`.
- `UNKNOWNS:` Whether future Antigravity desktop/CLI builds expose identical `schedule`/`manage_task` parameter names — mitigated by preserving the existing live create/readback/cancel check and fail-closed unarmed outcome when unavailable.

**SWE rubric:** Extends the existing canonical scheduling owner (`handsfree`) and its direct caller (`8-minutes`) surgically with zero new subsystems, scripts, dependencies, or test suites.

## Rating

PRS rating persisted via `releases_app.py roadmap pickup` (`rmi-01MA00PGS8S4T64E3T55GW61NG`, read back): **`rated 70/65/50/90`** (`calc=275`, no operator override).
- `pri: 70` — Directly requested by operator with live ground-truth failure on Antigravity ACP; breaks recurring supervision on any follow-up user message; cheap, safe fix.
- `sev: 65` — Silent cancellation of an armed recurring watch with zero chat notice stalls supervision until noticed; no data loss or corruption; recoverable by re-arming with `IsDaemon: true`.
- `appeal: 50` — Neutral default (no operator score supplied).
- `effort: 90` — Small, reversible wording-only update across two `SKILL.md` files plus manual walkthroughs/red controls and relay QA.
- **Recurrence windows:** `2026-12-03..2026-12-16` (1 distinct Antigravity `schedule` incident: `#1940`; `#1887` and `#1889` are distinct scopes) vs `2026-11-19..2026-12-02` (0 incidents; `/8-minutes` landed 2026-12-08 in `#1879`). Trend: **unknown / newly observed** (limited history on Antigravity ACP).

## Acceptance and bounded verification

**Acceptance criteria:**
1. **`skills/1-hourly/handsfree/SKILL.md` (Start step 3, Antigravity bullet):**
   - Explicitly requires `IsDaemon: true` paired with a finite `MaxIterations` matching the recorded wake cap (default `18` for standalone handsfree, or caller override cap) when using Antigravity's native `schedule` tool (e.g., Antigravity ACP / T3 Code).
   - Explicitly forbids both leaving `IsDaemon: false` (default, turn-scoped, silently cancelled when follow-up user steering interrupts the waiting turn) and arming an unbounded `IsDaemon: true` job without finite `MaxIterations`.
   - Requires verifying creation receipt and active-job readback via `manage_task(Action="list")` confirming the job is active with `isDaemon: true`, and recording `TaskId` and `manage_task(Action="kill", TaskId=...)` in the resume note.
   - Requires explicit cancellation via `manage_task(Action="kill", TaskId=...)` plus `manage_task(Action="list")` inactivity readback on terminal state, wake cap, or hard deadline (and if `IsDaemon: true` + finite `MaxIterations` + `manage_task` readback/kill cannot be verified, cancel any created job and leave the wake unarmed).
   - Preserves existing live same-conversation capability checks for Antigravity `/schedule` / Schedule UI / Antigravity CLI / Gemini CLI and project-scheduled-task exclusions.
2. **`skills/1-hourly/8-minutes/SKILL.md` (Launch step 3):**
   - Explicitly aligns with `handsfree`'s Antigravity `schedule` daemon contract: arm with `IsDaemon: true` paired with finite `MaxIterations` (at most `20`, never omitted or left at `IsDaemon: false`), verify active readback with `isDaemon: true` via `manage_task(Action="list")`, record `TaskId` and `manage_task(Action="kill", TaskId=...)` in the note, and explicitly cancel via `manage_task(Action="kill", TaskId=...)` plus inactivity readback on terminal state, wake cap, or deadline (leaving the job unarmed per the Unarmed outcome if the host cannot satisfy these requirements).
   - Preserves all existing `/8-minutes` contracts: `*/8 * * * *` / exact 8-minute cadence, 20-wake cap, 168-minute hard deadline, busy-tick coalescing, opt-in factory mode, unarmed outcome, closing `Next:` line, and retirement safety boundaries.
3. **Safety & scope preservation:**
   - No widened execution authority, no weakened wake caps/deadlines, no loosened cancellation contracts, no edits to sibling callers (`todo-list`, `advance`, `flywheel`) beyond verified inheritance via `handsfree`.
   - Frontmatter `description` on both edited skills remains unchanged and within 1,024 chars / 150 words.
4. **Bounded verification & test non-scope (GH-831):**
   - **Test non-scope:** No new `test/` suite, `validate.sh` registry entry, hook, or synthetic runner (forbidden by `AGENTS.md` *No new tests*, GH-831).
   - **Main smoke (instruction walkthrough):** Arming `/8-minutes` (`CronExpression: "*/8 * * * *"`, `IsDaemon: true`, `MaxIterations: 20`) and standalone `/handsfree` (`IsDaemon: true`, `MaxIterations: 18`) on Antigravity's native `schedule` host, verifying `manage_task(Action="list")` shows `isDaemon: true`, recording `TaskId` + `manage_task(Action="kill", TaskId=...)` in the note, surviving a follow-up user steering turn, and terminating via `manage_task(Action="kill", TaskId=...)` + `manage_task(Action="list")` inactivity readback on terminal state / cap / deadline.
   - **Adjacent smoke (instruction walkthroughs):** (a) Caller override (e.g., `/todo-list` `10 x 10m` delegating to `handsfree` -> `IsDaemon: true`, `MaxIterations: 10`); (b) Host lacking `IsDaemon: true` / `MaxIterations` / `manage_task` readback or kill -> cancel any created job, verify inactivity, leave unarmed (`UNARMED` in `/8-minutes`); (c) `/8-minutes factory` reusing an owner job -> unchanged owner-cancellation rule applies.
   - **Controlled red controls (witnessed before/after):** Replay acceptance checks against the pre-fix baseline (`592b0d23e94162a1e3269b8e3d0e2804cb36e9fb`) and against an in-memory removal of the added clauses (asserting nonempty inputs first); confirm both fail to require `IsDaemon: true`, finite `MaxIterations`, `isDaemon: true` readback, and `manage_task(Action="kill")` cancellation, while the patched files pass.
   - **Retained evidence:** Commit walkthroughs, red-control outputs, frontmatter-limit check, and `provenance.jsonl` under `TESTS-RESULTS/2026-12-16+GH-1940/`.
   - **Repo gates:** `python3 utils/py/releases_app.py check`, `utils/pdda/pdda.sh run`, `bash test/gh308-frozen-twin-guard.sh --check --staged`, and `utils/ci-route.sh` classification + push from a separate disposable full clone with verified `githooks/install.sh --check` and intact clone identity.

## Ordered implementation and verification

1. Commit this plan and PRS intake (`PROJECT/2-WORKING/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md`, `releases.db`, `releases.sql`) on branch `fix/XYZ-forge-gh1940-antigravity-schedule-daemon-2026-12-16` -> expect clean `releases check` and `utils/pdda/pdda.sh run`.
2. Run independent Codex plan QA (`relay-automation/new-relay.sh` + `relay-drive.sh --review-once` with paraphrase-first comprehension) -> expect attested `STATUS: Approved` (`VERDICT: PASS`) in `relay-system/2026-12-16/gh1940-plan.codex.md` before any implementation write.
3. Admit the owned PRS row (`python3 utils/py/releases_app.py roadmap update --gid rmi-01MA00PGS8S4T64E3T55GW61NG --accepted-start`) and book the manual implementation attempt (`gate_receipt.py attempt-start` against the maintained primary) -> expect verified admission and nonempty `XYZ_ATTEMPT_CONTEXT`.
4. Edit `skills/1-hourly/handsfree/SKILL.md` (Start step 3 Antigravity bullet) and `skills/1-hourly/8-minutes/SKILL.md` (Launch step 3 Antigravity clause) per the approved plan -> expect surgical diff limited to those two skill files with unchanged frontmatter descriptions.
5. Run baseline/clause-removal red controls, main + adjacent instruction walkthroughs, and frontmatter length checks; record results and `provenance.jsonl` under `TESTS-RESULTS/2026-12-16+GH-1940/` -> expect red controls fail pre-fix and pass post-fix, and `utils/pdda/pdda.sh run` + `releases check` clean.
6. Commit the implementation + evidence checkpoint and run final independent Codex relay QA (`relay-system/2026-12-16/gh1940-final.codex.md`) -> expect attested `STATUS: Approved` (`VERDICT: PASS`) covering the whole of #1940.
7. Qualify the exact approved commit via `utils/ci-route.sh`, verify `githooks/install.sh --check`, push from a separate disposable full clone with the booked attempt context, finish the attempt (`attempt-finish --outcome completed`), open the PR to `development`, link it via `link_pull_request`, audit/retire safe checkouts, and post the `#1940` closeout comment -> expect ready PR on `development` with verified head SHA and truthful checkout audit.

## Checkout manifest and handoff

Private manifest task ID: `GH-1940-start-task` (stored outside checkouts in session handoff scratch). Public records and GitHub comments use task-relative labels only; absolute paths stay in private handoff state. Protected primary remains untouched.

## Lessons Learned (For Future Agents)

Candidate lesson: on Antigravity's native `schedule` host, default `IsDaemon: false` crons cancel on follow-up user steering, so bounded daemon crons require `IsDaemon: true` + finite `MaxIterations` + explicit `manage_task(Action="kill")` and readback. Edit verdicts for `skills/1-hourly/handsfree/SKILL.md` and `skills/1-hourly/8-minutes/SKILL.md`: `confounded` / pre-landing (motivated by one live incident, post-edit verified via instruction walkthroughs and red controls rather than post-deploy live runs). Final `LESSONS-LEARNED.md` disposition: `NO_ENTRY`.
