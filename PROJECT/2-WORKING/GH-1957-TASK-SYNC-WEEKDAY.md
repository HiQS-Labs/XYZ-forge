---
title: "task-sync weekday stamps"
status: In progress
created: 2026-12-18
updated: 2026-12-18
owner: codex
gh_issue: 1957
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1957
doc_type: feature
complexity: 1
risk: 2
effort: 1
phases: 1
goal: Show the local weekday alongside each session's activity date.
non_goals:
  - Changing summaries, pins, eligibility, schedulers or live titles
---
# GH-1957 — task-sync weekday stamps

## Status

| What was just completed | What's next |
|---|---|
| Plan QA approved, implementation and offline checks passed at 8ed8065ad | Desktop follow-up final QA and qualification for PR #1959 |

## Key concepts

The task-sync CLI dispatches to adapters under `skills/3-weekly/task-sync/scripts/`.
ZCode, Antigravity, local/cloud/Desktop Claude, Codex and T3 use core.clean_base
and core.local_stamp with already localized activity. T3 uses the requested IANA zone,
retains the current description and skips titles over 512 UTF-16 units. A fresh
timestamp is enough to update the prefix. It cannot summarize newer prompts.
Only eligible raw ZCode and untitled local Claude sessions request agent summaries.

## Plan and acceptance

Triangulate (recon, disproof, smallest change). A format-only change stacks weekdays
when activity moves. Extend the existing shared parser and formatter together.
No new state or writer. Easy source rollback by reverting the diff before rollout.
After rollout pause writers before downgrade. Retain private per-ID old/new pairs
from ZCode and Antigravity apply output, local Claude transcripts plus run report,
Codex, Desktop and T3 native receipts and a private Claude Cloud before/after capture.
Restore old via app controls only if current equals new. The heartbeat count alone
cannot recover wording. Without pairs, avoid automatic rollback of applied titles.

1. Format MM-DD Ddd from the same datetime using fixed English Mon through Sun.
   Strip one exact weekday token after a dash date, retain existing date-only
   and Antigravity slash handling. Reserve that position, since a legacy description
   beginning with that exact token is indistinguishable. Preserve longer words
   and avoid restamping empty descriptions.
2. Align skill and CLI instructions, including Desktop identity and full
   local date checks below. Explain reruns without changing
   summary policy. No installation or native writes.
3. Check the old formatter fails the Friday example, then exercise the CLI with
   synthetic activity crossing a UTC/local date boundary, a stable rerun and a moved
   activity date. Expect one prefix, unchanged wording and no repeat proposal.
   Check all seven weekday tokens, legacy inputs and the T3 length limit manually.
   Retain receipts under TESTS-RESULTS, no new suites. Run final classified gates.

## Manual evidence details

Use the GH-1712 synthetic snapshot with CLI --ide t3, America/Los_Angeles.
For each invocation set captured_at to current Unix seconds, --exclude-thread self,
--t3-timezone America/Los_Angeles and --hours to floor(hours since 2026-12-18
07:59:59 UTC) + 2. Use the one-row fixture after Dec 18 08:00 UTC, set all run
times and local user message updatedAt to the same tested instant. Match list
and read titles, including on carry-forward. Never reuse stale captures.
Check exact old/new, swept=1, carry proposed title forward, require no repeat
then advance activity across 08:00 UTC Dec 18 and verify Thursday to Friday.
Base must fail Friday and clean_base("12-18 Fri Review task") expectations.
Verify 502/503 UTF-16 units including a supplementary character fit/skip respectively.
Cloud uses process TZ, T3 the selected zone, others the existing local clocks.

### Desktop follow-up after PR #1959 review

At 02855bca9 Desktop accepts all ages, rechecks MM-DD and routes declines by
a mutable title. Dec 19 02:00 UTC in Los Angeles gives Dec 18 Thu in 2025
and Dec 18 Fri in 2026. The old comparison passes both and could apply a stale
weekday. An unrelated sole title match can receive declined session metadata.
The updated skill must cover both issues without a new store, scheduler or writer.
This supersedes the original MM-DD forwarding and title lookup walkthrough.

1. In SKILL.md compare complete local dates of proposal activity_at and fresh
   lastActivityAt. Forward YYYY-MM-DD as activity_date and require the same local
   date in the sweeper. Offline, reject the year change, local midnight and
   legacy MM-DD payload, accept later same-day activity. Keep title format unchanged.
   Use this Mac's current zone throughout, with no process TZ override. At both
   writes require the proposed prefix to match the fresh local date and weekday.
   Reject a Los Angeles 12-18 Thu proposal rechecked in UTC as 12-19 Fri, even
   if both timestamps now convert to the same UTC date.
2. Use the existing per-device scheduled prompt to retain the ID returned when
   provisioning the interactive sweeper. Require the exact non-archived inventory
   ID, never a title fallback. Walk a sole impostor, duplicate titles, missing or
   archived ID and renamed genuine sweeper. Only the provisioned ID may receive.
3. Document coordinated upgrade and downgrade before resuming writes. Pause
   the task, drain old forwards, update both prompts and binding before enabling
   the new planner, verify readiness. For rollback reconcile the sweeper title
   and other applied titles from private evidence before restoring the old pair.
   Easy to revert source before deployment, costly afterwards. No live changes.
   In either direction wait for active runs and delivered/queued sweeper turns to
   finish or be confirmed cancelled before changing prompts or titles. Unknown or
   outstanding work holds the cutover. Before resuming read back skill, scheduled
   prompt and recipient ID, verify matching payload versions and sweeper readiness.
   For title-routed rollback require the genuine ID as sole matching recipient.
   Walk a queued forward with no receipt, a prompt mismatch and a sole impostor.
   Record red controls and offline walkthrough under GH-1957, no new tests.

Accept existing ZCode title_overridden transition on migration. Apply to a synthetic
12-18 Review notes with flag 0 on Friday, omit summary and sweep again. Expect one
initial request then none because a rename sets the flag. Document interruption risk
and that titled local Claude and overridden ZCode sessions do not resynthesize.

## Rating rationale and handoff

2026-12-18 · low urgency and severity (display convenience), neutral appeal,
high ease (shared formatter). Nov 20–Dec 3 and Dec 4–17 issue search found related
T3 activity/scope work (#1724, #1778, #1846), no observed weekday incidents.
Comment history incomplete, trend unknown. Checkout manifest keyed by GH-1957.
