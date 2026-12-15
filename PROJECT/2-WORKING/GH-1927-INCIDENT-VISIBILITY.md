---
title: "GH-1927: Surface severe first incidents in Whack-a-Mole"
status: in-progress
created: 2026-12-15
updated: 2026-12-15
owner: Codex
goal: "Show documented high-impact incidents even when recurrence evidence is sparse."
gh_issue: 1927
---

## Status

| What was just completed | What's next |
|---|---|
| Final relay approved the initial implementation and local and hosted checks passed on 0950f173b | Verify review fixes on [PR #1928](https://github.com/HiQS-Labs/XYZ-forge/pull/1928) before merge |

## Evidence and scope

[Issue #1927](https://github.com/HiQS-Labs/XYZ-forge/issues/1927) · Checkout manifest GH-1927 (private).
At the development base, skills/3-weekly/whack-a-mole/SKILL.md §2 reads candidate bodies and telemetry.
§3 needs two shared signals. §4 shows three clusters and an aggregate remainder, then stops at ≤5.
The thin-window rule can stop even earlier. A single dated outage report with failed requests and no
repeated fixes can therefore disappear. A longer window or larger repeat weight cannot guarantee visibility.
#1489 added telemetry discovery and #1515 addresses invariant analysis after selection. Neither changes these exits.

2026-12-15 rating rationale for the RELEASES row (74/72/50/92). Missing an outage during triage
can delay action. This is a reporting defect with no proven production failure caused by the skill.
One operator example warrants prompt attention. Appeal neutral, small instruction edit.
Forge issue/PR search for whack-a-mole updates Dec 1–14 versus Nov 17–30 found no distinct confirmed
reports of this omission in either period (#293 tracks Radar, #1512 covers invariant discovery).
Incomplete comment/reopen history leaves trend unknown.

Triangulate — existing instruction path, two competing aims. Preserve recurrence evidence and give
incident impact its own visible place in the same report. No new ranking, monitor, source of truth,
deployment, consumer edit or write permission. Easy rollback by reverting the skill edit.
Main risk is alert fatigue from hypothetical failures.

## Implementation and acceptance

1. In §2 inspect allowed in-window evidence before recurrence filtering, including unseeded reports and relevant comments. Require concrete harm, redact, deduplicate and distinguish recovery, independent effects and unproved mechanisms. → A single report can support observed harm without proving a cause.
2. Report before ranking and all thin/low exits. Include source, impact, uncertainty and next read-only check. → Replay a mixed window with three stronger clusters and a singleton. The incident remains visible, the winner unchanged. A lone outage survives thin data and a score of five still stops umbrella work.
3. Walk the instructions against an unsupported alarm and missing telemetry. → No invented incident or all-clear. Compare base and candidate, preserving §3, §6 signatures, approval and existing issue handling. Retain manual evidence in TESTS-RESULTS per GH-831. No new suites, runners or fuzzers.

## Results

Base bf2551f288b63b4058c23f661912d05573280cad. Plan relay approved with no findings.
The §2 report and early exits at fac860f6e cover issue items 1–2. The mixed, thin,
score-five and unsupported-warning walkthroughs in TESTS-RESULTS/2026-12-15+GH-1927/SUMMARY.md
cover item 3 and the base omission. This is instruction-level evidence only.
