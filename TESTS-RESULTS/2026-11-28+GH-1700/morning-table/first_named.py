#!/usr/bin/env python3
"""Read-only check: the first issue numbers the operator named on the four ledger mornings.
Prints numbers, clock minutes and whether each number is an XYZ-forge issue. No prompt text."""
import json, os, re, sqlite3, subprocess
from datetime import datetime
from zoneinfo import ZoneInfo
PT = ZoneInfo("America/Los_Angeles")
DAYS = {"2026-11-24": 1592, "2026-11-26": 1609, "2026-11-27": 1610, "2026-11-28": 1611}
p = os.path.expanduser("~/.t3/userdata/statev2.sqlite")
con = sqlite3.connect("file:" + p + "?mode=ro", uri=True, timeout=5)
con.row_factory = sqlite3.Row
con.execute("PRAGMA query_only=1"); con.execute("PRAGMA busy_timeout=3000")
f = lambda s: datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=ZoneInfo("UTC"))
kids = {r[0] for r in con.execute("select child_thread_id from orchestration_v2_projection_subagents")}
rows = []
for r in con.execute("select thread_id, created_at, json_extract(payload_json,'$.createdBy') cb, json_extract(payload_json,'$.text') tx from orchestration_v2_projection_messages where role='user'"):
    if r["cb"] == "user" and r["tx"] and r["thread_id"] not in kids:
        d = (f(r["created_at"]).astimezone(PT)).date().isoformat()
        if d in DAYS:
            nums = [int(m.group(1)) for m in re.finditer(r"(?<![\w#])#(\d{2,5})(?!\d)", r["tx"])]
            rows.append((d, f(r["created_at"]), nums))
def in_xyz(n):
    r = subprocess.run(["gh", "api", f"repos/HiQS-Labs/XYZ-forge/issues/{n}", "--jq", '.state + " " + (.pull_request != null|tostring)'], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else "not-xyz"
cache = {}
for d, led in DAYS.items():
    body = subprocess.run(["gh", "issue", "view", str(led), "--repo", "HiQS-Labs/XYZ-forge", "--json", "body", "--jq", ".body"], capture_output=True, text=True).stdout
    ledger = {int(x) for x in re.findall(r"(?<![\w#])#(\d{2,5})(?!\d)", body)}
    h = sorted((t, nums) for dd, t, nums in rows if dd == d)
    t0 = h[0][0]
    seen, out = set(), []
    for t, nums in h:
        for n in nums:
            if n not in seen and len(out) < 6:
                seen.add(n)
                cache.setdefault(n, in_xyz(n))
                out.append((n, round((t - t0).total_seconds() / 60), cache[n], "in-ledger" if n in ledger else "not-in-ledger"))
    print(f"{d} (ledger #{led}): " + " | ".join(f"#{n} +{m}m {s} {l}" for n, m, s, l in out))
con.close()
