#!/usr/bin/env python3
"""GH-1904 manual check: a `gh` stand-in (MERGE_CLEANUP_GH_BIN) that replays saved PR JSON.

$GH_STUB_STATE is a JSON file: {"prs": [list rows], "details": {"N": detail | "FAIL"},
"fail_list_once": bool}. Every invocation is appended to $GH_STUB_LOG. Anything other than
`pr list` and `pr view` exits 9, so an unexpected call shows up as a failure."""
import json
import os
import sys

argv = sys.argv[1:]
with open(os.environ["GH_STUB_LOG"], "a") as log:
    log.write(json.dumps(argv) + "\n")
path = os.environ["GH_STUB_STATE"]
state = json.load(open(path))
if argv[:1] == ["--version"]:
    print("gh version 2.80.0 (2026-01-01)")
    sys.exit(0)
if argv[:2] == ["pr", "list"]:
    if state.get("fail_list_once"):
        state["fail_list_once"] = False
        json.dump(state, open(path, "w"))
        print("connection reset by peer", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(state["prs"]))
    sys.exit(0)
if argv[:2] == ["pr", "view"]:
    detail = state["details"].get(argv[2], "FAIL")
    if detail == "FAIL":
        print("GraphQL: Could not resolve to a PullRequest", file=sys.stderr)
        sys.exit(1)
    print(json.dumps(detail))
    sys.exit(0)
print(f"gh_stub: unexpected call {argv}", file=sys.stderr)
sys.exit(9)
