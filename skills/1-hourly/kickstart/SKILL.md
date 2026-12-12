---
name: kickstart
description: >-
  Codify the operator's assisted factory pattern: an observer/session-recovery parent
  session delegates the actual outer loop to one child session, composing Flywheel,
  Conveyor, and Jog with bounded evidence-backed adaptation and session recovery. Use
  for "kickstart", "start the factory outer loop", "kickstart daily goals", or when
  coordinating an observer-led outer loop.
---

# Kickstart — observer-led outer-loop child with bounded session recovery

Codify the operator's assisted factory pattern: invoking `kickstart` creates an
observer/session-recovery parent session that delegates the actual outer loop to
exactly one child session. The parent maintains supervision until the operator
explicitly approves a less-supervised mode based on evidence.

This skill composes existing Forge primitives — [Flywheel](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/flywheel/SKILL.md),
[Conveyor](../conveyor/SKILL.md), and [Jog](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/jog/SKILL.md) — alongside
native host delegation and completion events. It introduces no new queue, runtime
scheduler, database schema, daemon, or test suite.

---

## 1. Disjoint Parent vs Child Responsibilities

Kickstart enforces a strict, non-overlapping separation of duties between the parent
session and the single delegated outer-loop child session. There are never competing writers.

### Parent (Observer & Session Recovery)
1. **Intake Resolution:** Resolves target repository, raw daily-goals requests, selected
   scope/holds, exact execution mode, provider/subscription preferences, and existing budgets.
2. **Queue and Authority:** Builds the queue with
   `python3 skills/1-hourly/kickstart/scripts/build_queue.py --repo-root . --out <queue file> --save-inputs <capture folder>`
   (pass `--other-session` and `--needs-operator` for the holds resolved in step 1). The capture folder is new or
   empty, inside the run folder ([Flywheel's work directory placement](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/flywheel/SKILL.md#work-directory-placement-gh-1803)),
   and holds the run's inputs for an offline replay (`replay.json`
   carries the command); it is local evidence, cited by hash, and holds issue and PR bodies and comments, so it is
   written owner-only, inherited access entries cleared, and is not committed unreviewed. `--out` overwrites
   its target and the output carries no v1 headers (`build_queue.py:366-371,638-641`), so a new run
   record is the two v1 headers followed by that output, built once as in
   [section 6, step 2](#6-start-and-resume-recipe-ol-17); a resume never rebuilds over an existing
   record. The parent records the operator's authority grant in the printed Authority block of that
   run record, then dispatches.
   A resumed session re-reads the grant there instead of asking again. The printed Authority block
   bakes in the run defaults (KS-03) so mid-run amendments are not needed for these classes:
   - **CodeRabbit advisory (U5):** merge requires current-head review with no open Major, OR 30 min
     elapsed since a `@coderabbitai review` request on the **current head** with no review; reviews
     are re-read immediately before merge, the timeout path is recorded as `advisory not received;
     predeclared waiver used` (never as reviewed/approved), and any posted Major blocks until fixed
     or answered.
   - **Fail-closed decision defaults (KS-11):** round cap requires explicit independent reviewer
     approval of the final head (Minor/nit deferral only when explicitly tagged and accepted by the
     reviewer, never auto-accepted on gate/hook/containment/schema/kernel/Costly `full_required`
     surfaces, and never claiming `Approved` beyond what the reviewer stated; otherwise park);
     forecast conflict hubs route to a separate recorded batch; KS-02 decision comments apply only
     when authored by `--owner`, applicable, and not superseded.
   - **Quota fallback:** switch the reviewer seat to `agy` (recording the actual model) ONLY when
     the stop reason verbatim states quota; if both providers are capped, park.
   - **Flywheel per-PR approval:** once granted by the operator, this block satisfies Flywheel's
     per-PR merge approval step (`skills/2-daily/flywheel/SKILL.md:109-120`) for `--owner` PRs while
     preserving full-SHA `--prs N@<approved-full-sha>` pin verification before `--execute`.
   - **Live-repo runs (#1328 R9):** a Flywheel run on a live repository is built with
     `--handoff-only` (section 6, step 2.5): its grant has no merge class, so the CodeRabbit and Flywheel
     per-PR approval defaults above apply only to the receiving side and the controlled landing test.
   The script's ordering is a
   closed list, first match wins: own clean (confirmed `MERGEABLE`) PRs, own conflicting or
   failing PRs, own behind or not-yet-`MERGEABLE` PRs as one merge-cleanup batch, drafts (finish
   or close; a draft stays a draft even when it also conflicts), small bug issues, operator-decided
   proceed issues (released by a latest `--owner` comment whose first non-empty line starts with
   `Operator decision`, never falling into unclassified), docs issues, stale merge-batch and
   inventory issues (verify, then close), operator-decided close issues (`Operator decision: close`
   — child verifies acceptance on `origin/development` and closes citing the commit), refactors
   gated on a named predecessor, final QA. Held PRs, other authors' PRs, decision-needed (unless
   released by `--owner`), `Operator decision: hold` overrides, issues with a `status:held` label,
   body `HELD:` marker, `Blocked by #N`, or open/active-gating `after #N` (fail-closed across all
   issue types, not overridden by an operator decision comment), other-session-owned and
   unclassified items go to Needs-operator, and so does any PR whose closing keywords name a
   parked issue: merging it would close an issue the run may not close.
   Under #1328 R9 the merge-cleanup batch, forecast and conflict-hub routes in this step serve only the receiving
   side and the controlled landing test: the parent follows the `--handoff-only` queue lines, which assess each own
   PR individually, and KS-11b, which reports a PR still conflicting after its one refresh `NOT VIABLE AT B`.
3. **Child Dispatch:** Records one child owner and durable handoff pointer, then starts
   the outer-loop child through the host's supported delegation mechanism (`delegate_task`
   or platform native delegate). Never starts multiple competing child sessions.
4. **Passive Observation:** Observes native completion events, questions, or completion
   watches. Does not poll a running delegate or PR (`task_status`, `sleep` loops, `Monitor`,
   `ScheduleWakeup`).
5. **Unsupported Host Guard:** If host capabilities do not support the required delegation
   mechanism or completion event/watch, the parent reports the missing capability explicitly,
   leaves a resumable handoff with pending state and next owner, and halts. It never pretends,
   starts a background daemon/cron, or falls back to direct unassisted execution.
6. **Session Recovery:** On session drops, interruptions, pauses, or stops, verifies stopped
   ownership across the child session and any child-spawned builders/writers before any
   redispatch. Unknown or live ownership holds; never retries an unknown outcome. Preserves
   original deadlines, attempt counters, and authority.
7. **Bounded Assisted Repair:** Performs explicit, bounded parent repair when needed, and
   reports assisted versus unattended operation truthfully.
8. **Authority Boundary:** Merging `--owner` PRs requires the operator's recorded grant in the
   run record's Authority block (step 2). Never merges anyone else's PR, deploys code, or updates
   installed skills without explicit separate operator authorization. Under #1328 R9 there is no
   merge grant: the run ends at the section 6, Step 4b handoff and merges nothing.

### Child (Outer-Loop Executor)
1. **Skill Composition:** Composes existing skills — Conveyor for raw intake and preparation,
   Flywheel for adaptive loop execution, Jog for serial execution and recovery, start-task
   for task execution, and relay-xyz for independent QA. Does not start another supervisor hierarchy.
2. **Execution & Evidence:** Drives normal task dispatch, build, test, review, and evidence
   collection within the assigned budgets.
3. **Execution Owner Semantics:** Follows the selected execution owner's exact continuation
   and stop semantics. On task-local holds, advances independent eligible ready work only
   when authorized by that owner's rules (e.g. Jog GH-1400 wake permits continuing after a
   newly approved published PR or a validated exit 5 pre-advance-failed receipt, but halts on
   readiness refusal, lock contention, guard-killed gate, crash, missing/mismatched receipt,
   or clone ledger change).
4. **Shared Unsafe Stops:** On shared unsafe conditions (lock contention, git safety
   violations, ledger drift, exhausted global budget) or owner-mandated stops, halts dispatch
   immediately, leaves a resumable checkpoint with observed evidence, and reports to parent.
5. **Pre-Handback Final-QA Staleness Gate & Autonomous Re-Run (KS-13 / GH-1557):** Before handing
   back on Normal Completion, the child fetches `origin/development` in `LANDING_CLONE` and queries
   `python3 skills/1-hourly/kickstart/scripts/kickstart_status.py --record <run-record> --development-head $(git -C <LANDING_CLONE> rev-parse origin/development) --skip-prs --json`,
   following one reconciled decision table:
   - `handback_allowed == true` (`status == "fresh"`, or `status == "missing"` with 0 landings in
     the run -> `handback-ready` / `handback-ready-no-landings`): proceed to handback.
   - `rerun_required == true` (`status == "stale"` due to any landing recorded after the last
     canonical `GATE: final-QA`, red verdict, or verified `origin/development` drift; or
     `status == "missing"` with >=1 landings -> `rerun-final-qa` / `run-final-qa`): **autonomously**
     run/re-run final QA (tier 1 + full disposable-clone gate on the verified `origin/development`
     tip, backgrounded in full) **without waiting for the parent or operator to ask**. Record
     `GATE: final-QA <tested-sha> full <Ns> green` via `run_record.py append` ONLY after both
     checks succeed, then **re-fetch and re-verify the current `origin/development` head AFTER QA
     completes** and re-run `kickstart_status.py` so any landing that occurred during QA cannot be
     certified using a stale head. If the re-run fails, record `GATE: final-QA <tested-sha> full
     <Ns> red`, keep `handback_allowed == false`, do NOT claim Normal Completion, and hand back with
     the failure evidence within run budgets.
   - `status == "unknown"` (`handback_allowed == false`, `rerun_required == false` ->
     `verify-development-head`): fetch/verify live `origin/development` head and reassess; if remote
     head verification fails, hold handback and never claim Normal Completion.
   Under #1328 R9 the run lands nothing: a `stale` caused only by other maintainers moving
   `origin/development` is not a re-run trigger, because the section 6, Step 4b handoff records the base it
   was verified against and promises nothing about a later one.
6. **Long Operations (Background-Only Execution, KS-07):** `merge-cleanup --execute` and every full
   classified gate (`./validate.sh`, full-route pre-push or disposable-clone gates) MUST launch
   through the host's native background execution mechanism and wait via native completion
   notification (no polling loops, no `sleep`, no custom guard or runner wrapper). Foreground
   execution of these operations is forbidden; if the host lacks native background execution and
   completion notification that survives >10 minutes (for example, hosts whose background command
   tool enforces a hard 600s wall-clock kill), halt under Transition 3 (Shared Unsafe Stop) rather
   than falling back to foreground execution or mislabeling a fixed-time timer as a completion
   notification. Qualification boundaries: controlled/disposable-clone checks verify
   foreground-timeout kill versus host-native background completion without manufacturing
   production incidents (U8), while full run-2 acceptance additionally requires at least one real
   run-2 operation exceeding 10 minutes completing in the background with its result consumed
   exactly once (U7 — uncredited until run 2). Under #1328 R9 a run starts no landing
   `merge-cleanup --execute`; the rule still governs its full gates and the retirement-only
   `--retire-published-pr --execute` of Transition 1.

### Unambiguous Landing Path & Exit-Code Handling (KS-09, U10)
Under #1328 R9 a Flywheel run on a live repository runs none of the landing commands below; they are the
reference for the receiving side and the controlled landing test, and `LANDING_CLONE` stays pinned because it
is the Jog primary (section 6, step 1) and because Transition 1's retirement-only `--retire-published-pr` still
passes `--primary <LANDING_CLONE>`.
- **Single Pinned `LANDING_CLONE:`:** The run record (`## 1a. Run Record Contract (v1)`) declares
  exactly one `LANDING_CLONE: <path>` header for the entire run. Every `merge_cleanup.py`
  invocation (`--execute`, `--reconcile-pr`, `--record-sweep`, `--retire-published-pr`) MUST pass
  `--primary <LANDING_CLONE>`. Never create or switch to a second landing clone mid-run, and
  never write to the user's primary checkout unless it was explicitly pinned as `LANDING_CLONE`.
  If an existing Jog primary pin conflicts with `LANDING_CLONE` (`--primary differs from the pinned
  Jog primary`, `merge_cleanup.py:3102-3121`, exit `2`), resolve the pin explicitly before launch rather
  than switching primaries mid-run. The pin must be `LANDING_CLONE` itself, because the post-merge Jog
  step calls `jog land`, which requires the pinned primary (`jog_run.py:1576-1584`).
  Task builds NEVER write to `LANDING_CLONE`. Status, recovery, and audit tools read attempt
  records ONLY from `<LANDING_CLONE>/.tick/merge-cleanup/` so the 2-repair ceiling cannot be
  reset by switching clones.
- **Per-Merge Durability (No Deferred Reconciliation):** `merge-cleanup` runs post-merge
  reconciliation after EACH verified remote merge (`merge-cleanup/SKILL.md:402-405`); do NOT defer
  reconciliation to the end of a batch. One post-batch sweep runs at the end.
- **Exit 4 (`landed, QA pending`):** When `merge_cleanup.py` exits `4` under a
  `qualification.full_suite=promotion` policy, first confirm the pending batch record is the
  intended batch and preserve any real findings if a sweep ran, then follow
  [section 6, step 6.3](#6-start-and-resume-recipe-ol-17) before recording any verdict. A `deferred`
  (or `findings`) verdict covers the landed PRs and ends the batch's QA-pending state
  (`batch_record.py:245-247,567-585`), so a batch that will receive a covering hosted `clean` stays
  pending from exit 4 onward, including before the hosted run is dispatched. Record `verdict: deferred`
  (first line, then a non-empty reason citing the deferred promotion-gate policy) with
  `merge_cleanup.py --primary <LANDING_CLONE> --record-sweep <file> --batch <id>` only as a terminal closeout where
  no covering hosted verdict is planned, with `<id>` the record name of the batch this run adopted or opened (the exit-4
  `STATUS:` line prints it; section 6, step 6.3). Exit `0` from `--record-sweep` records receipt of the
  deferred verdict — it is NOT proof of a passing full gate.
- **Active Hosted `wave-reconcile.yml` Run During Local Reconciliation (Child Exit `8` → Wrapper Exit `2`):**
  `wave_reconcile.py` exits `8` when a hosted `wave-reconcile.yml` run is active, while the
  `merge_cleanup.py` wrapper (`run_local_wave_reconcile` → `land_prs` / `--reconcile-pr`) converts
  any nonzero child exit to `False` and exits `2` (`post-merge reconciliation FAILED — stopping
  before the next PR`). Because primary-pin and preflight failures also exit `2`, **never assume
  every exit `2` means `MERGED`**. Always inspect the observed command logs (for child exit `8` /
  active hosted `wave-reconcile.yml` output) AND verify live remote PR state first. When remote
  state confirms the PR is ALREADY `MERGED` with an incomplete local durability checkpoint:
  1. Preserve the `MERGED` PR and its incomplete durability checkpoint; stop further landings
     immediately.
  2. Never pass `--force-local-reconcile` and NEVER re-merge.
  3. Wait via the host's supported background/wakeup mechanism within the original run wall
     deadline until the active hosted `wave-reconcile.yml` run and any promotion quiet window
     finish.
  4. Re-check stopped ownership and live remote PR state, then complete reconciliation via
     `merge_cleanup.py --primary <LANDING_CLONE> --reconcile-pr <N> --execute`.
  5. If the original run wall deadline expires before reconciliation completes, stay in a
     recorded `HOLD` and hand back with observed evidence.

### Batch Planning & 3+ PR Landing Defaults (KS-10, U5/U9)
Under #1328 R9 the run builds no batch, forecast or merge sequence; this section is the receiving side's
and the controlled landing test's reference.
- **Forecast Acquisition & U5 Pin Revalidation:** Before landing a 3+ PR batch, obtain the
  landing forecast from `merge-cleanup`'s dry run with exact `--prs N@<approved-full-sha>,...`.
  A newly ready PR or changed head SHA, integration base, or ordering NEVER silently joins an
  already-forecast batch: refresh pins and re-run the dry-run forecast (for 3+ PRs) or the
  appropriate small-subset check (for 1–2 PRs) whenever membership, order, head SHA, or
  integration base changes.
- **GH-1066 Independent Sequence Review:** Complete the existing GH-1066 independent sequence
  review when the batch is selected (before the first merge, even when splitting into smaller
  passes) AND explicitly reopen affected review whenever batch members, ordering, or the
  integration base change (`merge-cleanup/SKILL.md:299,314-320`).
- **Deterministic Forecast Dispatch Defaults (3+ PR Batches):**
  - *Complete `direct` or `direct in passes` forecast:* execute each approved pass with
    `--landing-plan direct --landing-reason "<reason>"`, refreshing `--prs` full-SHA pins and
    reopening affected sequence review after any base, head, or member change; honor configured
    `qualification.canary_command` and the existing post-batch sweep.
  - *`group` forecast (or conflict hubs):*
    - **3+ PR clean subset:** execute ONLY after a fresh, complete 3+ PR dry-run forecast proves
      that subset folds clean and all hard dependencies are met; record remaining conflict hubs
      as a held separate batch (KS-11b).
    - **1–2 PR clean subset** (below `merge_cleanup.py:3419-3431`'s `len >= 3` forecast threshold):
      NEVER pad with unrelated PRs to reach 3, and NEVER describe independent per-PR dry-run
      output (the command without `--execute`) as proof of a combined fold (`merge_cleanup.py:2634-2648,2735-2759` simulates each
      PR against the unchanged integration base without advancing it):
      - *1-PR singleton:* verify via fresh pinned dry run against current base + hard
        dependencies met + GH-1066 scope check (or HOLD if uncertain).
      - *2-PR pair:* choose one of three supported paths: (i) run disposable-full-clone
        sequential-fold preparation per `merge-cleanup/SKILL.md:308-313`, recording frozen heads,
        integration base, order, and actual clean combined-fold result; (ii) dispatch one
        approved singleton first, then refresh integration base, pins, and affected sequence
        review before considering the second; or (iii) explicitly HOLD the pair with an owner
        and recovery condition. Record remaining conflict hubs as a held separate batch.
  - *Withheld / incomplete forecast (`recommendation: None`):* preserve the diagnostic verbatim
    and use the owner's bounded retry or hold path with **zero dispatch**; NEVER infer a clean
    set or dispatch blindly, even if valid `--landing-plan` arguments could be supplied.

---

## 1a. Run Record Contract (v1)

Every kickstart run record uses the versioned v1 grammar parsed and written by a single
canonical stdlib tool: `skills/1-hourly/kickstart/scripts/run_record.py` (GH-1543 / KS-15).
Downstream status, amendment, recovery, and checkpoint steps read and append through this
contract rather than ad-hoc regexes or unlocked appends.

- **Initialization headers** (required when initializing or migrating a run record to v1):
  - `RUN-RECORD-VERSION: 1` (mandatory; single header, no duplicates)
  - `LANDING_CLONE: <path>` (pinned landing checkout for active runs; single non-empty header)
- **Machine-readable event lines** (optional leading `- ` bullet tolerated):
  - `OPERATOR_AMENDMENT: <ID> <ISO-UTC-TS> <text citing operator turn/comment/decision>`
  - `PARENT_NOTE: <ID> <ISO-UTC-TS> <text>`
  - `INTERVENTION: <ID> <ISO-UTC-TS> <text>`
  - `APPLIED: <ID> → <disposition: applied|superseded|escalated> <action/artifact> [<ISO-UTC-TS>]`
    - *Reserved-word precedence:* if the first token after `→` (or `->`) is lowercase
      `applied`, `superseded`, or `escalated`, it is parsed as the explicit disposition and
      the remaining action/reason must be non-empty (so `APPLIED: OA-1 → escalated` alone is
      invalid). `superseded` must name a declared newer amendment ID (appearing later in the record). Otherwise, compact legacy
      text (`APPLIED: OA-1 → merged #1508`) defaults to `disposition="applied"`.
    - *Progression & unresolved state:* repeated `APPLIED:` lines are allowed only after
      `escalated` (never after terminal `applied` or `superseded`). Amendments with no `APPLIED:`
      line or latest disposition `escalated` remain unresolved until resolved.
  - `GATE: <target> [head <sha>] <route> [<Ns>|(duration not recorded)] <green|red>`
    (also accepts `GATE: final-QA <sha> <route> <verdict> (duration not recorded)`).
  - `BASELINE: <summary>` (optional summary line).
- **Subcommands (`run_record.py`):**
  - `validate <record> [--require-landing-clone] [--json]` — validates v1 grammar and reports
    `unresolved_amendments` and `escalated_amendments`.
  - `check-amendments <record> [--require-landing-clone] [--json]` — strictly read-only pre-landing
    and on-resume gate; exits `0` ONLY when the record parses cleanly and zero unresolved entries
    remain across `OPERATOR_AMENDMENT:`, `PARENT_NOTE:`, and `INTERVENTION:` (exits `2` on any
    pending/escalated entry or parse error).
  - `append <record> --kind <...> ...` — acquires a persistent sibling lock (`<record>.lock`),
    reads and validates the complete candidate record inside the lock, then writes atomically
    via temp file + `fsync` + `os.replace`.
  - `snapshot <record> [--out PATH]` — rejects empty input, normalizes local macOS/Linux
    absolute home-directory paths to `~`, redacts secret tokens, and strips stray XML/tool tags.
  - `checkpoint --record <path> --clone <dir> --primary <dir> --branch <branch> --dest <relpath> [--push]` —
    commits (and optionally pushes without force) a redacted snapshot to a clean, dedicated
    non-integration branch clone confined against `--primary`, `LANDING_CLONE`, and symlink escapes.
    Before publishing a new remote head, `--push` checks the clone's hook installation (GH-1576)
    and reserves a gate attempt on the selected branch in `--primary` (GH-1673).

### Authoritative Amendment Enforcement (KS-06, U2/U11/U12)
- **Single Authoritative Channel:** The run record is the sole authoritative channel for
  mid-run amendments (`OPERATOR_AMENDMENT:` citing the operator turn/comment/decision,
  `PARENT_NOTE:`, and `INTERVENTION:`). Thread or chat messages are at most wake-up signals
  and NEVER satisfy, clear, or supersede a run-record amendment.
- **Explicit Disposition Required:** Every declared entry across all three prefixes carries a
  stable ID and MUST reach an explicit disposition in the run record:
  - `applied` — names the concrete action/artifact taken,
  - `superseded` — names a later declared amendment ID (which itself must reach a terminal
    disposition before the global amendment check clears), or
  - `escalated` — explicitly holds the run (remains blocking until resolved).
- **Mandatory Pre-Landing & On-Resume Gate:** Before every landing and at every session resume,
  run `skills/1-hourly/kickstart/scripts/run_record.py check-amendments <record>`. Any non-zero exit
  (exit `2`) blocks all landings and unrelated work until every unresolved entry is dispositioned.
  Append `APPLIED: <ID> → <disposition> <action/artifact>` BEFORE executing the affected action.
- **Two Crash-Window Recovery Rules on Resume:**
  1. *Window A (crash after chat/wake acknowledgement, before `APPLIED:` is persisted):*
     `run_record.py check-amendments` exits `2` on resume and blocks landings and unrelated work
     until a valid disposition is persisted to the run record.
  2. *Window B (crash after `APPLIED: <ID> → applied <action/artifact>` is persisted, before the
     affected action's external effect completes):* on resume, before advancing unrelated work,
     reconcile the recorded action/artifact against actual observable state (remote PR/issue state,
     git ref, or saved receipt) per Transition 4 step 3: adopt if verified complete; execute before
     unrelated work if provably unstarted and safe; HOLD without repeating external effects if the
     outcome is uncertain.

---


### Fail-Closed Decision Defaults (KS-11)

When an item hits a decision point during an authorized run, the child applies these deterministic defaults instead of asking the operator or guessing:

- **(a) Relay Round Cap (`KS-11a`):** Land ONLY with an independent reviewer's explicit approval covering the exact final head SHA (`reviewed_sha == current_head`). Minor/nit findings may be deferred ONLY when ALL hold:
  1. The reviewer explicitly tagged every deferred finding `Minor`/`nit` AND explicitly accepted the deferral on the current head SHA; AND
  2. Direct inspection of the actual changed files AND change-level reversibility confirms NO gate, hook (e.g., `githooks/*`), containment, schema, kernel, or Costly/irreversible surface is touched; AND
  3. `utils/ci-route.sh` does NOT report `full_required=true`. Treat `full_required=false` conservatively: it NEVER grants permission to defer on a named protected surface (for example, `githooks/pre-push` classifies as `full_required=false` because it is unmapped) or when surface/reversibility classification is unknown (`unknown -> PARK`).
  Any PR landed with reviewer-accepted Minor/nit deferrals MUST state the deferred items explicitly in the PR body and run record and NEVER claim unqualified `Approved` beyond what the reviewer stated. Otherwise, **PARK** the item in `PARKED/` and continue independent work. Under #1328 R9, "land" here reads "report `VIABLE` in the handoff" (section 6, Step 4b, V4).
- **(b) Conflict Hubs (`KS-11b`):** PRs identified as conflict hubs by the `merge-cleanup` landing forecast route to a separate recorded batch rather than stalling clean PRs or asking the operator. Under #1328 R9 the run runs no forecast; a PR still `DIRTY` or `CONFLICTING` after its one refresh is reported `NOT VIABLE AT B` (section 6, Step 4b, V2).
- **(c) Operator Decisions (`KS-11c` / KS-02):** Honor an operator hold release ONLY when authored by `--owner`, applicable to the current issue/head state, and not superseded by a later owner decision or run-record amendment; otherwise keep the item **HELD**.

### Daily-Goals Queue Scoping (`build_queue.py --daily-goals <issue>`, KS-14)

When launching a run scoped to a daily-goals issue, pass `--daily-goals <issue>` (and optionally `--daily-goals-json <file>` for deterministic offline replay) to `skills/1-hourly/kickstart/scripts/build_queue.py`:
- Scopes the execution queue to the items the issue names. When the body has a task list (any `- [ ]` / `- [x]` line, GH-1569), only an unchecked `- [ ]` line admits, and only its FIRST `#N` (or same-repo `owner/repo#N`): later `#N` on that line, checked `- [x]` lines and prose such as an "Out of scope: #N" sentence are not admitted. A body with no task list keeps the prose rule: every unchecked local `#N` / same-repo `owner/repo#N` is admitted. Foreign-repo references like `other/repo#123` are ignored atomically in both modes.
- Lifts the `Daily goals*` out-of-scope filter for that single input issue (omitting it from `Not queued`) and ignores `--since-days` for referenced issues (including folded `(closes #...)` annotations).
- Preserves all U15/KS-02 holds and safety evidence across every closing target of admitted PRs (including unselected/older targets), failing closed on missing/closed daily-goals issues, zero open selections, incomplete PR inputs, or uninspectable closing targets.
- Default invocations without `--daily-goals` remain unchanged.

## 2. Daily-Goal Intake and Preparation Boundary

Raw intake is permitted at invocation, but raw intake alone never confers execution readiness.

1. **Intake Routing:**
   - **Existing Issue / URL:** If input is already an existing GitHub issue or URL, it routes
     directly to [Conveyor](../conveyor/SKILL.md) for preparation.
   - **Raw Prose / Uncaptured Goal:** If input is raw prose, an uncaptured daily goal, or a
     new item without an issue, it must first obtain an issue through the authorized issue-creation
     owner ([idea](../idea/SKILL.md), `gh issue create`, or repo intake SOP) before routing to Conveyor.
2. **Preparation Phase:** Conveyor prepares the capture doc in `PROJECT/1-INBOX/`, scopes the
   change, establishes the Preflight Contract, and applies the Product Release System (PRS)
   rating (`pri/sev/appeal/effort`).
3. **Readiness Gate:** Documentation publication and Jog pickup/admission checks remain
   mandatory prerequisites. Neither raw intake nor issue creation allows skipping straight
   to builder dispatch.

---

## 3. Host Delegation and Event-Driven Observation

The parent starts exactly one outer-loop child session:

1. **Delegation Protocol:**
   - Use the host's native supported delegation mechanism (e.g., T3 Code `delegate_task`,
     Claude Agent delegation, or Codex child thread).
   - Pass the explicit task brief, target repository, selected scope, and remaining budget limits.
   - Isolation uses the repository's standard worktree/clone policy; never create unmanaged
     checkout directories.
2. **Reactive Wakeup (Zero Polling):**
   - Wait on supported completion events or watches.
   - Do not loop on `task_status`, do not invoke shell `sleep` commands, and do not arm redundant
     heartbeat timers while a native delegate is executing.
   - Questions or requests from the child wake the parent for bounded assistance.
3. **Missing Capability Fallback:**
   - When running in an environment without supported child delegation or completion watches,
     record: `status: held`, `reason: missing_host_delegation_capability`, `next_owner: operator`.
   - Leave a resumable handoff record and halt. Do not manufacture an ad-hoc cron or background
     daemon.

---

### Derived Read-Only Status Report (`kickstart_status.py`, GH-1547 / KS-04)

Use `skills/1-hourly/kickstart/scripts/kickstart_status.py --record <path> [--target-root <repo>] [--json]`
for a thin, strictly read-only status snapshot over existing records (never a readiness engine, never
writes refs, `FETCH_HEAD`, objects, or locks):

- **Run record:** parsed via `run_record.py:parse_record`, reporting completed items, current item,
  interventions, record validation errors, and unapplied `OPERATOR_AMENDMENT:` / `PARENT_NOTE:` lines
  (never hidden by legacy parse warnings).
- **Open PRs:** calls `pr_minder.py --json --no-conflict-files --repo-root <target-root>` (or
  `--prs-json` replay) to summarize per-PR `merge_ready` hygiene and blockers.
- **Pinned attempt records (U10):** scans ONLY the run record's pinned `LANDING_CLONE`'s
  `.tick/merge-cleanup/*/pr-*.json` for `in_progress` attempts and pairs each with remote PR state
  (`gh pr view` or `--remote-prs-json`; unavailable -> `unknown`).
- **U3 Liveness:** reports `waiting` | `quiet` | `stale-candidate` | `confirmed-stopped` | `unknown`.
  `confirmed-stopped` requires complete 4-part ownership proof (`owner=stopped`, `lock=clear`,
  `children=stopped`, `sessions=stopped`); log age alone NEVER yields `confirmed-stopped` and NEVER
  authorizes `attempt_record.py finish` or redispatch.
- **Final-QA staleness (KS-13 / GH-1557):** reads canonical `GATE: final-QA <sha> ... green|red`,
  separates actual landings (`MERGED` progress lines — catching multi-SHA lines citing both `qa_sha`
  and a new landing SHA, plus SHA-less later `MERGED` lines — and caller-verified
  `--development-head`) from non-landing task `GATE:` lines, and emits deterministic handback fields
  (`rerun_required`, `handback_allowed`, `latest_landing_sha`, `target_head`, `recommended_action`).
  Handback is allowed ONLY when `handback_allowed == true` (`fresh`, or `missing` with 0 landings);
  `stale` or `missing` with landings requires autonomous child re-run before handback, and `unknown`
  requires verifying the live remote head. Under #1328 R9 a drift-only `stale` with zero landings by the run
  follows the Child step 5 exception instead (section 1).
- **Verbatim stop reason (KS-05 seam):** quotes exclusive `--receipt` / `--run-log` diagnostics, or a
  shared `<harness-root>/.relay-scratch/escalation-reason` ONLY when its own self-contained payload
  carries both matching `--invocation-id` and `reason` (mtime-only and sidecar-only attribution are
  rejected as `unknown / unattributable`).

---

## 4. Lifecycle Handoffs and Session Recovery Protocol

Every state transition leaves durable, verifiable evidence.

```
+-------------------------------------------------------------------------------+
|                                    PARENT                                     |
|  +--------------------+       delegate       +-----------------------------+  |
|  |  Resolve Intake &  | -------------------> |       Passive Observer      |  |
|  |  Record Pointer    |                      | (awaits native completion)  |  |
|  +--------------------+                      +-----------------------------+  |
+-------------------------------------------------------------|-----------------+
                                                              | event / halt
+-------------------------------------------------------------v-----------------+
|                                    CHILD                                      |
|  +-------------------------------------------------------------------------+  |
|  | Outer-Loop Execution: Conveyor -> Flywheel -> Jog -> start-task         |  |
|  +-------------------------------------------------------------------------+  |
|         |                           |                            |            |
|         v (PR ready)                v (task hold)                v (unsafe)   |
|   Normal Completion          Task-Local Hold              Shared Unsafe Stop  |
|   - PR & receipts            - Record evidence/reason     - Halt immediately  |
|   - Hand off to parent       - Follow owner semantics     - Checkpoint state  |
|                                (e.g. Jog GH-1400 wake)    - Report to parent  |
+-------------------------------------------------------------------------------+
```

### Transition 1: Normal Completion
- **Condition:** Child completes the requested batch or daily-goal tasks, runs classified gates,
  commits review receipts, opens ready PRs, completes the execution owner's closeout, AND passes
  the KS-13 pre-handback `kickstart_status.py` staleness gate (`final_qa.handback_allowed == true`:
  `fresh` on freshly verified `origin/development` with 0 later landings, or `missing` with 0
  landings). If `final_qa.rerun_required == true`, the child autonomously re-runs final QA,
  re-verifies `origin/development` after QA completes, and re-checks before handback; on a red
  re-run or unverified remote head (`unknown`), the child holds Normal Completion and hands back
  with failure/hold evidence. Under #1328 R9 the Child step 5 exception applies: a `stale` caused only by
  `origin/development` drift, with a green final-QA line and zero landings by this run, does not block Normal
  Completion; the run proceeds to the section 6, Step 4b handoff (a red verdict or a recorded landing still does).
- **Evidence:** PR URLs, commit SHAs, passing gate logs, canonical `GATE: final-QA` matching the
  final verified `origin/development` head (when landings occurred), and independent review verdicts.
- **Action:** Child returns completion event with summary. Parent inspects results, records
  completion, and presents the deliverable to the operator.
- **Run Closeout Checkout Retirement (GH-1729):** After the KS-13 gate passes and before the completion
  event (under #1328 R9: after the KS-13 gate or its drift-only exception, as order step 5 of section 6, Step 4b,
  once the handback is posted), the child audits every directory in the run's inventory (Flywheel's work directory placement): the recorded `checkpoint`, `publication` and `exec` clones, any other recorded clone and the run folder, and, last, the
  pinned `LANDING_CLONE` when this run created it solely for itself (never an operator-pinned primary, a peer
  clone or an unrecorded path). It follows the
  [flywheel run closeout contract](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/flywheel/SKILL.md#run-closeout-checkout-retirement-gh-1729),
  which owns the retirement route, the `jog-preserved-*` retry-ref disposition and the report. Kickstart adds:
  every `merge_cleanup.py` call keeps `--primary <LANDING_CLONE>` (KS-09) and `--execute` runs in the
  background (KS-07); the landing clone cannot retire itself that way, so it takes the verified-Trash path
  from outside it, only after the final reconcile where the run landed anything and when no batch record, hold or
  `.tick/merge-cleanup/` attempt record is still needed. Under #1328 R9 there is no reconcile; the clone is audited in
  Step 4b's original window with the same checks. Put the `Checkouts retired:` / `Checkouts preserved:` lines in the
  completion event. Preservation does not downgrade Normal Completion; an unaudited run does. Transitions 2
  and 3 retire nothing.

### Transition 2: Task-Local Hold
- **Condition:** An individual task hits a blocker, missing product decision, or local failure.
- **Owner Semantics:** Child strictly obeys the active execution owner's rules:
  - *Jog GH-1400 wake:* continuing independent work is permitted only after a newly approved
    published PR or a validated exit 5 pre-advance-failed receipt whose own gate ran and failed.
    A readiness refusal, lock contention, guard-killed gate, crash, missing/mismatched receipt,
    or clone ledger drift halts the wake immediately.
- **Evidence:** Held task ID, concrete blocker explanation, observed exit code, and designated next owner.
- **Action:** Child records hold evidence in the task record. If owner permits continuation,
  proceeds to next ready task; otherwise halts and hands off to parent.

### Transition 3: Shared Unsafe Stop
- **Condition:** A repository-wide or environment-level safety boundary is triggered: lock contention,
  unregistered writer, git-safety violation, primary ledger drift, exhausted global budget, or
  missing host capability.
- **Evidence:** Concrete violation log, lock file path, divergent ref SHAs, or resource accounting.
- **Action:** Child halts immediately, leaves a resumable checkpoint, and alerts parent. Parent
  assesses the boundary and engages the operator if required.

### Transition 4: Interruption & Session Recovery
When a parent session drops, disconnects, or is reinvoked to recover an in-flight run (under #1328 R9, first
apply the read-only section 6, step 8.6 terminal check; a matching posted handback ends recovery there):

1. **Concrete Evidence Identification:** Returning parent re-reads existing records to identify:
   - Child session / thread ID.
   - PID / lock state.
   - Target execution clone / worktree path.
   - Last recorded milestone and task ID.
   - Last accepted receipt digest.
   - Remaining authorized budgets (wall deadline, max tasks, attempts).
   - Uncertain action records.
2. **Stopped-Ownership Proof:** Parent must verify that the prior child session and any
   child-spawned builders/writers are truly stopped (not paused, detached, or running in background).
   - Live, paused, or unknown ownership strictly refuses replacement.
   - If an owner, builder, or lock state cannot be verified dead, the run holds for operator intervention.
3. **Saved-Result Reconciliation:** Reconcile saved outcomes before dispatch. If a completed result
   exists on disk but was not acknowledged, adopt that result rather than repeating execution.
4. **Supported Recovery Ladder:**
   - `resume` first: reconcile durable state, adopt saved results without spending fresh attempt tokens.
   - `retry-gate`: if the build was approved but the gate failed, re-run only the gate on the same head SHA.
   - `retry-build`: execute a fresh attempt only if the build genuinely needs a fresh bounded attempt
     and attempt budget remains.
   - *Never retry an unknown outcome:* an uncertain build or external mutation holds for operator inspection.
5. **Budget Preservation:** Recovery preserves original deadlines, attempt counters, and authority;
   redispatches only within remaining unexpired budgets.

### Killed-Landing Self-Recovery Protocol (KS-08)
When a landing (`merge-cleanup --execute`) is killed or interrupted mid-flight, the child executes
this fail-closed recovery protocol BEFORE touching any stale attempt record. Under #1328 R9 a run starts no
landing, so this protocol serves the receiving side and the controlled landing test:

1. **Stopped-Ownership Proof (Mandatory First Gate):**
   - Verify the prior landing owner, its lock owner (`<record>.lock` and any repo/driver lock), and
     every associated builder, check, or push subprocess or detached session are truly stopped
     (using the stopped-ownership protocol above). Live, paused, or unknown ownership MUST hold
     immediately without modifying any attempt record or redispatching.
   - Identify the exact coordinator record under the pinned
     `<LANDING_CLONE>/.tick/merge-cleanup/<repo_slug>/pr-<N>.json` and the exact `in_progress`
     attempt index before any `finish` call. Never create or switch to a second landing clone, and
     never delete or reset attempt entries (preserving the 2-repair ceiling).
2. **Remote PR State Check (`gh pr view <N> --json state,headRefOid,mergeCommit`):**
   - **`MERGED` (unreconciled locally):** launch
     `merge_cleanup.py --primary <LANDING_CLONE> --reconcile-pr <N> --integration-branch <original-integration-branch> --execute` (backgrounded),
     passing the exact integration branch used by the interrupted landing. If that integration branch
     cannot be confirmed, HOLD recovery rather than relying on the default branch.
     NEVER run `--resume` or attempt another merge.
   - **`OPEN` with `headRefOid` unchanged** (matching BOTH the original authorized full-SHA pin AND
     the interrupted `in_progress` attempt's `head_sha`):
     1. Record the diagnostic cause (consumes no budget):
        `MERGE_CLEANUP_RECORD=<abs-record-path> python3 skills/2-daily/merge-cleanup/scripts/attempt_record.py note --kind diagnosis --text "<cause>"`
     2. Close the interrupted attempt (preserving its entry and repair count):
        `MERGE_CLEANUP_RECORD=<abs-record-path> python3 skills/2-daily/merge-cleanup/scripts/attempt_record.py finish --index <idx> --outcome aborted-<cause>`
     3. Confirm every PR in the original `--prs` list is still `OPEN` (do NOT run `--resume --execute`
        while any PR in the original `--prs` list is no longer open; reconcile already-merged PRs via
        `--reconcile-pr` with the original `--integration-branch` or HOLD for operator review before
        proceeding) and confirm `repair_count` is preserved and within budget. Check batch ownership before
        launching, not after: `--resume --execute` extends, and can write the landing plan and allowlist into, the batch it
        adopts before it prints `Resuming merge batch <url>` (`merge_cleanup.py:3673-3686`). From the pinned primary's
        batch records (`<LANDING_CLONE>/.tick/merge-cleanup/<repo-slug>/batch-*.json`, newest first;
        `attempt_record.py:49-51`, `batch_record.py:60-61,273-290`), the command adopts the newest unfinished batch whose
        planned PRs overlap the original `--prs`, else the newest QA-pending batch (`batch_record.py:260-269`). Unless that batch is this run's, or when it cannot be determined, HOLD for the
        operator and do not launch; the printed URL only confirms the check. Then launch
        `merge_cleanup.py --primary <LANDING_CLONE> --root <ROOT> --prs <original-authorized-N@full-sha-list> [<original-landing-policy-flags>] --resume --execute`
        (backgrounded), repeating the original run's exact checkout scope (`--prefix` and every `--exclude`) and its
        `TMPDIR` override (section 6, step 6.2); without them the scan falls back to no filters. Never widen the PR
        selection during recovery.
   - **`OPEN` with `headRefOid` changed, `CLOSED`, or remote state/outcome unknown:** HOLD (never
     retry an unknown outcome).
3. **Budget & Repair-Ceiling Preservation:** Recovery preserves original wall deadlines, global
   task budgets, authority bounds, and the 2-repair ceiling across retries.

---

## 5. Verification and Acceptance

1. **Actual Diff Classification:** Run `utils/ci-route.sh` against the final actual diff from
   `development` to determine the applicable route (`docs`, `fast`, or `full`) and test tier.
2. **Applicable Checks:** Execute all applicable classified checks (e.g. `utils/pdda/pdda.sh run`
   for docs route; required tier suites if classified otherwise), reporting any failure or unavailable
   check honestly.
3. **Manual Instruction Walkthrough:** Perform a source-only manual instruction walkthrough of
   the main path (intake -> delegation -> normal completion) and adjacent recovery/hold paths
   (unsupported host stop, task-local hold following owner semantics, session interruption and
   stopped-ownership proof).
4. **Evidence Retention:** Save nonempty walkthrough results and nonempty `provenance.jsonl` under
   `TESTS-RESULTS/<date>+GH-<issue>/`.
5. **Truthful Qualification:** Distinguish instruction-level walkthrough evidence from live
   unattended factory qualification. Live unattended qualification remains a separate milestone.

---

## 6. Start and Resume Recipe (OL-17)

A fresh reader can start, run, land and resume a run from this section alone. It adds no skill, script,
daemon or scheduler: every command below is an existing tool, cited `file:line`. Paths are relative to the
Forge checkout. Abbreviations: **JS** = `skills/2-daily/jog/SKILL.md`, **JR** = `utils/py/jog_run.py`,
**BQ** = `skills/1-hourly/kickstart/scripts/build_queue.py`, **RR** = `skills/1-hourly/kickstart/scripts/run_record.py`,
**MC** = `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, **MS** = `skills/2-daily/merge-cleanup/SKILL.md`,
**BR** = `skills/2-daily/merge-cleanup/scripts/batch_record.py`,
**FS** = `skills/2-daily/flywheel/SKILL.md`. Evidence for the publication steps (3 and 4) is the manual rehearsal
`TESTS-RESULTS/2026-11-28+GH-1688/` (no suite covers `--checkpoint-root`; the rehearsal drives `JogCheckpoint`
and the canonical writers, with a stubbed pre-push hook on a local origin, so the real push gate is not part of it).
Under #1328 R9 a Flywheel run on a live repository stops at Step 4b's handoff and never executes Step 6; landing
belongs to the receiving side (the daily merge plan #1766, merge-cleanup, the operator and the PRs' maintainers).

### Step 1. Clones and pins

Use four separate full clones of the same origin, plus nothing else (a limit on checkouts; the run folder and capture folder are plain folders, not clones). Never reuse the operator's own checkout.
Create each one as a direct child of the maintained primary's parent folder, named `<repo-name>-flywheel-<run>-<role>`,
and enter it in the run's directory inventory when it is created, per
[Flywheel's work directory placement](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/2-daily/flywheel/SKILL.md#work-directory-placement-gh-1803); choose the
run record's path before creating the first one.

| Role | What it is | Rule | Cite |
|---|---|---|---|
| Run clone | the Jog primary and `LANDING_CLONE`; on `development`; runs `jog add`, `jog run`, `merge_cleanup.py` | one clone for all three; never switch it mid-run | JR:1576-1584; MC:3102-3121; `utils/py/harness_paths.py:156-185` |
| Exec clone | `jog run --target-root`; builders and reviewers run here | not the run clone, no ledger changes before dispatch | JR:542-553, 2833-2834; JS:286-288 |
| Publication clone | `jog run --checkpoint-root`; pushes the wake checkpoint ledger | not the run or exec clone; on `development`; clean; gate installed | JR:2525-2529, 2575-2580, 1187-1204, 2825-2834; JS:311-322 |
| Checkpoint clone | `run_record.py checkpoint --clone`; pushes the redacted run record to its own branch | clean; branch is not `development`, `main` or `master` | RR: `checkpoint_record` |

- **Retirement.** At Normal Completion these clones are audited and retired under Transition 1
  (Run Closeout Checkout Retirement, GH-1729); until then they stay, because resume needs them.
- **`LANDING_CLONE:` under #1328 R9.** The run clone still carries the `LANDING_CLONE:` header, because it is the
  Jog primary and `run_record.py validate --require-landing-clone` needs it, but a live-repo run makes no landing,
  reconcile or sweep `merge_cleanup.py` call there; only Transition 1's retirement-only `--retire-published-pr` uses it.
- **Primary pin, clone-local.** Pin the run clone once, from inside it, with a clone-local setting (no `--global`; the
  pin lookup reads local or global config):
  `key="$(PYTHONPATH=utils/py python3 -c 'from harness_paths import primary_config_key; print(primary_config_key("."))')"; git config "$key" "$PWD"`
  (`utils/py/harness_paths.py:156-170`; JS:277-279). Jog and merge-cleanup then refuse any other path.
- **Hooks.** In every clone that pushes (run, publication, checkpoint), run `bash githooks/install.sh` then
  `bash githooks/install.sh --check`; a clone without the gate refuses the push (`githooks/install.sh:62-85`;
  JR:1187-1204; RR: `_require_gate_wired`). Never use `--no-verify` or `XYZ_SKIP_PREPUSH`.

### Step 2. Start from the daily-goals issue and build the queue

1. **Intake first.** Start from the daily-goals issue; Conveyor prepares each target before it is admitted
   (section 2 above; "Daily-Goals Queue Scoping" in section 1a).
2. **Build the queue once, into a separate file, then compose the run record.**
   `python3 skills/1-hourly/kickstart/scripts/build_queue.py --repo-root . --daily-goals <N> --out <queue file> --save-inputs <capture folder> [--other-session ..] [--needs-operator ..]`
   Pass `--save-inputs` when the queue is built for a new run; a resume reuses the record and builds nothing. The queue
   file is a sibling of the capture folder, never inside it; both live in the run folder.
   (BQ:412-427, 433-445). `--out` overwrites its target and the output has no v1 headers (BQ:366-371, 638-641), so on a **new** run:
   `{ printf 'RUN-RECORD-VERSION: 1\nLANDING_CLONE: %s\n\n' "$LANDING_CLONE"; cat <queue file>; } > <run record>` then
   `python3 skills/1-hourly/kickstart/scripts/run_record.py validate <run record> --require-landing-clone` (RR: `parse_record`).
   On a **resume**, never rebuild: re-read the existing record. Record the operator's authority grant in its Authority block.
   On a new run, pass each of the plan's pre-launch decisions as `--decision "<id>: <question>"`; put the lines printed by `run_record.py validate <run record> --require-launch-ready` in the single operator ask (#1328 R8, #1763), record the answers in place of `PENDING` and the grant in place of `NOT YET GRANTED`, and proceed to Step 3 only once that check exits 0.
3. **CLOSED targets are omitted, not reported.** The issue listing is open-only, a CLOSED daily-goals issue exits the
   builder, and a CLOSED issue it references is skipped without appearing under `Not queued` (BQ:488, 518-519, 532-541).
   Compare the goals issue's `- [ ]` selections with the OPEN targets actually queued (BQ:277-303) and
   `gh issue view <N>` each missing one before admission.
4. **Unclassified and mislabelled targets go to the operator.** First match wins: a docs label or `.md` filename in the
   title queues as docs, then a bug label or a `.py/.sh/.txt/.json/.yml` filename queues as a bug, then
   `Arc/Plan/Research/Spike/Umbrella/Radar/Daily goals` titles, a `Flywheel arc` ledger, run or batch record, a
   `Merge sequence <date>: #N, #N` record and the `High-value automation fix candidates` list are `Not queued`
   (so `Plan: revise deploy.py` queues as a bug), and anything else is Needs-operator
   `unclassified; operator picks scope` (BQ:104-110, 348-362). Fix a wrong bucket before admission. If an
   authorized triager confirms an unlabelled selection is a bug and its title has no code filename, apply the
   repository's `bug` label, then rerun queue construction and check its bucket. When scope still needs a
   decision, use `--needs-operator`, `--other-session`, or an `--owner` comment that starts
   `Operator decision` (BQ:171). Do not edit the queue by hand.
5. **Live-repo runs under #1328 R9: no merge grant, no merge verbs.** Add `--handoff-only` to the step 2
   command. It strikes the merge grant and the Flywheel per-PR approval line from the Authority block, restates
   KS-11a/b in their R9 form (report `VIABLE`; no forecast or batch, a still-conflicting PR is `NOT VIABLE AT B`)
   and words each own-PR queue line as a handoff (Step 4b). A record already built without it gets those lines struck
   before the grant is recorded; that is the one allowed hand edit. The operator's grant then names no merge class.

### Step 3. Admit rows, hold rows last, and publish the admission before any wake

1. Admit work rows first, then hold rows, in the run clone: `python3 utils/py/releases_app.py jog add <GH-NUM>` per row
   (JS:156; `utils/py/releases_app.py:4785-4792`). A hold (`status:held` label, `HELD:` line, `Blocked by #N`) is parked by
   the wake before any lease, still spends a `--max-tasks` slot, and with `--checkpoint-root` ends that wake, so each hold
   row costs one later wake; adding holds last keeps work rows ahead of them (JR:1850, 3337-3344).
2. `jog retry <GH-NUM>` requeues a row at its retained position in the active queue (#1702).
   Use `jog bump <GH-NUM>` only for an intended priority change. Neither verb resolves a previous dispatch
   with no valid result. The supervised wake can park the row again; follow Step 8 to recover it.
3. **Publish the admission, and every between-wake ledger edit, before the wake.** In the run clone commit only the owned
   ledger paths and push `development` through the normal gated push: `git add -- releases.db releases.sql` (plus the
   adopted views `RELEASES-PREVIEW.html` and `LEADERBOARD.html` when they exist), commit, push (JS:301-308; JR:2541-2544).
   The wake refuses a dirty ledger (`checkpoint refuses pre-existing ledger changes without an active journal`) and
   unpublished commits (`checkpoint refuses unpublished local commits`) (JR:2604, 2609). Rehearsal R3 shows both refusals
   and that a fresh clone then sees no rows; this is exactly why Runs A and B never published their rows.
4. After the initial admission push, fast-forward both the exec and publication clones before Step 4 or its
   `--dry-run`. With each clone clean and on `development`, run `git pull --ff-only origin development` in
   that clone and confirm its HEAD contains the admission commit. Hold if either clone cannot fast-forward.
   In later live supervised wakes Jog aligns the exec clone during dispatch. For dry-run, verify the exec
   clone is current before reading its readiness output.

### Step 4. Wake with `--checkpoint-root`

`python3 utils/py/releases_app.py jog run --target-root <exec clone> --checkpoint-root <publication clone> --builder codex --reviewer agy --max-tasks N --supervise-until <UTC epoch>`
(one shell line; JS:13-15; JR:3130-3132). `--checkpoint-root` requires positive `--max-tasks` and the real Marathon
executor, and the publication clone must differ from the exec clone (JR:2825-2834). The wake works from local state,
publishes once at the end, and reconciles a moved `development` itself (it prints `reconciled wake checkpoint onto moved
development`, then `published primary checkpoint`: both are a normal success). A checkpoint stop is only
`jog: checkpoint held: <message>` with exit 2; the list is closed and lives in the "Checkpoint publication (`--checkpoint-root`)" section of `skills/2-daily/jog/SKILL.md`
(including its "At admission" entry `hold check deferred:`), which this recipe does not restate. A fresh clone of `development` then shows the run's exact rows, states and attempts, holds included, with no hand
copy (rehearsal R1, R2). Edits made between wakes (`retry`, `bump`, `add`) are committed and pushed first, as in step 3;
an uncommitted one is refused (rehearsal R2).

### Step 4b. Handback and handoff manifest (#1328 R9, #1768)

A Flywheel run on a live repository delivers viable PRs plus this manifest, then stops. It never lands, never
builds or computes a merge sequence, and never asks for exact-head approval to land.

**Order, one snapshot.** After the last lane finishes, inside the original deadline: (1) read every row live once
(head H, base B, time T); (2) append the run-record mirror from that read; (3) publish the Step 5 checkpoint;
(4) post the handback comment carrying that same snapshot, without a new read; (5) run the Transition 1 checkout
retirement. The staleness line covers a base move between T and the post; it spends no refresh and no R2 round.
If the checkpoint cannot publish inside the deadline, post the comment anyway and disclose the unpublished
checkpoint in it.

**Viable PR, at one observed snapshot (head H, base B, time T).** Every row is read live; all of V1-V6 hold:

- **V1** targets the repo's integration branch; H is a full 40-character SHA; the PR is not a draft unless withheld (V6).
- **V2** `mergeable` is `MERGEABLE` at B; record `mergeStateStatus` as read. `CLEAN` is viable. `BLOCKED` is viable
  only when its sole cause is a listed receiver prerequisite (maintainer review, an approval line), never failing
  checks. `DIRTY`, `CONFLICTING` and `UNKNOWN` (after polling) are not viable. An unknown or inconsistent read is
  recorded as unverified.
- **V3** required checks succeeded on exactly H (run URLs), or "no required checks reported" is recorded.
- **V4** an independent review receipt names H (relay approval by a different model or person than the builder).
  When H differs from the relay-approved head only by the base merge-up, a cross-model attestation that the
  merge-only delta on H leaves the lane's own diff unchanged is that receipt; a non-merge repair commit needs its
  own independent review. Without a receipt naming H the row is `NOT VIABLE AT B (review not on head)`.
- **V5** the receipts that apply to the delivery path: the preflight contract; a committed Jog receipt bundle for
  Jog-built lanes (or equivalent review and gate provenance for assisted lanes); a changelog entry where the repo
  keeps one.
- **V6** nothing is dropped silently. A withheld item is an open draft PR (opened as a draft; a later conversion
  needs an R8 write grant) with a `WITHHELD (reason)` row; if it is not a draft, the row records its actual state
  and asks the receiver for an explicit exclusion. A parked item gets a `PARKED (reason)` row.

**One refresh per PR per run.** At most one merge of the current base into a PR branch (merge, never rebase),
only when the PR reads `DIRTY` or `CONFLICTING` (not merely `BEHIND`), before final-head CI and review, inside the
original deadline. Nothing resets it. A PR that is not viable at the read is reported `NOT VIABLE AT B (reason,
conflicting paths if identified)`; there is no second refresh. A run may close with zero viable PRs and then earns
no delivery credit.

**Run-level invariants** (not per-PR viability): parent touches and agent repairs disclosed once (R4), or 0 per
delivered lane; no `--no-verify`, `XYZ_SKIP_PREPUSH`, force-push, or cap or gate weakening; only the granted
write classes, no deploy or send.

**The manifest** is a section of the existing handback comment on the plan issue; no new file or schema:

```
### Handoff (Flywheel to merge-sequence system)
Verified against: <owner>/<repo> <integration-branch>@<full 40-char base SHA B> at <ISO UTC T> (the one live read, step 1 of the order above; per row if rows used different bases)
| PR | Head H (full SHA) | Status | mergeable / mergeStateStatus at B | Required checks on H (run URLs) | Independent review naming H (who) | Receipt bundle path | Disclosures | Receiver prerequisites |
Status: VIABLE | NOT VIABLE AT B (reason) | WITHHELD (reason) | PARKED (reason)
Disclosures: post-review changes (merge-only delta or repair commits and their review), supervisor-repaired recoveries and agent- or human-assisted repairs, each named separately (R4), scope wider than prefill, Jog attempt caps reached.
Receiver prerequisites known now: e.g. a by-name approval line the repo requires, maintainer review state, a hosted sweep.
Staleness: states (H, B) at T and promises nothing about a later base. A moved base is not a defect of this deliverable. Re-verify against the live base before landing.
Not done by the Flywheel: landing, merge-sequence building, any refresh after this comment.
```

**Run-record mirror** (order step 2), appended before the Step 5 checkpoint so the published record carries the
same snapshot the comment posts:
`python3 skills/1-hourly/kickstart/scripts/run_record.py append <run record> --line "BASELINE: handoff <owner>/<repo> base=<B> T=<ts> VIABLE=#<n>@<H>,... NOT-VIABLE=#<n>@<H> WITHHELD=#<n>@<H>"`.
Keep parked items in the comment only, and never write the literal words `MERGED`, `DONE`, `PARKED` or `CLOSED`
in this line or any progress-log line: `kickstart_status.py` counts a line under `## Progress log` that carries
them as a landing or a finished item (`kickstart_status.py:38-41, 125-134`). `check-amendments` must still exit 0;
it proves the record is valid, not that the handoff is.

**Terminal rule.** After the handback is posted the run is over. It does not land or reconcile (no landing
`merge_cleanup.py` run, `--reconcile-pr` or `--record-sweep`, no `jog land`, no merge); merge the base into, rebase, `update-branch` or otherwise push to a handed-off branch;
ask the operator to re-approve a head because the base moved; hold the window open for the base to quiet;
resolve changelog or ledger conflicts on handed-off PRs; build a merge sequence or staging fold; or start or
cancel watches on the PRs. Base movement after the handback spends no R2 round and is not a blocker. The run may
answer questions about a lane and disclose a mistaken observation against H; a defect found later is the
receiver's to return as new work. The one write after the post is order step 5, by the original run in the same
closeout (never by a resume, step 8.6): the Transition 1 retirement, by the routes Transition 1 and Flywheel's closeout give
each recorded path (no reconcile in this window), with the run folder just before the landing clone and the landing clone
last when this run created it. It touches no PR branch; a checkout or folder that fails a check is preserved with its
recorded reason.

### Step 5. Publish the run record from the checkpoint clone

Run `python3 skills/1-hourly/kickstart/scripts/run_record.py checkpoint --record <run record> --clone <checkpoint clone> --primary <LANDING_CLONE> --branch <branch> --dest <relpath> --push`.
Start a new checkpoint branch from the intended base in the clean checkpoint clone. The helper selects the named branch,
commits the redacted snapshot, and books its own reservation only when that exact remote ref needs publishing. The installed
gate admits the push under that reservation, and the helper archives the budget on success (RR: `_publish_checkpoint`).

Keep the same private run record path and landing clone on retries. The budget key uses a digest of the resolved record path
and the `-checkpoint-publish` suffix. A failed push leaves the local commit and consumes an attempt. An exhausted budget
leaves the remote ref untouched. The helper books no attempt for a local-only checkpoint or an already-published head.
If it reports that publication succeeded with accounting pending, retry the unchanged checkpoint in the same clone to finish
its matching reservation. Before staging a new snapshot with `--push`, the helper archives a matching completed reservation
or finishes a matching active reservation when the clone's current head is already on the exact remote ref
(RR: `_settle_checkpoint_attempt`). Use the result's `head_sha` and `push_status` to identify the published checkpoint.

### Step 6. Landing authority (pin, approval and scope, sweep, Jog rows)

> **Scope:** reference for the receiving side and the controlled landing test; a Flywheel run on a live repo
> does not execute it (#1328 R9). Such a run ends at Step 4b.

1. **Pin.** Every merge-cleanup call passes `--primary <LANDING_CLONE>`, and that path must be the Jog pin from step 1, or
   merge-cleanup exits 2 at startup or, after the first merge, `jog land` halts (MC:3102-3121; JR:1576-1584; MC:1946).
2. **Approval.** The operator approves exact PR heads. Take the dry run's `--prs N@<approved-full-sha>,...` pins, compare
   each to the approved SHA, then run `--execute` in the host's native background mechanism (KS-07 and KS-10 in section 1;
   MC:3073-3075; MS:291). The dry run is the same command without `--execute`; there is no `--dry-run` flag (MC:3087).
   **Scope both runs identically** when the run's clones sit beside other checkouts: `--root <folder holding the run's clones>`
   replaces the default scan roots (MC:3155-3161; MS:242), `--prefix <substring unique to this run's clones>` limits what
   can reach teardown (MS:127-135), and one `--exclude <name>` per step 1 clone that must survive to closeout (exec,
   publication, checkpoint) and per matching sibling lists it as `PRESERVED_USER_EXCLUDE` and keeps it out of teardown;
   it never filters PRs (MC:3070-3072, 2023-2035; `skills/2-daily/merge-cleanup/scripts/scan_clones.py:1205-1213`; MS:256). Run C's form: `merge_cleanup.py --primary <LANDING_CLONE> --root <parent> --prefix flywheel-runC --exclude flywheel-runC-checkpoint --exclude flywheel-runC-exec --exclude flywheel-runC-pub --prs N@<sha>,...`.
   Prefix the `--execute` with `TMPDIR=/tmp` when the dry run's `PRE-FLIGHT:` lines warn that a harness `TMPDIR` may be
   deleted mid-run (MC:1655-1660; MS:520-522).
3. **Sweep.** `.merge-cleanup.json:3-6` sets `full_suite: promotion` and the hosted `sweep_command`
   `gh workflow run wave-reconcile.yml --ref development`, so merge-cleanup exits 4 by design (MC:3642-3664). Three cases:
   - *Small-gate batch:* merge-cleanup runs the local sweep itself and can record `clean` before any hosted run (MC:3649-3658;
     BR:539-555). When the run requires the hosted sweep, pass `--no-auto-sweep` on the `--execute` so the batch stays
     QA-pending (MC:3092).
   - *Batch of 2+ PRs, full gate:* exit 4, batch pending. **Keep it pending while the hosted run is in flight.** A `deferred`
     or `findings` verdict covers the landed PRs, ends the QA-pending state and makes the batch refuse a later `--record-sweep`
     (not QA pending; BR:245-247, 567-585), so a later `clean` would have nothing to attach to.
     Instead: (a) the owner dispatches `gh workflow run wave-reconcile.yml --ref development`, takes the run id from
     `gh run list --workflow wave-reconcile.yml --limit 1`, and appends
     `python3 skills/1-hourly/kickstart/scripts/run_record.py append <run record> --kind parent-note --id SWEEP-<run id> --text "hosted run <run id> pending for #A #B"`
     (a `PARENT_NOTE:` is an amendment: see step 8.2); (b) waits through the host's native background wait (`gh run watch <run id>`);
     (c) applies `AGENTS.md:327-340` Promotion step 3 in full: the receipt whose `run_url` ends in the run id,
     `gate == validate.sh --parallel 4`, `result == pass`, no `deferred` line in `gh run view <run id> --log`,
     `tested_commit` an ancestor of the landed tip, and every commit in `<tested_commit>..origin/development` bot-authored with
     declared paths; (d) checks that the pending batch's landed PRs are this run's (the batch issue URL merge-cleanup prints)
     and leaves any unrelated older pending batch alone; (e) records the disposition (step 8.2), then writes the verdict file
     (`verdict: clean` first line, then the run id and tested commit) and runs `merge_cleanup.py --primary <LANDING_CLONE> --record-sweep <file> --batch <id>`.
   - *Failed, deferred, stale or mismatched hosted run:* never `clean`, and not `findings` while a redispatch is still wanted
     (findings covers the batch exactly as deferred does). Record the failure as
     `python3 skills/1-hourly/kickstart/scripts/run_record.py append <run record> --kind gate --target wave-reconcile --sha <tip> --route full --verdict red`
     (RR: `_format_append_line`, gate branch) and as a comment on the batch issue while the owner fixes and redispatches.
     Use `verdict: findings` only as the terminal handoff.
   - *Single-PR queue with no adopted batch:* a fresh run opens no batch (`select_batch` needs 2+ PRs, MC:3667-3689), so
     there is no batch of this run's for `--record-sweep --batch <id>` to name, and any QA-pending batch it could name is older, unrelated debt. Verify the hosted run the same
     way and record it as a `GATE:` line. A `--resume` run checks for an unfinished or QA-pending batch before that
     threshold, even for one PR, and writes to the batch it adopts before printing `Resuming merge batch <url>`
     (MC:3673-3686; BR:260-269). Check the adoption before launching, as in the KS-08 resume (section 4): when the batch
     it will adopt is this run's, treat it as the 2+ case above; otherwise hold for the operator without launching.
   - *Every verdict write:* `--record-sweep <file>` requires `--batch <id>` (GH-1780) and writes only to that batch: no id
     records nothing and exits 2 listing the QA-pending ids; an unknown or not-QA-pending id also exits 2. Pass the record
     name of the batch this run adopted or opened (the exit-4 `STATUS:` line prints it for this run's batch; a line saying
     the batch was not adopted is unrelated debt). Before every `--record-sweep` (`clean`, `findings` or `deferred`), confirm
     from the batch records (KS-08) that the id is this run's batch and that the verdict covers its landings. If it is not,
     hold for the operator without recording, so no other batch is consumed.
   Hosted dispatch and reading its receipt are the owner's steps; merge-cleanup never reruns a full sweep locally (MS:565-568;
   AGENTS.md:200-202, 324-332). MS:456 says to record `verdict: deferred` until the receipt exists; for a run that must record a covering
   hosted `clean`, this step governs, because a recorded `deferred` ends the QA-pending state (BR:245-247).
4. **Jog rows a landed PR leaves open.** merge-cleanup completes a mapped Jog row only through `jog land`, which needs the
   PR's committed `TESTS-RESULTS/<date>+GH-<n>/jog/<id>/receipt.json` bundle (MC:1840-1854; MS:763-770; JS:256-259,
   293-299). A PR published by an assist outside Jog has none, so the landing logs `warn: Jog row GH-<n> is mapped to PR
   #<p> but the merged tree has no committed receipt bundle; not a Jog delivery — row left as-is` and the row keeps its
   status (Run C: #1707 left GH-1692 `failed`). The same warning also fires for a PR whose branch name merely contains
   `gh<N>` (MC:1617-1621), so a warning alone proves nothing.
   - *When:* only after step 3 has recorded its verdict and, when that hosted run also qualifies a promotion, after the
     promotion PR merges. A non-bot commit pushed during that quiet window invalidates the receipt for the advanced tip
     (`AGENTS.md:327-340`).
   - *Verified delivery:* with the run clone clean, run `git pull --ff-only origin development` there first (the hosted
     run publishes its receipt commit to `development`). Then all of these must hold: the PR is a run-owned assist the
     operator approved for this exact issue; `gh pr view <p> --json state,mergeCommit,baseRefName,body` shows it merged
     into `development` and naming GH-<n> as its delivery; `python3 utils/py/releases_app.py jog list --all` shows GH-<n>
     `failed` or `parked`; and the step 8.1 check (Transition 4) proves no Jog run, supervisor or lease still owns it.
     Then, in the run clone, `python3 utils/py/releases_app.py jog drop <GH-n> --reason "delivered by PR #<p> without a Jog receipt bundle"`
     sets it `dropped`, never `completed` (JS:165-166). Publish the ledger delta as in step 3.3 and record the drop on
     the batch issue (including a batch a `--resume` adopted, per step 3), or, when no batch was opened or adopted, as a
     `PARENT_NOTE:` with its `APPLIED:` (step 8.2). Never `jog retry` a
     verified delivery (that requeues landed work) and never leave it `failed`.
   - *Anything else is ambiguous:* leave the row unchanged, `failed` included, and record it for the operator.

### Step 7. Subscription routes, observer ownership, delegation, bounded waits

- **Subscription routes.** Builder `codex` and reviewer `agy` through their subscription-authenticated CLIs (JS:13;
  `HARNESS-MODELS-REGISTRY.md:30,126`). Claude Code is the orchestrator and final reviewer, never a default headless builder
  (`HARNESS-MODELS-REGISTRY.md:29`). The reviewer seat falls back to `agy` only on a verbatim quota stop (section 1, Parent
  step 2, Quota fallback). The Codex and `agy` turns run outside the Bash sandbox (`skills/1-hourly/relay-xyz/SKILL.md:462-467`).
- **Observer ownership and delegation.** One parent observes, one child runs the outer loop, never two writers (section 1;
  section 3). Delegate through the host's native mechanism; a host without delegation or completion events records
  `status: held`, `reason: missing_host_delegation_capability` and halts (section 3, step 3).
- **Bounded native waits.** Wait on a native exact-PR/head watcher or a delegate's completion event. Record the awaited identity, next
  action, hard deadline and the subscription or job identity in the handoff, and end the subscription when the wait ends or the deadline
  passes (FS:154-165). No `sleep`, `Monitor`, `ScheduleWakeup` or `task_status` loops (section 1, Parent step 4).
  `merge-cleanup --execute` and every full gate run in native background only (KS-07, section 1).
  If the host's background command tool kills jobs after 600 seconds, use a host-native detached operation
  with a completion notification that survives the limit. A timer alone cannot establish completion.
  If the host lacks that capability, halt under Transition 3 (Shared Unsafe Stop).
  When a PR/check watch wakes the owner, filter third-party bot checks (e.g. CodeRabbit or Blacksmith) to the watched GitHub Actions check, observe the live PR head independently (e.g. `gh pr view <pr> --json headRefOid`), and call `releases jog resume <GH> --head-sha <event-sha> --live-head-sha <live-sha> --event-id check_run:<id>` (exit `3` means stale or duplicate event refused — take no action and keep holds/deadlines intact).
- If reconciliation after an admitted event fails, the event is still saved as accepted before reconciliation runs, so replaying it is refused as `duplicate_event` (exit `3`), and the recovery is the unchanged bare `releases jog resume <GH>`, which reconciles durable state and spends no build turn.

### Step 8. Resume under the original deadline

Under #1328 R9, run the step 8.6 terminal check first; items 1-5 apply only when it establishes that no handback
was posted.

1. **One replacement observer, never two.** Re-read the run record, then prove the previous child, builders, locks and sessions
   are stopped before any redispatch (Transition 4 in section 4; `kickstart_status.py --record <run record> --json`, `--skip-prs`
   for a read-only snapshot: `skills/1-hourly/kickstart/scripts/kickstart_status.py:979-998`). Unknown or live ownership holds.
2. **Every amendment needs its disposition.** Run `python3 skills/1-hourly/kickstart/scripts/run_record.py check-amendments <run record>`
   on resume and before every landing; it exits 2 while any `OPERATOR_AMENDMENT:`, `INTERVENTION:` or `PARENT_NOTE:` lacks its
   `APPLIED:` (RR: `main`, `check-amendments` branch; section 1a). A pending-hosted-sweep note is no exception. After
   reconciling the run id and its live state (`gh run view <run id>`), append
   `python3 skills/1-hourly/kickstart/scripts/run_record.py append <run record> --kind applied --id SWEEP-<run id> --action "<what was adopted or done>"`
   (use `--disposition escalated` to hold when the live state is uncertain; RR: `_format_append_line`, applied branch).
   Then apply the step 6.3 receipt checks and record the verdict.
3. **Re-invoke the same wake command with the same absolute `--supervise-until`.** If a checkpoint wake left a journal, the same
   command recovers and publishes it first, and a committed journal refuses new ledger edits; an already-expired deadline refuses
   before any work starts (JS:44; JR:2582-2609, 2636-2641, 3142-3150, 3254-3275). A supervised re-invocation can start ordinary
   dispatch right after recovery, so keep it inside the remaining authorized budget; never extend or reset the deadline.
   A wake that ends with `jog: checkpoint held: hold check deferred: ...` (exit 2) was stopped by GitHub's quota or a transient
   lookup failure before the next task's lease (GH-1727). The row is still `pending`, not parked, and nothing needs `retry`.
   Re-invoke the same wake after the printed reset time, or once the cause clears when none is shown, inside the same deadline;
   do not loop a redispatch.
4. **Resolve the recorded dispatch before choosing another build.** The supervised wake can recover a valid
   approved result for the recorded target without a new builder turn. It parks an interrupted dispatch
   with a missing or invalid result, even if `retry` or `bump` put that row back in the queue.
   Standalone `jog resume <GH-NUM>` can also re-project a saved result or park the row, which dirties the
   ledger. Inspect the prior target, branch, attestation and attempts. Where an approved build needs only
   gate recovery, follow the Jog recovery verbs (JS). If the build genuinely needs another attempt, use
   `jog retry-build <GH-NUM> --target-root <exec clone> --builder codex --reviewer agy` only as an explicit
   operator decision under the original budget. It preserves the current lane branch when a saved
   receipt matches that branch and clone. Otherwise it aligns the named disposable clone. It then
   checks hold and stale evidence, promotes an eligible inbox contract, and uses a fresh Tick token
   in the same lane.
   Follow the Jog crash-leftover rules. If changing clones would lose lane-attempt accounting, hold.
   Standalone `retry-build` has no `--supervise-until`; if the host cannot enforce the remaining authorized
   time, hold. It tries the hold lookup once: `jog: retry-build GH-N not started — hold-check-deferred: ...` (exit 2) means a
   quota or transient failure, with the row untouched; run it again only as a new operator decision, after the printed reset time or, when none is shown, once the cause clears, inside the original budget. Publish the owned ledger delta as in Step 3 before the next checkpoint wake.
5. **A killed landing** follows the Killed-Landing Self-Recovery Protocol (KS-08, section 4); never retry an unknown outcome.
6. **After the handback is posted (#1328 R9), a resume only re-reads.** Before any write or dispatch, run
   `check-amendments` and `kickstart_status.py --record <run record> --skip-prs`, then look for the Step 4b
   `BASELINE: handoff` mirror and a handback comment on the plan issue that matches it (same base B, same PR heads).
   - *Mirror and matching comment:* terminal. Stop with zero writes: no amendment write, sweep action, dispatch,
     refresh, merge-up, retirement or re-approval request, however far the base has moved (Step 4b, terminal rule).
     Report any checkout retirement the original closeout left pending (order step 5) for a separately owned
     cleanup. A comment for a different snapshot does not count.
   - *Mirror, no matching comment:* hold with the plan issue untouched and record the gap for the operator. The
     mirror lacks the comment's reasons, checks, reviews and parked rows, and a replacement owner neither rebuilds
     the comment nor re-reads the rows.
   - *No mirror:* a handback comment for this run on the plan issue (posted while the checkpoint failed to publish,
     Step 4b order) is terminal: zero writes, as above. An uncertain read or comment identity holds with zero writes.
     Only when the read establishes that no handback was posted did the run stop short of it; follow items 1-5.

### Known limitations (do not rely on them; each has an avoidance)

- **#1696, supervisor lock double acquire.** Two launches that both read the same stale lock holder can both acquire it
  (`utils/py/jog_run.py:1723-1778`). *Avoid:* start exactly one named replacement observer, never two (step 8.1).
- **#1697, a rewritten `development` loses an earlier-published row.** A non-fast-forward rewrite of `development` between wakes can publish
  without a row published earlier (`utils/py/jog_run.py:2602-2614, 2761-2819`). *Avoid:* never force-push or rewrite `development`.
