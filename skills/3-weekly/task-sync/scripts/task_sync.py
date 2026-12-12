#!/usr/bin/env python3
"""task_sync — unified IDE task-list grooming (GH-896).

One CLI over per-IDE adapters (zcode, agy, codex, claude, claude-cloud, claude-desktop, t3). Default is dry-run; pass
``--apply`` to commit. Emits one merged JSON report; per-IDE sections
stay machine-addressable (the heartbeat consumes ``needs_summary``).

    task_sync.py --doctor
    task_sync.py                       # dry-run, both IDEs
    task_sync.py --apply               # the heartbeat invocation
    task_sync.py --set-title <id> "Short description of last action"
    task_sync.py --zcode-db /tmp/copy.sqlite --agy-root /tmp/agy-fixture ...

Safety contract (core-enforced, GH-896): schema-validate before write
with a clear abort; dry-run by default; write only on change; a failed
or empty-authoritative read never triggers a destructive write;
Antigravity writes are gated on the app being closed; the Electron store
is backed up and replaced atomically. One IDE's store failure never
blocks the other — each section reports its own error.
"""

from __future__ import annotations

import argparse
import importlib
import json
import math
import os
import sys
import sqlite3
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import core  # noqa: E402

ADAPTERS = ("zcode", "agy", "codex", "claude", "claude-cloud", "claude-desktop", "t3")
# Read-only planners over a native snapshot; app tools own their mutations.
PLAN_ONLY = ("codex", "claude-cloud", "claude-desktop", "t3")

SWEEP_KNOBS = ("hours", "all", "pin_hours", "no_pin", "unpin_days", "include_cron", "group")


def _build_adapter(name: str, args, apply: bool):
    module_name = {"agy": "antigravity", "claude-cloud": "claude", "claude-desktop": "claude"}.get(name, name)
    module = importlib.import_module(f"adapters.{module_name}")
    if name == "t3":
        return module.T3Adapter(args.t3_snapshot, args.exclude_thread, args.t3_timezone, apply=apply)
    if name == "claude-cloud":
        return module.ClaudeCloudAdapter(args.claude_snapshot, args.exclude_thread, apply=apply)
    if name == "claude-desktop":
        return module.ClaudeDesktopAdapter(args.desktop_snapshot, args.exclude_thread, apply=apply)
    if name == "claude":
        return module.ClaudeLocalAdapter(root=args.claude_root, apply=apply)
    if name == "codex":
        return module.CodexAdapter(args.codex_snapshot, args.exclude_thread, apply=apply)
    if name == "zcode":
        return module.ZcodeAdapter(db_path=args.zcode_db, apply=apply)
    if name == "agy":
        return module.AntigravityAdapter(
            agy_root=args.agy_root,
            apply=apply,
        )
    raise SystemExit(f"task-sync: unknown adapter {name!r}")


def _sweep_kwargs(args) -> dict:
    return {
        "hours": args.hours,
        "include_all": args.all,
        "pin": args.pin,
        "pin_hours": args.pin_hours,
        "unpin_days": args.unpin_days,
        "include_cron": args.include_cron,
        "group": args.group,
    }


def run_doctor(args) -> tuple[dict, int]:
    ides = {}
    red = 0
    receipt = core.receipt_path()
    receipt_state = "absent"
    receipt_red = None
    plan_only = all(name in PLAN_ONLY for name in args.ide)
    if not plan_only and os.path.exists(receipt):
        try:
            with open(receipt, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, dict) or not isinstance(data.get("at"), str):
                    raise ValueError("receipt must be an object with a timestamp")
                at = data["at"]
            receipt_state = at
            if at == "unreadable":
                receipt_red = f"heartbeat receipt unreadable at {receipt}"
            else:
                last_apply = datetime.fromisoformat(at)
                age = datetime.now(last_apply.tzinfo) - last_apply
                if age > timedelta(hours=2):
                    receipt_red = (
                        f"heartbeat receipt stale: last apply {at} "
                        f"({age.total_seconds() / 3600:.1f}h ago) — heartbeat may be dead"
                    )
        except (OSError, ValueError):
            receipt_state = "unreadable"
            receipt_red = f"heartbeat receipt unreadable at {receipt}"
    for name in args.ide:
        adapter = _build_adapter(name, args, apply=False)
        try:
            ides[name] = adapter.doctor()
        except (core.AdapterError, OSError, sqlite3.Error) as exc:
            ides[name] = {"ok": False, "reds": [str(exc)]}
        if not ides[name].get("ok"):
            red = 1
    report = {
        "mode": "doctor",
        "heartbeat": {
            "receipt": receipt,
            "state": receipt_state,
            "note": "pending — no receipt yet" if receipt_state == "absent" else receipt_state,
        },
        "ides": ides,
    }
    if plan_only:
        report["heartbeat"] = {"state": "native-tools-required",
                               "note": "snapshot readiness only; verify native changes in the app"}
    if receipt_red:
        report["heartbeat"]["red"] = receipt_red
        red = 1
    return report, red


def run_sweep(args, apply: bool) -> tuple[dict, int]:
    ides = {}
    red = 0
    for name in args.ide:
        adapter = _build_adapter(name, args, apply=apply)
        try:
            ides[name] = adapter.sweep(**_sweep_kwargs(args))
        except (core.AdapterError, OSError, sqlite3.Error) as exc:
            ides[name] = core.new_ide_report()
            ides[name]["error"] = str(exc)
            red = 1
    report = core.merge_report("apply" if apply else "dry-run", ides)
    if apply and any(rep.get("error") is None for rep in ides.values()):
        report["receipt"] = core.write_receipt(report["mode"], ides)
    return report, red


def run_set_title(args) -> tuple[dict, int]:
    task_id, description = args.set_title
    ides = {}
    red = 0
    apply = args.apply
    for name in args.ide:
        adapter = _build_adapter(name, args, apply=apply)
        try:
            if name == "agy":
                ides[name] = adapter.set_title(task_id, description, auto_pin=args.auto_pin)
            else:
                ides[name] = adapter.set_title(task_id, description)
        except (core.AdapterError, OSError, sqlite3.Error) as exc:
            ides[name] = {"task_id": task_id, "found": False, "renamed": [], "error": str(exc)}
            red = 1
    report = core.merge_report("apply" if apply else "dry-run", ides)
    return report, red


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Unified IDE task-list grooming (zcode, agy, codex, claude, claude-cloud, claude-desktop). "
                    "Dry-run by default."
    )
    parser.add_argument("--ide", default="zcode,agy",
                        help="comma-separated adapters to run (default: zcode,agy)")
    parser.add_argument("--apply", action="store_true",
                        help="commit writes (default is dry-run)")
    parser.add_argument("--doctor", action="store_true",
                        help="health check: store reachability, schema, app gate, heartbeat receipt")
    parser.add_argument("--set-title", nargs=2, metavar=("TASK_ID", "TITLE"),
                        help="set one task's title per selected IDE; stamps it with the "
                             "task's own last-activity mm-dd date (a supplied stamp is normalized)")
    parser.add_argument("--zcode-db", metavar="PATH", default=None,
                        help="override the ZCode task index DB (probes use copies)")
    parser.add_argument("--agy-root", metavar="PATH", default=None,
                        help="override the Antigravity root dir; its electron store is "
                             "<root>/app_storage.json (probes use fixture roots)")
    parser.add_argument("--t3-snapshot", metavar="PATH", help="fresh native T3 snapshot (planning only)")
    parser.add_argument("--t3-timezone", metavar="IANA", help="explicit IANA timezone for T3")
    parser.add_argument("--codex-snapshot", metavar="PATH",
                        help="fresh native Codex state + actual turn activity snapshot (planning only)")
    parser.add_argument("--exclude-thread", metavar="ID",
                        help="Codex heartbeat chat / Claude cloud or Desktop session ID; excluded there; for T3, identifies the caller and permits its selection")
    parser.add_argument("--claude-root", metavar="PATH", default=None,
                        help="override the Claude Code root (default ~/.claude: projects/ transcripts, "
                             "sessions/ running registry); probes use fixture roots")
    parser.add_argument("--claude-snapshot", metavar="PATH",
                        help="fresh native Claude cloud sessions + actual turn activity snapshot (planning only)")
    parser.add_argument("--desktop-snapshot", metavar="PATH",
                        help="fresh Claude Desktop list_sessions snapshot (planning only)")
    parser.add_argument("--hours", type=float, default=24.0,
                        help="sweep window in hours of last activity (default 24; claude-desktop titles have no window, GH-1230)")
    parser.add_argument("--all", action="store_true",
                        help="sweep everything recent rather than the default candidate set")
    parser.add_argument("--pin", dest="pin", action="store_true", default=True,
                        help="ZCode: pin tasks active within --pin-hours (default)")
    parser.add_argument("--no-pin", dest="pin", action="store_false",
                        help="skip pin writes (does not disable --unpin-days)")
    parser.add_argument("--pin-hours", type=float, default=24.0,
                        help="ZCode pin window in hours of last activity (default 24)")
    parser.add_argument("--unpin-days", type=float, default=None, metavar="N",
                        help="ZCode: also unpin tasks inactive for N days (default: never)")
    parser.add_argument("--include-cron", action="store_true",
                        help="ZCode: also touch automation-owned tasks (default: skip)")
    parser.add_argument("--group", metavar="NAME", default=None,
                        help="ZCode: add pinned-window tasks to this named task group")
    parser.add_argument("--auto-pin", action="store_true",
                        help="Agy: opt into derived pin writes including app_storage.json "
                             "for --set-title targets (gated, backed up, atomic)")
    args = parser.parse_args(argv)

    args.ide = [s.strip() for s in args.ide.split(",") if s.strip()]
    unknown = [s for s in args.ide if s not in ADAPTERS]
    if unknown:
        parser.error(f"unknown --ide value(s): {unknown} (choose from {list(ADAPTERS)})")
    if not args.ide:
        parser.error("--ide resolved to an empty list")
    if args.group and args.set_title:
        parser.error("--group applies to sweeps only; not valid with --set-title")

    if "t3" in args.ide:
        if not args.t3_timezone:
            parser.error("T3 requires --t3-timezone")
        try:
            ZoneInfo(args.t3_timezone)
        except (ValueError, ZoneInfoNotFoundError):
            parser.error("T3 --t3-timezone must be a valid IANA timezone")
        supplied = list(sys.argv[1:] if argv is None else argv)
        unsupported = ("--all", "--pin", "--no-pin", "--pin-hours", "--include-cron", "--auto-pin")
        if (args.all or args.include_cron or args.auto_pin or not args.pin
                or any(a.startswith("--") and any(flag.startswith(a.split("=", 1)[0])
                       for flag in unsupported) for a in supplied)):
            parser.error("T3 does not support --all, pin, or cron options")

    snapshots = {"t3": ("T3", args.t3_snapshot, "--t3-snapshot"),
                 "codex": ("Codex", args.codex_snapshot, "--codex-snapshot"),
                 "claude-cloud": ("Claude cloud", args.claude_snapshot, "--claude-snapshot"),
                 "claude-desktop": ("Claude Desktop", args.desktop_snapshot, "--desktop-snapshot")}
    for name in (n for n in args.ide if n in PLAN_ONLY):
        label, snapshot, flag = snapshots[name]
        if args.apply or args.set_title or args.unpin_days is not None or args.group:
            parser.error(f"{label} plans only: apply titles/pins via native tools; "
                         "--apply/--set-title/--unpin-days/--group unsupported")
        if not snapshot or not args.exclude_thread:
            parser.error(f"{label} requires {flag} and --exclude-thread")
        if any(not math.isfinite(v) or v <= 0
               for v in (args.hours, args.pin_hours)):
            parser.error(f"{label} hours/pin-hours must be positive finite numbers")

    if args.doctor:
        report, red = run_doctor(args)
    elif args.set_title:
        report, red = run_set_title(args)
    else:
        report, red = run_sweep(args, apply=args.apply)

    json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 3 if red else 0


if __name__ == "__main__":
    sys.exit(main())
