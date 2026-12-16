# GH-1940 manual instruction walkthroughs and red controls

Checked implementation commit `6ae0ba4625c807bd79af6650ca851f47b08aac02` against baseline `592b0d23e94162a1e3269b8e3d0e2804cb36e9fb`:
- `skills/1-hourly/handsfree/SKILL.md` blob `2f85992f72531c804a211a240ff1fbec0a779d9f`
- `skills/1-hourly/8-minutes/SKILL.md` blob `73ca8ff2668cb6e5661527ca1b34eb1595ab0827`

These are instruction-level dispositions and deterministic text-predicate checks (`red-control.log`), not live scheduler runtime tests. No timer was created or cancelled during this verification run. The live ground-truth incident that motivated #1940 was observed separately on 2026-12-16 in T3 Code via the Antigravity ACP harness (documented in issue #1940 and `PROJECT/2-WORKING/GH-1940-ANTIGRAVITY-SCHEDULE-DAEMON.md`).

## Main path (instruction walkthrough)

1. **Standalone `/handsfree` on Antigravity native `schedule` host:**
   - Start step 2 creates `temp/handsfree-2026-12-16-<token>.md` with cadence 10 minutes, cap 18 wakes, hard deadline `start + 3 hours`.
   - Start step 3 (Antigravity bullet) requires arming `schedule` with `IsDaemon: true` paired with `MaxIterations: 18` (explicitly rejecting `IsDaemon: false` default and unbounded `IsDaemon: true`).
   - Active-job readback via `manage_task(Action="list")` confirms the job is active with `isDaemon: true`.
   - The note records `TaskId` and `manage_task(Action="kill", TaskId=...)` as the cancellation method.
   - A normal follow-up operator steering message arrives; because the job is daemon-scoped (`isDaemon: true`), it is not silently cancelled by turn interruption.
   - On completion, user stop, wake 18, or 3-hour hard deadline, wake step 5 marks the note terminal, executes `manage_task(Action="kill", TaskId=...)`, and verifies inactivity via `manage_task(Action="list")`.
2. **`/8-minutes` on Antigravity native `schedule` host:**
   - Launch step 2 creates `temp/8-minutes-2026-12-16-<token>.md` with cap 20 and deadline `<= 168 minutes`.
   - Launch step 3 invokes `handsfree` and enforces the Antigravity daemon contract: `CronExpression: "*/8 * * * *"`, `IsDaemon: true`, finite `MaxIterations: 20` (never omitted or `IsDaemon: false`), `manage_task(Action="list")` readback confirming `isDaemon: true`, and recording `TaskId` + `manage_task(Action="kill", TaskId=...)` in the note.
   - On terminal state, user stop, wake 20, or 168-minute deadline, Bounded wake prompt / step 5 marks the note terminal, cancels via `manage_task(Action="kill", TaskId=...)`, and verifies inactivity via `manage_task(Action="list")`.

## Adjacent paths (instruction walkthroughs)

| Fictional input / variation | Observed instruction disposition |
|---|---|
| `/todo-list` (`10 x 10m`) delegating to `handsfree` on Antigravity `schedule` host | Inherits `handsfree` Start step 3: arms with `IsDaemon: true` + `MaxIterations: 10`, verifies `isDaemon: true` on `manage_task(Action="list")`, records `TaskId` + `manage_task(Action="kill", TaskId=...)`, and cancels + verifies inactivity at completion/cap/100m deadline. |
| Agent attempts `schedule` with `IsDaemon: false` (default) | Rejected by both `handsfree` Start step 3 and `8-minutes` Launch step 3 as non-qualifying (turn-scoped cron silently cancels on follow-up user steering). |
| Agent attempts `schedule` with `IsDaemon: true` and no `MaxIterations` | Rejected by both `handsfree` Start step 3 ("never arm an unbounded `IsDaemon: true` job without `MaxIterations`") and `8-minutes` Launch step 3 ("finite `MaxIterations` (at most 20, never omitted...)"). |
| Antigravity host lacks `IsDaemon: true`, finite `MaxIterations`, or `manage_task` readback/kill | Fail closed: cancel any created job (and verify inactivity) and leave the wake unarmed (`UNARMED — no wake will fire in this conversation: ...` + one bounded pass + terminal `unarmed` note in `/8-minutes`). |
| `/8-minutes factory` reusing an existing owner job | Launch step 3 explicitly preserves the Opt-in factory observation rule: reused owner job keeps owner cancellation; observer marks only its own note terminal and does not kill the shared owner job. |
| Antigravity desktop `/schedule` UI or Antigravity CLI / Gemini CLI surface | Preserved live same-conversation create/readback/cancel check; project scheduled tasks do not qualify; capability is never inferred from another surface. |
| Frontmatter loader limits (`LESSONS-LEARNED.md:307`) | Both frontmatter `description` fields are unchanged from `592b0d23e94162a1e3269b8e3d0e2804cb36e9fb`: `handsfree` 377/1024 chars (60/150 words), `8-minutes` 297/1024 chars (42/150 words). |

## Witnessed red controls (`red-control.log`)

Nonempty extraction asserted before every check:
- Pre-fix baseline `handsfree@592b0d23`: **2/9** checks pass (all 7 new Antigravity daemon/cap/readback/kill predicates FAIL; existing fail-closed and `/schedule`/CLI preservation PASS).
- In-memory clause-removed `handsfree`: **2/9** checks pass (same 7 predicates FAIL).
- Patched candidate `handsfree@6ae0ba46`: **9/9** checks PASS.
- Pre-fix baseline `8-minutes@592b0d23`: **2/9** checks pass (all 7 new Antigravity daemon/cap/readback/kill/owner-exception predicates FAIL; existing cap-20 and cadence/deadline checks PASS).
- In-memory clause-removed `8-minutes`: **2/9** checks pass (same 7 predicates FAIL).
- Patched candidate `8-minutes@6ae0ba46`: **9/9** checks PASS.
- `utils/ci-route.sh pull_request` on the complete changed-path set: `route=docs`, `tier=1`, `pdda_needed=true`, `full_required=false`.
- Raw `git diff --name-status`, complete skill diff vs base, blob hashes, `ci-route.sh`, and `releases_app.py check` output retained in `TESTS-RESULTS/2026-12-16+GH-1940/revision-diff.log`.
