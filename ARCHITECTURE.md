---
title: Relay Architecture — headless Claude, Codex, and agy turns over a tick token
status: Reference
created: 2026-06-22
updated: 2026-10-15
owner: noelsaw
doc_type: architecture
summary: Verified map of how `relay-drive.sh`, per-agent turn shims, `relay-turn-lib.sh`, the `RELAY-TURN` tick task, and the relay thread file coordinate one-turn-at-a-time multi-agent work, plus the roadmap query pipeline and the adoption gate for derived views.
verified_against:
  - relay-automation/relay-drive.sh
  - relay-automation/relay-turn-lib.sh
  - relay-automation/claude-turn.sh
  - relay-automation/codex-turn.sh
  - relay-automation/agy-turn.sh
  - relay-automation/poll.sh
  - utils/py/relay_drive.py
  - utils/py/codex-turn.py
  - utils/py/agy-turn.py
  - utils/py/claude-turn.py
  - utils/py/rtl.py
  - bin/tick
  - utils/py/wave_reconcile.py
  - utils/releases-merge-resolve.sh
---

# Relay Architecture

For XYZ’s product purpose, see [Guiding Principles](GUIDING-PRINCIPLES.md#purpose).
[ROUTER’s role split](ROUTER.md#role-split) separates XYZ policy from PDDA-layer governance.

The relay is a process supervisor around a shared `tick` task, not an in-process multi-agent API.

That distinction matters: Claude does not call Codex or agy as functions. The system shells out to
each model's own CLI in a separate subprocess, one turn at a time, and coordinates them through two
shared artifacts on disk:

- the `RELAY-TURN` task in `tick`, which answers "whose turn is it?"
- the relay thread Markdown file, which holds the human-readable review state

## Skills Index

One-line pointer to every skill in `skills/`, grouped by how often an operator reaches for it
(GH-744). The tier is the skill's parent folder — `skills/<tier>/<name>/SKILL.md` — so a directory
listing sorts the same way this index reads. Follow a link for the skill's full trigger conditions
and usage; this index exists so a task can be routed to the right skill without reading all of them.
Re-tiering a skill is a `git mv` plus its row here; nothing in the harness depends on which tier a
skill sits in, only on the two-level depth (see `skills/README.md`).

### `1-hourly` — Every hour

_the in-task loop: intake, recon, planning discipline, review relays, the ledger._

| Skill | Purpose |
|---|---|
| [8-minutes](skills/1-hourly/8-minutes/SKILL.md) | Supervise session-family work with bounded 8-minute wakes and scoped retirement; optionally observe a factory batch. |
| [anti-stall](skills/1-hourly/anti-stall/SKILL.md) | Name which kind of stall a session is in and route it to the one existing skill or contract that owns the way out. |
| [better-options](skills/1-hourly/better-options/SKILL.md) | Falsify the apparent option set, then surface smaller viable alternatives. |
| [consult](skills/1-hourly/consult/SKILL.md) | One-shot cross-model second opinion (Codex + agy in parallel), reconciled. |
| [conveyor](skills/1-hourly/conveyor/SKILL.md) | Refine existing issues into grounded capture plans, Preflight Contracts and rated, published pickup packets. |
| [current-session](skills/1-hourly/current-session/SKILL.md) | Plain-English recap of every operator request this session, then post missing findings, decisions and test results to their existing issues/PRs (preview/hold on request). |
| [triage](skills/1-hourly/triage/SKILL.md) | Thin `/triage` entry point to conveyor preparation; hands off to start-task or Jog. |
| [debug-mantra](skills/1-hourly/debug-mantra/SKILL.md) | Debug by reproducing, tracing the fail path, falsifying, and cross-referencing evidence. |
| [five](skills/1-hourly/five/SKILL.md) | 5-and-5 decision checksum over a plan/feature/fix — five load-bearing decisions + five explicit non-goals, each cited. |
| [handsfree](skills/1-hourly/handsfree/SKILL.md) | Advance authorized work through bounded native check-ins (default 10 minutes/3 hours), with caller overrides and verified cancellation. |
| [idea](skills/1-hourly/idea/SKILL.md) | File a GitHub issue directly with operator alignment, targeted recon, architectural sketch, and EGM paraphrase-first consult review; zero disk footprint, no HQ or ledger. |
| [kickstart](skills/1-hourly/kickstart/SKILL.md) | Codify the operator's assisted factory pattern with an observer parent delegating an outer-loop child. |
| [ponytail](skills/1-hourly/ponytail/SKILL.md) | Forces the simplest/minimal solution (YAGNI lens) for a given change. |
| [recon](skills/1-hourly/recon/SKILL.md) | Trace an existing system end to end before planning a change. |
| [relay](skills/1-hourly/relay/SKILL.md) | Scaffold and run the portable file-based Producer/Reviewer protocol. |
| [relay-automation](skills/1-hourly/relay-automation/SKILL.md) | Tick-backed automation library behind the `/relay` review loop. |
| [relay-xyz](skills/1-hourly/relay-xyz/SKILL.md) | Drive an automated relay review loop with the shipped harness. |
| [sanity-check](skills/1-hourly/sanity-check/SKILL.md) | Reframe the goal, assess a blocker, or audit a plan. Use Prune to turn long lists into decisions and ordered next steps. |
| [sharpen](skills/1-hourly/sharpen/SKILL.md) | Research a question or refresh a plan with parallel workers, then verify the evidence and recommend a course of action. |
| [standup](skills/1-hourly/standup/SKILL.md) | Session-scoped triage — what's open, rotting, or off-plan. |
| [start-task](skills/1-hourly/start-task/SKILL.md) | Carry one or more issues through governed intake, grounded planning, relay QA, execution, and ready PRs. |
| [swe](skills/1-hourly/swe/SKILL.md) | Surgical planning, implementation, and review balancing safety, security, maintainability, and performance. |
| [triangulate](skills/1-hourly/triangulate/SKILL.md) | Reconcile three independent probes into an evidence-ranked verdict. |
| [unstuck](skills/1-hourly/unstuck/SKILL.md) | Interrupt a stalled AI session and restore movement toward the original outcome. |

### `2-daily` — A few times a day

_landing, queueing and driving work; multi-session and multi-repo coordination._

| Skill | Purpose |
|---|---|
| [advance](skills/2-daily/advance/SKILL.md) | Continue an authorized campaign for counted steps or to traceable completion, with bounded native continuation. |
| [agent-chorus](skills/2-daily/agent-chorus/SKILL.md) | Start/join a local multi-agent discussion thread over a six-digit ID (AgentChorus, formerly Agent2Agent). |
| [ci-debug](skills/2-daily/ci-debug/SKILL.md) | Debug failing CI pipelines and pre-push gates in safe full-clone isolation via debug-mantra, recon, and ponytail. |
| [close-the-loop](skills/2-daily/close-the-loop/SKILL.md) | Report possible forgotten follow-ups from the current conversation, with evidence and next actions; report-only (for a session recap that posts GitHub updates, see current-session). |
| [daily-planner](skills/2-daily/daily-planner/SKILL.md) | Adapt the weekly plan to daily outcomes using the shared planning engine. |
| [end-session-xyz](skills/2-daily/end-session-xyz/SKILL.md) | Close out a session in one pass: recap, project fit, done check, GitHub remediation (comments and evidence-bound checklist ticks) and retirement of session checkouts whose work is in a published PR still on origin. Opt-in `-ledger` records verified outcomes and the operator's same-day GitHub activity in this repo on today's Daily Work Ledger. Opt-in `-daily` lists, read-only and in chat only, what is still open from the operator's day across T3 threads, Slack and GitHub. |
| [express](skills/2-daily/express/SKILL.md) | Explicit hotfix or documentation fast lane — existing covering suite or PDDA docs gate, bounded direct development landing, commit-bound receipts and reconciliation. |
| [file-xyz-bug](skills/2-daily/file-xyz-bug/SKILL.md) | File a bug against the xyz harness from any repo/session. |
| [flightdeck](skills/2-daily/flightdeck/SKILL.md) | Per-repo, per-task digest of the last N hours from T3 Code, Rebalance, Clio and your GitHub activity, with a PR line per segment and a trajectory read; `--serve` launches the Flightdeck dashboard. |
| [flywheel](skills/2-daily/flywheel/SKILL.md) | Drive real work through existing intake, Jog, review, recovery and landing skills with bounded autonomous repair and explicit continuation. |
| [hq](skills/2-daily/hq/SKILL.md) | Multi-repo command center — resolve a project name and act across repos. |
| [jog](skills/2-daily/jog/SKILL.md) | Capture and execute an immediate serial task queue one item at a time. |
| [laser-focus](skills/2-daily/laser-focus/SKILL.md) | Lock the release target (mandatory ledger gate), optionally freeze a consult-checked 100% goal list, then place client/PO input: align now, defer, park or decide. |
| [merge-cleanup](skills/2-daily/merge-cleanup/SKILL.md) | Land open PRs in dependency order, reconcile, and tear down clones/worktrees that are proven landed. |
| [merge-prepare](skills/2-daily/merge-prepare/SKILL.md) | Read-only merge plan before any landing: per-PR readiness facts and a mechanical verdict from `merge_cleanup.py --plan`, then the caller's rulings, top 3, sequence and groups. |
| [phase-qa](skills/2-daily/phase-qa/SKILL.md) | Add phase-appropriate QA checks to plans and review completed phases. |
| [pr-minder](skills/2-daily/pr-minder/SKILL.md) | One manual remediation pass over open PRs on an author-activity age ladder (nudge, repair, decide, retire); never merges or closes. |
| [prs-backfill](skills/2-daily/prs-backfill/SKILL.md) | Backfill and keep current PRS four-axis ratings on registered unrated rows — scripted packets, agent rating, independent review, hash-approved writes via `roadmap rate`. |
| [relay-to-issue](skills/2-daily/relay-to-issue/SKILL.md) | Turn a finished relay thread into a checklist-style GitHub issue. |
| [releases](skills/2-daily/releases/SKILL.md) | Read/author/publish the releases.db planning ledger. |
| [review-code-xyz](skills/2-daily/review-code-xyz/SKILL.md) | Meticulous ground-truth review of a local diff or branch using recon, debug-mantra, and workhorse/unstuck ladders (fixes reversible issues). |
| [review-merged-xyz](skills/2-daily/review-merged-xyz/SKILL.md) | Report-only post-merge regression review of a landed PR or batch: rank cross-PR suspects, test against the pre-landing base, end in a go / no-go for pre-deployment QA. |
| [review-pr-xyz](skills/2-daily/review-pr-xyz/SKILL.md) | Report-only GitHub PR review: validate the PR's claims first, then recon + debug-mantra, post graded findings. |
| [review-xyz](skills/2-daily/review-xyz/SKILL.md) | Multi-model, worktree-isolated code review; posts to GitHub PRs. |
| [start-day](skills/2-daily/start-day/SKILL.md) | Morning routine over existing skills: themed ledger first pass, three-way cross-check, Slack draft, one merge plan, delegation. |
| [start-marathon](skills/2-daily/start-marathon/SKILL.md) | Review intake and plans, prepare collision-safe lanes, and dry-run the marathon. |
| [todo-list](skills/2-daily/todo-list/SKILL.md) | Turn the preceding assistant list into a numbered todo list, execute it in recommended order, and arm a 10x10m watchdog wake via handsfree. |
| [where-are-we-at](skills/2-daily/where-are-we-at/SKILL.md) | Deep ground-truth status assessment of a topic/subsystem using recon, debug-mantra, and merge-cleanup. |
| [workhorse](skills/2-daily/workhorse/SKILL.md) | Disciplined end-to-end resolution ladder: triage intake, ground truth, plan, build, verify. |
| [xyz](skills/2-daily/xyz/SKILL.md) | Coordinate concurrent agents on non-overlapping lanes via `tick`. |
| [xyz-mod](skills/2-daily/xyz-mod/SKILL.md) | Read-only Claude Code mod: `/xyz-status` prints hosted runs, tick claims and marathon/relay drivers with no model turn. |
| [yesterday-today](skills/2-daily/yesterday-today/SKILL.md) | Refresh today's planned-work ledger issue from yesterday's: verify each claim against GitHub, read feedback, keep the goal header and % estimate, then one independent low-effort review. |
| [next-steps-mod](skills/2-daily/next-steps-mod/SKILL.md) | Claude Code mod: every answer ends with a `Next:`/`Also:`/`Or:` block, drawn as one-press buttons above the prompt, the top one as the Tab suggestion, plus `/next-steps`; auto-loads from the Skills Army HQ link. |

### `3-weekly` — Weekly

_cadence reviews, cleanup sweeps, collection and publishing maintenance._

| Skill | Purpose |
|---|---|
| [10days](skills/3-weekly/10days/SKILL.md) | Sweep recent GitHub issues, verify still-valid, build a marathon plan from survivors. |
| [baseline](skills/3-weekly/baseline/SKILL.md) | Turn a circular complaint thread about a process or policy into graded evidence, one concrete ask per item and a local HTML deck with one question to agree on per slide. |
| [connect-the-dots](skills/3-weekly/connect-the-dots/SKILL.md) | Given a problem or new feature, restate it as capabilities and find the existing modules that already cover them (maps, then code index, then grep); returns a cited fit table and the remainder that is new. |
| [converge](skills/3-weekly/converge/SKILL.md) | Cluster findings across several `/dry` Convergence Maps by shape to find what repeats. |
| [dry](skills/3-weekly/dry/SKILL.md) | Trace a codebase resource-first and report the subsystems that should be one subsystem. |
| [end-of-week](skills/3-weekly/end-of-week/SKILL.md) | Reconcile weekly governance evidence, file ranked gaps, correct metadata and verify the configured kanban projection. |
| [honest](skills/3-weekly/honest/SKILL.md) | Produce a defensible ground-truth assessment of repository maturity and claims. |
| [marathon-cleanup](skills/3-weekly/marathon-cleanup/SKILL.md) | Audit and archive completed PDDA marathon plans/bundles. |
| [merge-cleanup-deep](skills/3-weekly/merge-cleanup-deep/SKILL.md) | Back up and triage the checkouts /merge-cleanup preserved with read-only sub-agents: PR-worthy, superseded, or scrap. |
| [push-downstream](skills/3-weekly/push-downstream/SKILL.md) | Publish XYZ-forge into its standalone child repos (XYZ-mini, XYZ-skills-army-mini, AgentChorus-Skill) with the one embedded-manifest publisher `utils/py/xyz_mini_sync.py`: one, several or `--target all` per run, preview first, read-only `--check` for child CI (GH-589, GH-955). XYZ-forge is the upstream for all of them. |
| [radar](skills/3-weekly/radar/SKILL.md) | Per-repo strategic compass — Run/Grow/Transform flow, defect clustering. |
| [skills-army-hq](skills/3-weekly/skills-army-hq/SKILL.md) | Manage durable local skill copies, a catalog, backups and owned global app symlinks. Canonical here; published to XYZ-skills-army-mini via `push-downstream` (GH-955). |
| [sop](skills/3-weekly/sop/SKILL.md) | Catch SOP / runbook / lessons-learned docs up to recent events; recon, propose additive diffs, apply only on approval. |
| [stale-issues](skills/3-weekly/stale-issues/SKILL.md) | Find open issues whose work already merged: script pass, then read-only Haiku agents, then Sonnet/Opus QA that closes with evidence; umbrella and tracker issues stay report-only. |
| [task-sync](skills/3-weekly/task-sync/SKILL.md) | Unified IDE task-list grooming (GH-896): one core + per-IDE adapters (ZCode, Antigravity, native Codex planner) date-stamp titles with last-activity mm-dd, write last-action descriptions, manage pins; dry-run default, doctor, one 15-minute heartbeat, Skills Army HQ-deployable. |
| [weekly-planner](skills/3-weekly/weekly-planner/SKILL.md) | Dual-horizon weekly planning and team orchestration skill built around XYZ Forge PRS (releases.db) and PDDA, with zero-dependency markdown fallback, 2nd-pass adversarial conflict audit, and shared engine with daily-planner. |
| [weekly-shipped](skills/3-weekly/weekly-shipped/SKILL.md) | Summarize what shipped to main over the last week, user-impact framed. |
| [whack-a-mole](skills/3-weekly/whack-a-mole/SKILL.md) | Cluster 14 days of recurring bugs by churn and file one approved root-cause umbrella issue. |
| [worth-it](skills/3-weekly/worth-it/SKILL.md) | Price initial or remaining value; `/worth-it continue` returns Continue / Pivot / Park / Stop, one bounded proof and approval-aware results capture. Pinned upstream source and update recipe: [NOTICE](skills/3-weekly/worth-it/NOTICE). |

### `4-occasional` — Least frequently

_setup, audits, one-off tooling and specialist lenses._

| Skill | Purpose |
|---|---|
| [ate](skills/4-occasional/ate/SKILL.md) | Drive bounded, unattended variation-test matrices and roll findings into one issue. |
| [browserbase](skills/4-occasional/browserbase/SKILL.md) | Give an agent a real cloud browser (Browserbase) for research, scraping, form-driving and site monitoring. |
| [ci-coverage-audit](skills/4-occasional/ci-coverage-audit/SKILL.md) | Audit whether a green test suite catches real bugs via stratified break-test sampling, combined live proof, and ranked remediation bundles. |
| [ci-doctor](skills/4-occasional/ci-doctor/SKILL.md) | Diagnose CI health and benchmark `runs-on`/config variants side by side. |
| [ci-optimize](skills/4-occasional/ci-optimize/SKILL.md) | Audit, harden and optimize CI/CD pipelines using zero-cost, production-tested principles. |
| [ci-suite-audit](skills/4-occasional/ci-suite-audit/SKILL.md) | Audit registered CI test suites and recommend retention, split, nightly, quarantine or turn-off verdicts. |
| [defect-campaign](skills/4-occasional/defect-campaign/SKILL.md) | Specify bounded Radar-to-ATE/fuzz discovery and evidence dispositions; execution and remediation require separate approval. |
| [feynman](skills/4-occasional/feynman/SKILL.md) | Translate dense technical material into accurate, layered plain language. |
| [front-door](skills/4-occasional/front-door/SKILL.md) | Audit whether a newcomer can actually go from clone to working install. |
| [github-auth-debug](skills/4-occasional/github-auth-debug/SKILL.md) | Diagnose the macOS split where git authentication works but `gh` fails. |
| [install-improve-audit](skills/4-occasional/install-improve-audit/SKILL.md) | Get an unfamiliar repository building, fix blockers, and open a bounded PR. |
| [open-router](skills/4-occasional/open-router/SKILL.md) | Resolve a colloquial model name to its canonical OpenRouter slug. |
| [re-vendor-xyz](skills/4-occasional/re-vendor-xyz/SKILL.md) | Refresh one repo's vendored `.xyz/` copy safely: published source, no live run, backup, verified result. |
| [read-only](skills/4-occasional/read-only/SKILL.md) | Add a narrow read-only command allowlist to Claude Code settings. |
| [readme-audit](skills/4-occasional/readme-audit/SKILL.md) | Audit a README as both user-facing artifact and map of the repo's docs. |
| [rpr](skills/4-occasional/rpr/SKILL.md) | Generalize recent permission prompts into narrow local allowlist rules. |
| [shakedown](skills/4-occasional/shakedown/SKILL.md) | Audit script-calling skills across CWD, install, symlink, and permission scenarios. |
| [spike-360](skills/4-occasional/spike-360/SKILL.md) | Interrogate authority before introducing or moving a source of truth. |
| [swe-diagram](skills/4-occasional/swe-diagram/SKILL.md) | Generate interactive architecture and Git-history diagrams from local evidence. |
| [timbre](skills/4-occasional/timbre/SKILL.md) | Write copy in a specific human voice via a cartographer → drafter → critic pipeline. |
| [vendor-stack](skills/4-occasional/vendor-stack/SKILL.md) | Install the XYZ harness + optional PDDA runtime into a target repo. |
| [vscode-color](skills/4-occasional/vscode-color/SKILL.md) | Assign a stable per-repository VS Code workspace tint. |

## Verified Scope

This document is based on the current code in:

- [relay-automation/relay-drive.sh](relay-automation/relay-drive.sh)
- [relay-automation/relay-turn-lib.sh](relay-automation/relay-turn-lib.sh)
- [relay-automation/claude-turn.sh](relay-automation/claude-turn.sh)
- [relay-automation/codex-turn.sh](relay-automation/codex-turn.sh)
- [relay-automation/agy-turn.sh](relay-automation/agy-turn.sh)
- [relay-automation/poll.sh](relay-automation/poll.sh)
- [bin/tick](bin/tick)

Where a behavior is only described in comments or operator notes, this doc says so explicitly.

## Stack Model

There are five load-bearing layers:

```text
relay-drive.sh -> utils/py/relay_drive.py (default)
  supervisor loop; reads tick + thread status, picks the active actor, invokes one shim

codex-turn.sh / agy-turn.sh / claude-turn.sh -> matching utils/py/*-turn.py (default)
  per-agent dispatch shims; "is it my turn?", build prompt, run CLI, enforce containment

utils/py/rtl.py -> relay-turn-lib.sh
  shared containment bridge/core; allowlist, worktree isolation, scoped commit

RELAY-TURN (tick task)
  the turn pointer; claim / ping / release --to / done

relay-system/<date>/<slug>.md
  the thread file; STATUS and review blocks, but not the source of turn ownership
```

The shell entry points default to their Python implementations when `XYZ_PYTHON` is unset or `1`
and Python3.8+ is available. `XYZ_PYTHON=0` selects the historical inline Bash fallback; a missing
or too-old Python interpreter also falls back with a warning. Python dispatchers import the shared
`rtl` bridge and launch each agent CLI as a subprocess. The bridge still delegates containment to
`relay-turn-lib.sh`; `tick` projection and a Markdown thread remain the shared coordination state.

## What Decides Turn Order

The `RELAY-TURN` task is authoritative for turn ownership.

The driver reads `tick info <task>` and derives the current actor like this:

- `status: claimed` -> current actor is `claimer`
- `status: open` with `handoff-to` -> current actor is `handoff-to`
- anything else -> no live actor

The default logic lives in [utils/py/relay_drive.py](utils/py/relay_drive.py), reached through
[relay-automation/relay-drive.sh](relay-automation/relay-drive.sh), and matches
the fields printed by [bin/tick](bin/tick).

The thread file's `STATUS:` header signals terminal intent, not proof of approval:

- `Approved` or `Closed` plus a done token is necessary but insufficient for successful termination
- the driver must observe a successful reviewer-role turn, preserve the prior review text, and
  attest the nonempty added review bytes against the reviewed revision/artifact
- pre-existing terminal text without an attestation from the current driver run is rejected
- the header does not decide whose turn is next

`relay-drive.sh` enforces agreement between the two:

- file terminal + token still live -> exit `4` (`close mismatch`)
- file non-terminal + token gone -> exit `4`
- token actor did not move after a turn -> exit `3` (`no progress`)

## How a Turn Is Invoked

Each headless turn follows the same pipeline:

1. `relay-drive.sh` reads the current `RELAY-TURN` actor and exports `RELAY_AGENT`,
   `RELAY_FILE`, and `RELAY_TASK`.
2. The selected shim checks whether `RELAY_AGENT` matches its configured agent id.
   If not, it exits `0` and defers.
3. The shim calls `rtl_init` and `rtl_turn_prompt` from
   [relay-automation/relay-turn-lib.sh](relay-automation/relay-turn-lib.sh).
4. The shim calls `rtl_before` to snapshot the pre-turn `HEAD` and the working-tree
   dirty set, so enforcement later acts only on changes this turn introduced. (Without
   it, `rtl_enforce` cannot distinguish the turn's edits from pre-existing ones and
   would reset `HEAD` and exit `6` on any change — see
   [agy-turn.sh:97](relay-automation/agy-turn.sh#L97),
   [codex-turn.sh:62](relay-automation/codex-turn.sh#L62),
   [claude-turn.sh:122](relay-automation/claude-turn.sh#L122).)
5. The executing Python Codex and Claude shims run the model CLI with
   `subprocess.run(..., timeout=turn_timeout)`; agy uses its bounded process-group/idle loop.
   The historical Bash shims use the sleep/kill watchdog in `relay-turn-lib.sh`.
6. The shim calls `rtl_enforce`, which:
   - resets the repo if the agent committed during its turn
   - reverts off-allowlist tracked changes
   - stages only the allowlist
   - creates one file-scoped commit
   - never pushes

### Actual CLI invocations

| Agent | Invocation built by the shim |
|---|---|
| Codex | `env -u OPENAI_API_KEY codex exec -s workspace-write -c approval_policy=never --add-dir "<TICK_REPO_ROOT>/.tick" "<prompt>"` by default |
| agy | `agy --dangerously-skip-permissions --print-timeout 900s [--model ...] -p "<prompt>"` by default |
| Claude | `claude -p "<prompt>" --model claude-sonnet-4-6 --allowedTools "Bash,Read,Edit,Write" --permission-mode acceptEdits --output-format json --max-turns 12 --max-budget-usd 0.50` |

These core defaults come from the executing Python dispatchers; environment variables select
models, flags and the wall-clock cap. Codex strips the API key from its subprocess environment
unless explicitly allowed. The command text documents existing behavior; it changes no permissions.

## Containment Model

The shared containment contract lives in `relay-turn-lib.sh`, not in the individual shims.

### 1. Path allowlist

Every turn is constrained to:

- the relay thread file
- any extra paths passed in `ALLOW_PATHS`

Reviewer turns are stricter. If the thread file's first `NEXT:` line names `Reviewer`,
`rtl_init` drops `ALLOW_PATHS` and limits the turn to the relay file only.

### 2. Commit-bypass guard

If the agent moves `HEAD` during its turn, `rtl_enforce` does a hard reset back to the pre-turn
commit and exits `6`.

That is an intentional destructive action, but only against commits the turn itself created.

### 3. File-scoped commit, no push

After enforcement, `rtl_enforce` stages only the allowlisted paths and creates a commit only if
there is a staged diff:

```text
relay(<task>): <agent> turn (<tool> headless; no push)
```

No shim pushes.

### 4. Timeout watchdog

Timeout ownership follows the executing lane: Python Codex and Claude use `subprocess.run` with
a timeout; Python agy uses process-group wall/idle bounds. The shared Python
`utils/py/rtl.py::rtl_run_bounded` exists, but these three CLI dispatchers do not call it.
The historical Bash fallback uses `relay-turn-lib.sh::rtl_run_bounded`, its sleep/kill watchdog.

- default Python shims map ordinary CLI failures to `5` and timeout results to `7`
- Python Claude prioritizes containment result `6` over a failed or timed-out CLI
- Python Codex and agy return bounded timeout/failure results before the enforcement return code;
  their earlier off-lane worktree checks can separately exit `6`
- the historical Bash helper itself returns the command status, or `7` after its watchdog kill;
  individual shim failure handling remains in each dispatcher

### 5. Worktree isolation

Driven runs default to worktree isolation.

`relay-drive.sh` exports `RELAY_WORKTREE_ISOLATION=1` unless the operator explicitly overrides it.
When that flag is on:

- the shim creates a throwaway worktree at `ROOT@HEAD`
- the agent CLI runs with `cwd` set to that worktree
- `.tick` stays shared through `TICK_REPO_ROOT`
- only allowlisted files are copied back
- any off-lane edit in the worktree is discarded and the turn fails with exit `6`

This is why the normal architecture is stronger than a simple "run then revert" story: the default
supervised path isolates writes before enforcement runs.

Direct shim invocation is different: each leaf shim still treats worktree isolation as opt-in unless
the caller exports `RELAY_WORKTREE_ISOLATION=1`.

## The `tick` Token Lifecycle

The relay pointer is a normal `tick` task whose fields are projected by the kernel:

```text
tick claim   RELAY-TURN --agent codex --paths ...
tick ping    RELAY-TURN --agent codex
tick release RELAY-TURN --agent codex --to claude-a
tick done    RELAY-TURN --agent codex
```

In `tick info`, the supervisor reads:

```text
status:   open|claimed|done|...
claimer:  <agent>        # only when claimed
handoff-to: <agent>      # when an open task is reserved for the next actor
```

The important architectural point is that handoff is encoded in `tick` state, not inferred from
the thread file body.

### Foreign-CWD safety (GH-12)

The coordination-mutation verbs (`claim` / `take` / `scope` / `release` / `break` / `done` /
`ping` / `reap`) resolve the repo root as `TICK_REPO_ROOT` → `git rev-parse` → cwd. When that
root is *inferred* (not pinned via `TICK_REPO_ROOT`), `tick` echoes the resolved root to stderr
and **refuses** the verb if that repo has no `.tick/events` — so a mutating call from the wrong
working directory fails loudly instead of silently no-op'ing in (or auto-creating) the wrong
repo's log. Driven turns and the shims pin `TICK_REPO_ROOT` to the harness clone, so they stay on
the trusted path. Verified against [bin/tick](bin/tick); detail in
[PROJECT/3-COMPLETED/GH-12-TICK-FOREIGN-CWD-SILENT-NOOP.md](PROJECT/3-COMPLETED/GH-12-TICK-FOREIGN-CWD-SILENT-NOOP.md).

## Agent-Specific Behavior

### Codex shim

Verified default behavior from [utils/py/codex-turn.py](utils/py/codex-turn.py), reached through
[relay-automation/codex-turn.sh](relay-automation/codex-turn.sh):

- strips `OPENAI_API_KEY` unless `CODEX_ALLOW_API_KEY=1`
- defaults to `codex exec -s workspace-write -c approval_policy=never`, adding the shared `.tick` path
- defaults to a persistent transcript under `relay-system/logs/<date>/` unless `CODEX_LOG` is set
- does not capture token stats yet

Operational note from code comments, not runtime enforcement:

- the comments warn that Codex may need a looser approval/sandbox config on a fresh device

### agy shim

Verified default behavior from [utils/py/agy-turn.py](utils/py/agy-turn.py), reached through
[relay-automation/agy-turn.sh](relay-automation/agy-turn.sh):

- runs `agy -p` headlessly with `--dangerously-skip-permissions`
- pins `--print-timeout` to the same wall-clock limit used by the watchdog
- treats `exit 0` plus an empty log as a hard failure (`exit 5`)
- warns in cross-repo mode that agy resolves relative paths against process CWD, not `AGY_TURN_ROOT`

Operational consequence:

- cross-repo relay prompts may need absolute target paths inside the thread content for agy to find
  the right files

### Claude shim

Verified default behavior from [utils/py/claude-turn.py](utils/py/claude-turn.py), reached through
[relay-automation/claude-turn.sh](relay-automation/claude-turn.sh):

- pins the model, default `claude-sonnet-4-6`
- sets `--allowedTools "Bash,Read,Edit,Write"`
- blocks selected external commands by shadowing them on `PATH`
- captures token counts from JSON output and records them with `tick cost`

The PATH shadow is a guardrail, not a perfect sandbox. The code comments are explicit that an
absolute-path call could bypass it; worktree isolation is the stronger boundary.

## End-to-End Turn Example

```text
relay-drive.sh reads tick info RELAY-TURN
  -> actor = codex
  -> exports RELAY_AGENT=codex
  -> runs codex-turn.sh

codex-turn.sh
  -> confirms RELAY_AGENT matches CODEX_AGENT
  -> builds the shared prompt
  -> default Python dispatcher runs codex exec under subprocess.run(timeout=...)
  -> codex edits the relay file and uses ./bin/tick to ping/release or done
  -> rtl_enforce reverts off-lane changes, stages only the allowlist, commits, no push

relay-drive.sh
  -> re-reads RELAY-TURN
  -> if actor moved, continue
  -> terminal STATUS + done requires this driver's successful reviewer-turn attestation
  -> attest nonempty appended review bytes against reviewed revision/artifact, then stop
  -> pre-existing terminal text or unattested approval escalates
```

The key invariant is simple: the model writes the review state and moves the token; the harness owns
containment and commits.

## Adjacent Drivers

`poll.sh` is not the turn-taker. It is a decision engine that answers whether to:

- run the runner
- run the watchdog
- idle
- stop
- nudge a non-Claude peer

In relay mode it uses the same split as `relay-drive.sh`:

- `tick` decides whose turn is runnable
- the relay file's `STATUS:` decides whether the loop is terminal

## Adjacent Subsystems

The GH-32 RELEASES ledger, the Product Release System (PRS), has its own authority split (SQLite at
runtime, a GID-keyed SQL dump at git merge boundaries) and its own transform triggers — see
[RELEASES-DB-FAQS.md](RELEASES-DB-FAQS.md).
In legacy mode, `releases roadmap sync` mirrors the markdown ledger into `roadmap_items`.
In this repo's releases mode, the RELEASES DB is authoritative and that legacy sync is a no-op.

## The Ledger and its Derived Views

`releases.db` is the source of truth for this repo's roadmap and release ledger. Three human-readable
views are *derived* from it (`LEADERBOARD.md`, `RELEASES-PREVIEW.html`, `LEADERBOARD.html`), and every one of them is **adopted by presence**: a generator refreshes
a view only if that file already exists at the repo root. A repo that never baked one — a fixture, a
fresh clone, a vendored `.xyz/` install — is a silent no-op, not an error. The ledger's `projections`
setting precedes that check for ordinary ledger writes and hosted reconciliation: `off` disables
their automatic refreshes, while the default `auto` leaves the decision to presence (set via
`pdda-install.sh --projections`). The merge resolver explicitly rebuilds adopted views after a
ledger merge; it checks presence and deletions independently of this setting.

Ordinary ledger writes automatically refresh adopted HTML views; hosted reconciliation refreshes
the adopted preview and Markdown leaderboard. Explicit generators remain available to create a
view for adoption. Presence and deletion handling make views addable and removable without
changing consumers.

> For the whole of it on one canvas — truth, generators, the adoption gate, all three views, and every
> write path together — open the generated pan-and-zoom map at
> [`ARCHITECTURE/ledger-diagram.html`](ARCHITECTURE/ledger-diagram.html) (spec:
> [`ledger-diagram.json`](ARCHITECTURE/ledger-diagram.json); rebuild per
> [`ARCHITECTURE/README.md`](ARCHITECTURE/README.md)).

```mermaid
flowchart TD
    subgraph truth["Source of truth — GH-32"]
        DB[("releases.db<br/>SQLite, runtime")]
        SQL["releases.sql<br/>GID-keyed dump,<br/>the git merge surface"]
        DB <-. "dump / rebuild" .-> SQL
    end

    subgraph gens["Generators — always available, never deleted"]
        G2["utils/leaderboard.sh"]
        G3["export_timeline.py --preview"]
        G4["export_timeline.py --leaderboard"]
    end

    subgraph views["Derived views at the repo root — all opt-in"]
        V2["LEADERBOARD.md<br/>not adopted here (GH-727)"]
        V3["RELEASES-PREVIEW.html<br/>not adopted here"]
        V4["LEADERBOARD.html<br/>not adopted here"]
    end

    subgraph consumers["Automatic refresh and view staging paths"]
        C1["releases_app.py<br/>refresh_preview() — after a DB write"]
        C2["releases-merge-resolve.sh<br/>— after a ledger merge"]
        C2a["merge-cleanup ledger_merge.py<br/>— during a landing batch"]
        C3["wave_reconcile.py<br/>— after a merged PR"]
        C4["express.py / jog_run.py<br/>— stage into a lane commit"]
    end

    SWITCH{{"projections setting<br/>is off?"}}
    GATE{{"does the file already<br/>exist at the repo root?"}}

    DB --> gens
    C2a --> C2
    C1 -- "HTML refresh" --> SWITCH
    C3 -- "preview + Markdown" --> SWITCH
    C4 -- "via ledger writes" --> SWITCH
    C2 -- "explicit merge rebuild" --> GATE
    SWITCH -- "yes: views disabled" --> SKIP["skip — silent no-op"]
    SWITCH -- "no: auto / on" --> GATE
    GATE -- "no: NOT adopted" --> SKIP
    GATE -- "yes: adopted" --> gens
    G2 --> V2
    G3 --> V3
    G4 --> V4

    style SWITCH fill:#fff3cd,stroke:#997404
    style GATE fill:#fff3cd,stroke:#997404
```

### Adopted by presence across all derived views (GH-567)

Previously, `ROADMAP-DASHBOARD.md` was an asymmetric, required root Markdown view enforced by a
pre-push staleness guard and `router_audit.py`. Under GH-567, `ROADMAP-DASHBOARD.md` and its staleness
machinery were retired to eliminate merge collisions and synchronization churn. Under GH-727 the
committed `LEADERBOARD.md` was retired the same way: the file was deleted and its generator kept.
`bash utils/leaderboard.sh` now prints the ranked Markdown to stdout when no root copy exists.

All remaining views (`LEADERBOARD.md`, `RELEASES-PREVIEW.html`, `LEADERBOARD.html`) are strictly opt-in,
and none is adopted in this repo. Delete one and every consumer stops refreshing it. Render it to the
repo root and commit it (for the Markdown view, `LEADERBOARD_OUTPUT=LEADERBOARD.md bash
utils/leaderboard.sh`), and every consumer resumes. That is why retiring or adding a view is a deletion or addition rather than a refactor.
Roadmap queries are now served on-demand via `python3 utils/py/releases_app.py roadmap list`.

### Two ways the gate used to leak, and how they were closed (GH-474)

The rule above was stated everywhere and enforced almost everywhere. Two paths ignored it, and
either one silently resurrected a view somebody had deliberately removed:

- **`wave_reconcile.py` refreshed `RELEASES-PREVIEW.html` unconditionally.** This repo reconciles
  after every merged PR, so an un-adopted preview came back within a day. Now presence-gated like
  the rest. Pinned by `test/gh202-wave-reconcile-issue-state.sh`, whose stub exporter *writes* the
  artifact when invoked — so "absent afterwards" proves the step did not run, and a companion
  assertion proves an adopted view is still refreshed, so the gate cannot decay into a mute button.
- **`releases-merge-resolve.sh` treated every unmerged view as "take either side and regenerate."**
  For a delete/modify conflict that restores a deleted file. Working-tree presence cannot detect
  this and that is the trap: during a delete/modify the surviving side's copy is sitting right
  there, so a `-f` test reports "adopted" for a file one side just removed. The resolver now reads
  both commits and honours the deletion. The hole was symmetric, so
  `test/gh57-live-merge-resolve.sh` scenario 9 drives a real `git merge` in **both** directions.

The lesson generalises past these two files: **an adoption rule enforced by four consumers out of
six is not an adoption rule.** A view is only removable if every write path agrees it is optional.
## The Roadmap Query Pipeline (GH-567)

`releases.db` is the roadmap's source of truth. Previously, `ROADMAP-DASHBOARD.md` was a committed derivation
of it, kept in sync via `githooks/dashboard-staleness-guard.sh` and `utils/roadmap-dashboard.sh`. Under GH-567,
the committed Markdown dashboard and its push guard were excised to eliminate merge collisions and synchronization churn.

Roadmap queries are now served directly on-demand via:
- `python3 utils/py/releases_app.py roadmap list` (human/terminal default)
- `python3 utils/py/releases_app.py roadmap list --json` (machine/automation interface, consumed by `utils/hq/rollup.sh`)
- `python3 utils/py/releases_app.py roadmap render` (on-demand ephemeral export)

## Non-Claims

This document does not claim:

- that every operational warning in comments has been re-proven in a live environment today
- that detached child processes are impossible in every CLI path
- that the relay thread format alone is enough to recover ownership without `tick`

The code supports a stronger and narrower claim: ownership is `tick` state, review content is the
thread file, and safety/commit behavior is centralized in `relay-turn-lib.sh`.
