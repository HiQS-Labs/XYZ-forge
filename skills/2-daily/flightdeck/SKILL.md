---
name: flightdeck
description: >-
  Summarize the operator's activity across every repo and project for the last N hours (default
  24) from the Flightdeck sources, in this order: T3 Code threads, the Rebalance HiQS signal (when
  its database exists), Clio prompts, then the operator's own GitHub PRs and issues across all
  orgs. Breaks the report into repo → task/mini-project segments, gives every segment a short
  summary and a PR line whether or not a PR exists yet, and ends with a trajectory read. Prints in
  chat and saves a dated Markdown copy under ~/.flightdeck/reports/; never posts to GitHub.
  --serve also launches the local Flightdeck dashboard with T3 Code enabled. Use for /flightdeck,
  "what have I been working on", "activity across all my repos", "where is my effort going",
  "start the flightdeck server". Not for this session only (current-session), one repo's open work
  (standup) or one topic in depth (where-are-we-at).
---

# Flightdeck

Turn the Flightdeck sources into a per-repo, per-task digest the operator can read in a minute.
The facts come from `python3 -m src.flightdeck.digest` (read-only; reuses the Flightdeck
connectors and aggregator). You write the summaries and the trajectory from those facts only.

## Parameters

| Parameter | Effect |
|---|---|
| `--hours N` | Activity window in hours (default 24). |
| `--serve` | Also launch the Flightdeck dashboard (see Step 2). |
| `--serve-only` | Launch the dashboard and skip the digest. |
| `--no-github` | Skip the GitHub search; no `gh` call is made. |

## Step 1 — locate the XYZ-forge checkout

Deployed copies of this skill are flat, so do not assume the repo is three folders up. Use the
first candidate that contains `src/flightdeck/aggregate.py`:

1. `$XYZ_REPO`
2. this skill's own directory `../../..` (resolve symlinks first)
3. `bash ~/.claude/skills/relay-xyz/find-harness.sh --root` (or the same locator under your app's skills root)
4. `git rev-parse --show-toplevel` of the current directory

None found → stop and say: "Flightdeck code not found; set XYZ_REPO to your XYZ-forge clone."
Run every command below from that root (`FORGE`).

## Step 2 — `--serve` / `--serve-only` (otherwise skip)

`P=${FLIGHTDECK_PORT:-8768}`.

1. **Is the port taken?** `lsof -nP -iTCP:$P -sTCP:LISTEN`. If anything listens, never start or
   replace a process:
   - `curl -sS -m 15 http://127.0.0.1:$P/flightdeck.json` returns JSON with `sources[]`:
     - `t3_code` is `disabled` → warn: "A Flightdeck server is already running on port P without
       T3 Code. Stop PID <pid> and rerun /flightdeck --serve."
     - `t3_code` is `unavailable` → report that T3 Code could not be read (its `error`).
     - otherwise report `http://127.0.0.1:$P/flightdeck/` as already running.
   - Any other answer (503, not JSON, no answer) → report "Port P is occupied by PID <pid> and is
     not serving a healthy Flightdeck snapshot" and stop Step 2.
2. **Port free:** `mkdir -p ~/.flightdeck`, then compute the connector set with the existing loader
   (it honours `FLIGHTDECK_CONNECTORS`, a `FLIGHTDECK_CONFIG` file and the defaults) plus T3 Code:

   ```bash
   cd "$FORGE"
   SET=$(python3 -c "from src.flightdeck.contract import ConnectorConfig as C; print(','.join(sorted(C.from_environment().enabled | {'t3_code'})))")
   FLIGHTDECK_CONNECTORS="$SET" python3 -m src.flightdeck.server --port "$P" >> ~/.flightdeck/server.log 2>&1
   ```

   Start the server line with your host's native background mechanism (for example Claude Code's
   `run_in_background`), not `nohup … &`. Poll `/flightdeck.json` for up to 20 seconds. On success,
   confirm `t3_code` is `ok` in its `sources[]` and report `http://127.0.0.1:$P/flightdeck/`
   (timeline: `/flightdeck/timeline`) and the PID to stop it. On timeout, report the failure with
   the last lines of `~/.flightdeck/server.log`; do not retry on another port.
3. Tell the operator once: with T3 Code on, any local process can read T3 prompt excerpts from the
   loopback endpoint while the server runs.

`--serve-only` ends here.

## Step 3 — run the digest

```bash
cd "$FORGE" && python3 -m src.flightdeck.digest --hours N [--no-github]
```

It prints one JSON document: `window`, `sources` (each `ok` / `disabled` / `unavailable` /
`read failed`, with `error`), `read_order`, `truncated`, and `repos[]` → `segments[]`. Each
segment has `key` (`issue:N`, `pr:N`, `branch:…`, `thread:…` or `misc`), `label`, `sources`,
`first_at`/`last_at`, `issue`, `prs[]` (`state`, `draft`, `readiness`, `url`), `pr_status`
(`open` / `merged` / `closed` / `none`), `pr_checked`, `prompts` (newest 3), `commits` (newest 5)
and `threads`. A non-zero exit or unparseable output → report it and stop; do not write a report
from guesses.

## Step 4 — write the report

Plain English, no invented status: every claim must come from a digest field.

```markdown
# Flightdeck — <local date time>, last <N>h

Sources: T3 Code <state> · Rebalance <state> · Clio <state> · GitHub <state>
<one line per gap: a source that is not ok (with its error); a GitHub search with `capped: true`
 ("GitHub PR search hit its 100-result limit; more activity may be missing", likewise for issues);
 or "Snapshot truncated: some repos or lanes were cut">

## <repo name>

### <segment label> · `<segment key>`
<1–3 sentences: what moved — the ask in the prompts, commits landed, issue/PR state changes.>
PR: #<n> (<state>[, draft][, <readiness>]) <url>[; #<n> (…) <url>]   ← all PRs on one line, or exactly:
PR: No PR found (checked: <pr_checked joined with ", ">)

## Trajectory
<3–6 sentences: where effort concentrated (repos/tasks by activity), what is converging toward
merge (open PRs), what is active without a PR yet, what stalled, and how much context switching.>
```

Rules:

- Repos in digest order; inside each, every segment in digest order. Do not drop, merge or rename
  segments; the key in each heading must match the digest.
- **Issue-update-only segments** (no `prompts`, no `commits`, no `prs`) render compactly, one bullet
  each, under a final `### Issue updates only` heading in that repo, still with their key, a short
  summary and the PR line:
  `- <label> · `<key>` — <≤15-word summary>. PR: No PR found (checked: …)`
- Every segment gets a non-empty summary and exactly one `PR:` line (several PRs share that line,
  separated by `; `). Show `readiness` only for open PRs. `pr_status: none` always
  renders as "No PR found (checked: …)", never "no PR exists": the sources are bounded.
- `misc` segments summarize unlinked commits; a `thread:` segment is a conversation with no issue,
  PR or branch reference yet. Say so plainly.
- Name the sources in the order above (T3 Code first) and prefer T3 evidence when sources disagree.
- Keep prompt quotes short (under ~20 words) and never paste secrets, tokens or file contents.

## Step 5 — save and print

`mkdir -p ~/.flightdeck/reports` and write the report to
`~/.flightdeck/reports/<YYYY-MM-DD-HHMM>.md` (local time). Print the report in chat, then the file
path. Never commit the report or post it to GitHub, Slack or any other service: it contains
private repo names and prompt text.

## Boundaries

- Read-only over local data and `gh search`; the skill's own writes are under `~/.flightdeck/`
  (the digest's `--snapshot-out` refuses any path outside it). The existing T3 Code connector reads a
  live database through a private temporary copy that it deletes after the read; that is unchanged
  connector behaviour, not a report output.
- No scheduler, no cache, no new connector. Data gaps are reported, not filled by guessing.
- The dashboard itself is documented in
  [`web/flightdeck/README.md`](https://github.com/HiQS-Labs/XYZ-forge/blob/development/web/flightdeck/README.md).
