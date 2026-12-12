# GH-1911 smoke receipt — `/flightdeck` digest skill

Manual check (GH-1088), no suite (GH-831). Candidate code: `5176658a15abef1b3e7105bdc3263049b9f3242e`.
Machine: operator's Mac, live local data. **Privacy boundary:** raw snapshot JSON, digest JSON,
the saved report and the red-control copies stay in `~/.flightdeck/smoke/2026-12-12/` and
`~/.flightdeck/reports/` and are not committed. This receipt holds commands, exit statuses,
counts and verdicts only: no prompt text, titles or repository names.

## Admission checks

| Check | Command | Result |
|---|---|---|
| Lint | `ruff check src/flightdeck/digest.py src/flightdeck/connectors.py src/flightdeck/aggregate.py` | exit 0, "All checks passed!" |
| Inventory ratchet (GH-777) | `python3 utils/pdda/check_inventory_ratchet.py --check` | exit 0, "clean (matches baseline, 0 new scripts/connects)" |
| Existing Flightdeck tests, before change (stash) | `python3 -m pytest -q -p no:cacheprovider test/flightdeck/test_flightdeck.py test/flightdeck/test_work_status.py` | 51 passed |
| Same, after change | same | 51 passed (default reader order unchanged) |

## Main path — the skill end to end, 24 h

Followed `skills/2-daily/flightdeck/SKILL.md` Steps 1, 3, 4 and 5 from the task clone.

- `python3 -m src.flightdeck.digest --hours 24 --snapshot-out ~/.flightdeck/smoke/2026-12-12/snapshot.json > ~/.flightdeck/smoke/2026-12-12/digest.json` → exit 0, about 7 s.
- Sources: `t3_code` ok (connector reported `message-cap`), `rebalance` ok, `clio` ok, `git_pulse` ok,
  `topology`/`continuity` unavailable (not configured), `github_prs` ok (uncapped), `github_issues` ok (uncapped);
  snapshot `truncated: true` (aggregator caps), shown in the report header.
- `read_order` (observed from the snapshot's source order): `t3_code, rebalance, clio, git_pulse, topology, continuity`.
- Digest: 10 repos, 106 segments. Keys: 90 `issue:`, 4 `pr:`, 5 `thread:`, 7 `misc`. PR status: 6 open, 15 merged, 85 none.
  52 segments are issue-update-only and render in the compact form.
- Report written to `~/.flightdeck/reports/2026-12-12-1418.md` (26 KB) and printed.
- Comparison (`check-report.py.txt` in this folder):
  `python3 check_report.py ~/.flightdeck/smoke/2026-12-12/snapshot.json ~/.flightdeck/smoke/2026-12-12/digest.json ~/.flightdeck/reports/2026-12-12-1418.md`
  → `segments json=106 report=106 equal-label-groups=2 witness=yes`, `VERDICT PASS`, exit 0.
  (a) Input witness: the newest in-window T3 lane with no issue, PR, branch or parent reference, picked from the
  raw snapshot independently of the digest. Its `thread:` key is present in the digest JSON and the report.
  (b) Every `(repo, key)` matches one-to-one between JSON and Markdown.
  (c) Every segment has a non-empty summary and a `PR:` line, and `## Trajectory` is non-empty.
  Two label groups share a label across distinct keys, and they pass intact.

### Red controls

| Control | Mutation | Result |
|---|---|---|
| Lost upstream | Witness segment removed from **both** the digest JSON and the report copy | exit 1: "(a) witness missing from digest JSON", "(a) witness missing from report" |
| Lost in report | One PR-less segment with prompts/commits removed from the report copy only | exit 1: "(b) 1 digest segment(s) missing from report" |

## Grouping rules — in-memory probe

`PYTHONPATH=. python3 probe-rules.py.txt`, which uses synthetic input with no live data. It runs once with the lanes in
the given order and once reversed. Both runs end in `PASS`:

- a reference-free T3 child whose `parent_prompt_id` points at the `issue:7` prompt joins `issue:7`
  even though the same parent thread also has an `issue:8` prompt;
- a PR-only lane (`prs=[9]`) and a lane whose bare `#9` was parsed as an issue both join `issue:7`
  through PR 9's linked issue;
- an open PR updated a week ago attaches once to the in-window `issue:7` as context. The segment's
  activity times are unchanged, and an unrelated week-old PR creates no segment;
- `none` keeps `pr_checked` = the ok sources (`t3_code`, `rebalance`).

No live example of an older context PR existed in the 24 h or 1 h windows. The probe above covers it.

## Adjacent paths

| Path | Command | Result |
|---|---|---|
| `--hours 1` | `python3 -m src.flightdeck.digest --hours 1` | exit 0; 7 repos, 30 segments; 0 segments with activity older than the window |
| Rebalance absent | `FLIGHTDECK_REBALANCE_DB=/nonexistent/rebalance.db python3 -m src.flightdeck.digest --no-github` | exit 0; `rebalance` unavailable (`FileNotFoundError`); `read_order` still starts `t3_code, rebalance, clio`; 4 repos |
| `--no-github` | `python3 -m src.flightdeck.digest --hours 24 --no-github` | exit 0; no `github_*` sources; no `gh` call |
| `gh` missing | `PATH=/usr/bin:/bin python3 -m src.flightdeck.digest --hours 24` | exit 0; `github_prs`/`github_issues` `read failed` (`FileNotFoundError: gh not on PATH`); connector data intact |
| `--serve`, explicit clio-only setting | port free (`lsof` exit 1); set computed by the skill's loader one-liner under `FLIGHTDECK_CONNECTORS=clio` → `clio,t3_code`; server started in background | `/flightdeck.json` 200, sources `clio` ok, `t3_code` ok, others disabled; `/flightdeck/` 200 |
| `--serve` second call | `lsof` shows the listener; snapshot inspected; nothing started | same PID before and after |
| Running server without T3 | server started with `FLIGHTDECK_CONNECTORS=clio`; skill Step 2.1 | `t3_code` disabled → warning "already running on port 8768 without T3 Code. Stop PID … and rerun"; nothing replaced |

Both test servers were stopped afterwards (port 8768 free, `lsof` exit 1).

## Known limitations (recorded, not fixed here)

- T3 Code files a thread under the T3 project it was started in. Sub-agent threads about other
  repos therefore appear under that project's repo, and their bare `#N` references are read in that repo.
- Squash-merge commit subjects ending `(#N)` are read upstream as issue references. Without PR
  context for that repo the segment keys as `issue:N` and is labelled by its commit subject.
- Aggregator caps (100 repos, 30 lanes per repo) can cut older prompts in very busy repos. The
  report header shows `truncated`.

## Privacy grep

The receipt was checked for the witness prompt's first 30 characters and for every repository name in the digest,
both case-insensitive. Result: 0 hits (see `provenance.jsonl`).
