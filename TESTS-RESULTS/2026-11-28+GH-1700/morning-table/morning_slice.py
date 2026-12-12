#!/usr/bin/env python3
"""Read-only first slice for #1700 Phase 1: the four mornings with a pre-filed ledger.
Prints issue numbers, counts and clock times only. No prompt text is printed or saved."""
import collections, json, os, re, sqlite3, subprocess
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

PT = ZoneInfo("America/Los_Angeles")
REPO = "HiQS-Labs/XYZ-forge"
LEDGERS = {"2026-11-24": 1592, "2026-11-26": 1609, "2026-11-27": 1610, "2026-11-28": 1611}
p = os.path.expanduser("~/.t3/userdata/statev2.sqlite")
con = sqlite3.connect("file:" + p + "?mode=ro", uri=True, timeout=5)
con.execute("PRAGMA query_only=1")
con.execute("PRAGMA busy_timeout=3000")
con.row_factory = sqlite3.Row
f = lambda s: datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=ZoneInfo("UTC"))

def gh_json(*args):
    return json.loads(subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout)

# XYZ-forge issues referenced anywhere this run (one REST call each, cached)
cache = {}
def issue(n):
    if n not in cache:
        d = gh_json("api", f"repos/{REPO}/issues/{n}")
        cache[n] = {"state": d["state"], "closed": d["closed_at"], "pr": "pull_request" in d,
                    "created": d["created_at"], "title": d["title"][:70]}
    return cache[n]

kids = {r[0] for r in con.execute("select child_thread_id from orchestration_v2_projection_subagents")}
prompts = collections.defaultdict(list)   # local date -> [(utc, thread_id, numbers)]
threads = {}
for r in con.execute("select thread_id, payload_json from orchestration_v2_projection_threads"):
    d = json.loads(r["payload_json"] or "{}")
    threads[r["thread_id"]] = d
for r in con.execute("select thread_id, created_at, json_extract(payload_json,'$.createdBy') cb, json_extract(payload_json,'$.text') tx from orchestration_v2_projection_messages where role='user'"):
    if r["cb"] == "user" and r["tx"] and r["thread_id"] not in kids:
        nums = sorted({int(m.group(1)) for m in re.finditer(r"(?<![\w#])#(\d{2,5})(?!\d)", r["tx"])})
        prompts[(f(r["created_at"]).astimezone(PT)).date().isoformat()].append((f(r["created_at"]), r["thread_id"], nums))

for day, led in LEDGERS.items():
    L = gh_json("issue", "view", str(led), "--repo", REPO, "--json", "body,state,createdAt,comments")
    lines = L["body"].splitlines()
    task_lines = [l for l in lines if re.match(r"\s*[-*] \[[ xX]\]", l)]
    named = sorted({int(m.group(1)) for l in lines for m in re.finditer(r"(?<![\w#])#(\d{2,5})(?!\d)", l)})
    named_tasks = sorted({int(m.group(1)) for l in task_lines for m in re.finditer(r"(?<![\w#])#(\d{2,5})(?!\d)", l)})
    h = sorted(prompts.get(day, []))
    first_prompt = h[0][0] if h else None
    # when did the operator first name each issue that day (top-level threads)?
    first_seen = {}
    for t, tid, nums in h:
        for n in nums:
            first_seen.setdefault(n, t)
    xyz_named = []
    for n in named:
        try:
            xyz_named.append((n, issue(n)))
        except subprocess.CalledProcessError:
            pass
    closed_7 = sum(1 for n, i in xyz_named if i["closed"] and f(i["closed"]) <= first_prompt + timedelta(days=7))
    closed_now = sum(1 for n, i in xyz_named if i["closed"])
    prs = sum(1 for n, i in xyz_named if i["pr"])
    in_prompts = [n for n, i in xyz_named if n in first_seen]
    new_threads = [(d.get("createdAt"), t) for t, d in threads.items() if t not in kids and d.get("createdAt")
                   and (f(d["createdAt"]).astimezone(PT)).date().isoformat() == day]
    # the first XYZ-forge issue the operator named that day, by clock time
    first_xyz = None
    for t, tid, nums in h:
        ok = [n for n in nums if 1300 <= n <= 1800]
        if ok:
            first_xyz = (min(ok), round((t - first_prompt).total_seconds() / 60, 1))
            break
    print(f"\n== {day}  ledger #{led} ({L['state']}, filed {L['createdAt'][:10]})  task lines={len(task_lines)}  named XYZ-forge issues={len(xyz_named)} (of which PRs={prs})")
    print(f"   operator prompts that day: {len(h)}; first at {first_prompt.astimezone(PT).strftime('%H:%M') if first_prompt else '--'} PT; threads started that day: {len(new_threads)}")
    print(f"   ledger items the operator also named in a prompt that day: {len(in_prompts)} of {len(xyz_named)} -> {in_prompts}")
    for n in in_prompts[:8]:
        print(f"      #{n}: first named {(first_seen[n] - first_prompt).total_seconds() / 60:.0f} min after the first prompt; now {issue(n)['state']}")
    print(f"   first XYZ-forge-range number the operator named: {first_xyz}; in the ledger: {bool(first_xyz and first_xyz[0] in set(x[0] for x in xyz_named))}")
    print(f"   outcomes of the {len(xyz_named)} named issues: closed by day+7 = {closed_7}; closed now = {closed_now}; still open = {len(xyz_named) - closed_now}")
con.close()
