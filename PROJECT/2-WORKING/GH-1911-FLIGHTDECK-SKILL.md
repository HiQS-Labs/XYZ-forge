---
gh_issue: 1911
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1911
title: "GH-1911: add /flightdeck cross-repo activity digest skill with optional --serve"
status: Active (2-WORKING)
created: 2026-12-12
updated: 2026-12-12
owner: operator (via /start-task)
doc_type: feature
effort: 2
complexity: 2
risk: 1
phases: 1
ratings_provisional: false
branch: feat/XYZ-forge-gh1911-flightdeck-skill-2026-12-12
non_goals:
  - Changing the Flightdeck dashboard UI, connector protocol, aggregator semantics or REGISTRY
  - Posting anything to GitHub (the digest carries private-repo names and prompt text)
  - A scheduler, daemon, cache, database or new connector
  - New test suites or registry entries (GH-831); verification is a manual smoke receipt
  - Publishing the skill to the XYZ mini children (xyz_mini_sync.py allowlist unchanged)
  - Deploying the skill globally via skills-army-hq (separate operator action)
related:
  - https://github.com/HiQS-Labs/XYZ-forge/issues/549
  - https://github.com/HiQS-Labs/XYZ-forge/issues/1704
goal: >
  Add skills/2-daily/flightdeck/SKILL.md plus one small read-only module,
  src/flightdeck/digest.py, that reuses the existing Flightdeck connectors and aggregator
  (T3 Code, Rebalance, Clio, Git Pulse) plus the operator's own GitHub activity to print a
  per-repo, per-task digest of the last N hours (default 24) with a PR line for every
  segment, and an optional --serve parameter that launches the existing Flightdeck server
  with the t3_code connector enabled.
---

# GH-1911 — `/flightdeck` cross-repo activity digest

## Status

| What was just completed | What's next |
|---|---|
| Intake (issue #1911, ledger row `rated 45/20/50/70`), fresh clone, recon and this plan | Codex plan QA via relay-xyz, then implementation |

## Observed problem

The operator works across many repos at once (XYZ-forge, its consumers, client repos) through
T3 Code, Claude Code, Codex, ZCode and agy. The Flightdeck dashboard already reads those
signals, but it is a live visual board; there is no command that answers "what have I been
doing across everything in the last day, task by task, and where is it heading?" as text an
agent can summarize and the operator can keep.

## Recon & Ground Truth

Inspected at base `a5371d7ffbb1755020bb390262d53c5fbb8ea60a` (`origin/development`).

- **Connectors** (`src/flightdeck/connectors.py`): `read_rebalance` (:389), `read_clio` (:185),
  `read_git_pulse` (:255) and the T3 Code reader (`t3_code`, opt-in, README "t3_code serves T3
  Code prompt and assistant-reply excerpts ... off until you name it"). `work_references`
  (:125) parses issue/PR references from free text and is reused for GitHub search results.
- **Aggregator** (`src/flightdeck/aggregate.py:47-53`): `FlightdeckAggregator(config).snapshot(timeout)`
  returns `{schema_version, generated_at, sources, repos, coverage, truncated}`. Each repo carries
  `lanes` (prompt sessions: `thread_title`, `task`, `prompt_text`, `issue`, `issues`, `prs`,
  `branch`, `parent_thread_id`, `last_prompt_at`, `source_ref`), `issues`, `prs` (with
  `readiness`, `issue`, `issues`, `is_draft`, `is_merged`, `state`), `events` (commits with
  `issues`, `occurred_at`) and `checkouts`. Repo ids are canonical `github.com/owner/name` keys.
- **Live probe** (2026-12-12, connectors `rebalance,clio,git_pulse,t3_code`): all four sources
  `ok`; 100 repos (cap hit, `truncated: true`), 35 with lanes, 24 with issues, 14 with PRs;
  282 lanes (158 T3, 124 Clio). So the data the skill needs already exists; only grouping,
  windowing and GitHub gap-fill are missing.
- **Config** (`src/flightdeck/contract.py:73-140`): `ConnectorConfig.from_environment()`;
  `FLIGHTDECK_CONNECTORS` replaces defaults; `t3_code` is not a default. Frozen dataclass, so
  `dataclasses.replace(cfg, enabled=...)` adds `t3_code` without touching the contract.
- **Server** (`src/flightdeck/server.py:83-100`): `python3 -m src.flightdeck.server [--port]`,
  loopback only, default port 8768 (`FLIGHTDECK_PORT`). Used as-is by `--serve`.
- **Inventory ratchet** (`utils/pdda/check_inventory_ratchet.py`, GH-777): new loose scripts under
  `utils/`, `scripts/`, `bin/` fail; direct `sqlite3.connect` outside gateways fails. A module in
  `src/flightdeck/` that only calls the aggregator and `gh` adds neither.
- **Skill layout** (`skills/README.md`): `skills/<tier>/<name>/SKILL.md`; the Skills Index row in
  `ARCHITECTURE.md` is part of the change; deployed copies are flat, so the skill must locate the
  Forge root rather than assume `../../..`. Existing locator pattern:
  `skills/2-daily/file-xyz-bug/find-xyz.sh` (env override → skill location → relay-xyz locator →
  current repo). The skill reuses that order in prose; no new locator script.
- **Publishing**: `utils/py/xyz_mini_sync.py` uses an explicit allowlist; a new skill is not
  published to children.
- **Prior art** (`prior_art_recon.py --query "flightdeck digest"`): #549 (closed) built the
  connector stream this reuses; no open PR or existing digest/skill. Not an existing fix.

### Mode before skill (GH-1299)

Checked: `standup` (this session + one repo's ledgers, script-rendered, 15-line cap, forbids
narrating agent work), `current-session` (this conversation only), `where-are-we-at` (one topic
deep-dive in one repo), `radar` (one repo's SDLC over 2-3 weeks, GitHub-first), `yesterday-today`
(one daily ledger issue). None judges the unit this asks for — cross-repo, cross-agent activity
from the Flightdeck sources grouped by task — and none owns the Flightdeck server. A new skill is
the smallest fit.

## Triangulate routing & Preflight Bet Check

- **Routing:** recon (done above, live snapshot probe) + ponytail. No debug lens: nothing is
  broken. Step 0b: the mechanism is needed because the snapshot is ~100 repos / hundreds of lanes
  of raw JSON; an agent cannot window and group that reliably by reading it. Evidence floor: one
  live snapshot probe (done) and a smoke run on real data.
- **Outcome sought:** one command that tells the operator, per repo and per task, what moved in
  the last day and whether a PR exists, plus where effort is trending.
- **Smallest viable bet:** one ~150-line read-only module that windows and groups the existing
  snapshot and appends `gh search` results; one SKILL.md that runs it, writes the summaries, saves
  the report, and optionally starts the existing server. Not built: UI changes, new connectors,
  caching, scheduling, GitHub posting.
- **Alternatives rejected:** (a) SKILL.md only, agent reads `/flightdeck.json` directly —
  rejected: hundreds of lanes and events, windowing and parent/child thread folding done by an
  LLM is error-prone and expensive. (b) Add a `--digest` flag to `server.py` — rejected: mixes a
  one-shot CLI into the long-running server's entry point. (c) Fold into `standup` — rejected
  above (different unit and scope).
- **Rollback:** delete the skill folder, `src/flightdeck/digest.py` and the index row. No state
  is written anywhere except the operator's own `~/.flightdeck/reports/`.

## PRS Rating Rationale (2026-12-12)

`rated 45/20/50/70`. Severity 20: no defect; the gap is visibility. Priority 45: operator asked
directly, no deadline, nothing blocked. Appeal 50 (neutral, no operator value given). Effort 70:
small change on existing code. Recurrence: not a defect class; n/a. Uncertainty: GitHub search
rate limits and the 100-repo snapshot cap (reported, not hidden).

## Design Specification

### `src/flightdeck/digest.py` (new, read-only)

`python3 -m src.flightdeck.digest [--hours 24] [--no-github]` prints one JSON document:

```
{ "generated_at", "window": {"hours", "since"},
  "sources": [ {connector, availability, error?} ... , {"connector": "github", ...} ],
  "truncated": bool,
  "repos": [ { "repo_id", "name", "last_activity",
      "segments": [ { "key", "label", "sources": [...], "first_at", "last_at",
          "issue": {number, title, state, url} | null,
          "prs": [ {number, title, state, draft, merged, readiness, url, updated_at} ],
          "pr_status": "open" | "merged" | "closed" | "none",
          "prompts": [ {at, agent, source, text<=240} ]  (newest 3),
          "commits": [ {at, summary, sha7} ]  (newest 5),
          "threads": [ thread titles ] } ] } ] }
```

1. **Config:** `ConnectorConfig.from_environment()`. If `FLIGHTDECK_CONNECTORS` is unset, add
   `t3_code` with `dataclasses.replace` (the digest is local stdout, so the README's reason for
   keeping T3 off — an unauthenticated HTTP endpoint — does not apply). An explicit
   `FLIGHTDECK_CONNECTORS` is respected unchanged.
2. **Snapshot:** `FlightdeckAggregator(config).snapshot(timeout=20)`; copy `sources` and
   `truncated` through so gaps are visible.
3. **Window:** keep lanes by `last_prompt_at`, events by `occurred_at`, PRs/issues by
   `updated_at`, all `>= now - hours`. Unparseable timestamps are dropped.
4. **Segment key per repo**, first match wins:
   `issue:<N>` (lane/event/PR `issue` or first of `issues`; a PR with no issue but a lane naming it
   joins that lane's key) → `pr:<N>` → `branch:<name>` (lane `branch`, ignoring default branches
   `main`/`master`/`development`) → `thread:<parent_thread_id or t3_thread_id or session_id>`
   (T3 child lanes fold into the parent thread) → `misc` (unlinked commits).
   Label: issue title if known, else PR title, else thread title, else first 80 chars of the task.
5. **PR attachment:** every in-window PR whose `issue`/`issues` match a segment's issue attaches
   to it; otherwise it becomes its own `pr:<N>` segment. Also attach out-of-window **open** PRs
   linked to an in-window issue segment, so "is there a PR yet" is answered even if the PR was
   opened earlier. `pr_status` = open if any open, else merged, else closed, else `none`.
6. **GitHub gap-fill** (skipped with `--no-github` or when `gh` is missing / fails; the failure is
   recorded as a `github` source with `availability: "read failed"` and the error): `gh search prs
   --involves=@me --updated ">=<since-date>" --limit 100 --json
   repository,number,title,state,url,updatedAt,isDraft,body` and the same for `gh search issues`.
   Repo key via `canonical_github_key`; PR→issue links via `work_references(title + body, repo)`.
   Items merge into the matching repo/segment (dedup by repo+number); new repos/segments are
   created with `sources: ["github"]`. Body text is used for linking only and never emitted.
7. **Order:** repos by `last_activity` desc; segments by `last_at` desc; repos with no in-window
   segment are omitted.

### `skills/2-daily/flightdeck/SKILL.md` (new)

Parameters: `--hours N` (default 24), `--serve` (also launch the dashboard), `--serve-only`
(launch, skip the digest), `--no-github`.

1. **Locate Forge** (flat deployed copies cannot assume `../../..`): `XYZ_REPO` env → the skill's
   own `../../..` when it contains `src/flightdeck/aggregate.py` → `~/.claude/skills/relay-xyz/find-harness.sh --root`
   → current git toplevel. Stop with a clear message if none has `src/flightdeck/`.
2. **`--serve`:** if `curl -fsS http://127.0.0.1:${FLIGHTDECK_PORT:-8768}/flightdeck/` already
   answers, report the URL and do not start a second server. Otherwise, from the Forge root,
   start `FLIGHTDECK_CONNECTORS=${FLIGHTDECK_CONNECTORS:-rebalance,clio,git_pulse,topology,continuity,t3_code} python3 -m src.flightdeck.server`
   in the background with output to `~/.flightdeck/server.log`, wait for that URL to
   answer, and report `http://127.0.0.1:<port>/flightdeck/` plus how to stop it (the PID).
   (Note: T3 prompt text is then readable by any local process on loopback, per the operator's
   2026-12-12 decision.)
3. **Digest:** run `python3 -m src.flightdeck.digest --hours N` from the Forge root.
4. **Write the report** (Markdown): a header with window, sources and any gaps (`truncated`,
   failed sources); then per repo `## <owner/name>`, per segment `### <label>` with a 1-3
   sentence plain-English summary of what moved (from prompts, commits, issue/PR state) and one
   PR line: `PR #N (<state>, <readiness>) <url>` or `No PR yet`. End with `## Trajectory`: 3-6
   sentences on where effort concentrated, what is converging toward merge, what stalled
   (activity but no PR), and context switching. Summaries are grounded in the digest only; no
   invented status.
5. **Save and print:** write `~/.flightdeck/reports/<YYYY-MM-DD-HHMM>.md` (mkdir -p), print the
   report in chat and the file path. Never post it to GitHub or commit it.

### Other edits

- `ARCHITECTURE.md` Skills Index: one row for `flightdeck` (2-daily).
- `web/flightdeck/README.md`: one short paragraph naming the digest command and the skill.

## Ordered Implementation Plan

1. Write `src/flightdeck/digest.py` per the spec. Verify: `python3 -m src.flightdeck.digest --hours 24 --no-github | python3 -m json.tool` succeeds on live data; `ruff check src/flightdeck/digest.py` clean; `python3 utils/pdda/check_inventory_ratchet.py --check` passes.
2. Add GitHub gap-fill. Verify: a run with `gh` shows a `github` source `ok` and at least one segment whose `sources` include `github`; a run with `PATH` stripped of `gh` shows `github` `read failed` and still exits 0 with connector data.
3. Write `skills/2-daily/flightdeck/SKILL.md`, Skills Index row, README paragraph.
4. Focused checks: existing `test/flightdeck/test_flightdeck.py` (unchanged module behavior), skills lint used by the docs route, `utils/pdda/pdda.sh run`.
5. Smoke (GH-1088), receipts under `TESTS-RESULTS/2026-12-12+GH-1911/`: main path = follow the skill end to end for 24h (report written, every segment has a summary and a PR line); adjacent path = `--serve` twice (second call detects the running server and starts nothing) plus `--hours 1` (small or empty window renders "no activity" cleanly).

## Acceptance Criteria & Verification Scope

- [ ] Every segment in the report has a summary and exactly one PR line (`PR #N ...` or `No PR yet`). Red control: a segment from a lane with no linked PR renders `No PR yet`, not omitted.
- [ ] Segments are grouped repo → task: lanes naming the same issue in one repo land in one segment; a T3 child thread folds into its parent's segment. Witness: smoke receipt shows a repo with ≥2 lanes in one issue segment.
- [ ] Window honored: nothing older than `--hours` appears except open PRs attached to an in-window issue. Witness: `--hours 1` run.
- [ ] GitHub gap-fill adds the operator's PRs/issues from repos without Rebalance data and degrades to a visible `read failed` source without failing the run.
- [ ] `--serve` starts the existing server with `t3_code` enabled and never starts a second one on the same port.
- [ ] Nothing is written outside `~/.flightdeck/`; nothing is posted to GitHub.
- [ ] Inventory ratchet, ruff and existing flightdeck tests stay green; no new test files (GH-831).

Test non-scope: no new suites, fixtures or registry entries; no fuzzing of the grouping rules.
