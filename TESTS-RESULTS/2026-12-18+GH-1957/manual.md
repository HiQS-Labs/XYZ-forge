# GH-1957 manual checks

Base 50ddc0d49. Candidate 8ed8065ad. No live sessions or schedules touched.
From repo root with Python 3, use a fresh temp/ directory in a disposable clone.

## Controls

The T3 command below on the base implementation exited 1 at the first title assertion.
It swept one row and proposed `12-18 Review task`, missing Fri.
Separately `PYTHONPATH=skills/3-weekly/task-sync/scripts python3 -B -c 'import core; print(core.clean_base("12-18 Fri Review task")); assert core.clean_base("12-18 Fri Review task")=="Review task"'`
returned `Fri Review task` and exited 1 before implementation.
The same expectation passes in the candidate check.

## T3 and shared core

Run this block with `python3 -B`. It reuses only the GH-1712 synthetic fixture setup.
The last two titles include a two-unit emoji, so the printed Python lengths
501 and 502 are 502 and 503 UTF-16 units. The display clips long proposals
after the first 52 characters. Assertions compare complete strings.

```python
from pathlib import Path
exec(Path("TESTS-RESULTS/2026-11-29+GH-1712/probe.py").read_text().split("def recheck(")[0])
def check(title, at, expected, skipped=0):
    snapshot['captured_at']=datetime.now(timezone.utc).timestamp()
    hours=int((snapshot['captured_at']-datetime.fromisoformat('2026-12-18T07:59:59+00:00').timestamp())//3600)+2
    row['title']=detail['title']=title
    run['requestedAt']=run['startedAt']=run['completedAt']=item['updatedAt']=at
    Path("temp/t3.json").write_text(json.dumps(snapshot))
    out=subprocess.check_output(["python3","-B","skills/3-weekly/task-sync/scripts/task_sync.py","--ide","t3","--t3-snapshot","temp/t3.json","--t3-timezone","America/Los_Angeles","--exclude-thread","self","--hours",str(hours)])
    r=json.loads(out)["ides"]["t3"]
    actual=[p["new"] for p in r["renamed"]]
    print(at, title[:35],len(title),"=>",str(actual)[:52],"swept",r["swept"],"skipped",r["skipped"])
    assert all(p["old"]==title for p in r["renamed"])
    assert not r["error"] and r["swept"]==1-skipped and r["skipped"]==skipped and actual==expected
fri="2026-12-18T08:00:00Z"
thu="2026-12-18T07:59:59Z"
check("12-17 Review task",fri,["12-18 Fri Review task"])
check("Review task",thu,["12-17 Thu Review task"])
check("12-17 Thu Review task",thu,[])
check("12-17 Thu Review task",fri,["12-18 Fri Review task"])
check("12-18 Fri Review task",fri,[])
check("x"*500+"😀",fri,["12-18 Fri "+"x"*500+"😀"])
check("x"*501+"😀",fri,[],1)
for i,day in enumerate("Mon Tue Wed Thu Fri Sat Sun".split()):
    d=datetime(2026,12,14+i)
    stamp=core.local_stamp(d)
    assert stamp==f"12-{14+i} {day}" and core.clean_base(stamp+" Friday agenda")=="Friday agenda"
    assert core.clean_base(stamp)==""
assert core.clean_base("12/17 Fri agenda",slash_stamps=True)=="Fri agenda"
assert core.clean_base("12-17 Friday agenda")=="Friday agenda"
assert core.clean_base("12-17")==""
assert core.clean_base("12-18 Fri Review task")=="Review task"
print("Weekdays, bare stamps, slash migration and word boundaries passed")
```

Exit 0

```text
2026-12-18T08:00:00Z 12-17 Review task 17 => ['12-18 Fri Review task'] swept 1 skipped 0
2026-12-18T07:59:59Z Review task 11 => ['12-17 Thu Review task'] swept 1 skipped 0
2026-12-18T07:59:59Z 12-17 Thu Review task 21 => [] swept 1 skipped 0
2026-12-18T08:00:00Z 12-17 Thu Review task 21 => ['12-18 Fri Review task'] swept 1 skipped 0
2026-12-18T08:00:00Z 12-18 Fri Review task 21 => [] swept 1 skipped 0
2026-12-18T08:00:00Z xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx 501 => ['12-18 Fri xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx swept 1 skipped 0
2026-12-18T08:00:00Z xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx 502 => [] swept 0 skipped 1
Weekdays, bare stamps, slash migration and word boundaries passed
```

## ZCode migration

Run with `TZ=America/Los_Angeles python3 -B` in a disposable full clone.
HOME points into temp/ for both CLI calls. Intentionally omit the summary step.

```python
import sqlite3,subprocess,json,os
from pathlib import Path
from datetime import datetime
import sys
sys.path.insert(0,'skills/3-weekly/task-sync/scripts')
from adapters.zcode import EXPECTED_TASK_COLUMNS
p=Path("temp/z1957.sqlite")
assert not p.exists()
db=sqlite3.connect(p)
db.execute("create table tasks ("+",".join(sorted(EXPECTED_TASK_COLUMNS))+")")
db.execute("insert into tasks (workspace_key,task_id,title,title_overridden,pinned,updated_at,deleted,archived,meta_json) values ('w','t','12-18 Review notes',0,0,?,0,0,'{}')",(int(datetime(2026,12,18,8).timestamp()*1000),))
db.commit()
for count in (1,0):
    out=subprocess.check_output(['python3','-B','skills/3-weekly/task-sync/scripts/task_sync.py','--ide','zcode','--zcode-db',str(p),'--all','--apply','--no-pin'],env=dict(os.environ,HOME=str(Path('temp').resolve())))
    report=json.loads(out)['ides']['zcode']
    state=db.execute("select title,title_overridden from tasks").fetchone()
    print(state,"renamed",len(report['renamed']),"needs_summary",len(report['needs_summary']))
    assert state==('12-18 Fri Review notes',1) and not report['error'] and report['swept']==1 and len(report['renamed'])==len(report['needs_summary'])==count
```

Exit 0

```text
('12-18 Fri Review notes', 1) renamed 1 needs_summary 1
('12-18 Fri Review notes', 1) renamed 0 needs_summary 0
```

## Original Claude Desktop walkthrough at 8ed8065ad (superseded below)

Read SKILL.md, Claude Desktop steps 3, 4, 7 and the sweeper prompt.
For 2026-12-19 02:00 UTC in Los Angeles the proposed local date is 12-18.
Unchanged activity passes the direct check and forwards 12-18 alone on decline.
At 08:00 UTC the local date is 12-19 so both comparisons refuse the stale date.
Each singleton below matches. Two matches refuse forwarding.

- `task-sync sweeper`
- `12-18 task-sync sweeper`
- `12-18 Fri task-sync sweeper`

This was an offline reading of the instructions. No native forwarding was attempted.

## Desktop follow-up for PR #1959

Run this block from the root with `TZ=America/Los_Angeles python3 -B` and temp/
available. The CLI produces the proposal. The comparisons below illustrate the
old and new checks in the instructions, which native agents perform.

```python
import json,time,subprocess
from datetime import datetime
from pathlib import Path
activity='2025-12-19T02:00:00+00:00'
row=dict(sessionId='target',title='Review billing',lastActivityAt=activity,isRunning=False,isArchived=False)
Path('temp/desktop.json').write_text(json.dumps(dict(captured_at=time.time(),sessions=[row])))
out=subprocess.check_output(['python3','-B','skills/3-weekly/task-sync/scripts/task_sync.py','--ide','claude-desktop','--desktop-snapshot','temp/desktop.json','--exclude-thread','self'])
r=json.loads(out)['ides']['claude-desktop']
assert r['swept']==1 and not r['error']
p,=r['renamed']
print(p)
assert p['activity_at']==activity and p['new']=='12-18 Thu Review billing'
def local(s):
    return datetime.fromisoformat(s).astimezone().date()
before=local(p['activity_at'])
for t in ('2025-12-19T07:59:59+00:00','2025-12-19T08:00:00+00:00','2026-12-19T02:00:00+00:00'):
    after=local(t)
    print(after,after.strftime('%a'), 'MM-DD',before.strftime('%m-%d')==after.strftime('%m-%d'),'YYYY-MM-DD',before==after)
```

Exit 0

```text
{'task_id': 'target', 'old': 'Review billing', 'new': '12-18 Thu Review billing', 'activity_at': '2025-12-19T02:00:00+00:00'}
2025-12-18 Thu MM-DD True YYYY-MM-DD True
2025-12-19 Fri MM-DD False YYYY-MM-DD False
2026-12-18 Fri MM-DD True YYYY-MM-DD False
```

Manual walk through the updated SKILL.md Desktop steps 3, 4, 7, sweeper seed
and upgrade section. Assume unchanged title and an eligible target.

- The old check accepts next year's Friday with the original Thursday stamp.
  Both new checks accept later same-day activity, reject midnight and next year.
  Step 4 forwards 2025-12-18. A legacy 12-18 payload fails the full-date check.
- Recheck the same instant in UTC. Both timestamps now map to Dec 19, but
  the proposed 12-18 Thu disagrees with 12-19 Fri, so skip at either writer.
- With provisioned ID A absent and ordinary B titled 12-18 Fri task-sync sweeper,
  the old procedure selects B. The new one sends nothing. No binding, A archived
  or A equal to caller also fails. With A and B identically titled, only A receives.
  Renaming A leaves the binding intact.
- Before either cutover, one queued forward without evidence of completion or
  cancellation keeps changes paused. A mismatched prompt pair or missing readiness
  reply blocks resume. With aligned prompts, verified ID and readiness the new
  pair can resume. Legacy rollback additionally refuses B alone or two matches
  until A is the sole eligible recipient and its title is reconciled.

Offline only. No native forwarding, scheduling or device rollout was exercised.
