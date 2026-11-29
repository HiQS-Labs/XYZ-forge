import sys
from datetime import datetime, timezone, timedelta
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
assert '&lt;hello&gt;' in m.render()
assert not plan(m)['renamed']
m.rename_thread('e','t',p['new'],clientRequestId=r['request_id'])
assert m.calls == 1 and m.sequence == 1
m = Mock([row], now.isoformat()); p = plan(m)['renamed'][0]; m.rows[('e','t')]['title']='manual'; assert apply(m,[p])[0]['status']=='skipped' and m.calls == 0
for activity, stamp in [('2026-03-08T09:59:00Z','03-08'),('2026-11-01T08:30:00Z','11-01'),('2026-11-29T07:30:00Z','11-28')]:
    n = datetime(2026,11,29,12,tzinfo=timezone.utc); x = Mock([{**row,'userActivity':activity}], n.isoformat()); assert plan(x)['renamed'][0]['new'].startswith(stamp)
assert units('😀') == 2
assert not plan(Mock([{**row,'title':'x'*510}],now.isoformat()))['renamed']
assert not plan(Mock([],now.isoformat()))['renamed']
for bad in [None, 'bad', '2027-01-01T00:00:00Z']:
    try: plan(Mock([{**row,'userActivity':bad,'runActivity':'bad'}],now.isoformat()))
    except core.AdapterError: pass
    else: raise AssertionError('invalid activity accepted')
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
