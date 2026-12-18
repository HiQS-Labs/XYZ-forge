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

## Claude Desktop instruction walkthrough

Read SKILL.md, Claude Desktop steps 3, 4, 7 and the sweeper prompt.
For 2026-12-19 02:00 UTC in Los Angeles the proposed local date is 12-18.
Unchanged activity passes the direct check and forwards 12-18 alone on decline.
At 08:00 UTC the local date is 12-19 so both comparisons refuse the stale date.
Each singleton below matches. Two matches refuse forwarding.

- `task-sync sweeper`
- `12-18 task-sync sweeper`
- `12-18 Fri task-sync sweeper`

This was an offline reading of the instructions. No native forwarding was attempted.
