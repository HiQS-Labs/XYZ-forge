---
gh_issue: 1724
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1724
title: T3 active title eligibility
status: In progress
created: 2026-11-29
updated: 2026-11-29
owner: Codex
goal: Date-stamp eligible active T3 threads including the caller.
doc_type: project
effort: 2
complexity: 2
risk: 2
phases: 1
---
# T3 active title eligibility

## Status
| What was just completed | What's next |
|---|---|
| Intake and source tracing on the authorized #1718 stack. | Independent plan review, implementation and verification. |

Caller identity is needed to bind a snapshot to its collector. It currently doubles as an exclusion in normalize_snapshot and preview. The busy predicate is also used by read, recheck and offline apply. A real native rename plus readback succeeded for two running top-level conversations including the caller. A prior sweep picked short sessions because it mistook itemCount for a message page limit. No loss of data. Two misses in one incident, recurrence trend unknown. PRS rating 68/38/50/72.

1. Admit the caller and active top-level threads throughout selection, read, preview and pre-write checks. Keep caller/environment identity, archived/deleted/parented/subagent checks and defer while title regeneration is pending. No changes to other IDEs or their self exclusion. Keep the existing CLI spelling for compatibility.
2. Prefer the caller if active and recent visible candidates within the existing ten-target selection. Never prefilter by itemCount. Read forward to terminal message coverage, allowing more than five message pages; retain bounded target count, strictly advancing cursor, freshness and complete results. Split a long or moving target from stable targets and report incomplete or unselected coverage accurately. Keep the list page limit. Never substitute sidebar metadata for work activity.
3. Retain exact old-title comparison and native readback. A later work timestamp on the same full local calendar date still yields the same proposed title, so allow it; reject regressions, future evidence, day rollover and ambiguity. Preserve title wording and stable request IDs. Use a single helper for both offline apply and native recheck. Keep existing 24h default and report it; running alone cannot prove a date. Boundaries include local midnight, DST, no actual activity and manual retitles. No CAS guarantee.
4. Extend the existing manual probes to show red before/green after for self, active peer, sixth page and advancing same-day time, plus regeneration, stale title, identity, future and date rollover controls. Use a privacy-safe live CLI smoke on the caller and peer, verify a stable replan and report coverage. No new suite. Code rollback is a revert; publishing or merging prerequisites is separately scoped.

Checkout manifest GH-1724 is held in private handoff state. No merge or deployment requested.

## Plan QA dispositions
Require a nonempty matching native currentThreadId/projectId and explicit matching environment on every request, including fresh rechecks. Preserve the same target, project and title at write time. Add missing as well as mismatched scope controls. A complete read with no new activity is distinct from a skipped read. The live targets have already been stamped and verified natively in the operator session. Keep their current wording. For each target prove terminal coverage, swept=1 and zero proposals when correct, then replay those same shapes privately with only a stale title in list/read records to require an actual proposal for each. A fresh recheck vetoes a concurrent manual title change. A sixth page carries decisive activity; removing it fails closed. Drive one snapshot per selected target if a peer is unstable. Positive native writes are already witnessed; never falsify live inputs or temporarily edit user titles for a test. Bind new proposals to the planning IANA zone and validate the recheck against the actual clock. Keep request identities stable across retries.
