# Flightdeck HTML app

Run from the repository root:

```bash
python3 -m src.flightdeck.server
```

Open <http://127.0.0.1:8768/flightdeck/> (overview) or <http://127.0.0.1:8768/flightdeck/timeline> (horizontal prompt timeline). The server binds to loopback only and
refreshes no source. The browser reads a new passive snapshot every 150 seconds.

The static registry contains six connectors enabled by default (`rebalance`, `clio`,
`git_pulse`, `topology`, `continuity`, and `t3_code`) plus the optional `xyz_work`. Defaults discover the canonical local
Rebalance database, `~/.claude/prompt-log.jsonl`, `~/git-pulse-sync`, and `~/.t3/userdata/statev2.sqlite`. Topology
and continuity stay unavailable until their existing producers persist versioned
JSON and the paths are configured.

Optional environment variables:

| Variable | Meaning |
|---|---|
| `FLIGHTDECK_PORT` | Loopback port; default `8768` |
| `FLIGHTDECK_CONNECTORS` | Comma-separated enabled connector IDs; empty means none |
| `FLIGHTDECK_XYZ_ROOTS` | `:`-separated repo roots for the in-progress work view (`xyz_work`); off when unset. If `FLIGHTDECK_CONNECTORS` or the `connectors` list in `FLIGHTDECK_CONFIG` is set, it must also list `xyz_work` |
| `FLIGHTDECK_REBALANCE_DB` | Rebalance SQLite path |
| `FLIGHTDECK_CLIO_JSONL` | CLIO-compatible prompt JSONL path |
| `FLIGHTDECK_GIT_PULSE_DIR` | Git Pulse sync root |
| `FLIGHTDECK_PULSE_DEVICE` | This Mac’s Git Pulse device ID. Enables timeline favorites and stories with an enrolled fleet checkout. |
| `FLIGHTDECK_TOPOLOGY_JSON` | Existing scanner's versioned topology snapshot |
| `FLIGHTDECK_CONTINUITY_JSON` | Existing producer's versioned milestone/handoff snapshot |
| `FLIGHTDECK_T3_DB` | Read-only T3 Code `statev2.sqlite` path; default `~/.t3/userdata/statev2.sqlite` |
| `FLIGHTDECK_CONFIG` | Optional JSON file containing the same lowercase path keys and `connectors` array |

Source pills read `ok`, `off` or `not set up` (grey), `partial` (amber; a row or root cap was hit,
but nothing failed to read), `read failed` (red, including when one `xyz_work` root fails;
the tooltip names the error and the variable to check), or `stale`. Hover a pill
for how to enable it. Cards show **Progress not measured** because no source yet
reports a progress window. That is expected, not an error.

The connector protocol is intentionally static: add one module reader and one
`REGISTRY` entry. Connectors parse and attribute; aggregation owns identity,
deduplication, progress, coverage, and PR readiness.

Regenerate or verify design tokens:

```bash
python3 -m src.flightdeck.tokens
python3 -m src.flightdeck.tokens --check
```

The production app supports overview (A), repository focus (B), issue focus (C),
spotlight dimming, Escape one-level navigation, swipe/drag, a copyable handoff,
6 PM wrap-up countdown, and system/dark/light appearance. Reference mockups under
`docs/mockups/flight-dashboard/` remain unchanged.

## Timeline favorites and stories

Use the private Git Pulse checkout already configured for this Mac, with fleet
mode enabled. Set `FLIGHTDECK_PULSE_DEVICE` to the device ID in the local
`~/.config/git-pulse/config.sh`. For example:

```bash
FLIGHTDECK_PULSE_DEVICE=noels-mac-mini python3 -m src.flightdeck.server
```

Star a repository in the timeline to see its story blocks. Blocks split at a
45-minute idle gap or a three-hour span. **Summarize with Haiku** sends bounded
prompt and reported-outcome excerpts for that block using the signed-in Claude
Code CLI at high effort. The original prompt cards remain available for evidence.

Flightdeck writes the favorite choices and generated summaries under
`devices/<device-id>/flightdeck/`. The scheduled fleet collector publishes
these projections using its existing writer lock. Macs merge favorite changes by
timestamp and reuse cached summaries when the local prompt evidence matches.
New story JSON files carry the repo ID, arc start and end, generation time,
prompt IDs, and available source, IDE, and agent labels. They can be read
directly without a Flightdeck snapshot. T3 Code arcs identify their IDE.
CLIO supplies source and agent labels. Older cache files still load when
their matching activity is available. Raw prompt excerpts stay out of Pulse.

## Manual experimental harness

This harness is intentionally absent from `validate.sh`, CI workflows, and the
CI route registry. Run it only when debugging Flightdeck:

```bash
python3 -m src.flightdeck.manual_harness --check
python3 -m src.flightdeck.manual_harness
```

The second command serves the real UI at <http://127.0.0.1:8770/flightdeck/>
using temporary fixtures for all five connectors. Python 3 and Node.js are required;
there are no npm dependencies. Checks use a fixed clock and exercise the real HTTP
snapshot and production JavaScript selector. Cases cover continuous sessions older
than two hours, interleaved prompts, issue/PR URLs, multiple issues, topic changes,
stale/future timestamps, closed issues, open PRs carried across days, duplicate
commit evidence, two checkouts, and a milestone. Source-isolated assertions and
negative controls prevent fresh issue records from masking broken attribution.
Fixture bytes must stay unchanged after consumer reads. Interactive preview dates
are reset to the current time after the checks. Press Ctrl-C to remove the fixtures.

Issue cards retain today's observed context (browser local calendar day) and issues
linked to cached open PRs. Each card labels the basis and age; its timeline still
shows only the last hour. Issue titles/closing links associate PR review sessions;
PR title associations are inferred. Known closed issues are excluded. Prompt
follow-ups retain references when consecutive prompts are no more than two hours
apart; explicit new references replace the old topic. These are observed contexts,
not proof an agent process is still running. Existing snapshot limits and partial
source coverage still apply.

Known upstream gap: CLIO's installed Codex tailer can miss the first prompt when
it first discovers a rollout at EOF. Flightdeck does not read raw private rollouts
or backfill missing prompts. See the [visibility Recon Map](../../PROJECT/2-WORKING/recon-flightdeck-issue-visibility.md)
for the evidence and the bounded producer repair still needed.

PR rows remain verification-needed until a producer supplies current-head and required-policy attestation. Successful reads do not establish merge readiness. Prompt-only intent stays neutral; old or failed snapshots visibly expire, and Read latest remains available after polling pauses. All observed repositories remain scrollable. Basename-only records remain separate until an explicit identity/alias is available. Cached explicit closing links take precedence over title inference.
