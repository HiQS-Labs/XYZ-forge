# GH-1724 final review
STATUS: In Progress
NEXT: claude-a (Producer)

Final independent code QA for GH-1724. Check implementation vs approved plan, two versioned manual probes and GH-1724 live smoke receipt. Base b7d5e1cb. Assess real risks, scope, dates, exclusions and session binding. Use exactly ### Round 1 · Reviewer · Codex with substantive text immediately below it. If accepted mark STATUS: Approved. Code is committed; review only.

### Round 1 · Reviewer · Codex

**Changes requested.** The seeded implementation at `902d1b41ba9afd6e43a71bd1fa7b8aa6a8789c1e` admits the active caller and supports complete forward paging. The native pre-write path still lacks the caller and original-project binding required by the approved plan.

1. **[Blocker] Recheck can return `ready` outside the planning caller or project.** The accepted plan requires nonempty matching native caller and project identity through pre-write recheck (`PROJECT/2-WORKING/GH-1724-T3-ACTIVE-TITLES.md:33`). Planning checks the list's caller and project and verifies every read request's environment (`adapters/t3.py:236–256,269–274`, under `skills/3-weekly/task-sync/scripts/`). The proposal drops caller and project (`:91–95`). The documented recheck passes only an externally supplied list row, fresh pages and the proposal (`skills/3-weekly/task-sync/SKILL.md:129–146`). It checks the environment against the proposal but the project only against that supplied row (`adapters/t3.py:154–167,279–283`), then checks target, lifecycle, title and activity (`:123–138`). The probe gets `ready` with no caller evidence, with a different caller supplied, and with both baseline and fresh read substituted to project B for a plan made in project A. The environment mismatch control aborts. Require fresh verified caller context and compare the fresh project to the original planning scope before returning ready. The native tool need only supply scope through a verified list or equivalent context if message reads lack caller identity. Add missing and mismatched fresh-caller/project controls to the existing manual probe. Matching scope with same-day progress must still return ready with the same request ID. This finding measures the local authorization decision and does not assert that a native rename was attempted.
2. **[Should] Retain revision-bound GH-1724 verification.** The existing GH-1712 probe checks sixth-page decisive activity and missing terminal coverage, active self, scope omissions at planning, and DST/date vetoes (`TESTS-RESULTS/2026-11-29+GH-1712/probe.py:133–165`). The GH-1272 probe covers mock apply, retry IDs, lifecycle and keyed readback (`TESTS-RESULTS/2026-11-29+GH-1272/probe.py:10–19,113–129`). The GH-1724 receipt records terminal evaluations for the caller (one page) and running peer (12 pages), each with `swept=1` and zero proposals, then one proposal per stale-title replay. That distinguishes a correct no-op from a silently dropped target. The candidate rows give no revision or exit statuses, and the combined baseline rejection cannot distinguish a caller regression from a peer or pagination regression (`TESTS-RESULTS/2026-11-29+GH-1724/provenance.jsonl:1–4`). The prior reviewer recorded the isolated caller/active-peer red outcomes and the same-day advance rejection in `gh1724-plan.codex.md:90–96`. Link the applicable controls and record isolated before/after results for the four changed behaviors in the approved plan, including the positive sixth-page path, with the tested revisions and observed exits. Preserve the private snapshots and already-correct live titles.

The selection recipe prioritizes caller and recent candidates within ten targets, retains the five-page list limit, and defers unstable targets to fresh single-target collections (`skills/3-weekly/task-sync/SKILL.md:84–102`). The adapter requires terminal message pages and advancing positions (`adapters/t3.py:149–216`). It derives the stamp from actual local user or latest-run activity, uses the 24-hour default for CLI sweeps, and shares the pre-write date/lifecycle check with offline apply (`:34–37,69–94,99–112,123–138,303–306`). The in-memory probe below reproduced both same-day acceptance across the DST fold and vetoes for midnight rollover, timestamp regression, future work and changed title. It observed stable request IDs on the original proposal. The documented native readback and residual post-recheck race are consistent with the approved plan (`SKILL.md:146–153`).

The nearest Forge index, generation `2026-11-29T05:15:28Z`, lacks the seeded adapter and current evidence files. I used direct worktree source for those paths. No reviewer phase gate was declared. The two versioned manual probes and the native smoke were reviewed as evidence. I did not execute their fixtures or call native tools in this worktree.

#### Reviewer probe

Run from the worktree root. Exit **0**. The probe uses the seeded adapter with in-memory native-shaped inputs.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 -B - <<'PY'
import sys
from datetime import datetime, timezone
sys.path.insert(0, 'skills/3-weekly/task-sync/scripts')
from adapters.t3 import normalize_snapshot, preview, recheck
from core import AdapterError
now = datetime.now(timezone.utc)
at = '2026-11-01T08:55:00Z'
row = dict(threadId='target', projectId='a', title='Review task', latestRunId=None,
           parentThreadId=None, relationshipToParent=None, status='running')
def page(row, activity=at, env='env', **extra):
    return dict(request=dict(environmentId=env, threadId='target', view='messages'),
                response=dict(thread=dict(row, runCount=0, archived=False, activeRunId=None,
                                          titleRegeneration=None),
                              recentRuns=[], items=[dict(position=0, visibility='local',
                              sourceThreadId='target', type='user_message', updatedAt=activity)],
                              nextPosition=0, hasMore=False, **extra))
snapshot = dict(captured_at=now.timestamp(), environment_id='env', selected_thread_ids=['target'],
                list_pages=[dict(request=dict(environmentId='env', includeSubagents=False),
                                 response=dict(currentThreadId='target', projectId='a', total=1,
                                               threads=[row], nextCursor=None))],
                reads={'target':[page(row)]})
report = preview(normalize_snapshot(snapshot, 'target'), now=now,
                 timezone='America/Los_Angeles', self_id='target')
p, = report['renamed']
print('active caller:', report['swept'], p['new'])
other = dict(row, projectId='b')
for label, baseline, read in [
    ('absent caller', row, page(row)),
    ('different caller', row, page(row,currentThreadId='other')),
    ('substituted project', other, page(other)),
    ('same-day DST advance', row, page(row,'2026-11-01T09:05:00Z')),
    ('local midnight', row, page(row,'2026-11-02T08:00:00Z')),
    ('clock regression', row, page(row,'2026-11-01T08:00:00Z')),
    ('future activity', row, page(row,'2099-01-01T00:00:00Z')),
    ('manual retitle', row, page(dict(row,title='Manually renamed'))),
    ('environment mismatch', row, page(row,env='wrong')),
]:
    try:
        result = recheck(baseline,[read],p)
        print(label + ':', result['status'], result['clientRequestId'] == p['clientRequestId'])
    except AdapterError as exc:
        print(label + ':', exc)
PY
```

```text
active caller: 1 11-01 Review task
absent caller: ready True
different caller: ready True
substituted project: ready True
same-day DST advance: ready True
local midnight: skipped True
clock regression: skipped True
future activity: skipped True
manual retitle: skipped True
environment mismatch: invalid or incomplete read pages
```
