# GH-1879 plan QA — Claude round 2

Reviewer: Claude `claude-opus-5-5` through Claude Code delegate
Frozen revised plan: `2efa2d5d51fadb82e46466446d3b1da8df03caec`
Review mode: read-only, independent, source-backed
Verdict: **STATUS: Changes requested** (two new Should findings)

## Closed findings

- **S1 closed:** 168-minute outer bound, scheduler-receipt deadline, cadence readback, and arming-delay/wake-20 smoke.
- **S2 closed:** native-terminal child state, owner retirement report, Flywheel/Kickstart report-only, and live-owner preservation.
- **S3 closed:** per-artifact writer grants, report-only default, and live-child routing/no parent writes.
- **S4 closed:** requested preservation classes plus eligible flip.
- The `8-minutes` rename is consistent across visible user-facing paths, note name, heading, and live issue.
- The Skills Index row is grounded in `ARCHITECTURE.md:42`, “One-line pointer to every skill in `skills/`”.
- Scope remains one instruction skill plus one index row, with no new runtime machinery or test registry entry.

## S5 · Should — standard cron cannot express an exact 8-minute cadence

Evidence: the revised plan required exact 8-minute readback, while handsfree directs Claude Code to `/loop`/`CronCreate`, whose five-field cron `*/8 * * * *` fires at minutes 0, 8, … 56 and then 0, producing a 4-minute hour-wrap interval.

Required correction: explicitly accept and disclose `*/8 * * * *` with that wrap; reject other rounded steps. Record first next-run time, require the projected twentieth occurrence plus scheduler delay to fit the deadline, and disclose when fewer wakes are possible.

Falsifier: smoke records `*/8`, the hour-wrap gap, and projected wake 20 including a 4-minute delay.

## S6 · Should — current-session-owned artifacts could never retire

Evidence: requiring an owning child to be terminal excludes artifacts created by the parent itself, despite the request covering current-session and sub-session ownership.

Required correction: permit current-session artifacts when their owning workflow passes its completion boundary and its retirement report leaves the exact path for later retirement.

Falsifier: a parent-owned clone left for later receives an eligible preview; the same clone already audited receives no action.

## Optional observations

- Add owner-already-audited and terminal Flywheel-owned rows to the red-control matrix.
- The internal releases roadmap title still says `session-watch`; re-sync it if the existing writer supports that metadata.

STATUS: Changes requested
