import sys
from datetime import datetime, timezone
sys.path.insert(0, 'skills/3-weekly/task-sync/scripts')
import core
from adapters.t3 import preview, apply, units
from t3_spike import Mock, verify
now = datetime(2026, 11, 29, 12, tzinfo=timezone.utc)
row = dict(environmentId='e', threadId='t', title='<hello>', userActivity='2026-11-29T07:30:00Z', runActivity=None)
def plan(m, clock=now): return preview(m, now=clock, timezone='America/Los_Angeles', self_id='self')
m = Mock([row], now.isoformat(), emit='--red' not in sys.argv)
p = plan(m)['renamed'][0]
r = apply(m, [p])[0]
verify(m, p)
if '--red' in sys.argv: raise AssertionError('red unexpectedly passed')
assert '&lt;hello&gt;' in m.render() and '<hello>' not in m.render()
assert not plan(m)['renamed']
m.rename_thread('e','t',p['new'],clientRequestId=r['request_id'])
assert m.calls == 1 and m.sequence == 1
m = Mock([row], now.isoformat()); p = plan(m)['renamed'][0]; m.rows[('e','t')]['title']='manual'; assert apply(m,[p])[0]['status']=='skipped' and m.calls == 0
for activity, stamp in [('2026-03-08T07:30:00Z','03-07'),('2026-03-09T07:30:00Z','03-09'),('2026-11-01T07:30:00Z','11-01'),('2026-11-02T07:30:00Z','11-01'),('2026-11-29T07:30:00Z','11-28')]:
    n = datetime(2026,11,29,12,tzinfo=timezone.utc); x = Mock([{**row,'userActivity':activity}], n.isoformat()); assert plan(x)['renamed'][0]['new'].startswith(stamp)
assert units('😀') == 2
assert not plan(Mock([{**row,'title':'x'*510}],now.isoformat()))['renamed']
assert not plan(Mock([],now.isoformat()))['renamed']
for bad, message in [('bad', 'invalid aware timestamp'),
                     ('2026-11-29T07:30:00', 'invalid aware timestamp'),
                     ('2027-01-01T00:00:00Z', 'future activity')]:
    x = Mock([{**row, 'userActivity': bad, 'runActivity': None}], now.isoformat())
    try:
        plan(x)
    except core.AdapterError as exc:
        assert str(exc) == message, (bad, str(exc))
        assert x.calls == 0
    else:
        raise AssertionError('invalid activity accepted')
x = Mock([{**row, 'userActivity': None, 'runActivity': None,
           'updatedAt': now.isoformat()}], now.isoformat())
assert plan(x)['skipped'] == 1 and not plan(x)['renamed'] and x.calls == 0
for rows in [[row,row], [{**row,'threadId':''}]]:
    try: plan(Mock(rows,now.isoformat()) if len(rows)==1 else type('D',(Mock,),{'list_threads':lambda self,**kw: {'ok':True,'complete':True,'captured_at':now.isoformat(),'threads':rows}})([],now.isoformat()))
    except core.AdapterError: pass
    else: raise AssertionError('bad inventory accepted')
child={**row,'threadId':'child','parentThreadId':'t'}; x=Mock([row,child],now.isoformat()); plan(x); assert ('e','child') not in x.reads
x=Mock([row],now.isoformat()); assert x.rename_thread('e','t','\n first\u2028second',clientRequestId='a')['ok']; assert x.sidebar[('e','t')]=='first'
for s in ['\ud800','a'*257]:
    try: x.rename_thread('e','t','ok',clientRequestId=s)
    except core.AdapterError: pass
    else: raise AssertionError('invalid request ID')
print('PASS synthetic planner, retry, drift, date, unicode, inventory and sidebar')
for patch in ({'ok':False}, {'complete':False}, {'captured_at':'2026-11-29T11:00:00Z'}):
    class Bad(Mock):
        def list_threads(self, **kw): return {**super().list_threads(**kw), **patch}
    x=Bad([row],now.isoformat())
    try: plan(x)
    except core.AdapterError: assert x.calls == 0
    else: raise AssertionError('bad inventory accepted')
class Race(Mock):
    def rename_thread(self, environmentId, threadId, title, **kw):
        self.rows[(environmentId,threadId)]['title']='manual after recheck'
        return super().rename_thread(environmentId,threadId,title,**kw)
x=Race([row],now.isoformat()); p=plan(x)['renamed'][0]; apply(x,[p]); verify(x,p); assert x.rows[('e','t')]['title'] == p['new']
print('PASS failed/truncated/stale inventory; no-CAS interleaving overwrote manual edit')

# Independent boundary observations; no registry or new suite.
for count, accepted in [(253, True), (254, False)]:
    x = Mock([{**row, 'title': '😀' * count}], now.isoformat())
    report = plan(x)
    assert bool(report['renamed']) is accepted
    assert report['swept'] == int(accepted) and report['skipped'] == int(not accepted)
    if accepted:
        assert units(report['renamed'][0]['new']) == 512
        apply(x, report['renamed']); verify(x, report['renamed'][0])

exclusions = [dict(threadId='self'), dict(threadId='child', parentThreadId='t'),
              dict(threadId='sub', relationshipToParent='subagent'),
              dict(threadId='arch', archived=True), dict(threadId='gone', deleted=True)]
class Unfiltered(Mock):
    def list_threads(self, *, includeSubagents):
        assert includeSubagents is False
        return super().list_threads(includeSubagents=True)
x = Unfiltered([row, *[{**row, **patch} for patch in exclusions]], now.isoformat())
assert len(plan(x)['renamed']) == 1 and x.reads == [('e', 't')]
x = Mock([{**row, 'title': '09-29'}], now.isoformat())
assert plan(x)['skipped'] == 1 and not plan(x)['renamed']

class ReadPatch(Mock):
    patch = {}
    remove = None
    def read_thread(self, e, t):
        data = {**super().read_thread(e, t), **self.patch}
        if self.remove:
            data.pop(self.remove, None)
        return data
for field in ['userActivity', 'runActivity']:
    x = ReadPatch([row], now.isoformat()); x.remove = field
    for operation, message in [(lambda: plan(x), 'failed, incomplete or drifting read'),
                               (lambda: apply(x, [p]), 'recheck failed')]:
        try:
            operation()
        except core.AdapterError as exc:
            assert str(exc) == message and x.calls == 0
        else:
            raise AssertionError('incomplete read accepted')
for patch in [{'ok': False}, {'complete': False}, {'title': 'manual drift'}]:
    x = ReadPatch([row], now.isoformat()); x.patch = patch
    try:
        plan(x)
    except core.AdapterError as exc:
        assert str(exc) == 'failed, incomplete or drifting read' and x.calls == 0
    else:
        raise AssertionError('failed/drifting read accepted')

# Lifecycle changes between preview and re-read must not produce a mutation.
p = plan(Mock([row], now.isoformat()))['renamed'][0]
for patch in [dict(archived=True), dict(deleted=True),
              dict(relationshipToParent='subagent'), dict(parentThreadId='parent')]:
    x = ReadPatch([row], now.isoformat()); x.patch = patch
    assert not plan(x)['renamed'] and plan(x)['skipped'] == 1
    assert apply(x, [p])[0]['status'] == 'skipped' and x.calls == 0

# A different row bearing the desired title must not mask missing target delivery.
x = Mock([row, {**row, 'threadId': 'other', 'title': p['new']}], now.isoformat(), emit=False)
apply(x, [p])
try:
    verify(x, p)
except AssertionError as exc:
    assert str(exc) == 'sidebar event missing'
else:
    raise AssertionError('same-title sibling masked missing target event')
print('PASS isolated future/naive/missing activity, never-active skip, offset-sensitive DST')
print('PASS emoji budget, all exclusions, failed/drifting reads, lifecycle recheck, keyed sidebar')
