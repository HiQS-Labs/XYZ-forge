# GH-1911 smoke receipt — `/flightdeck` digest skill

Manual check (GH-1088), no suite (GH-831). Candidate code: `87ca7bf4096f0caa4027cc670f9e785c4821ecd0`. After that commit the branch merges `origin/development` (`cd6d0df3d`), which touches no Flightdeck files.
That revision includes the final-QA round 1-3 fixes plus the operator-authorized round-4 R11 fix (see below); this receipt replaces the earlier ones recorded at `5176658a1`, `f515b0949` and `0a7d23915`.
The checks ran on the operator's Mac against live local data.

**Privacy boundary:** raw snapshot JSON, digest JSON, the saved report and the red-control copies stay in
`~/.flightdeck/smoke/2026-12-12/` and `~/.flightdeck/reports/` and are not committed. This receipt holds
commands, exit statuses, counts, SHA-256-prefixed repo ids and verdicts only: no prompt text, titles or
repository names.

## Admission checks (at the candidate)

| Check | Command | Exit / result |
|---|---|---|
| Lint | `ruff check src/flightdeck/digest.py src/flightdeck/connectors.py src/flightdeck/aggregate.py` | 0, "All checks passed!" |
| Inventory ratchet (GH-777) | `python3 utils/pdda/check_inventory_ratchet.py --check` | 0, "clean (matches baseline, 0 new scripts/connects)" |
| Existing Flightdeck tests | `python3 -m pytest -q -p no:cacheprovider test/flightdeck/test_flightdeck.py test/flightdeck/test_work_status.py` | 0, 51 passed (also 51 before the change) |

## Main path — the skill end to end, 24 h

The run followed `skills/2-daily/flightdeck/SKILL.md` Steps 1, 3, 4 and 5 from the task clone.

1. `python3 -m src.flightdeck.digest --hours 24 --snapshot-out ~/.flightdeck/smoke/2026-12-12/snapshot.json > ~/.flightdeck/smoke/2026-12-12/digest.json` → exit 0.
2. Sources: `t3_code` ok (the connector reported `message-cap`), `rebalance` ok, `clio` ok, `git_pulse` ok;
   `topology`/`continuity` unavailable (not configured); `github_prs` ok and `github_issues` ok, both uncapped.
   The snapshot was `truncated: true` (aggregator caps), and the report header says so.
3. `read_order` is observed from the snapshot's source order: `t3_code, rebalance, clio, git_pulse, topology, continuity`.
4. The digest has 10 repos and 106 segments. 55 segments have prompts, commits or PRs; the rest are issue-update-only and
   use the compact form. 11 segments are GitHub-only, and 1 repo was seen only through GitHub (gap-fill).
5. Report: `~/.flightdeck/reports/2026-12-12-1447.md`, printed in chat. Each segment has exactly one `PR:` line.
6. Comparison (`check-report.py.txt`):
   `python3 check_report.py ~/.flightdeck/smoke/2026-12-12/snapshot.json ~/.flightdeck/smoke/2026-12-12/digest.json ~/.flightdeck/reports/2026-12-12-1447.md`
   → exit 0, `segments json=106 report=106 equal-label-groups=2 witness=yes`, `VERDICT PASS`. It checks:
   - (a) an **input witness** taken from the raw snapshot without using the digest: the newest in-window T3 lane
     with no issue, PR, branch or parent reference. Its `thread:` key must be in both the JSON and the report.
   - (b) one-to-one `(repo, key)` between the JSON and the Markdown, with no duplicate headings.
   - (c) every segment has a non-empty summary and **exactly one** `PR:` line, and `## Trajectory` is non-empty.
   - (d) `read_order` puts `t3_code` before `rebalance` and `clio`.

   Two pairs of segments share a label but have different keys. Both pairs pass.

### Red controls (each must fail)

| # | Mutation | Exit | Failure line |
|---|---|---|---|
| 1 | Witness removed from **both** digest JSON and report copy | 1 | "(a) witness missing from digest JSON", "(a) witness missing from report" |
| 2 | One PR-less work segment removed from the report copy only | 1 | "(b) 1 digest segment(s) missing from report" |
| 3 | Digest rebuilt from `snapshot(order=None)` (dashboard default, T3 read last) | 1 | "(d) read_order does not put t3_code before rebalance and clio" (observed order `rebalance, clio, git_pulse, topology, continuity, t3_code`; (b) mismatches also appear because this rebuild skips GitHub) |
| 4 | One `PR:` line duplicated in the report copy | 1 | "(c) 1 segment(s) lack a summary or do not have exactly one PR line" |
| 5 | One segment heading block duplicated in the report copy | 1 | "(b) 1 duplicate segment heading(s) in report" |

### Live grouping witnesses (anonymized)

These were computed from the raw snapshot with the digest's own `_lane_keys`:

- 9 `issue:` segments hold 2 or more in-window lanes. One repo (`7640ec77`) has segments with 2, 5 and 2 lanes.
- 16 in-window T3 child lanes (with `parent_thread_id`):
  - 9 carry their own issue, PR or branch reference.
  - 1 has no reference and inherits an issue, PR or branch key, through its exact parent-prompt chain or
    the parent thread's single resolved key.
  - 6 end on `thread:<parent>`. Either the exact parent prompt is itself unkeyed, or the parent thread's resolved keys
    disagree (round 3 R11: the fallback now uses resolved keys, which is more conservative).

## Grouping rules — in-memory probe

`PYTHONPATH=. python3 TESTS-RESULTS/2026-12-12+GH-1911/probe-rules.py.txt` uses only synthetic input. Each check looks
at the segment that actually holds a given prompt, not just at the set of keys. It also asserts that the input
snapshot is not mutated.

- **At the candidate:** exit 0, 76 `PASS`, `VERDICT PASS`. Checks, run in both lane orders where order matters:
  - A child of the `issue:7` prompt lands in `issue:7`.
  - A child of an unkeyed parent prompt follows that prompt to `thread:P`.
  - A child pointed at the `issue:8` prompt lands in `issue:8`.
  - A PR-only lane and a bare `#9` both land in `issue:7`.
  - A week-old open PR attaches once, as context, without moving activity times.
  - Unlinked PR 9 named through `pr_targets`, a bare number or `prs` attaches to `issue:7`. A foreign-repo target attaches nothing.
  - A newer GitHub row refreshes cached PR state. An older row cannot overwrite it.
  - A milestone event is not reported as a commit.
  - An empty-subject commit still renders as `issue:7`.
  - (R8) A PR-only lane joins the issue that another lane naming the same unlinked PR gives. A lone PR-only lane keeps `pr:9`.
  - (R9) A grandchild follows the parent chain to `issue:7`, while one with its own `issue:8` stays there.
  - A parent cycle terminates.
  - (R10) A commit naming a lane-linked PR lands in that issue with one PR. Without the lane it keeps `pr:9`.
  - (R11) A pointerless grandchild joins the parent thread's resolved `issue:7`. If the parent thread's keys disagree, it stays on `thread:B`.
- **Red control at the pre-fix revision `8543733f8`**: the code was extracted with `git archive` into a scratch folder,
  and the same probe ran from there. Exit 1. It failed on "child of an unkeyed parent prompt follows it to thread:P"
  (both orders), "unlinked PR 9 named via pr_targets/issues attaches to issue:7" and "newer GitHub row refreshes cached
  PR state". It then crashed with `IndexError` on the milestone input. These are the final-QA round 1 findings R1-R4.
- **Red control at the round-1-fix revision `868d911d0`**: exit 1 on "PR-only lane joins the issue its PR's other lane names" and "grandchild follows the parent chain to issue:7" (both orders). These are the round 2 findings R8 and R9.
- **Red control at the round-3-fix revision `fee287a4c`**: exit 1, only on "pointerless grandchild stays thread:B when B resolves to an issue and a thread key" (both orders). That is round 4's open R11 case.
- **Red control at the round-2-fix revision `5d5e0db1d`**: exit 1 on the R10 and R11 checks (both orders).

## Round-4 R11 fix (operator-authorized after the escalated final review; not re-reviewed)

Final QA ended `Escalated` at the restricted round 4 with one [Should] open (R11 mixed case). The operator authorized
the one-line fix on 2026-12-12. The parent-thread fallback now inherits a key only when **all** resolved keys of the
parent thread agree, thread keys included. The reviewer's own falsifier now prints `issue:7 thread:A thread:B` in both
lane orders, and pointing c at b still yields `issue:7`. The probe covers both cases. At this candidate the live smoke
re-ran: 106/106; red controls 2 and 4 exit 1; ruff, ratchet and 51/51 existing tests pass. Red controls 1, 3 and 5
were last run at `fee287a4c`; this fix does not touch the code paths they exercise. No fifth review was run.

## CodeRabbit follow-up (PR #1914)

Fix at `3b6551a84`, also not re-reviewed by Codex. `gh_search` now judges `capped` on the raw response, before the
exact-time filter. Before the fix, a search that returned 100 rows and then lost one to the filter reported
`capped: false`. The skill's report header now warns when a GitHub search hit its limit. Check: a synthetic 99-row
result from a capped search reports `count 99, capped True`, and 99 plain rows report `capped False`. The live run
exits 0, the probe passes 76/76, the 51 existing tests pass, and the ratchet is clean.

## Adjacent paths

| Path | Command | Exit / result |
|---|---|---|
| `--hours 1` | `python3 -m src.flightdeck.digest --hours 1` | 0; 6 repos, 38 segments, 0 with activity older than the window |
| Rebalance absent | `FLIGHTDECK_REBALANCE_DB=/nonexistent/rebalance.db python3 -m src.flightdeck.digest --no-github` | 0; `rebalance` unavailable; `read_order` starts `t3_code, rebalance, clio`; no `github_*` source |
| `gh` missing | `PATH=/usr/bin:/bin python3 -m src.flightdeck.digest` | 0; `github_prs`/`github_issues` `read failed`; connector data intact |
| Private export only | `python3 -m src.flightdeck.digest --no-github --snapshot-out ./snap.json` | 2, "--snapshot-out must be inside ~/.flightdeck"; no file created |
| `--serve`, explicit clio-only setting | port free (`lsof` exit 1); skill loader one-liner under `FLIGHTDECK_CONNECTORS=clio` → `clio,t3_code`; server in background | `/flightdeck.json` 200 with `clio` ok and `t3_code` ok, all others disabled; `/flightdeck/` 200 |
| `--serve` second call | `lsof` shows the listener; snapshot inspected; nothing started | same PID before and after |
| Running server without T3 | server started with `FLIGHTDECK_CONNECTORS=clio`; skill Step 2.1 | `t3_code` disabled → warning "already running on port 8768 without T3 Code. Stop PID … and rerun"; nothing replaced |

Both test servers were stopped afterwards (port 8768 free, `lsof` exit 1). The server checks ran at `5176658a1`.
The round-1 fixes touch only `digest.py`, the SKILL wording for PR lines and the plan, not the server path.

## Known limitations (recorded, not fixed here)

- T3 Code files a thread under the T3 project it was started in. Sub-agent threads about other repos therefore
  appear under that project's repo, and their bare `#N` references are read in that repo.
- Upstream parsing reads squash-merge commit subjects ending `(#N)` as issue references. When that repo has no
  PR context, the segment keys as `issue:N` and takes its commit subject as the label.
- Aggregator caps (100 repos, 30 lanes per repo, 3 prompts shown per segment) can hide older prompts on a busy
  day. The report header shows `truncated`.

## Privacy grep (recorded directly)

The grep ran over every file in this folder. It searched, case-insensitively, for the witness prompt's first 30
characters and for every owner and repo name in the digest, except `XYZ-forge` itself.

Result: 16 needles, 0 hits; exit 0. `provenance.jsonl` describes the check in one row. The script itself is not committed, because its needles are the private names.
