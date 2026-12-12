#!/usr/bin/env python3
"""GH-1894 smoke: a `gh` stand-in (MERGE_CLEANUP_GH_BIN) serving PR JSON from $GH_STUB_STATE.

Every invocation is appended to $GH_STUB_LOG. State keys: repo, origin (bare path), prs {N: fields},
closes {N: [issue,...]}, mutations [{after_list, pr, set}], created [], list_calls, fail_create_once,
create_failed, create_empty. A mutation applies to every read once `list_calls` exceeds `after_list`."""
import json
import os
import subprocess
import sys

argv = sys.argv[1:]
state_path = os.environ["GH_STUB_STATE"]
with open(os.environ["GH_STUB_LOG"], "a") as log:
    log.write(json.dumps(argv) + "\n")
state = json.load(open(state_path))


def save():
    json.dump(state, open(state_path, "w"), indent=1)


def opt(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


def prs_now():
    prs = {int(k): dict(v) for k, v in state["prs"].items()}
    for m in state.get("mutations") or []:
        if state.get("list_calls", 0) > m["after_list"]:
            prs[int(m["pr"])].update(m["set"])
    return prs


def origin_head(branch):
    r = subprocess.run(["git", "ls-remote", state["origin"], f"refs/heads/{branch}"], capture_output=True, text=True)
    return r.stdout.split("\t")[0].strip() if r.returncode == 0 and r.stdout.strip() else ""


if argv[:1] == ["--version"]:
    print("gh version 2.80.0 (2026-01-01)")
    sys.exit(0)
if argv[:2] == ["pr", "list"] and "--head" in argv:
    head, base = opt("--head"), opt("--base")
    rows = []
    for c in state["created"]:
        if c["headRefName"] == head and (base is None or c["baseRefName"] == base):
            rows.append(dict(c, headRefOid=origin_head(head), state="OPEN"))
    print(json.dumps(rows))
    sys.exit(0)
if argv[:2] == ["pr", "list"]:
    state["list_calls"] = state.get("list_calls", 0) + 1
    save()
    print(json.dumps([dict(p, number=n) for n, p in sorted(prs_now().items())]))
    sys.exit(0)
if argv[:2] == ["pr", "view"]:
    n = int(argv[2])
    p = prs_now().get(n)
    if p is None:
        print(f"no PR {n}", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(dict(p, number=n, state="OPEN", mergeCommit=None, mergeable="MERGEABLE")))
    sys.exit(0)
if argv[:2] == ["api", "graphql"]:
    n = int(next(a.split("=", 1)[1] for a in argv if a.startswith("number=")))
    nodes = [{"number": i, "repository": {"nameWithOwner": state["repo"]}} for i in state.get("closes", {}).get(str(n), [])]
    print(json.dumps({"data": {"repository": {"nameWithOwner": state["repo"], "pullRequest": {
        "closingIssuesReferences": {"nodes": nodes, "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}}))
    sys.exit(0)
if argv[:2] == ["pr", "create"]:
    if state.get("fail_create_once") and not state.get("create_failed"):
        state["create_failed"] = True
        save()
        sys.exit(1)
    number = 900 + len(state["created"])
    url = f"https://github.com/{state['repo']}/pull/{number}"
    state["created"].append({"number": number, "url": url, "headRefName": opt("--head"), "baseRefName": opt("--base"),
                             "title": opt("--title"), "body": open(opt("--body-file")).read(),
                             "isCrossRepository": False})
    save()
    if not state.get("create_empty"):
        print(url)
    sys.exit(0)
if argv[:2] == ["repo", "view"]:
    print(json.dumps({"mergeCommitAllowed": True, "nameWithOwner": state["repo"]}))
    sys.exit(0)
print(f"gh stub: unsupported {argv}", file=sys.stderr)
sys.exit(1)
