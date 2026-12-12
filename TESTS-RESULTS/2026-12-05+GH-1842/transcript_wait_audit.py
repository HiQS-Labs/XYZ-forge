#!/usr/bin/env python3
"""Read-only audit of shell wait loops in T3 Code transcripts (GH-1842 baseline).

Opens the T3 Code state database read-only, finds `command_execution` items that
wait by shell (sleep, until/while loops, `gh pr checks`, `gh run watch`), and sorts
each into one of three buckets:

  native_existed    a native wait (t3_background_wait / Monitor / watch_pull_request)
                    fits this wait; the agent used a shell loop instead.
  child_should_end  a delegated child waiting on PR/CI. Children never arm watchers,
                    so the right move is to end the turn and let the parent wait.
  no_alternative    a short settle delay or a lock wait that no native wait replaces.

Anything the rules cannot place goes to `unclassified`, never to a bucket by default.
Counts come from text matches on recorded command input: treat them as approximate.

Usage:
  python3 TESTS-RESULTS/2026-12-05+GH-1842/transcript_wait_audit.py [--since 2026-12-02] [--db PATH] [--json]
"""
import argparse
import collections
import json
import re
import sqlite3
import sys
from datetime import datetime

DEFAULT_DB = "~/.t3/userdata/statev2.sqlite"
NATIVE_TOOLS = ("watch_pull_request", "t3_background_wait", "t3_thread_wait", "Monitor", "task_status")
TS_FMT = "%Y-%m-%dT%H:%M:%S.%fZ"

PR_CHECK = re.compile(r"\bgh\s+pr\s+checks\b|\bgh\s+run\s+watch\b")
PR_VIEW = re.compile(r"\bgh\s+pr\s+(view|status)\b")
LOOP_OR_SLEEP = re.compile(r"\bsleep\s+\d|\buntil\b.*;\s*do|\bwhile\b.*;\s*do")
LOOP = re.compile(r"\buntil\b.*;\s*do|\bwhile\b.*;\s*do")
LOCAL_WAIT = re.compile(r"pgrep|kill\s+-0|\.output\b|\.md\b|\.log\b|\.out\b|watch-exit|tail\s+-f")
LOCK_WAIT = re.compile(r"\.lock\b|index\.lock")
SETTLE = re.compile(r"\bsleep\s+([0-5])(\.\d+)?\b")


def thread_kind(thread_id):
    if thread_id.startswith("thread:delegated-task:"):
        return "child"
    if thread_id.startswith("mcp:launch"):
        return "launch"
    return "top"


def seconds(item):
    try:
        return (datetime.strptime(item["completedAt"], TS_FMT)
                - datetime.strptime(item["startedAt"], TS_FMT)).total_seconds()
    except Exception:
        return 0.0


def classify(cmd, kind):
    """Return (wait_type, bucket) or None when the command is not a shell wait."""
    if PR_CHECK.search(cmd) or (PR_VIEW.search(cmd) and LOOP_OR_SLEEP.search(cmd)):
        return ("pr_ci", "child_should_end" if kind == "child" else "native_existed")
    if not LOOP_OR_SLEEP.search(cmd):
        return None
    if LOCK_WAIT.search(cmd):
        return ("lock", "no_alternative")
    if LOCAL_WAIT.search(cmd):
        return ("local_process", "native_existed")
    if LOOP.search(cmd):
        return ("other_loop", "native_existed")  # Monitor's until-loop is the native form
    if SETTLE.search(cmd):
        return ("settle", "no_alternative")
    return ("other_sleep", "unclassified")


def audit(db, since):
    con = sqlite3.connect("file:%s?mode=ro" % db, uri=True)
    native = collections.defaultdict(set)
    for tid, pj in con.execute(
            "select thread_id, payload_json from orchestration_v2_projection_turn_items "
            "where type='dynamic_tool' and updated_at>=?", (since,)):
        for tool in NATIVE_TOOLS:
            if tool in pj:
                native[tid].add(tool)
    rows = collections.Counter()
    hours = collections.Counter()
    with_native = collections.Counter()
    for tid, pj in con.execute(
            "select thread_id, payload_json from orchestration_v2_projection_turn_items "
            "where type='command_execution' and updated_at>=?", (since,)):
        item = json.loads(pj)
        verdict = classify(item.get("input") or "", thread_kind(tid))
        if not verdict:
            continue
        key = (verdict[1], verdict[0], thread_kind(tid))
        rows[key] += 1
        hours[key] += seconds(item) / 3600
        if native.get(tid):
            with_native[key] += 1
    return rows, hours, with_native


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--since", default="2026-12-02")
    ap.add_argument("--db", default=DEFAULT_DB)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    import os
    rows, hours, with_native = audit(os.path.expanduser(args.db), args.since)
    buckets = collections.Counter()
    bucket_hours = collections.Counter()
    for (bucket, _wtype, _kind), n in rows.items():
        buckets[bucket] += n
        bucket_hours[bucket] += hours[(bucket, _wtype, _kind)]
    if args.json:
        print(json.dumps({
            "since": args.since,
            "total": sum(rows.values()),
            "buckets": {b: {"calls": buckets[b], "hours": round(bucket_hours[b], 2)} for b in buckets},
            "detail": [{"bucket": b, "wait_type": w, "thread_kind": k, "calls": n,
                        "hours": round(hours[(b, w, k)], 2), "in_thread_with_native_tool": with_native[(b, w, k)]}
                       for (b, w, k), n in sorted(rows.items())],
        }, indent=2))
        return 0
    print("since %s  total wait-type commands: %d" % (args.since, sum(rows.values())))
    print("bucket | calls | hours (upper bound)")
    for b, n in buckets.most_common():
        print("%s | %d | %.1f" % (b, n, bucket_hours[b]))
    print("\nbucket | wait_type | thread_kind | calls | in thread that used a native tool")
    for (b, w, k), n in sorted(rows.items()):
        print("%s | %s | %s | %d | %d" % (b, w, k, n, with_native[(b, w, k)]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
