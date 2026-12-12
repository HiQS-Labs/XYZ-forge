# GH-1724 final2 review
STATUS: Approved
NEXT: codex (Reviewer)

Recheck previous final findings only, against candidate 26c2c785 and new revision-bound controls. Fresh list recheck now binds caller, project and environment. Confirm isolated coverage: prior plan receipt has separate normalized red caller, peer and same-day controls; long history now tested separately with idle metadata. Use ### Round 2 · Reviewer · Codex and mark STATUS: Approved when resolved. Review only.

### Round 2 · Reviewer · Codex

**Approved.** Both findings from the previous final review are resolved for candidate `26c2c785`.

1. The proposal retains the planning caller and project (`skills/3-weekly/task-sync/scripts/adapters/t3.py:91–96`). The native recipe gathers a fresh list envelope and complete fresh message pages before each write (`skills/3-weekly/task-sync/SKILL.md:129–149`). Recheck compares the fresh list caller, project and request environment with the proposal. It also checks the baseline project, then validates the target and project in the read and the environment in every read request (`adapters/t3.py:155–167,280–295`). The probe below rejected missing and mismatched scope fields, including a project substituted consistently across all fresh inputs. Matching scope with progress across the DST fold returned `ready` with both original request IDs. Local date rollover returned `skipped`.
2. `TESTS-RESULTS/2026-11-29+GH-1724/provenance.jsonl:5–14` records five matched base/candidate comparisons with revisions and exits. The live caller and running peer each moved from exit 3 to exit 0 with one evaluated target and zero proposals. Both stale-title replays yielded one proposal on the candidate. The separate 12-page idle-history pair isolates pagination from running status and moves from exit 3 to exit 0 with one proposal. The earlier normalized probe records separate caller and active-peer exclusions and the same-day advance veto (`relay-system/2026-11-29/gh1724-plan.codex.md:89–101`). The existing manual probe checks decisive activity on page six and rejects truncation (`TESTS-RESULTS/2026-11-29+GH-1712/probe.py:163–174`). The reviewer probe independently observed both one-page active targets being evaluated, the decisive sixth page, truncation rejection and same-day acceptance.

The nearest Forge graph generation, `2026-11-29T05:15:28Z`, lacks the seeded adapter and receipts. This review used direct worktree source. The live smoke and base outcomes are recorded evidence. The reviewer probe made zero native calls and performed no native writes. No reviewer phase gate was declared.

#### Reviewer probe

Run from the worktree root. Exit **0**.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 -B - <<'PY'
import copy, json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.path.insert(0, "skills/3-weekly/task-sync/scripts")
from adapters.t3 import normalize_snapshot, preview, recheck
from core import AdapterError

now = datetime.now(timezone.utc)
at = "2026-11-01T08:55:00Z"
row = dict(threadId="target", projectId="p", title="Review task", status="completed",
           latestRunId=None, parentThreadId=None, relationshipToParent=None)

def scope(caller, row):
    return dict(request=dict(environmentId="env", includeSubagents=False),
                response=dict(currentThreadId=caller, projectId=row["projectId"], total=1,
                              threads=[row], nextCursor=None))

def pages(row, count=1, activity=at):
    return [
        dict(request=dict(threadId=row["threadId"], environmentId="env", view="messages",
                          afterPosition=i - 1),
             response=dict(thread=dict(row, runCount=0, archived=False, activeRunId=None,
                                       titleRegeneration=None), recentRuns=[],
                           items=[dict(position=i, type="user_message", visibility="local",
                                       sourceThreadId=row["threadId"],
                                       updatedAt=activity if i == count - 1 else "2026-11-01T07:00:00Z")],
                           nextPosition=i, hasMore=i < count - 1))
        for i in range(count)
    ]

def plan(caller, row, reads):
    snapshot = dict(captured_at=now.timestamp(), environment_id="env",
                    selected_thread_ids=[row["threadId"]], list_pages=[scope(caller, row)],
                    reads={row["threadId"]: reads})
    return preview(normalize_snapshot(snapshot, caller), now=now,
                   timezone="America/Los_Angeles", self_id=caller)

def abort(label, operation):
    try:
        operation()
    except AdapterError:
        print(label, "aborted")
    else:
        raise AssertionError(label)

for label, caller in [("active caller", "target"), ("active peer", "self")]:
    active = dict(row, status="running", title="11-01 Review task")
    result = plan(caller, active, pages(active))
    assert result["swept"] == 1 and result["renamed"] == []
    print(label, "swept=1 proposals=0")

history = pages(row, 6)
proposal, = plan("self", row, history)["renamed"]
assert proposal["activity"] == "2026-11-01T08:55:00+00:00"
print("idle target", "pages=6 decisive=" + proposal["activity"])
abort("missing terminal page", lambda: plan("self", row, history[:-1]))
fresh = pages(row, activity="2026-11-01T09:05:00Z")
verified = scope("self", row)
result = recheck(row, fresh, proposal, scope=verified)
assert result == dict(status="ready", clientRequestId=proposal["clientRequestId"],
                      undoClientRequestId=proposal["undoClientRequestId"])
print("same-day DST advance", "ready both request IDs stable")
assert recheck(row, pages(row, activity="2026-11-02T08:00:00Z"), proposal,
               scope=verified)["status"] == "skipped"
print("local date rollover", "skipped")
for parent, key, value in [("response", "currentThreadId", "other"),
                           ("response", "projectId", "q"),
                           ("request", "environmentId", "other")]:
    for mutation in ("missing", "mismatched"):
        claim = copy.deepcopy(verified)
        if mutation == "missing":
            claim[parent].pop(key)
        else:
            claim[parent][key] = value
        abort(mutation + " " + key, lambda: recheck(row, fresh, proposal, scope=claim))
other = dict(row, projectId="q")
abort("substituted project in all fresh inputs",
      lambda: recheck(other, pages(other), proposal, scope=scope("self", other)))
bad = copy.deepcopy(fresh)
bad[0]["request"]["environmentId"] = "other"
abort("different read environment", lambda: recheck(row, bad, proposal, scope=verified))

path = Path("TESTS-RESULTS/2026-11-29+GH-1724/provenance.jsonl")
records = [json.loads(line) for line in path.read_text().splitlines()]
pairs = {}
for entry in records:
    if "revision" in entry:
        pairs.setdefault(entry["check"], []).append(entry)
assert len(pairs) == 5
for check, (before, after) in pairs.items():
    assert before["revision"].startswith("b7d5e1cb") and after["revision"].startswith("26c2c785")
    assert (before["exit"], before["swept"], before["proposals"]) == (3, 0, 0)
    assert (after["exit"], after["swept"], after["proposals"]) == (0, 1, int(not check.startswith("live")))
    assert before["message_pages"] == after["message_pages"] == (1 if check.endswith("caller") else 12)
print("revision receipt", "5 matched base/candidate pairs")
PY
```

```text
active caller swept=1 proposals=0
active peer swept=1 proposals=0
idle target pages=6 decisive=2026-11-01T08:55:00+00:00
missing terminal page aborted
same-day DST advance ready both request IDs stable
local date rollover skipped
missing currentThreadId aborted
mismatched currentThreadId aborted
missing projectId aborted
mismatched projectId aborted
missing environmentId aborted
mismatched environmentId aborted
substituted project in all fresh inputs aborted
different read environment aborted
revision receipt 5 matched base/candidate pairs
```

### Attestation · relay-drive — 2026-11-30T02:59:24Z
task: RELAY-GH1724-FINAL2
reviewer: codex
status: Approved
reviewed-head: 39ce0629d4205f626826d01026729222d9e3214d
added-range: 455+7574
added-sha256: 9b1f6cd171714c678881cf2bab04b6987b1beb22ca98151e78e483fe70298684
gate-run: undeclared
