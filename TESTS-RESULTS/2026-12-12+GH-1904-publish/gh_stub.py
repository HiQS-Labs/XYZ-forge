#!/usr/bin/env python3
"""GH-1904 Delivery 2 manual check: a `gh` stand-in (MERGE_CLEANUP_GH_BIN) for `--plan --publish`.

$GH_STUB_STATE (JSON): {"prs": [list rows], "details": {"N": detail | "FAIL"}, "pr_states": {"N": "MERGED"},
"issues": [{"number", "title", "body", "labels": [names], "state", "updatedAt", "comments": [bodies]}],
"fail": {"issue create": "connection reset", ...}, "next_issue": 500}.
Every call is appended to $GH_STUB_LOG. The state file is rewritten after each write, so a check can read
the resulting issues back. Anything unrecognised exits 9."""
import json
import os
import re
import sys

argv = sys.argv[1:]
with open(os.environ["GH_STUB_LOG"], "a") as log:
    log.write(json.dumps(argv) + "\n")
path = os.environ["GH_STUB_STATE"]
state = json.load(open(path))


def save():
    json.dump(state, open(path, "w"), indent=1)


def opt(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def fail_if(key):
    msg = (state.get("fail") or {}).pop(key, None)
    if msg is not None:
        save()
        print(msg, file=sys.stderr)
        sys.exit(1)


def issue(n):
    return next((i for i in state["issues"] if i["number"] == int(n)), None)


def pick(i, fields):
    out = {}
    for f in fields.split(","):
        out[f] = [{"name": x} for x in i["labels"]] if f == "labels" else i.get(f)
    return out


if argv[:1] == ["--version"]:
    print("gh version 2.80.0 (2026-01-01)")
    sys.exit(0)
if argv[:2] == ["pr", "list"]:
    print(json.dumps(state["prs"]))
    sys.exit(0)
if argv[:2] == ["pr", "view"]:
    n = argv[2]
    if "state" in (opt("--json") or "").split(",") and "headRefOid" not in opt("--json"):
        st = (state.get("pr_states") or {}).get(n)
        if st is None:
            print("not found", file=sys.stderr)
            sys.exit(1)
        print(json.dumps({"state": st}))
        sys.exit(0)
    d = state["details"].get(n, "FAIL")
    if d == "FAIL":
        print("GraphQL: Could not resolve to a PullRequest", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(d))
    sys.exit(0)
if argv[:2] == ["issue", "list"]:
    fail_if("issue list")
    rows = [i for i in state["issues"] if i["state"] == "OPEN"]
    if opt("--label"):
        rows = [i for i in rows if opt("--label") in i["labels"]]
    q = opt("--search")
    if q:
        m = re.search(r'"([^"]+)"', q)
        words = (m.group(1) if m else q.split(" in:")[0]).lower().split()
        rows = [i for i in rows if all(w in i["title"].lower() for w in words)]
    rows = sorted(rows, key=lambda i: i["updatedAt"], reverse=True)[: int(opt("--limit", "30"))]
    print(json.dumps([pick(i, opt("--json")) for i in rows]))
    sys.exit(0)
if argv[:2] == ["issue", "view"]:
    i = issue(argv[2])
    print(json.dumps(pick(i, opt("--json"))))
    sys.exit(0)
if argv[:2] == ["label", "create"]:
    fail_if("label create")
    reg = state.setdefault("label_registry", [])
    if argv[2] not in reg:
        reg.append(argv[2])
    save()
    sys.exit(0)
if argv[:2] == ["issue", "create"]:
    fail_if("issue create")
    n = state.get("next_issue", 500)
    state["next_issue"] = n + 1
    labels = [opt("--label")] if opt("--label") else []
    if labels and labels[0] not in state.get("label_registry", []):
        print(f"could not add label: '{labels[0]}' not found", file=sys.stderr)
        sys.exit(1)
    state["issues"].append({"number": n, "title": opt("--title"), "body": open(opt("--body-file")).read(),
                            "labels": labels, "state": "OPEN", "updatedAt": "2026-12-12T23:00:00Z", "comments": []})
    save()
    fail_if("issue create:after")  # the issue was made, but the call still reports a failure
    print(f"https://github.com/HiQS-Labs/XYZ-forge/issues/{n}")
    sys.exit(0)
if argv[:2] == ["issue", "edit"]:
    fail_if("issue edit")
    i = issue(argv[2])
    if opt("--title"):
        i["title"] = opt("--title")
    if opt("--body-file"):
        i["body"] = open(opt("--body-file")).read()
    if opt("--add-label") and opt("--add-label") not in state.get("label_registry", []):
        print(f"'{opt('--add-label')}' not found", file=sys.stderr)
        sys.exit(1)
    if opt("--add-label") and opt("--add-label") not in i["labels"]:
        i["labels"].append(opt("--add-label"))
    i["updatedAt"] = "2026-12-12T23:30:00Z"
    save()
    sys.exit(0)
if argv[:2] == ["issue", "comment"]:
    fail_if("issue comment")
    issue(argv[2])["comments"].append(open(opt("--body-file")).read() if opt("--body-file") else opt("--body"))
    save()
    sys.exit(0)
if argv[:2] == ["issue", "close"]:
    fail_if("issue close")
    i = issue(argv[2])
    i["state"] = "CLOSED"
    if opt("--comment"):
        i["comments"].append(opt("--comment"))
    save()
    sys.exit(0)
print(f"gh_stub: unexpected call {argv}", file=sys.stderr)
sys.exit(9)
