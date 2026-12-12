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
  - Changing the Flightdeck dashboard UI, connector protocol, aggregator semantics or REGISTRY (the only shared-code change is an optional reader-order parameter whose default keeps today's order)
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
| Plan QA Approved (round 4/4). Implementation, smoke receipt (105/105, five red controls, probe 68/68) and final QA rounds 1-3 fixes done. **Final QA escalated at the restricted round 4** (`relay-system/2026-12-12/gh1911-final-qa.md`): R10 and the receipt nit closed; one [Should] remains open (R11 mixed case: a pointerless grandchild inherits `issue:7` when its parent thread resolves to `{issue:7, thread:A}`; expected `thread:B`). Review allowance spent; no fifth review. | Operator decision: authorize the one-line fix (check uniqueness on the full resolved key set) and how to review it, or accept the finding as a known limitation; then full-gate qualification in a disposable clone and the PR. Attempt reservation `GH-1911-start-task` left open. |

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
  returns `{schema_version, generated_at, snapshot_id, sources, repos, coverage, truncated}`. Each repo carries
  `lanes` (prompt sessions: `thread_title`, `task`, `prompt_text`, `issue`, `issues`, `prs`,
  `branch`, `parent_thread_id`, `last_prompt_at`, `source_ref`), `issues`, `prs` (with
  `readiness`, `issue`, `issues`, `is_draft`, `is_merged`, `state`), `events` (commits with
  `issues`, `occurred_at`) and `checkouts`. Repo ids are canonical `github.com/owner/name` keys, or `local/<slug>` when no GitHub alias resolves (`aggregate.py:73-79`).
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
- **Rollback:** delete the skill folder, `src/flightdeck/digest.py`, the index row and the optional `order` parameter. No state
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
{ "generated_at", "snapshot_id", "window": {"hours", "since"},
  "sources": [ {"id", "availability", "coverage"?, "error"?} ... ,   # snapshot source.id copied
               {"id": "github_prs", ...}, {"id": "github_issues", ...} ],
  "read_order": ["xyz_work"?, "t3_code", "rebalance", "clio", ...],   # actual reader order
  "truncated": bool,
  "repos": [ { "repo_id", "name", "last_activity",
      "segments": [ { "key", "label", "sources": [...], "first_at", "last_at",
          "issue": {number, title, state, url} | null,
          "prs": [ {number, title, state, draft, merged, readiness, url, updated_at} ],
          "pr_status": "open" | "merged" | "closed" | "none",
          "pr_checked": ["t3_code", "rebalance", "github_prs", ...]   # sources that were ok
          "prompts": [ {at, agent, source, text<=240} ]  (newest 3),
          "commits": [ {at, summary, sha7} ]  (newest 5),
          "threads": [ thread titles ] } ] } ] }
```

1. **Config:** `ConnectorConfig.from_environment()`, then always union `t3_code` into `enabled`
   with `dataclasses.replace` (also when `FLIGHTDECK_CONNECTORS` or a config-file `connectors`
   list is set; the operator asked for T3 as the first source). The digest prints to local stdout
   only, so the README's reason for keeping T3 off — an unauthenticated HTTP endpoint
   (`web/flightdeck/README.md:13-16`) — does not apply.
2. **Snapshot and read order:** requirement 1 asks to scan T3 first. `read_connectors`
   (`connectors.py:975-992`) walks `REGISTRY` in its fixed order (T3 last) under one shared
   deadline, so a slow earlier reader can starve T3. Smallest change through the existing path:
   add an optional `order: Sequence[str] | None = None` parameter to `read_connectors` and pass it
   through `FlightdeckAggregator.snapshot(timeout, order=None)`. `None` keeps today's REGISTRY
   order, so the dashboard and server are unchanged. When given, readers run in that order and
   any REGISTRY id not listed runs after it in REGISTRY order; `xyz_work` stays first when
   enabled because later readers use its `established_issues` (`connectors.py:983-986`). The
   digest passes `("xyz_work", "t3_code", "rebalance", "clio")`, calls `snapshot(timeout=30, order=...)`,
   and emits `read_order` so the order is checkable; GitHub search runs after the snapshot. The
   `sources` array then follows that order too. A missing Rebalance DB is reported `unavailable`
   and the run continues ("if it exists"). Report presentation and evidence precedence follow the
   same order: T3 Code → Rebalance → Clio (→ Git Pulse) → GitHub.
3. **Activity vs. context:** the window (`>= now - hours`, exact timestamp) selects **activity**:
   lanes by `last_prompt_at`, events by `occurred_at`, PRs/issues by `updated_at`. Unparseable
   timestamps are dropped. PR/issue **context** (titles, state, linked PRs) is looked up in the
   whole snapshot, not just the window, so an older open PR still answers "is there a PR yet"
   for an in-window segment without changing its activity times or creating an old-only segment.
4. **Segment key per repo**, two passes. Pass 1 computes each lane's own key, first match wins:
   `issue:<N>` (`issue`, else first of `issues`) → `pr:<N>` (first of `prs`, else first
   `pr_targets` entry whose `repo_id` equals this repo; foreign-repo targets are ignored) →
   `branch:<name>` (ignoring `main`/`master`/`development`) → `thread:<t3_thread_id or session_id>`.
   Before pass 1, a lane with no issue but a PR ref resolves that PR through the snapshot's PR
   records: if PR N has an `issue`, the lane keys `issue:<that>` (so PR-only lanes and the PR land
   together, independent of lane order).
   Pass 2: a lane whose own key is only `thread:` and that has a parent inherits, in order:
   (a) the key of the exact parent prompt lane (`parent_prompt_id` = that lane's `id`, e.g.
   `t3:a`); else (b) the parent thread's key only if all of that thread's lanes resolved to one
   unique non-thread key; else (c) `thread:<parent_thread_id>`. So a reference-free child of the
   `t3:a → issue:7` prompt joins `issue:7` even when the same parent thread also has
   `t3:b → issue:8`. Events key by first of `issues`, else `misc` (unlinked commits). A PR with an
   `issue` joins `issue:<N>`; else a PR whose number a lane names joins that lane's key; else
   `pr:<N>`. Each PR attaches to exactly one segment. Conflicting references on one lane resolve
   by the first-match order above (issue beats PR).
   Label: issue title if known, else PR title, else T3 thread title, else first 80 chars of the
   task. Repo heading: `owner/name`, or the `local/<slug>` id when no GitHub alias exists
   (`contract.py:39-47`, `aggregate.py:73-79`).
5. **PR attachment and status:** attach every PR (in-window or context) linked to the segment.
   `pr_status` = open if any open, else merged, else closed, else `none`. Every available PR
   source is bounded (Rebalance caches a capped, partial set, `connectors.py:454-457,519`; the
   GitHub search sees only items updated in the window), so the digest never claims a PR does not
   exist: `none` always renders as "No PR found (checked: <pr_checked>)", where `pr_checked` lists
   the sources that were `ok`. No extra searches are added to prove absence.
6. **GitHub gap-fill** (skipped entirely with `--no-github`, no `gh` call made): two searches,
   each recorded as its own source entry (`github_prs`, `github_issues`) with `ok` or
   `read failed` + error, so a partial failure is visible and the run still exits 0:
   `gh search prs --involves=@me --updated ">=<since-date>" --limit 100 --json repository,number,title,state,url,updatedAt,isDraft,body`
   and `gh search issues --involves=@me --updated ">=<since-date>" --limit 100 --json repository,number,title,state,url,updatedAt,isPullRequest,body`
   (issue results with `isPullRequest` true are dropped; `isDraft` is not requested for issues).
   `--involves` is the operator's 2026-12-12 choice ("PRs/issues you authored, commented on, or
   reviewed"), not `--author`. The search is date-granular, so results are filtered again on the
   exact `updatedAt` cutoff. Repo key via `canonical_github_key`; PR→issue links via
   `work_references(title + body, repo)`. Items merge into the matching repo/segment (dedup by
   repo+number); new repos/segments get `sources: ["github"]`. Body text is used for linking only
   and never emitted.
7. **Order:** repos by `last_activity` desc; segments by `last_at` desc; repos with no in-window
   segment are omitted. Inside a segment, prompts list T3 before Clio at equal recency.

### `skills/2-daily/flightdeck/SKILL.md` (new)

Parameters: `--hours N` (default 24), `--serve` (also launch the dashboard), `--serve-only`
(launch, skip the digest), `--no-github`.

1. **Locate Forge** (flat deployed copies cannot assume `../../..`): `XYZ_REPO` env → the skill's
   own `../../..` when it contains `src/flightdeck/aggregate.py` → `~/.claude/skills/relay-xyz/find-harness.sh --root`
   → current git toplevel. Stop with a clear message if none has `src/flightdeck/`.
2. **`--serve`:** port `P=${FLIGHTDECK_PORT:-8768}`.
   - **Port occupied?** `lsof -nP -iTCP:$P -sTCP:LISTEN` first. If anything listens, never start
     or replace a process. Then `curl -sS -m 15 http://127.0.0.1:$P/flightdeck.json`: a 200 with
     `sources[]` → if `t3_code` is `disabled`, warn "a Flightdeck server is already running on P
     without T3 Code; stop PID <pid> and rerun --serve"; if `unavailable`, report that distinctly;
     else report the URL. Any other answer (503, non-JSON, no answer) → report "port P is occupied
     by PID <pid> and not serving a healthy Flightdeck snapshot" and stop.
   - **Port free:** `mkdir -p ~/.flightdeck`, compute the effective set with the existing loader
     (covers `FLIGHTDECK_CONNECTORS`, a `FLIGHTDECK_CONFIG` file list and defaults):
     `python3 -c "from src.flightdeck.contract import ConnectorConfig as C; print(','.join(sorted(C.from_environment().enabled | {'t3_code'})))"`
     run from the Forge root, and start
     `FLIGHTDECK_CONNECTORS=<set> python3 -m src.flightdeck.server --port $P` in the background
     (the host's native background mechanism, output to `~/.flightdeck/server.log`). Poll
     `/flightdeck.json` for up to 20 s; on success confirm `t3_code` is `ok` in its sources and
     report `http://127.0.0.1:$P/flightdeck/` plus the PID to stop it. On timeout report failure
     with the last log lines; do not retry with a different port.
   - Note in the reply: T3 prompt text is then readable by any local process on loopback, per the
     operator's 2026-12-12 decision.
3. **Digest:** run `python3 -m src.flightdeck.digest --hours N [--no-github]` from the Forge root
   (`--no-github` forwarded when given).
4. **Write the report** (Markdown): a header with window, sources and any gaps (`truncated`,
   failed sources, read order); then per repo `## <owner/name>` (or `local/<slug>`), per segment
   `### <label> · \`<key>\`` (the key keeps equal labels distinct and lets the smoke trace it) with
   a non-empty 1-3 sentence plain-English summary of what moved (from prompts, commits, issue/PR state) and one
   PR line: `PR #N (<state>, <readiness>) <url>` or `No PR found (checked: <sources>)`. Every
   digest segment appears; none are merged or dropped. End with `## Trajectory`: 3-6
   sentences on where effort concentrated, what is converging toward merge, what stalled
   (activity but no PR), and context switching. Summaries are grounded in the digest only; no
   invented status.
5. **Save and print:** write `~/.flightdeck/reports/<YYYY-MM-DD-HHMM>.md` (mkdir -p), print the
   report in chat and the file path. Never post it to GitHub or commit it.

### Other edits

- `ARCHITECTURE.md` Skills Index: one row for `flightdeck` (2-daily).
- `web/flightdeck/README.md`: one short paragraph naming the digest command and the skill.

## Ordered Implementation Plan

0. Add the optional `order` parameter to `read_connectors` and `FlightdeckAggregator.snapshot` (default `None` = unchanged). Verify: existing `test/flightdeck/test_flightdeck.py` passes unchanged; a manual trace (`read_order` in digest output) shows `t3_code` before `rebalance` and `clio`, also with `FLIGHTDECK_REBALANCE_DB` pointed at a missing file.
1. Write `src/flightdeck/digest.py` per the spec. Verify: `python3 -m src.flightdeck.digest --hours 24 --no-github | python3 -m json.tool` succeeds on live data; `ruff check src/flightdeck/digest.py` clean; `python3 utils/pdda/check_inventory_ratchet.py --check` passes.
2. Add GitHub gap-fill. Verify: a run with `gh` shows `github_prs`/`github_issues` `ok` and at least one segment whose `sources` include `github`; a run with `PATH` stripped of `gh` shows both `read failed` and still exits 0 with connector data; `--no-github` shows no github source and makes no `gh` call.
3. Write `skills/2-daily/flightdeck/SKILL.md`, Skills Index row, README paragraph.
4. Focused checks: existing `test/flightdeck/test_flightdeck.py` (unchanged module behavior), skills lint used by the docs route, `utils/pdda/pdda.sh run`.
5. Smoke (GH-1088), manual check, no suite. **Privacy boundary:** raw snapshot JSON, digest
   JSON, report copies and red-control copies stay in `~/.flightdeck/smoke/2026-12-12/` (private,
   never committed). The committed receipt under `TESTS-RESULTS/2026-12-12+GH-1911/` holds only the
   commands (with home paths replaced by `~`), exit statuses, counts, keys with repo ids replaced by
   short SHA-256 prefixes, check verdicts and `provenance.jsonl`; no prompt text, titles or private
   repo names. Before commit, grep the receipt for the witness prompt's first 30 chars and every
   non-public repo name from the digest; any hit fails the receipt.
   - **Main path:** invoke the committed skill file (`skills/2-daily/flightdeck/SKILL.md`) end to end
     for 24h. Save the raw snapshot JSON and the digest JSON. A one-off comparison command recorded
     in the receipt (a) picks an **input witness** from the raw snapshot independently of the
     digest: an in-window lane with no issue/PR refs (e.g. this session's own T3 thread), computes
     its expected key, and fails unless that `(repo, key)` is in the digest JSON and its heading is
     in the saved Markdown (the receipt records only the hashed key); (b) extracts every `(repo, key)` from the JSON and every `## repo` /
     `### … · key` heading from the Markdown and fails unless they match one-to-one; (c) fails if
     any segment lacks a non-empty summary or a PR line, or `## Trajectory` is missing. **Red
     controls**, recorded: removing the witness segment from both the digest JSON and the report
     copy fails check (a); removing one PR-less segment from the report copy only fails (b); two
     segments with equal labels but distinct keys pass intact.
   - **Grouping witness:** record (hashed keys and lane counts only) one repo where ≥2 lanes share an `issue:` segment, and a T3 child
     lane (with `parent_thread_id`) that landed in its parent's segment, if present in live data
     (else say so).
   - **Adjacent paths:** `--serve` twice (second call starts nothing, same PID); `--serve` with
     `FLIGHTDECK_CONNECTORS=clio` (server sources show `clio` and `t3_code` enabled); `--hours 1`
     (small or empty window renders cleanly; no activity older than 1h; any older PR appears only
     as context on an in-window segment).

## Acceptance Criteria & Verification Scope

- [ ] The skill file exists and is the thing invoked in the smoke (a missing skill fails the main path).
- [ ] Every digest segment appears in the saved report with a summary and exactly one PR line (`PR #N ...` or `No PR found (checked: …)`), plus a Trajectory section. Rejection: the JSON↔Markdown comparison fails on the red-control copy with a PR-less segment removed.
- [ ] Segments are grouped repo → task: lanes naming the same issue in one repo land in one segment; a reference-free T3 child joins its parent's segment. Witness: smoke receipt.
- [ ] Window honored: no activity older than `--hours`; older PRs appear only as context on in-window segments. Witness: `--hours 1` run.
- [ ] GitHub gap-fill adds the operator's PRs/issues from repos without Rebalance data, each search degrades to a visible `read failed` source without failing the run, and `--no-github` makes no call.
- [ ] `--serve` starts the existing server with `t3_code` unioned into the connector set (also under an explicit `FLIGHTDECK_CONNECTORS`), never starts or replaces a second one on the same port, and warns when a running server lacks `t3_code`.
- [ ] Digest `read_order` shows `t3_code` before `rebalance` and `clio` (GitHub after the snapshot), including with the Rebalance DB absent; the dashboard's default order is unchanged (existing flightdeck tests).
- [ ] The digest and skill write nothing persistent outside `~/.flightdeck/` (`--snapshot-out` refuses other paths; the existing T3 connector's private temporary WAL copy, documented in `web/flightdeck/README.md`, is unchanged); nothing is posted to GitHub; the committed smoke receipt contains no prompt text or private repo names (grep check above).
- [ ] Inventory ratchet, ruff and existing flightdeck tests stay green; no new test files (GH-831).

Test non-scope: no new suites, fixtures or registry entries; no fuzzing of the grouping rules.

## Implementation notes (2026-12-12)

- Smoke on live data surfaced three grouping fixes, all inside `digest.py` and within the plan's rules: a bare `#N` that is a known PR (snapshot or GitHub) is a PR reference, not an issue; `pr:` segments merge into their PR's linked issue; untitled segments are labelled by their latest commit subject.
- `read_order` reports the observed order from the snapshot's `sources` array instead of a computed list.
- The skill renders issue-update-only segments (no prompts, commits or PRs) as one compact bullet each, so a 100+ segment day stays readable. Every segment still has its key, a summary and a PR line.
- Known limitations (upstream, not changed here): T3 files threads under the project they started in; squash-merge `(#N)` subjects read as issue refs; aggregator caps can cut older prompts. All three are listed in the smoke receipt.
- Final QA round 1 fixes: the exact parent prompt's key wins even when it is a `thread:` key; PR attachment uses each lane's normalized same-repo PR refs (explicit, `pr_targets`, bare known-PR numbers); a newer GitHub search row refreshes cached PR/issue state (an older row never overwrites); only `commit` events count as commits; untitled labels never crash on empty subjects; the digest copies snapshot records instead of mutating them; `--snapshot-out` is confined to `~/.flightdeck/`; the report has exactly one `PR:` line per segment.

- Final QA round 2 fixes: an unlinked PR takes the one issue that lanes naming it agree on (so a PR-only lane joins that issue in any lane order); reference-free children follow the exact parent-prompt chain to its resolved key, with a cycle stop.
- Final QA round 3 fixes: PR→issue resolution (record link, else lane-agreed issue) is shared by lanes, commits, PR segments and attachment; the parent-thread fallback uses the thread's resolved keys (with cycle protection) and keeps `thread:<parent>` when they disagree.
