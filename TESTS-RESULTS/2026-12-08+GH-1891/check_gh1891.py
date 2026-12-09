#!/usr/bin/env python3
"""GH-1891 manual check (not a registered test, GH-831): run the planner engine of one checkout
with subprocess.run patched in memory, so no GitHub or git call leaves the process.

usage: python3 -B check_gh1891.py <checkout> count|parity|fail

The fake answers by argv: `gh issue list --state open` (discovery), `gh issue list --state all`
(GH-1891 bulk read), `gh issue view N` (per-row lookup). Issue states come from one function, so
base and fix see the same GitHub. Witnesses: X=32 (Queue row, CLOSED -> already-closed),
Y=23 (Completed row, OPEN -> drift), M = deliberate miss (absent from the bulk list, view says
CLOSED), D=999999 (discovered via open list, distinctive title), B=999998 (OPEN, bulk list only).
"""
import json, os, sqlite3, sys
from collections import Counter
from subprocess import CalledProcessError, CompletedProcess
from unittest.mock import patch

root, mode = os.path.abspath(sys.argv[1]), sys.argv[2]
invert_x = "--invert-x" in sys.argv
sys.path.insert(0, os.path.join(root, "utils", "py"))
from _marathon_plan import Engine  # noqa: E402

db = sqlite3.connect(os.path.join(root, "releases.db"))
rows = {n: sec for n, sec in db.execute("select gh_number, section from roadmap_items where gh_number is not null")}
X, Y, D, B = 32, 23, 999999, 999998
M = next(n for n, s in sorted(rows.items()) if s == "Queue / parked intake" and n not in (X, Y))


def state_of(n):
    if n == X:
        return "OPEN" if invert_x else "CLOSED"
    if n in (Y, B):
        return "OPEN"
    if n == M:
        return "CLOSED"
    return "CLOSED" if rows.get(n) == "Completed" else "OPEN"


calls = Counter()


def fake(argv, **kw):
    if argv[:3] == ["gh", "issue", "list"]:
        st = argv[argv.index("--state") + 1]
        calls["list:" + st] += 1
        if st == "open":
            return CompletedProcess(argv, 0, json.dumps([{"number": D, "title": "Discovery witness GH-1891", "body": "", "labels": []}]).encode())
        if mode == "fail":
            raise CalledProcessError(1, argv)
        bulk = [{"number": n, "state": state_of(n)} for n in rows if n != M] + [{"number": B, "state": "OPEN"}]
        return CompletedProcess(argv, 0, json.dumps(bulk).encode())
    if argv[:3] == ["gh", "issue", "view"]:
        calls["view"] += 1
        calls["view-ids"] += 0
        if mode == "fail":
            raise CalledProcessError(1, argv)
        return CompletedProcess(argv, 0, state_of(int(argv[3])).encode())
    if argv[0] == "git":
        raise CalledProcessError(1, argv)
    assert argv in (["sh", "-c", "command -v gh"], ["gh", "auth", "status"]), argv
    return CompletedProcess(argv, 0, b"")


cfg = dict(root=root, roadmap=os.path.join(root, "ROADMAP.md"), queue_dir=os.path.join(root, "PROJECT", "2-WORKING"),
           today="probe", now="probe", policy="quick-wins", format="json", deep=False, require_gh=True,
           utils_dir=os.path.join(root, "utils"))
with patch("subprocess.run", side_effect=fake):
    e = Engine(cfg)
    res = e.compute()
recs = {r["gh"]: r for r in res["deduped"]}
closed = sorted(int(f["message"].split("#")[1].split()[0]) for f in e.findings if f["type"] == "already-closed")
drift_open = sorted(int(f["message"].split("#")[1].split()[0]) for f in e.findings
                    if f["type"] == "drift" and "still OPEN" in f["message"])
unver = sum(1 for r in res["deduped"] if "gh-unverified" in r.get("flags", []))
out = {"calls": {k: v for k, v in calls.items() if k != "view-ids"}, "gh_mode": e.GH_MODE, "exit_code": res["exit_code"],
       "gh_unverified_records": unver, "M": M, "M_state": recs.get(M, {}).get("state"),
       "X_already_closed": X in closed, "Y_drift": Y in drift_open,
       "D_title": recs.get(D, {}).get("title"), "B_present": B in recs,
       "already_closed_ids": closed, "drift_open_ids": drift_open, "records": len(recs)}
print(json.dumps(out, sort_keys=True))
