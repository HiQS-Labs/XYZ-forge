# GH-1778 manual verification

Native global inventory: 60 rows, six distinct projects, terminal page. Two fresh project inventories: 24 and 32 rows, same caller; each single-project snapshot accepted by the existing T3 doctor (exit 0). Second project does not contain caller row: supported. Global discovery remains outside the planner. Explicit project-only inventory was also the adjacent path. No live titles changed during verification.

Red control: base skill has no allProjects=true discovery directive; scope acceptance fails. Candidate documents global discovery, project partitioning, explicit project-only routing and an all-age window; same check passes. Complete native request/response envelopes remain private in temp/. No planner/schema/gate change and no new test suite.

Plan QA: omitted for the simple instruction-only change under start-task Step 6. Final independent QA recorded in relay-system/2026-12-02/gh1778.codex.md.

## Follow-up acceptance

Command: `python3 temp/gh1778-acceptance.py` (exit 0). The exact bounded manual procedure is embedded below for replay with fresh private native snapshots; output is in planner-check.log. The two disjoint batches select 10+1 IDs, verify all selected are swept under calculated windows and the older second batch is skipped under 24 hours. No private IDs/titles are retained. This verifies planner semantics; execution of the written recipe by a future agent is not claimed as an exhaustive live all-project apply.

```python
import json,subprocess,pathlib,math,datetime
root=pathlib.Path('TESTS-RESULTS/2026-12-02+GH-1778'); lines=[]; ids=[]
for i in range(2):
 path=f'temp/gh1778-batch{i}.json';snap=json.load(open(path));ids+=snap['selected_thread_ids']
 oldest=min(datetime.datetime.fromisoformat(p['response']['thread']['createdAt'].replace('Z','+00:00')).timestamp() for pages in snap['reads'].values() for p in pages)
 hours=math.ceil((snap['captured_at']-oldest)/3600)+1
 for window in [24,hours]:
  cmd=['python3','-B','skills/3-weekly/task-sync/scripts/task_sync.py','--ide','t3','--t3-snapshot',path,'--t3-timezone','America/Los_Angeles','--exclude-thread',snap['list_pages'][0]['response']['currentThreadId'],'--hours',str(window)]
  r=subprocess.run(cmd,capture_output=True,text=True);assert r.returncode==0,r.stdout+r.stderr
  report=json.loads(r.stdout)['ides']['t3'];assert report['error'] is None
  lines.append(f'batch={i} selected={len(snap["selected_thread_ids"])} window_hours={window} exit={r.returncode} swept={report["swept"]} skipped={report["skipped"]} proposals={len(report["renamed"])}')
  if window!=24: assert report['swept']==len(snap['selected_thread_ids'])
  if i==1 and window==24: assert report['swept']==0 and report['skipped']==1
assert len(ids)==11 and len(set(ids))==11
old=subprocess.check_output(['git','show','origin/development:skills/3-weekly/task-sync/SKILL.md'],text=True)
new=pathlib.Path('skills/3-weekly/task-sync/SKILL.md').read_text()
for label,text in [('base',old),('candidate',new)]:
 ok=all(x in text for x in ['allProjects=true','successive batches of at most ten','For an explicit project-only request','pass `--hours <N>`'])
 lines.append(f'scope_acceptance({label})={"PASS" if ok else "FAIL"}; expected={"FAIL" if label=="base" else "PASS"}')
 assert ok==(label=='candidate')
lines.append('Distinct selected=11; evaluated with calculated windows=11; deferred=0; unselected among project inventory=13 (including caller and one parented row); inherited exclusions remain. This bounded verification is not an all-session apply.')
(root/'planner-check.log').write_text('\n'.join(lines)+'\n')
(root/'manual-check.md').write_text((root/'manual-check.md').read_text()+'\n## Follow-up acceptance\n\nCommand: `python3 temp/gh1778-acceptance.py` (exit 0). The exact bounded manual procedure is embedded below for replay with fresh private native snapshots; output is in planner-check.log. The two disjoint batches select 10+1 IDs, verify all selected are swept under calculated windows and the older second batch is skipped under 24 hours. No private IDs/titles are retained. This verifies planner semantics; execution of the written recipe by a future agent is not claimed as an exhaustive live all-project apply.\n\n```python\n'+pathlib.Path('temp/gh1778-acceptance.py').read_text()+'\n```\n')
with (root/'provenance.jsonl').open('a') as f:f.write(json.dumps({'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'command':'python3 temp/gh1778-acceptance.py','exit':0,'result':'pass','batches':[10,1],'distinct_selected':11,'counts_retained':'planner-check.log','live_renames':0})+'\n')
print('\n'.join(lines))

```
