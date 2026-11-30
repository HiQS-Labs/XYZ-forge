"""Recorded manual native-shape experiment; run from repository root."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from datetime import datetime, timezone, timedelta
sys.path.insert(0, 'skills/3-weekly/task-sync/scripts')
import core
from adapters.t3 import normalize_snapshot, preview, recheck as native_recheck, T3Adapter
now = datetime.now(timezone.utc)
at = (now - timedelta(hours=1)).isoformat()
row = dict(threadId='target', projectId='project', title='Review task', latestRunId='run',
           parentThreadId=None, relationshipToParent=None, status='completed')
detail = dict(row, runCount=1, archived=False, activeRunId=None, titleRegeneration=None)
run = dict(runId='run', ordinal=5, requestedAt=at, startedAt=at, completedAt=at)
item = dict(position=0, type='user_message', visibility='local', sourceThreadId='target', updatedAt=at)
read = dict(request=dict(environmentId='environment',threadId='target', view='messages', limit=100, maxCharsPerItem=1, runLimit=5),
            response=dict(thread=detail, recentRuns=[run], items=[item], nextPosition=0, hasMore=False))
snapshot = dict(captured_at=now.timestamp(), environment_id='environment', selected_thread_ids=['target'],
    list_pages=[dict(request=dict(environmentId='environment',includeSubagents=False, cursor=0, projectId='project'),
      response=dict(projectId='project', currentThreadId='self', total=1, threads=[row], nextCursor=None))],
    reads={'target':[read]})
def recheck(row,pages,proposal):
    return native_recheck(row,pages,proposal,scope=snapshot['list_pages'][0])

def plan(s):
    return preview(normalize_snapshot(s, 'self'), now=now, timezone='America/Los_Angeles', self_id='self')
def rejected(s):
    try: plan(s)
    except core.AdapterError: return
    raise AssertionError('malformed coverage accepted')
def changed(): return copy.deepcopy(snapshot)
p = plan(snapshot)['renamed'][0]
assert p['new'] == (now-timedelta(hours=1)).astimezone(__import__('zoneinfo').ZoneInfo('America/Los_Angeles')).strftime('%m-%d')+' Review task'
assert p['clientRequestId'] != p['undoClientRequestId']
assert recheck(row, [read], p)['status'] == 'ready'
# Same normalization with a fresh title/activity/lifecycle drift returns skip.
for patch in [dict(title='manual'), dict(archived=True), dict(parentThreadId='parent'),
              dict(relationshipToParent='subagent'), dict(titleRegeneration={'requestId':'auto'})]:
    r=copy.deepcopy(read); r['response']['thread'].update(patch)
    assert recheck(row,[r],p)['status']=='skipped'
r=copy.deepcopy(read); r['response']['recentRuns'][0]['completedAt']=(now+timedelta(days=1)).isoformat()
assert recheck(row,[r],p)['status']=='skipped'
# Two complete forward pages; omit first cursor so position zero survives.
s=changed(); a=s['reads']['target'][0]; a['response'].update(hasMore=True)
b=copy.deepcopy(a); b['request']['afterPosition']=0; b['response'].update(hasMore=False,nextPosition=2,
    items=[dict(item,position=2,visibility='synthetic',updatedAt='ignored')])
s['reads']['target'].append(b); assert plan(s)['renamed']==[p]
# Complete list pagination and explicit empty selection.
s=changed(); lp=s['list_pages'][0]; lp['response'].update(threads=[],nextCursor=1)
b=copy.deepcopy(lp); b['request']['cursor']=1; b['response'].update(threads=[row],nextCursor=None)
s['list_pages'].append(b); assert plan(s)['renamed']==[p]
s=changed(); s.update(selected_thread_ids=[],reads={}); assert plan(s)['swept']==0
print('PASS native-shaped forward paging, ordinal gaps, request IDs, fresh recheck and explicit empty selection')
# Each mutation must independently fail closed, never hide activity as an empty success.
for mutation in [
    lambda s:s['reads']['target'][0]['request'].update(afterPosition=0),
    lambda s:s['reads']['target'][0]['response'].update(earlierPosition=0),
    lambda s:s['reads']['target'][0]['response'].update(hasMore=True),
    lambda s:s['reads']['target'][0]['response'].update(nextPosition=99),
    lambda s:s['reads']['target'][0]['response'].update(recentRuns=[]),
    lambda s:s['reads']['target'][0]['response']['thread'].update(runCount=True),
    lambda s:s['reads']['target'][0]['response']['thread'].pop('archived'),
    lambda s:s['reads']['target'][0]['response']['items'][0].pop('visibility'),
    lambda s:s['reads']['target'][0]['response']['items'][0].update(updatedAt='bad'),
    lambda s:s['reads']['target'][0]['response']['recentRuns'][0].update(completedAt='2099-01-01T00:00:00Z'),
    lambda s:s['reads']['target'][0]['response']['thread'].update(title='drift'),
    lambda s:s['list_pages'][0]['response'].update(total=2),
    lambda s:s['list_pages'][0]['response'].update(currentThreadId='other'),
    lambda s:s['list_pages'][0].update(request=None),
    lambda s:s.update(selected_thread_ids=['missing']),
    lambda s:s['reads'].update(unknown=[read]),
    lambda s:s.update(captured_at=now.timestamp()-301),
]:
    s=changed(); mutation(s); rejected(s)
for patch in [dict(parentThreadId='parent'),dict(relationshipToParent='subagent'),
              dict(archived=True),dict(deleted=True),dict(titleRegeneration={'requestId':'auto'})]:
    s=changed(); s['list_pages'][0]['response']['threads'][0].update(patch)
    tid=s['list_pages'][0]['response']['threads'][0]['threadId']; s['selected_thread_ids']=[tid]
    s['reads']={tid:[read]}; rejected(s)
    s['reads']={}; assert not plan(s)['renamed']
# No run and no local user activity: metadata timestamp cannot fabricate activity.
s=changed(); rr=s['reads']['target'][0]['response']; s['list_pages'][0]['response']['threads'][0]['latestRunId']=None
rr['thread'].update(latestRunId=None,runCount=0,updatedAt=now.isoformat()); rr.update(recentRuns=[],items=[],nextPosition=None)
assert plan(s)['skipped']==1
s=changed(); transport=normalize_snapshot(s,'self')
assert preview(transport,now=now,timezone='UTC',self_id='self',hours=0.5)['swept']==0
print('PASS malformed/failed coverage rejection, forbidden reads, never-active skip and hours accounting')
# Independent final-QA repros: malformed busy reads must still fail, and
# every page must belong to the proposal's environment and activity snapshot.
failures=[]
def must_abort(label, operation):
    try: operation()
    except core.AdapterError: return
    failures.append(label)
s=changed(); bad=s['reads']['target'][0]
bad['response']['thread'].update(archived=True,runCount='not-an-int')
bad['response'].update(recentRuns=[],items=[{'position':-99}],hasMore='garbage',nextPosition='bad')
must_abort('malformed excluded preview',lambda:plan(s))
must_abort('malformed excluded recheck',lambda:recheck(row,[bad],p))
busy=copy.deepcopy(read); busy['response']['thread']['titleRegeneration']={'requestId':'auto'}
must_abort('ignored extra busy page',lambda:recheck(row,[busy,{'request':None,'response':None}],p))
for part in ['list','read']:
    s=changed()
    page=s['list_pages'][0] if part=='list' else s['reads']['target'][0]
    page['request']['environmentId']='other'
    must_abort('cross-environment '+part,lambda:plan(s))
fresh=copy.deepcopy(read); fresh['request']['environmentId']='other'
must_abort('cross-environment recheck',lambda:recheck(row,[fresh],p))
def paged():
    s=changed(); a=s['reads']['target'][0]; a['response']['hasMore']=True
    b=copy.deepcopy(a); b['request']['afterPosition']=0
    b['response'].update(hasMore=False,nextPosition=2,items=[dict(item,position=2)])
    s['reads']['target'].append(b)
    return s
for value in ['NOT-A-DATE',now.isoformat()]:
    s=paged(); s['reads']['target'][1]['response']['recentRuns'][0]['completedAt']=value
    must_abort('later-page run timestamp '+value,lambda:plan(s))
s=changed(); del s['reads']['target'][0]['response']['items'][0]['type']
must_abort('missing item type',lambda:plan(s))
s=changed(); s.update(selected_thread_ids=[],reads={}); s['list_pages'][0]['response'].update(threads={},total=0)
must_abort('non-list empty inventory',lambda:plan(s))
s=changed(); s['list_pages'][0]['request']['cursor']=False
must_abort('boolean list cursor',lambda:plan(s))
s=paged(); s['reads']['target'][0]['response'].update(nextPosition=1,items=[dict(item,position=1)])
s['reads']['target'][1]['request']['afterPosition']=True
must_abort('boolean read cursor',lambda:plan(s))
# A valid newly busy page need not fetch further history, and never authorizes rename.
busy['response']['hasMore']=True
assert recheck(row,[busy],p)['status']=='skipped'
if failures: print('UNREJECTED final-QA repros:',', '.join(failures),flush=True)
assert not failures, failures
print('PASS final-QA malformed busy, environment, later-page timestamps, item type and cursor repros')
# Newer same-day activity keeps the proposed stamp, including the fall-back hour.
for instant, expected in [('2026-11-01T09:05:00Z','ready'), ('2026-11-02T08:00:00Z','skipped'),
                          ('2026-11-01T08:00:00Z','skipped')]:
    q = changed(); rr = q['reads']['target'][0]['response']
    old = '2026-11-01T08:55:00Z'
    rr['items'][0]['updatedAt'] = old
    rr['recentRuns'][0].update(requestedAt=old,startedAt=old,completedAt=old)
    prop = plan(q)['renamed'][0]
    rr['items'][0]['updatedAt'] = instant
    rr['recentRuns'][0].update(requestedAt=instant,startedAt=instant,completedAt=instant)
    assert recheck(row,q['reads']['target'],prop)['status']==expected
q = changed()
q['list_pages'][0]['response']['currentThreadId']='target'
q['list_pages'][0]['response']['threads'][0]['status']='running'
q['reads']['target'][0]['response']['thread'].update(status='running',activeRunId='run')
assert preview(normalize_snapshot(q,'target'),now=now,timezone='UTC',self_id='target')['swept']==1
for key in ('currentThreadId','projectId'):
    for replacement in (None,'other'):
        scope=copy.deepcopy(snapshot['list_pages'][0])
        scope['response'][key]=replacement
        must_abort('fresh scope '+key,lambda:native_recheck(row,[read],p,scope=scope))
assert not failures, failures
for drop in ('list','read','caller'):
    q = changed()
    if drop=='caller': q['list_pages'][0]['response']['currentThreadId']=None
    else: (q['list_pages'][0] if drop=='list' else q['reads']['target'][0])['request'].pop('environmentId')
    rejected(q)
q=paged()
pages=q['reads']['target']
for i in range(3,7):
    pages[-1]['response']['hasMore']=True
    page=copy.deepcopy(pages[-1]); page['request']['afterPosition']=pages[-1]['response']['nextPosition']
    page['response'].update(nextPosition=i,hasMore=False,items=[dict(item,position=i)])
    pages.append(page)
decisive=(now-timedelta(minutes=1)).isoformat()
pages[-1]['response']['items'][0]['updatedAt']=decisive
assert plan(q)['renamed'][0]['activity']==decisive
pages.pop(); rejected(q)
print('PASS active caller, sixth-page activity, scope binding, monotone local work date and DST')
with tempfile.TemporaryDirectory(prefix='t3-native-manual-') as tmp:
    path=Path(tmp)/'snapshot.json'; path.write_text(json.dumps(snapshot))
    adapter=T3Adapter(path,'self','America/Los_Angeles'); assert adapter.doctor()['ok']
    assert adapter.sweep()['renamed']==[p]
    cli=[sys.executable,'-B','skills/3-weekly/task-sync/scripts/task_sync.py','--ide','t3',
         '--t3-snapshot',str(path),'--t3-timezone','America/Los_Angeles','--exclude-thread','self']
    for args in [[],['--doctor']]:
        result=subprocess.run(cli+args,text=True,capture_output=True)
        assert result.returncode==0 and json.loads(result.stdout), result.stderr
    for args in [['--apply'],['--ide','zcode,t3','--apply'],['--t3-timezone','Invalid/Zone'],['--pin'],['--group','x'],['--al'],['--pin-h','24']]:
        result=subprocess.run(cli+args,text=True,capture_output=True)
        assert result.returncode==2 and 'error:' in result.stderr and not result.stdout
    if '--red' in sys.argv:
        s=changed(); s['reads']['target'][0]['response']['recentRuns']=[]
        path.write_text(json.dumps(s)); result=subprocess.run(cli,text=True,capture_output=True)
        print(result.stdout,flush=True)
        assert result.returncode==0, 'RED: missing latest-run coverage was rejected by the same CLI'
print('PASS CLI planner/doctor and mixed-writer/unsupported-option refusals')
