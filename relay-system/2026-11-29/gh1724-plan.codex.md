# GH-1724 plan review
STATUS: In Progress
NEXT: claude-a (Producer)

Review the GH-1724 plan under PROJECT/2-WORKING. Start by paraphrasing what it proposes, how the system works, and exclusions from the plan alone. Then validate against the T3 adapter and instructions, actual date semantics, false no-op controls and recheck races. Review plan only. If adequate mark STATUS: Approved. Modify only the review receipt.

## Reviewer round 1

### Plan-only paraphrase

The plan admits the caller and other active top-level T3 threads to the existing title-stamping workflow. Today the collector's ID also excludes the caller, and a shared busy check excludes active threads at several stages. The plan keeps collector and environment binding, reads up to ten expressly selected targets through complete forward message pagination, and derives the title prefix from each target's own work. A fresh per-target recheck can accept newer activity that leaves the local calendar date unchanged. Native rename and readback remain the write path. Parented, subagent, archived, deleted and regeneration-pending threads remain ineligible. Other IDE behavior, CLI spelling, list-page limit and default 24-hour window are outside the change. The plan excludes CAS, new suites, merging and deployment.

### Verdict

**Changes requested.** Two observed gaps need explicit plan acceptance criteria before implementation.

1. **[Blocker] Bind the newly eligible caller and pre-write read to the verified native scope.** The plan promises collector/environment binding (plan lines 23–25) while the seeded adapter accepts a null `currentThreadId` with any nonempty claimed caller (`adapters/t3.py:229–241`). It also accepts an omitted request environment in list and read envelopes (`:234–238, :145–151`), and the documented recheck passes only the list row, pages and proposal (`SKILL.md:116–141`). The in-memory probe below produced a proposal for an unbound collector and returned `ready` on an unscoped recheck. Explicit mismatches already have controls (`TESTS-RESULTS/2026-11-29+GH-1712/probe.py:68,102–108`). Add missing-identity controls too. Require positive caller and environment binding in the native recipe and validator, using explicit matching scope or a separately verified native context when the installed schema omits a field. Keep other adapters' semantics and the existing T3 flag spelling.
2. **[Should] Make the live no-op and page coverage checks discriminate.** Plan lines 26 and 28 call for coverage reporting and a stable replan. The existing live finding reports zero proposals after rename (`TESTS-RESULTS/2026-11-29+GH-1712/findings.md:13`). The seeded adapter drops self and running rows before counters can describe them (`adapters/t3.py:61–64, :259–266`). In the probe, a valid unchanged target and each silent exclusion all yielded zero renames. Make smoke acceptance require positive pre-rename proposals and verified native readback for both named targets, followed by fresh terminal coverage and an evaluated, unchanged disposition for each of those same IDs. A failed, deferred, unselected or dropped target must fail that assertion. For the sixth-page control, put the decisive newest local work item on that page and require its date. A missing terminal page must fail that target while a fully captured stable sibling can proceed. Update the old self/running exclusions and active-run recheck expectations in the existing manual evidence (`probe.py:35–42,75–80,127–129`), preserving regeneration and lifecycle controls.

### Date and recheck review

- The active-work date rule is sound. The existing preview derives the maximum actual local user-message or latest-run timestamp, rejects future evidence, and formats its conversion to the specified IANA zone (`adapters/t3.py:72–93, :174–193`, `core.py:31–33`). Keep the 24-hour filter relative to collection start. Require both original and fresh work instants to be valid and compare their ordering as instants before comparing year-month-day in the same zone. In the probe, 07:50Z and 07:55Z were both Nov 28 in Los Angeles, 08:00Z was Nov 29, and the DST fold moved local clock time backward on the same date. A prior year also rendered the same `11-28` prefix. Rollover should refer to the work date: a sweep crossing midnight can still correctly stamp yesterday's work.
- Native recheck currently uses exact timestamp-string equality, with no zone, trusted clock or collection timestamp in its inputs, and offline apply implements a second equality check (`adapters/t3.py:99–116, :271–278`). In implementation, bind the common check to the planning zone and a trusted clock at recheck, keep exact old-title equality, and preserve the request IDs for retries of the original proposal even when its fresh activity advanced. The plan's per-page consistency requirement should keep rejecting moving or ambiguous reads inside one capture (`:154–186`) while allowing coherent work progress between captures. Keep regeneration as a veto in collection and recheck, including when it appears on a later page. The current native recipe already documents the race after the final recheck (`SKILL.md:138–147`). Keep rechecks immediately before each individual write, the post-write readback, and the stop-and-reconcile path for ambiguity.

### Reviewer probe

Ran from the relay worktree with bytecode disabled. This in-memory probe used the seeded adapter and performed zero native calls or writes. Exit status **0**.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 -B - <<'PY'
import copy
from datetime import datetime
import sys
from zoneinfo import ZoneInfo
sys.path.insert(0, 'skills/3-weekly/task-sync/scripts')
from adapters.t3 import normalize_snapshot, preview, recheck
now = datetime.fromisoformat('2026-11-29T10:00:00+00:00')
activity = '2026-11-29T07:50:00Z'
row = dict(threadId='peer', projectId='p', title='Review task', latestRunId=None,
           parentThreadId=None, relationshipToParent=None, status='completed')
def page(row, at):
    return dict(request=dict(threadId=row['threadId'], view='messages', environmentId='env'),
                response=dict(thread=dict(row, runCount=0, archived=False, activeRunId=None,
                                          titleRegeneration=None),
                              recentRuns=[], items=[dict(position=0, type='user_message',
                                  visibility='local', sourceThreadId=row['threadId'], updatedAt=at)],
                              nextPosition=0, hasMore=False))
def sweep(row, reads):
    snapshot = dict(captured_at=now.timestamp(), environment_id='env',
                    selected_thread_ids=[row['threadId']], reads=reads,
                    list_pages=[dict(request=dict(includeSubagents=False, environmentId='env'),
                        response=dict(projectId='p', currentThreadId='self', total=1,
                                      threads=[row], nextCursor=None))])
    return preview(normalize_snapshot(snapshot, 'self'), now=now,
                   timezone='America/Los_Angeles', self_id='self', hours=24)
original = page(row, activity)
proposal, = sweep(row, {'peer': [original]})['renamed']
print('proposal', proposal['new'])
for at in (activity, '2026-11-29T07:55:00Z', '2026-11-29T08:00:00Z'):
    print('recheck', at, recheck(row, [page(row, at)], proposal)['status'])
correct = dict(row, title=proposal['new'])
for label, candidate, reads in (
    ('actually evaluated', correct, {'peer': [page(correct, activity)]}),
    ('caller silently excluded', dict(correct, threadId='self'), {}),
    ('running peer silently excluded', dict(correct, status='running'), {}),
):
    result = sweep(candidate, reads)
    print(label, 'swept', result['swept'], 'skipped', result['skipped'], 'renamed', len(result['renamed']))
zone = ZoneInfo('America/Los_Angeles')
for at in ('2026-11-29T07:50:00Z', '2026-11-29T07:55:00Z', '2026-11-29T08:00:00Z',
           '2026-11-01T08:55:00Z', '2026-11-01T09:05:00Z', '2025-11-28T08:01:00Z'):
    local = datetime.fromisoformat(at.replace('Z', '+00:00')).astimezone(zone)
    print('local', at, local.isoformat(), 'fold', local.fold, 'stamp', local.strftime('%m-%d'))
original['request'].pop('environmentId')
snapshot = dict(captured_at=now.timestamp(), environment_id='env',
                selected_thread_ids=['peer'], reads={'peer': [original]},
                list_pages=[dict(request=dict(includeSubagents=False),
                     response=dict(projectId='p', currentThreadId=None, total=1,
                                   threads=[row], nextCursor=None))])
result = preview(normalize_snapshot(snapshot, 'different-caller'), now=now,
                 timezone='America/Los_Angeles', self_id='different-caller', hours=24)
print('unbound caller/environment', result['renamed'][0]['new'])
print('unbound fresh-read environment', recheck(row, [original], proposal)['status'])
print('proposal keys', ','.join(sorted(proposal)))
PY
```

```text
proposal 11-28 Review task
recheck 2026-11-29T07:50:00Z ready
recheck 2026-11-29T07:55:00Z skipped
recheck 2026-11-29T08:00:00Z skipped
actually evaluated swept 1 skipped 0 renamed 0
caller silently excluded swept 0 skipped 0 renamed 0
running peer silently excluded swept 0 skipped 0 renamed 0
local 2026-11-29T07:50:00Z 2026-11-28T23:50:00-08:00 fold 0 stamp 11-28
local 2026-11-29T07:55:00Z 2026-11-28T23:55:00-08:00 fold 0 stamp 11-28
local 2026-11-29T08:00:00Z 2026-11-29T00:00:00-08:00 fold 0 stamp 11-29
local 2026-11-01T08:55:00Z 2026-11-01T01:55:00-07:00 fold 0 stamp 11-01
local 2026-11-01T09:05:00Z 2026-11-01T01:05:00-08:00 fold 1 stamp 11-01
local 2025-11-28T08:01:00Z 2025-11-28T00:01:00-08:00 fold 0 stamp 11-28
unbound caller/environment 11-28 Review task
unbound fresh-read environment ready
proposal keys activity,clientRequestId,environmentId,new,old,threadId,undoClientRequestId
```

Graph lookup used the nearest indexed Forge project (`2026-11-29T05:15:28Z`), which lacks the T3 adapter and spike files from this seeded worktree. Findings use direct worktree source and the probe above. The candidate implementation, native smoke and clone-only verification remain pending. No reviewer phase gate was specified.
