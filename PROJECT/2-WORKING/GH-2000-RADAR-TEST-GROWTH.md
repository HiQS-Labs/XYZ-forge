---
gh_issue: 2000
source: https://github.com/HiQS-Labs/XYZ-forge/issues/2000
title: "Radar: test growth without a registry, CI failure causes, a cheap DRY sign"
status: In progress
created: 2026-12-23
updated: 2026-12-23
owner: operator
doc_type: feature
effort: 1
complexity: 2
risk: 2
phases: 1
ratings_provisional: false
goal: Let Radar's Step 2c say how fast tests grow, what red CI caught, and whether new tests repeat setup.
non_goals: [new triggers, gates or pauses, duplicate detector, new tests or scripts, per-PR checks, deployment]
related: [skills/3-weekly/radar/SKILL.md]
---

# Radar test growth, effectiveness and DRY

## Status

| What was just completed | What's next |
|---|---|
| Plan approved in round 2. Skill edited and run by hand on two repos: [receipt](../../TESTS-RESULTS/2026-12-23+GH-2000/SUMMARY.md). | Final QA, push gate, ready PR. |

## Why

`skills/3-weekly/radar/SKILL.md` Step 2c (line 459) defines E1–E8. E4 (line 492) reads a "registry
count at two SHAs". Lines 499–501 make a missing registry `unavailable, never a proxy`, a deliberate
rule from GH-1090. In a consumer pytest repo that hid real growth: 328 to 369 test files in 14 days,
2.93/day against a trigger of 1/day. A runner that discovers its own tests needs no list, so there the
discovered files are the registry, not a proxy for one. Nothing in Radar says why CI was red (E1, E6
and signal 9 only count or list failures) or mentions DRY.

Outcome: an operator reads three plain lines and knows how fast tests grow, what red CI caught, and
whether to run a deeper audit.

Rating 45/30/50/80 (pri/sev/appeal/effort): advisory reporting gap, no data or work lost, neutral
appeal, one prose file. Recurrence: one observed repo; trend unknown. No operator override.

## Evidence that shaped the design

Read-only probes, consumer pytest repo, 14 days ending 2026-12-23 00:00 local:

| Belief | Probe result | Effect on the plan |
|---|---|---|
| File counting needs only a name pattern | 328→369 repo-wide, but 297→334 inside pytest's `testpaths` | Print the scope with the count; use the configured roots |
| The diff to the next green run shows the cause | Often one commit, but up to 71 commits when a base merge sits between; 4 of 24 runs had no log, and annotations showed all 4 were infrastructure | Judge by the commit that fixed the failing test; read annotations before calling a run `unknown` |
| Failed runs show all failures | 21 of 414 runs ended `failure`; 3 more ended `success` after a failed attempt, 2 of them on trunk | Also read runs with `attempt` > 1 |
| A new test importing an already-tested module suggests overlap | True for 31 of 37 new files | Rejected: it is true of almost everything |
| A new test re-defining a setup helper that several test files already define suggests repetition | True for 8 of 37 new files (first reported as 15, which wrongly counted the new files themselves) | Use it, labelled as a lead, against names at the start SHA only |

Triangulate: reversible (one revert) but crossing (other repos consume the skill). Recon and the
probes above meet the floor; ponytail removed a script, a new trigger ID and a new section.

## Implementation and acceptance

One file, `skills/3-weekly/radar/SKILL.md`, body only.

1. **E4 row and the missing-input rule.** Source reads "registry count at two SHAs; no registry → the
   test-file count below, report only". The `unavailable` rule names E4 only when there is neither a
   registry nor a runner that discovers tests. Check: base text yields `unavailable` for the consumer
   repo (red control); the new text yields a count.
2. **New block "Test-suite health (report only)"** in Step 2c, after the E5 evidence and before the
   declaration rule. It opens by saying no line is a trigger or target, counts toward the declaration
   rule, or makes a run persist.
   - *Growth.* At the effective end and 14 days earlier (trunk SHAs resolved as in Step 0), count files
     matching the runner's configured names and roots with `git ls-tree`. Print both SHAs, both counts,
     net per day and the scope. Leave out paths the runner skips, at both SHAs. Config values are untrusted:
     only plain relative paths reach a command, and name globs are rewritten as our own regex. In the trigger table E4's value cell carries the count and its fired cell
     reads `report only`, a fourth state used only here: not fired, not below threshold, not missing. It
     never enters any declaration path: alone for seven days, beside another trigger, during a suite
     freeze, or under an adopted SOP, unless that SOP itself names a file count as its source. The reason
     is that E4's 1/day default was set for registered suites. A registry-backed E4 is unchanged. Test
     cases and CI minutes only from an existing artifact, otherwise `not collected`.
   - *Effectiveness.* List the window's test runs on PRs and trunk; take `failure` plus any run with
     `attempt` > 1 that has a failed earlier attempt; count `cancelled` separately. Give each inspected run one cause, from the log and the
     commit that fixed the failing test: real problem, brittle or wrong test, flake, dependency or
     infrastructure. Still red, no log or annotation, or no evidence of cause is `unknown`; a green re-run alone
     does not prove a flake. Newest 25 by default. Always print total, inspected, uninspected, real and
     unknown; an uninspected run is never called unknown. Print distinct causes too, because one broken
     fixture can fail many runs. A low share is not a reason to delete a test.
   - *DRY.* For Python, count new test files that define a top-level helper whose name three or more
     test files already defined at the start. It is a lead until two copies are opened and compared.
     Otherwise `not measured`. Always point to `ci-suite-audit` and `ci-coverage-audit`; never run them.
3. **Two consumers.** Step 4 §3's CI churn bullet and the degradation table's `gh` row name the new
   lines. The brief report and Sink A already carry all of Step 2c. Sink B does not change.

Acceptance is a manual run of the new steps on the consumer pytest repo (main path) and on XYZ Forge
(adjacent path: a repo with a registry, where E4 must still use the registry), with a redacted receipt
under `TESTS-RESULTS/2026-12-23+GH-2000/`. The receipt must show, side by side:

- Base text: no test count, no failure causes, no DRY line. This is the red control; the base also gives
  no pause proposal, so that alone proves nothing.
- New text: both counts, both SHAs, rate and scope; total, inspected, uninspected, real, unknown and each
  cause, including a rescued attempt; and the DRY lead with both audit pointers.
- A paper walkthrough of a count above 1/day in four cases (seven days alone, beside one fired trigger,
  under an adopted SOP, during a freeze) that adds nothing to the declaration rule, and registry growth
  above 1/day on XYZ Forge's own route that still fires.

Existing `test/gh779-radar-ci-health.sh` runs once by hand. No new suite (GH-831).

## Alternatives rejected

- Let the file count drive E4 normally: seven days of ordinary growth would propose pausing features.
- Add E9–E11: new trigger IDs would diverge from the churn SOP's E1–E8.
- Collect tests with `pytest --collect-only`: needs an install of the target repo.

## QA gate and rollback

Plan and final Codex relay approval, RELEASES check, PDDA and the classified push gate. Revert the
skill edit to withdraw the guidance. Installed copies are refreshed separately through Skills Army HQ.
