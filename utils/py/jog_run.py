#!/usr/bin/env python3
"""jog_run.py — GH-259: Jog serial immediate-queue execution engine supervisor.

Supervises the serial execution of tasks in jog_queue:
1. Acquires the primary outer driver lock; execution clones acquire their own lock.
2. Reconciles any orphan `running` leases on startup via perform_write (resets dead PIDs to pending).
3. Pops pending tasks in strict position order.
4. Auto-promotes 1-INBOX contracts to 2-WORKING with probe linting and safety checks.
5. Executes swarm-preflight (ready -> drive, already-landed -> drop, not-ready -> park).
6. Dispatches single-phase turn runner.
7. Parks real execution at the primary publication / merge-cleanup landing checkpoint.
8. Re-anchors same-seam tasks on development and tears down throwaway worktrees cleanly.

GH-280 Phase 5: the DEFAULT per-task executor is marathon (the reviewed one-phase driver —
items 5-8 above describe the LEGACY relay loop, still reached via `--executor relay` or
`--simulate` during a documented compatibility window; every such run prints a deprecation
notice naming the window and the separate-removal fact).
"""

import argparse
import atexit
import datetime as _dt
import glob
import hashlib
import json
import os
import re
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# Ensure utils/py is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from harness_paths import (harness_home, repo_root, is_vendored, resolve_tool,
                           primary_config_key, require_primary, github_slug_from_origin,
                           LEDGER_REPAIR_PATHS)  # noqa: E402
from rtl import driver_lock_path, DriverLock, DriverLockBusy, DriverLockUnknownOwner  # noqa: E402
import relay_attest  # noqa: E402  GH-505/GH-509: validated reader of relay-drive/attest@1
from releases_app import (  # noqa: E402
    _ensure_jog_schema,
    connect,
    _require_jog_primary,
    _table_exists,
    jog_acquire_lease,
    jog_set_status,
    jog_reconcile_orphan_leases,
)


TRIVIAL_PROBE_PATTERNS = [
    re.compile(r"^(?:true|exit\s+0|:|echo\s+.*|sleep\s+.*)$", re.IGNORECASE),
]


# ── GH-280: structured Jog ↔ Preflight ↔ Marathon machine contracts ────────────────────────────
# Jog consumes Swarm Preflight's marathon-invocation@1 artifact and Marathon's marathon-drive/
# result@1 receipt as DATA. It never parses shell text, relay prose, or the driver's stdout —
# that is the GH-279 failure family this recalibration exists to end. These loaders are the one
# validation boundary: unsupported schema versions and malformed artifacts are refused loudly
# BEFORE any dispatch (no lease mutation, no token spend).

MARATHON_INVOCATION_SCHEMA = "swarm-preflight/marathon-invocation@1"
MARATHON_RESULT_SCHEMA = "marathon-drive/result@1"


class ContractError(Exception):
    """A machine contract failed validation — refuse before dispatch, never guess."""


def _load_contract_json(path, expected_schema, what):
    try:
        with open(path, "r", encoding="utf-8") as f:
            obj = json.load(f)
    except OSError as exc:
        raise ContractError(f"{what} unreadable at {path}: {exc}")
    except ValueError as exc:
        raise ContractError(f"{what} at {path} is not valid JSON: {exc}")
    if not isinstance(obj, dict):
        raise ContractError(f"{what} at {path} is not a JSON object")
    schema = obj.get("schema")
    if schema != expected_schema:
        raise ContractError(
            f"{what} at {path} carries schema {schema!r}; this Jog supports only "
            f"{expected_schema!r} — refusing rather than guessing at an unknown contract")
    return obj


def load_marathon_invocation(path):
    """Load and validate a swarm-preflight/marathon-invocation@1 artifact.

    Returns the dict on success; raises ContractError on anything a supervisor must not
    dispatch against. Packet presence is checked because argv embeds the packet path.
    """
    obj = _load_contract_json(path, MARATHON_INVOCATION_SCHEMA, "marathon invocation")

    argv = obj.get("argv")
    if not isinstance(argv, list) or not argv or any(not isinstance(a, str) or not a for a in argv):
        raise ContractError("invocation argv must be a non-empty array of non-empty strings")
    drive = argv[0]
    if not os.path.isabs(drive):
        raise ContractError(f"invocation argv[0] must be absolute (got {drive!r})")
    if not os.path.isfile(drive) or not os.access(drive, os.X_OK):
        raise ContractError(f"invocation drive command is not an executable file: {drive}")

    env = obj.get("env")
    if not isinstance(env, dict) or any(not isinstance(k, str) or not isinstance(v, str)
                                        for k, v in env.items()):
        raise ContractError("invocation env must be an object of string -> string")

    for key, check in (
        ("harness_root", os.path.isdir),
        ("target_root", os.path.isdir),
        ("packet_path", os.path.isfile),
    ):
        val = obj.get(key)
        if not isinstance(val, str) or not val:
            raise ContractError(f"invocation field {key!r} must be a non-empty string")
        if not check(val):
            raise ContractError(f"invocation field {key!r} does not resolve: {val}")

    for key in ("issue", "phase", "lane", "gate", "builder", "reviewer", "base_ref",
                "result_path", "packet_dir"):
        if key not in obj:
            raise ContractError(f"invocation is missing required field {key!r}")
    if not isinstance(obj.get("artifacts"), list):
        raise ContractError("invocation artifacts must be an array")
    return obj


def load_marathon_result(path):
    """Load and validate a marathon-drive/result@1 receipt.

    Field VALUES may be null (Marathon writes explicit nulls for unreached values); the KEYS
    must all be present with the right shape, so a truncated or hand-edited receipt is refused
    rather than half-trusted.
    """
    obj = _load_contract_json(path, MARATHON_RESULT_SCHEMA, "marathon result")

    return _validate_marathon_result(obj)


def _validate_marathon_result(obj):
    if not isinstance(obj, dict) or obj.get("schema") != MARATHON_RESULT_SCHEMA:
        raise ContractError("invalid Marathon result schema")
    for key in ("execution_id", "outcome", "reason", "exit_code", "issue", "phase", "lane",
                "token", "attempt", "target_repo", "base_branch", "head_branch", "head_sha",
                "gate", "acceptance", "pr", "timestamps"):
        if key not in obj:
            raise ContractError(f"result receipt is missing required field {key!r}")

    if not isinstance(obj["execution_id"], str) or not obj["execution_id"]:
        raise ContractError("result execution_id must be a non-empty string")
    if not isinstance(obj["exit_code"], int) or isinstance(obj["exit_code"], bool):
        raise ContractError("result exit_code must be an integer")
    if not isinstance(obj["outcome"], str) or not obj["outcome"]:
        raise ContractError("result outcome must be a non-empty string")
    for key in ("target_repo", "gate", "attempt", "pr", "timestamps"):
        if not isinstance(obj[key], dict):
            raise ContractError(f"result field {key!r} must be an object")
    return obj


# ── GH-280 Phase 2: the opt-in Marathon executor ───────────────────────────────────────────────
# `releases jog run --executor marathon --reviewer <agent>` delegates each leased item's
# execution to Marathon's reviewed one-phase driver through the Phase 1 contracts. Jog still
# owns the queue, lease, and driver lock (the outer serial boundary); it never seeds Tick,
# renders a relay, picks a branch, interprets agent output, runs a gate, or discovers a PR —
# those belong to Marathon, and the receipt is the only outcome Jog reads.
#
# Execution state lives under <root>/.tick/jog/<queue-global-id>/ (gitignored by every harness
# layout, so it can never trip the packet's own --require-clean): state.json is an append-only
# execution ledger for cold-start recovery, and <exec-id>/ holds that execution's packet and
# Marathon result receipt.
#
# GH-280 Phase 5: `marathon` is the DEFAULT executor. The legacy `relay` machinery stays
# functional behind `--executor relay` (and `--simulate`) for a documented compatibility
# window — it is THE rollback path — and its removal lands as its own commit one release
# cycle after this flip. Every legacy invocation prints a one-line stderr deprecation notice.

JOG_EXECUTION_STATE_SCHEMA = "jog/execution-state@1"

# GH-280 Phase 5: one line, stderr, on every legacy-machinery invocation (explicit
# `--executor relay`, or `--simulate` which stays on the relay machinery). Names the window
# and the separate-removal fact — removal is NOT part of the flip commit.
JOG_RELAY_DEPRECATION_NOTICE = (
    "jog: relay executor is legacy (compatibility window; removal lands as its own commit "
    "one release cycle after the Phase 5 flip — see "
    "PROJECT/3-COMPLETED/GH-280-JOG-MARATHON-RECALIBRATION.md)"
)


JOG_AUTO_MERGE_CHECKPOINT = (
    "--auto-merge requires the separate durable-transition publisher; "
    "use the primary publication checkpoint and merge-cleanup for delivery 1"
)


def validate_marathon_executor(args):
    """Fail-closed executor validation. Returns an error string or None; called before any
    lease mutation, lock acquisition, or dispatch (GH-280 reviewer policy: explicit only)."""
    if getattr(args, "auto_merge", False):
        return JOG_AUTO_MERGE_CHECKPOINT
    reviewer = getattr(args, "reviewer", None)
    if not reviewer:
        return ("--reviewer <agent> is required with --executor marathon (the default "
                "executor since the Phase 5 flip) — Jog does not select a reviewer by "
                "default (GH-280: no silent cost-bearing or same-agent route)")
    if reviewer == args.builder:
        return f"--reviewer must differ from --builder (both are '{reviewer}')"
    import contextlib
    import io
    import marathon_drive

    # Reuse execution's route/probe owners before any lease mutation. Keep the
    # imported driver's result state untouched by this admission-only call.
    diagnostic = io.StringIO()
    saved_result = marathon_drive._RESULT.copy()
    try:
        with contextlib.redirect_stderr(diagnostic):
            for role, actor in (("builder", args.builder), ("reviewer", reviewer)):
                marathon_drive.route_agent(actor, {})
                marathon_drive._probe_agent_bin(actor, role)
    except ValueError as exc:
        return str(exc)
    except SystemExit:
        return diagnostic.getvalue().strip() or "marathon agent admission failed"
    finally:
        marathon_drive._RESULT.clear()
        marathon_drive._RESULT.update(saved_result)
    return None


def _jog_state_paths(root, gid):
    base = os.path.join(root, ".tick", "jog", gid)
    return base, os.path.join(base, "state.json")


def _ledger_abs_path(root, gid, path):
    """Resolve a ledger-recorded path. GH-292 F2: new records store paths RELATIVE to the
    ledger base (<root>/.tick/jog/<gid>/) so the ledger survives a queue-row re-add (a fresh
    global_id) without re-key surgery. Absolute paths from older records still resolve."""
    if not path:
        return path
    if os.path.isabs(path):
        return path
    base, _ = _jog_state_paths(root, gid)
    return os.path.join(base, path)


def _ledger_rel_path(root, gid, path):
    """Store-side twin of _ledger_abs_path: absolute→relative when the path sits inside this
    ledger; anything else is stored verbatim."""
    if not path or not os.path.isabs(path):
        return path
    base, _ = _jog_state_paths(root, gid)
    try:
        rel = os.path.relpath(path, base)
    except ValueError:
        return path
    if rel == os.pardir or rel.startswith(os.pardir + os.sep):
        return path
    return rel


def jog_commit_execution_contract(target, gh_num):
    """Protect only this clone's promoted contract from turn containment; never stage ledger."""
    resolved = find_issue_doc(target, gh_num)
    paths = [os.path.relpath(resolved, target)] if resolved else []
    # Include the removed inbox side of a promotion using the resolved identity's basename.
    allowed = {f"PROJECT/{bucket}/{os.path.basename(resolved)}"
               for bucket in ("1-INBOX", "2-WORKING") } if resolved else set()
    staged = set(_git(target, "diff", "--cached", "--name-only", "-z").decode().split("\0")) - {""}
    if staged - allowed:
        raise ContractError("unrelated staged changes before execution contract commit")
    if paths:
        _git(target, "add", "--", *paths)
    if _git(target, "diff", "--cached", "--name-only").strip():
        _git(target, "commit", "-m", f"jog: prepare GH-{gh_num} execution contract")


def jog_resolve_ledger_gid(root, gh_num):
    """GH-292 F2: the gid whose ledger holds this issue's executions.

    Prefers the queue row's own global_id when its ledger exists; otherwise scans
    .tick/jog/*/state.json for a matching gh_number (newest first) so history written under a
    previous row identity is still found after DB loss + re-add. Returns None when the issue
    has no ledger at all."""
    gid = jog_current_gid(root, gh_num)
    if gid:
        _base, path = _jog_state_paths(root, gid)
        if os.path.isfile(path):
            return gid
    jog_dir = os.path.join(root, ".tick", "jog")
    if not os.path.isdir(jog_dir):
        return None
    candidates = []
    for name in os.listdir(jog_dir):
        _base, path = _jog_state_paths(root, name)
        if not os.path.isfile(path):
            continue
        try:
            with open(path, "r", encoding="utf-8") as f:
                state = json.load(f)
        except (OSError, ValueError):
            continue
        if state.get("gh_number") == gh_num:
            candidates.append((os.path.getmtime(path), name))
    if not candidates:
        return None
    return max(candidates)[1]


def jog_load_state(root, gid):
    """Load the append-only execution ledger for a queue row; a fresh one if absent."""
    _base, path = _jog_state_paths(root, gid)
    if os.path.isfile(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                state = json.load(f)
            if isinstance(state, dict) and state.get("schema") == JOG_EXECUTION_STATE_SCHEMA \
                    and isinstance(state.get("executions"), list):
                executions = state["executions"]
                if all(isinstance(entry, dict) and isinstance(entry.get("execution_id"), str)
                       and entry["execution_id"] for entry in executions):
                    identities = [entry["execution_id"] for entry in executions]
                    if len(identities) == len(set(identities)):
                        return state
        except (OSError, ValueError) as exc:
            raise ContractError(f"execution state unreadable at {path}: {exc}") from exc
        raise ContractError(f"invalid execution state at {path}; preserve it before recovery")
    return {"schema": JOG_EXECUTION_STATE_SCHEMA, "gid": gid, "executions": []}


def jog_save_state(root, gid, state):
    _require_jog_primary(root)
    _base, path = _jog_state_paths(root, gid)
    os.makedirs(_base, exist_ok=True)
    tmp = path + f".tmp.{os.getpid()}"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def jog_current_gid(root, gh_num):
    """The queue row's global_id (its durable identity across retries)."""
    conn = sqlite3.connect(os.path.join(root, "releases.db"))
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute("SELECT global_id FROM jog_queue WHERE gh_number = ? "
                           "ORDER BY id DESC LIMIT 1", (gh_num,)).fetchone()
        return row["global_id"] if row else None
    finally:
        conn.close()


def jog_verify_pr_before_merge(root, receipt, pr_number):
    """GH-300 (PR #281 review B1): verify GitHub truth against the receipt BEFORE merging.

    An approved receipt's PR identity is Marathon-owned and trusted as a record, but the
    merge must not act on it blind: a stale PR number that happens to resolve in this repo
    (or a PR whose head moved after the reviewed build) would otherwise be merged as-is.
    Mirrors the verification family `jog land` performs post-merge, adapted to pre-merge:
    the PR must still be OPEN with the receipt's base/head/head-SHA, the receipt must name
    this repo, and the gate must be green for that head. Returns (failures, pr); an empty
    failures list means the merge may proceed.
    """
    pr, err = _gh_pr_view(root, pr_number)
    if pr is None:
        return [f"pr view failed: {err}"], None
    checks = [
        ("state OPEN", pr.get("state") == "OPEN"),
        (f"base {receipt.get('base_branch')}", pr.get("baseRefName") == receipt.get("base_branch")),
        (f"head {receipt.get('head_branch')}", pr.get("headRefName") == receipt.get("head_branch")),
        (f"head SHA {str(receipt.get('head_sha') or '')[:8]}",
         pr.get("headRefOid") == receipt.get("head_sha")),
        ("receipt repo is this repo",
         not receipt.get("target_repo", {}).get("path")
         or os.path.realpath(receipt["target_repo"]["path"]) == os.path.realpath(root)),
    ]
    gate = receipt.get("gate") or {}
    checks.append(("gate green on the merge head",
                   gate.get("result") == "green"
                   and (not gate.get("receipt_path") or os.path.isfile(gate["receipt_path"]))))
    return [name for name, ok in checks if not ok], pr


def jog_project_marathon_outcome(root, gh_num, receipt, auto_merge=False,
                                 execution_id=None, result_path=None):
    """Project a validated Marathon result receipt into the queue via perform_write.

    Marathon owns the outcome; this only records it. Returns the queue action taken
    ("completed", "parked", "failed") plus a human reason. Never guesses a branch or PR:
    landing identity comes from the receipt, and a green phase without a PR is parked with
    the receipt's branch fields — it is never a global failure.

    GH-291 Scope 4: refused/escalated/parked reasons carry a trace segment naming the
    execution_id and result_path when the caller provides them, so a failed row points at
    its receipt without a ledger inspection.
    """
    outcome = receipt.get("outcome")
    reason = receipt.get("reason")
    if outcome == "approved":
        pr = receipt.get("pr") or {}
        pr_number = pr.get("number")
        if pr_number:
            note = f"awaiting-landing (PR #{pr_number}: {pr.get('url') or 'url unavailable'})"
            if auto_merge:
                failures, _ = jog_verify_pr_before_merge(root, receipt, pr_number)
                if failures:
                    return "parked", (f"{note} — auto-merge refused (verification failed: "
                                      f"{', '.join(failures)})")
                # GH-505/GH-509: an approved receipt without a validated candidate came from an
                # unattested run — park it; otherwise merge exactly that candidate.
                if not receipt.get("reviewed_candidate") or not receipt.get("attest_path"):
                    return "parked", f"{note} — auto-merge refused: receipt carries no reviewer attestation (GH-505)"
                record, why = relay_attest.load(
                    receipt.get("token"), expected_reviewer=receipt.get("reviewer"),
                    relay_file=None, target_repo=root, path=receipt.get("attest_path"))
                if record is None:
                    return "parked", f"{note} — auto-merge refused: {why}"
                merged, reason = _merge_reviewed_pr(root, pr_number, record,
                                                    expected_candidate=receipt.get("reviewed_candidate"))
                if merged:
                    return "completed", f"marathon approved; PR #{pr_number} merged at {receipt['reviewed_candidate'][:12]}"
                return "parked", f"{note} — auto-{reason}"
            return "parked", note
        head = receipt.get("head_branch")
        base = receipt.get("base_branch")
        pr_note = receipt.get("pr_note")
        bits = [f"head={head or 'unknown'}", f"base={base or 'unknown'}"]
        if pr_note:
            bits.append(pr_note)
        return "parked", "awaiting-landing (no PR yet — open one from the receipt's branches: " + \
            "; ".join(bits) + ")"
    label = f"marathon {outcome}: {reason} (exit {receipt.get('exit_code')})"
    if execution_id or result_path:
        label += f" [{execution_id or 'no-execution-id'}; result: {result_path or 'no-result-path'}]"
    return ("failed", label) if outcome != "parked" else ("parked", label)


def jog_reconcile_cold_start(root, gh_nums):
    """GH-280 cold start for the marathon executor: for each orphan-reconciled row that has a
    dispatched Marathon execution on record, inspect the durable result BEFORE the queue can
    lease and refire. A valid terminal result is re-projected idempotently (no turn spent);
    a dispatched execution with no valid result parks the row — never a silent refire."""
    for gh_num in gh_nums:
        gid = jog_resolve_ledger_gid(root, gh_num)
        if not gid:
            continue
        state = jog_load_state(root, gid)
        executions = state.get("executions") or []
        if not executions:
            continue
        latest = executions[-1]
        if latest.get("status") != "dispatched":
            continue
        receipt = None
        load_error = None
        result_path = _ledger_abs_path(root, gid, latest.get("result_path"))
        if result_path and os.path.isfile(result_path):
            try:
                receipt = load_marathon_result(result_path)
            except ContractError as exc:
                # GH-291 Scope 2: a future-schema (or otherwise invalid) receipt must be
                # distinguishable from a missing one — version skew parks with its cause named.
                receipt = None
                load_error = str(exc)
        if receipt is not None:
            action, reason = jog_project_marathon_outcome(
                root, gh_num, receipt,
                execution_id=latest.get("execution_id"), result_path=latest.get("result_path"))
            latest["status"] = f"projected-{action}"
            latest["projected_reason"] = reason
            jog_save_state(root, gid, state)
            jog_set_status(root, gh_num, action, failure_reason=reason)
            print(f"jog: cold start GH-{gh_num}: re-projected terminal Marathon result "
                  f"({action}) — no new execution fired")
        else:
            latest["status"] = "cold-start-paused"
            jog_save_state(root, gid, state)
            jog_set_status(root, gh_num, "parked",
                           failure_reason="cold-start: dispatched Marathon execution has no valid "
                                          "result receipt"
                                          + (f" (load error: {load_error})" if load_error else "")
                                          + " — inspect manually before any refire")
            print(f"jog: cold start GH-{gh_num}: dispatched execution {latest.get('execution_id')} "
                  f"has no valid result{f' ({load_error})' if load_error else ''} — parked; "
                  f"never silently refire")


def _marathon_argv_from_invocation(invocation, builder, reviewer):
    """The packet's argv with Jog's supervisor policy applied.

    Policy overrides, in one place so every dispatch path (run / retry-gate / retry-build)
    stays identical: the operator's reviewer/builder replace the packet's suggestions, the
    packet's --require-clean is dropped (a supervisor's own queue writes make the tree
    legitimately non-pristine between lease and dispatch), and the packet's suggested
    per-issue phase id is adopted so Marathon's lane namespace (and its attempt cap) stays
    per-issue instead of collapsing onto marathon's bare 'p1' default.
    """
    argv = list(invocation["argv"])
    for flag, value in (("--reviewer", reviewer), ("--builder", builder)):
        if flag in argv:
            argv[argv.index(flag) + 1] = value
        else:
            argv += [flag, value]
    # GH-1100: cwd does not override Marathon's ambient harness resolver.
    if "--target-root" not in argv:
        argv += ["--target-root", invocation["target_root"]]
    if "--require-clean" in argv:
        argv.remove("--require-clean")
    if "--phase-id" not in argv and invocation.get("phase"):
        argv += ["--phase-id", invocation["phase"]]
    # A one-phase lane is not proof of whole-issue delivery (GH-1344).
    while "--lane-closes-issue" in argv:
        argv.remove("--lane-closes-issue")
    return argv


def _marathon_env_from_invocation(invocation):
    """Keep Jog's tooling and coordination roots with its selected invocation."""
    env = dict(os.environ)
    env.update(invocation["env"])
    # GH-1100: target-root alone leaves phase files under the ambient harness root.
    # Preflight's executable is <harness>/relay-automation/marathon-drive.sh, also in .xyz/.
    env["XYZ_HARNESS"] = os.path.dirname(os.path.dirname(invocation["argv"][0]))
    env["MARATHON_ROOT"] = invocation["harness_root"]
    return env


def _execution_root(root, target):
    _require_jog_primary(root)
    return _validate_execution_target(root, target)


def _validate_execution_target(root, target):
    """The read-only target checks of _execution_root, minus the primary pin (GH-1426: dry-run
    validates the same target without the pin that read-only dry-run is documented not to need)."""
    if not target:
        raise ContractError("--target-root <disposable-full-clone> is required for Jog dispatch")
    target = os.path.realpath(os.path.expanduser(target))
    if target == os.path.realpath(root) or not os.path.isdir(os.path.join(target, ".git")):
        raise ContractError("execution target must be a separate full clone, not the primary or a worktree")
    if primary_config_key(root) != primary_config_key(target):
        raise ContractError("execution target origin differs from the primary")
    dirty_ledger = _git(target, "diff", "--name-only", "HEAD", "--", "releases.db", "releases.sql")
    lane_ledger = _git(target, "diff", "--name-only", "origin/development...HEAD", "--",
                       "releases.db", "releases.sql")
    if dirty_ledger.strip() or lane_ledger.strip():
        raise ContractError("execution clone already has ledger changes; preserve and reconcile before dispatch")
    return target


def _resolve_preflight_py(target):
    """swarm_preflight.py for an execution clone: its own copy, then its vendored .xyz/, then the
    harness home (GH-1093/GH-1098 A1, GH-279 #2). Returns the last candidate even when missing."""
    preflight_py = os.path.join(target, "utils", "py", "swarm_preflight.py")
    if not os.path.isfile(preflight_py):
        preflight_py = os.path.join(target, ".xyz", "utils", "py", "swarm_preflight.py")
    if not os.path.isfile(preflight_py):
        preflight_py = os.path.join(harness_home(), "utils", "py", "swarm_preflight.py")
    return preflight_py


def _preflight_summary(proc):
    """One non-empty line naming a completed swarm_preflight run's verdict and readiness cause
    (GH-1426): `<VERDICT> (exit N)[ — next: <reason>]`, else its first BLOCKED / CONTRACT ERROR /
    die line, else its last output line, else `exit N`. A return code that contradicts the
    printed verdict (a post-verdict failure) is appended so a `ready` is never reported unqualified."""
    out_lines = (proc.stdout or "").splitlines()
    lines = [ln.strip() for ln in out_lines + (proc.stderr or "").splitlines() if ln.strip()]
    verdict = next((ln.partition(":")[2].strip() for ln in lines
                    if ln.startswith("verdict ") and ":" in ln), None)
    if verdict:
        nxt = next((ln.split("— next:", 1)[1].strip() for ln in lines
                    if ln.startswith("readiness ") and "— next:" in ln), None)
        summary = verdict + (f" — next: {nxt}" if nxt else "")
        m = re.search(r"\(exit (\d+)\)", verdict)
        if m and int(m.group(1)) != proc.returncode:
            summary += f"; preflight exited {proc.returncode}: {lines[-1]}"
    else:
        summary = next((ln for ln in lines
                        if ln.startswith(("BLOCKED", "CONTRACT ERROR", "swarm-preflight:"))), None)
        summary = summary or (lines[-1] if lines else f"exit {proc.returncode}")
        # The CONTRACT ERROR headline says "see message above"; the cause is preflight's stderr line.
        err = next((ln.strip() for ln in (proc.stderr or "").splitlines() if ln.strip()), "")
        if summary.startswith("CONTRACT ERROR") and err:
            summary = f"CONTRACT ERROR: {err}"
    return summary[:300]


def _ledger_bytes(root):
    return {p: hashlib.sha256(Path(root, p).read_bytes()).hexdigest()
            for p in ("releases.db", "releases.sql") if os.path.isfile(os.path.join(root, p))}


def run_marathon_phase(root, gh_num, gid, builder, reviewer, auto_merge=False, mode="run",
                       target_root=None, deadline=None):
    """Execute one leased queue item through Preflight → Marathon's one-phase driver.

    Returns (queue_status, failure_reason): one of ("completed", reason) / ("parked", reason) /
    ("failed", reason) for jog_set_status. All durable state lands in the execution ledger
    under .tick/jog/<gid>/ so a restart can reconcile without a second dispatch.
    """
    # GH-1093/GH-1098 A1: prefer the preflight that ships IN this repo so a disposable clone is
    # judged against its own tree, not whatever a shell-global XYZ_HARNESS points at. Only a
    # root without its own copy (vendored .xyz/ layouts) falls through to the harness home.
    target = _execution_root(root, target_root)
    ledger_before = _ledger_bytes(target)
    preflight_py = _resolve_preflight_py(target)
    if not os.path.isfile(preflight_py):
        return "parked", f"marathon executor: swarm_preflight not found at {preflight_py} " \
                        f"(vendored installs resolve .xyz via the harness home — GH-279 #2)"
    if os.path.realpath(os.path.dirname(os.path.dirname(os.path.dirname(preflight_py)))) != os.path.realpath(target):
        print(f"jog: preflight script resolved outside this root ({preflight_py}); "
              f"SWARM_PREFLIGHT_ROOT pins evaluation to {target}")

    state = jog_load_state(root, gid)
    exec_id = f"gh{gh_num}-exec{len(state['executions']) + 1}"
    exec_dir = os.path.join(_jog_state_paths(root, gid)[0], exec_id)
    packet_dir = os.path.join(exec_dir, "preflight")
    record = {
        "execution_id": exec_id,
        "mode": mode,
        "started_at": _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "status": "dispatched",
        # GH-292 F2: ledger-internal paths are stored RELATIVE to the ledger base so the
        # history survives a queue-row re-add (fresh gid) without re-key surgery.
        "packet_dir": _ledger_rel_path(root, gid, packet_dir),
        "result_path": None,
    }
    state["executions"].append(record)
    state["gh_number"] = gh_num
    jog_save_state(root, gid, state)
    # GH-1426: no Marathon execution has happened yet; say that preflight is starting.
    print(f"jog: running preflight for GH-{gh_num} (execution {exec_id}, packet: {packet_dir})")

    pf = _jog_process(
        [sys.executable, preflight_py, "--gh-issue", str(gh_num), "--out", packet_dir],
        cwd=target, capture_output=True, text=True, deadline=deadline,
        env={**os.environ, "SWARM_PREFLIGHT_ROOT": target})
    if pf.returncode == 4:
        record["status"] = "completed-preflight-stale"
        jog_save_state(root, gid, state)
        return "completed", "preflight: already-landed"
    if pf.returncode != 0:
        record["status"] = "preflight-refused"
        jog_save_state(root, gid, state)
        # GH-1426: the last output line is "No packet written — …"; surface the verdict and the
        # readiness `next:` cause on the console and in the parked row instead.
        summary = _preflight_summary(pf)
        print(f"jog: GH-{gh_num} preflight refused: {summary}")
        return "parked", f"preflight-refused (exit {pf.returncode}): {summary}"

    invocation_path = os.path.join(packet_dir, "marathon-invocation.json")
    try:
        invocation = load_marathon_invocation(invocation_path)
        if (os.path.realpath(invocation["target_root"]) != target or
                os.path.realpath(invocation["harness_root"]) not in
                (target, os.path.realpath(os.path.join(target, ".xyz")))):
            raise ContractError("preflight invocation did not pin both roots to the execution clone")
    except ContractError as exc:
        record["status"] = "invalid-invocation"
        jog_save_state(root, gid, state)
        return "parked", f"invalid marathon invocation artifact: {exc}"

    argv = _marathon_argv_from_invocation(invocation, builder, reviewer)
    if mode == "retry-build":
        # A rebuild must not be satisfied by the attempt it retries (GH-491): dispatch on a
        # FRESH suffixed token in the same family. The spent token's history stays untouched —
        # Tick events are append-only and prior execution records are never deleted.
        _, prior_receipt = _jog_latest_receipt(root, gid)
        prior_token = (prior_receipt or {}).get("token")
        if not prior_token:
            # A crash can leave the original token done without writing the receipt.
            phase = argv[argv.index("--phase-id") + 1] if "--phase-id" in argv else "p1"
            prior_token = f"MARATHON-{phase.upper()}-TURN"
        argv += ["--relay-task", f"{prior_token}-{len(state['executions'])}"]
    argv += ["--execution-id", exec_id]
    _jog_set_aside_stale_result(invocation["result_path"])
    record["result_path"] = _ledger_rel_path(root, gid, invocation["result_path"])
    # GH-1633: the instant before the drive starts; a receipt older than this was not written by it.
    record["dispatched_epoch"] = time.time()
    # PR #281 review B4: persist the result path BEFORE dispatch — a crash mid-drive otherwise
    # orphans a receipt that was actually written (the ledger's newest record still says null).
    jog_save_state(root, gid, state)

    env = _marathon_env_from_invocation(invocation)
    # The primary's outer lock does not own this separate execution clone's lock.
    env.pop("RELAY_DRIVER_LOCKED", None)
    # GH-1098 A3: the agy shim's GH-492 idle bound (300 s of no CPU / no file writes) kills a
    # healthy builder that is waiting on its backend for a large brief (observed 2026-10-16,
    # GH-942). For jog-dispatched lanes the idle bound equals the wall cap; an operator export
    # still wins, and non-jog relays keep the shim default.
    env.setdefault("RELAY_TURN_IDLE_S", env.get("RELAY_TURN_TIMEOUT_S", "900"))

    # Execution is in another clone; containment cannot touch primary supervisor state.
    # Immediate transition publication is the separately reviewed second delivery.

    print(f"jog: dispatching marathon-drive ({invocation['drive_command']})")
    proc = _jog_process(argv, cwd=invocation["target_root"], env=env, deadline=deadline)
    record["drive_exit"] = proc.returncode

    try:
        receipt = load_marathon_result(invocation["result_path"])
        _jog_result_identity(receipt, gh_num, exec_id)
    except ContractError as exc:
        record["status"] = "no-valid-result"
        jog_save_state(root, gid, state)
        return "failed", (f"marathon-drive exited {proc.returncode} without a valid result "
                          f"receipt: {exc}")
    if _ledger_bytes(target) != ledger_before:
        record["status"] = "clone-ledger-changed"
        jog_save_state(root, gid, state)
        return "failed", "execution changed clone releases artifacts; preserve clone for inspection"
    if receipt.get("outcome") == "approved":
        try:
            record["committed_receipt"] = publish_jog_receipt(
                target, receipt, invocation["result_path"], base_ref="development",
                accounting_root=root)
            record["published_head"] = _git(target, "rev-parse", "HEAD").decode().strip()
        except (ContractError, OSError, subprocess.CalledProcessError) as exc:
            record["status"] = "receipt-publication-failed"
            jog_save_state(root, gid, state)
            return "parked", f"approved receipt not published: {exc}"
    record["status"] = "terminal"
    record["outcome"] = receipt["outcome"]
    record["reason"] = receipt["reason"]
    jog_save_state(root, gid, state)

    action, reason = jog_project_marathon_outcome(
        root, gh_num, receipt, auto_merge=auto_merge,
        execution_id=exec_id, result_path=invocation["result_path"])
    record["status"] = f"projected-{action}"
    record["projected_reason"] = reason
    jog_save_state(root, gid, state)
    return action, reason


# ── GH-280 Phase 3: explicit resume / gate-only retry / rebuild / landing semantics ────────────

def _jog_latest_receipt(root, gid, outcomes=None):
    """Newest loadable receipt (optionally filtered by outcome): (record, receipt) or (None, None).

    Scans executions newest-first; within an execution, its gate-retry receipts are newer than
    the original dispatch receipt (a green gate retry is the outcome that lands). History is
    read-only here — recovery never rewrites old receipts. Paths resolve relative-to-ledger
    (GH-292 F2) with absolute legacy paths still honored."""
    state = jog_load_state(root, gid)
    for record in reversed(state.get("executions") or []):
        candidates = [g.get("result_path") for g in reversed(record.get("gate_retries") or [])]
        candidates.append(record.get("result_path"))
        for rel_path in candidates:
            path = _ledger_abs_path(root, gid, rel_path)
            if not path or not os.path.isfile(path):
                continue
            try:
                receipt = load_marathon_result(path)
            except ContractError:
                continue
            if outcomes and receipt.get("outcome") not in outcomes:
                continue
            return record, receipt
    return None, None


def _jog_exec_dir(root, gid, record):
    packet_dir = _ledger_abs_path(root, gid, record.get("packet_dir"))
    return os.path.dirname(packet_dir or "") or \
        os.path.join(_jog_state_paths(root, gid)[0], record.get("execution_id", "exec"))


_RESUME_SHA_RE = re.compile(r"\A[0-9a-fA-F]{40}\Z")
_RESUME_EVENT_ID_RE = re.compile(r"\Acheck_run:[1-9][0-9]*\Z")
_RESUME_ELIGIBLE_STATUSES = ("pending", "running", "parked")


def _parse_resume_event_args(args):
    """GH-1751 (OL-15): validate optional event-admission flags before acquiring lock."""
    if args is None:
        return None
    raw_head = getattr(args, "head_sha", None)
    raw_live = getattr(args, "live_head_sha", None)
    raw_event = getattr(args, "event_id", None)
    if raw_head is None and raw_live is None and raw_event is None:
        return None
    if raw_head is None or raw_live is None or raw_event is None:
        raise ContractError(
            "event admission requires all three flags: --head-sha, --live-head-sha, --event-id"
        )
    head_sha = raw_head.strip() if isinstance(raw_head, str) else ""
    live_head_sha = raw_live.strip() if isinstance(raw_live, str) else ""
    event_id = raw_event if isinstance(raw_event, str) else ""
    if not _RESUME_SHA_RE.fullmatch(head_sha):
        raise ContractError(f"invalid --head-sha {raw_head!r}: expected 40-hex commit SHA")
    if not _RESUME_SHA_RE.fullmatch(live_head_sha):
        raise ContractError(f"invalid --live-head-sha {raw_live!r}: expected 40-hex commit SHA")
    if not _RESUME_EVENT_ID_RE.fullmatch(event_id):
        raise ContractError(f"invalid --event-id {raw_event!r}: expected check_run:<positive-int>")
    return (head_sha.lower(), live_head_sha.lower(), event_id)


def _jog_load_resume_events(root, gid):
    """GH-1751 (OL-15): load and validate <root>/.tick/jog/<gid>/resume-events.json."""
    base, _ = _jog_state_paths(root, gid)
    path = os.path.join(base, "resume-events.json")
    if not os.path.exists(path):
        return {"resume_events": []}
    try:
        with open(path, "r", encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError) as exc:
        raise ContractError(f"resume events unreadable at {path}: {exc}") from exc
    if not isinstance(doc, dict) or not isinstance(doc.get("resume_events"), list):
        raise ContractError(f"invalid resume events at {path}; expected object with resume_events list")
    for entry in doc["resume_events"]:
        if (not isinstance(entry, dict)
                or not isinstance(entry.get("event_id"), str)
                or not _RESUME_EVENT_ID_RE.fullmatch(entry["event_id"])
                or not isinstance(entry.get("head_sha"), str)
                or not _RESUME_SHA_RE.fullmatch(entry["head_sha"])
                or entry["head_sha"] != entry["head_sha"].lower()
                or entry.get("decision") not in ("accepted", "refused")
                or not isinstance(entry.get("reason"), str)
                or not entry["reason"].strip()):
            raise ContractError(f"invalid resume_events entry at {path}; preserve it before recovery")
    return doc


def _jog_save_resume_events(root, gid, doc):
    """GH-1751 (OL-15): atomic write of <root>/.tick/jog/<gid>/resume-events.json under lock."""
    _require_jog_primary(root)
    base, _ = _jog_state_paths(root, gid)
    path = os.path.join(base, "resume-events.json")
    tmp = path + f".tmp.{os.getpid()}"
    try:
        os.makedirs(base, exist_ok=True)
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(doc, f, indent=2)
            f.write("\n")
        os.replace(tmp, path)
    except OSError as exc:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise ContractError(f"failed to persist resume events at {path}: {exc}") from exc


def jog_resume(root, gh_num, args=None):
    """`jog resume <GH>` — reconcile existing durable state; spends no build turn.

    Reconciliation only: a valid terminal receipt is re-projected idempotently (no dispatch,
    no token); an approved receipt not yet published is published, which books one gate
    attempt (GH-1653); a dispatched execution without a receipt parks the row (the operator
    chooses retry-build); anything else is reported. Resume never fires Marathon on its own —
    a new fire is always the explicit retry-build decision. Holds the supervisor lock like the
    retry verbs (GH-1653); supervised recovery, which already holds it, calls the locked body."""
    _require_jog_primary(root)
    event = _parse_resume_event_args(args)
    supervisor_lock = JogSupervisorLock(root, conservative=True)
    supervisor_lock.acquire()
    try:
        return _jog_resume_locked(root, gh_num, args, _event=event)
    finally:
        supervisor_lock.release()


def _jog_resume_locked(root, gh_num, args=None, _event=None):
    _require_jog_primary(root)
    if _event is not None:
        head_sha, live_head_sha, event_id = _event
        try:
            conn = connect(os.path.join(root, "releases.db"), readonly=True)
            try:
                rows = conn.execute(
                    "SELECT global_id, status FROM jog_queue WHERE gh_number = ? LIMIT 2",
                    (gh_num,),
                ).fetchall()
            finally:
                conn.close()
        except (sqlite3.Error, OSError) as exc:
            raise ContractError(f"cannot read jog queue for GH-{gh_num}: {exc}") from exc
        if len(rows) != 1 or rows[0]["status"] not in _RESUME_ELIGIBLE_STATUSES:
            raise ContractError(
                f"GH-{gh_num} has no unique active jog queue row eligible for event admission"
            )
        gid = rows[0]["global_id"]
        events_doc = _jog_load_resume_events(root, gid)
        resume_events = events_doc["resume_events"]
        recorded_at = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        refusal_reason = None
        if head_sha != live_head_sha:
            refusal_reason = "stale_head"
        elif any(
            e.get("decision") == "accepted"
            and e.get("head_sha") == head_sha
            and e.get("event_id") == event_id
            for e in resume_events
        ):
            refusal_reason = "duplicate_event"
        if refusal_reason is not None:
            resume_events.append({
                "event_id": event_id,
                "head_sha": head_sha,
                "live_head_sha": live_head_sha,
                "decision": "refused",
                "reason": refusal_reason,
                "recorded_at": recorded_at,
            })
            _jog_save_resume_events(root, gid, events_doc)
            print(
                f"jog: resume GH-{gh_num} refused ({refusal_reason}): "
                f"event {event_id} head {head_sha[:12]} live {live_head_sha[:12]}"
            )
            return 3
        _, state_path = _jog_state_paths(root, gid)
        if os.path.lexists(state_path) and not os.path.isfile(state_path):
            raise ContractError(f"invalid execution state at {state_path}; preserve it before recovery")
        state = jog_load_state(root, gid)
        resume_events.append({
            "event_id": event_id,
            "head_sha": head_sha,
            "live_head_sha": live_head_sha,
            "decision": "accepted",
            "reason": "admitted",
            "recorded_at": recorded_at,
        })
        _jog_save_resume_events(root, gid, events_doc)
        print(f"jog: resume GH-{gh_num} admitted event {event_id} at {head_sha[:12]}")
    else:
        gid = jog_resolve_ledger_gid(root, gh_num)
        if not gid:
            print(f"jog: GH-{gh_num} is not in the jog queue")
            sys.exit(2)
        state = jog_load_state(root, gid)
    executions = state.get("executions") or []
    if not executions:
        print(f"jog: GH-{gh_num} has no marathon execution state — run `releases jog run "
              f"--reviewer <agent>` (marathon is the default executor) or `jog retry-build` "
              f"to dispatch")
        return 0

    latest = executions[-1]
    if latest.get("gate_retries"):
        try:
            publication = latest["gate_retries"][-1]
            receipt = load_marathon_result(_ledger_abs_path(root, gid, publication.get("result_path")) or "")
            _jog_result_identity(receipt, gh_num, publication.get("execution_id"))
            record = latest
        except (ContractError, AttributeError, TypeError) as exc:
            reason = f"resume held: latest gate retry has no valid matching result: {exc}"
            jog_set_status(root, gh_num, "parked", failure_reason=reason)
            print(f"jog: GH-{gh_num} {reason}")
            return 1
    else:
        record, receipt = _jog_latest_receipt(root, gid)
    if record is not None and record.get("execution_id") == latest.get("execution_id"):
        _jog_result_identity(receipt, gh_num, latest["gate_retries"][-1]["execution_id"]
                             if latest.get("gate_retries") else latest.get("execution_id"))
        publication = next((entry for entry in reversed(latest.get("gate_retries") or [])
                            if entry.get("execution_id") == receipt.get("execution_id")), latest)
        invocation_path = os.path.join(_ledger_abs_path(root, gid, latest.get("packet_dir")) or "", "marathon-invocation.json")
        if receipt.get("outcome") == "approved" and not publication.get("committed_receipt") and os.path.isfile(invocation_path):
            invocation = load_marathon_invocation(invocation_path)
            target = _execution_root(root, invocation["target_root"])
            publication["committed_receipt"] = publish_jog_receipt(
                target, receipt, _ledger_abs_path(root, gid, publication.get("result_path")),
                base_ref="development", accounting_root=root)
            publication["published_head"] = _git(target, "rev-parse", "HEAD").decode().strip()
        elif (receipt.get("outcome") == "approved" and publication.get("committed_receipt")
              and _jog_live_publication_row(jog_publication_record(root, gh_num),
                                            f"GH-{gh_num}-jog-publish")):
            # GH-1653: a saved publication whose attempt finish was interrupted. Only a pending
            # row reaches the execution clone or origin; a failure here never blocks projection.
            try:
                invocation = load_marathon_invocation(invocation_path)
                target = _execution_root(root, invocation["target_root"])
                head = _git(target, "rev-parse", "HEAD").decode().strip()
                jog_settle_publication_attempt(
                    target, root, gh_num, receipt.get("head_branch") or "",
                    head_is_bundle=bool(publication.get("published_head")) and head == publication["published_head"],
                    need_published=False)
            except (ContractError, OSError) as exc:
                print(f"jog: GH-{gh_num} receipt published; attempt accounting pending: {exc}", file=sys.stderr)
        action, reason = jog_project_marathon_outcome(
            root, gh_num, receipt,
            execution_id=latest.get("execution_id"), result_path=latest.get("result_path"))
        latest["status"] = f"projected-{action}"
        latest["projected_reason"] = reason
        jog_save_state(root, gid, state)
        jog_set_status(root, gh_num, action, failure_reason=reason)
        print(f"jog: resume GH-{gh_num}: terminal Marathon result re-projected ({action}) — {reason}")
        return 0
    if latest.get("status") == "dispatched":
        # GH-291 Scope 2: distinguish a future-schema/invalid receipt from a missing one —
        # version skew must park with its cause named, not read as "no result".
        load_error = None
        _p = _ledger_abs_path(root, gid, latest.get("result_path"))
        if _p and os.path.isfile(_p):
            try:
                load_marathon_result(_p)
            except ContractError as exc:
                load_error = str(exc)
        latest["status"] = "cold-start-paused"
        jog_save_state(root, gid, state)
        jog_set_status(root, gh_num, "parked",
                       failure_reason="resume: dispatched Marathon execution has no valid result "
                                      "receipt"
                                      + (f" (load error: {load_error})" if load_error else "")
                                      + " — inspect, then `jog retry-build` if a rebuild is wanted")
        print(f"jog: resume GH-{gh_num}: execution {latest.get('execution_id')} dispatched with no "
              f"valid result{f' ({load_error})' if load_error else ''} — parked; no token spent")
        return 1
    print(f"jog: resume GH-{gh_num}: latest execution {latest.get('execution_id')} is "
          f"'{latest.get('status')}' — nothing to reconcile; use jog retry-gate / retry-build / land")
    return 0


def jog_retry_gate(root, gh_num, args):
    """`jog retry-gate <GH>` — re-run ONLY the gate against the same head SHA.

    Marathon's native satisfied-lane path (GH-274) is the mechanism: with the phase's relay
    terminal and its tick token done, re-invoking marathon-drive skips render/reseed/dispatch
    and re-runs the pre-advance gate alone. Jog refuses if the head SHA moves during the
    retry — that state needs retry-build, not a gate check."""
    _require_jog_primary(root)
    error = validate_marathon_executor(args)
    if error:
        print(f"jog: {error}", file=sys.stderr)
        sys.exit(2)
    # GH-300 (B2): retry verbs dispatch marathon-drive exactly like the run executor, so
    # they hold the same supervisor lock — a retry fired beside a live drive is precisely
    # the concurrency the lock exists to prevent (GH-42 / GH-354). GH-1653: conservative,
    # like resume, so an initializing owner is refused rather than reclaimed.
    supervisor_lock = JogSupervisorLock(root, conservative=True)
    supervisor_lock.acquire()
    try:
        return _jog_retry_gate_locked(root, gh_num, args)
    finally:
        supervisor_lock.release()


def _is_relay_receipt_tail(target_root, prior_head, curr_head, invocation, receipt):
    """Determine whether curr_head is prior_head plus relay-receipt-only commits (GH-1332).

    Follows the same candidate + receipt-only tail rule Phase 0 set for landing (GH-505):
    1. prior_head must be an ancestor of curr_head.
    2. Any commits between prior_head and curr_head must change content ONLY within
       relay-system/, the lane's relay file (marathon-system/<lane>/RELAY.md),
       and marathon's phase records beside it (ESCALATION.md, PHASE-INTERRUPTED.md).
    3. If curr_head has no changes against prior_head (e.g. an empty commit),
       it does not touch a relay file and is refused.
    """
    if not prior_head or not curr_head:
        return False, "missing head SHA"
    if prior_head == curr_head:
        return True, None

    anc = subprocess.run(
        ["git", "-C", target_root, "merge-base", "--is-ancestor", prior_head, curr_head],
        capture_output=True, text=True)
    if anc.returncode != 0:
        return False, f"head moved (execution ran on {prior_head[:8]}, head is {curr_head[:8]}; not an ancestor)"

    diff_all = subprocess.run(
        ["git", "-C", target_root, "diff", "--name-only", "-z", prior_head, curr_head],
        capture_output=True, text=True)
    if diff_all.returncode != 0:
        return False, f"git diff failed: {diff_all.stderr.strip()}"
    changed_paths = [p for p in diff_all.stdout.split("\0") if p]
    if not changed_paths:
        return False, "no changes recorded between heads"

    lane = invocation.get("lane") or receipt.get("lane") or invocation.get("phase") or receipt.get("phase")
    phases_dir = "marathon-system"
    argv = invocation.get("argv") or []
    if "--phases-dir" in argv:
        try:
            idx = argv.index("--phases-dir")
            if idx + 1 < len(argv):
                pdir = argv[idx + 1]
                phases_dir = os.path.relpath(pdir, target_root) if os.path.isabs(pdir) else pdir
        except (ValueError, IndexError):
            pass

    allowed_files = set()
    if lane:
        relay_rel = os.path.normpath(os.path.join(phases_dir, lane, "RELAY.md"))
        allowed_files.add(relay_rel)
        d = os.path.dirname(relay_rel)
        for name in relay_attest.PHASE_RECORDS:
            allowed_files.add(os.path.normpath(os.path.join(d, name)))

    phase = invocation.get("phase") or receipt.get("phase")
    if phase and phase != lane:
        phase_rel = os.path.normpath(os.path.join(phases_dir, phase, "RELAY.md"))
        allowed_files.add(phase_rel)
        d = os.path.dirname(phase_rel)
        for name in relay_attest.PHASE_RECORDS:
            allowed_files.add(os.path.normpath(os.path.join(d, name)))

    if receipt.get("relay_file_rel"):
        r_rel = os.path.normpath(receipt["relay_file_rel"])
        allowed_files.add(r_rel)
        d = os.path.dirname(r_rel)
        for name in relay_attest.PHASE_RECORDS:
            allowed_files.add(os.path.normpath(os.path.join(d, name)))

    if "--relay-file" in argv:
        try:
            idx = argv.index("--relay-file")
            if idx + 1 < len(argv):
                rf = argv[idx + 1]
                rf_rel = os.path.relpath(rf, target_root) if os.path.isabs(rf) else rf
                allowed_files.add(os.path.normpath(rf_rel))
                d = os.path.dirname(rf_rel)
                for name in relay_attest.PHASE_RECORDS:
                    allowed_files.add(os.path.normpath(os.path.join(d, name)))
        except (ValueError, IndexError):
            pass

    for path in changed_paths:
        norm = os.path.normpath(path)
        if norm.startswith(f"{relay_attest.TRANSCRIPT_DIR}/") or norm == relay_attest.TRANSCRIPT_DIR:
            continue
        if norm in allowed_files:
            continue
        return False, f"head moved (tail commit changes non-relay path: {path})"

    return True, None


def _jog_retry_gate_locked(root, gh_num, args):
    gid = jog_resolve_ledger_gid(root, gh_num)
    if not gid:
        # Same refusal retry-build already had: a None gid here would otherwise surface
        # as a TypeError traceback from jog_load_state instead of a clean exit.
        print(f"jog: GH-{gh_num} has no jog queue row and no execution ledger", file=sys.stderr)
        sys.exit(2)
    record, receipt = _jog_latest_receipt(root, gid, outcomes=("approved",))
    if record is None:
        # A red gate escalates with outcome 'escalated'; the relay behind it is terminal and
        # its receipt still names the head — retry-gate applies there too.
        record, receipt = _jog_latest_receipt(root, gid, outcomes=("escalated",))
    if record is None:
        print(f"jog: GH-{gh_num} has no terminal Marathon execution to gate-retry", file=sys.stderr)
        sys.exit(2)

    published = ((record.get("gate_retries") or [{}])[-1].get("published_head")
                 or record.get("published_head"))
    prior_head = published or receipt.get("head_sha")
    invocation_path = os.path.join(
        _ledger_abs_path(root, gid, record.get("packet_dir")), "marathon-invocation.json")
    try:
        invocation = load_marathon_invocation(invocation_path)
    except ContractError as exc:
        print(f"jog: cannot gate-retry — {exc}", file=sys.stderr)
        sys.exit(2)

    _execution_root(root, invocation["target_root"])
    ledger_before = _ledger_bytes(invocation["target_root"])

    # The head-moved guard runs BEFORE dispatch: marathon's own runs commit transcripts (the
    # receipt head legitimately advances by those), so the meaningful invariant is that the
    # head is UNCHANGED between the execution and this retry — checked against the live repo
    # pre-dispatch, not against the post-run receipt (which would false-trip on the retry's
    # own transcript commit and burn a gate run to report it).
    # GH-1332: accept a candidate head when all commits after prior_head touch only the lane's
    # relay file or transcripts (the same candidate + receipt-only tail rule Phase 0 set).
    pre_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=invocation["target_root"],
                              capture_output=True, text=True)
    if pre_head.returncode == 0 and pre_head.stdout.strip() != prior_head:
        curr_head = pre_head.stdout.strip()
        is_tail, tail_why = _is_relay_receipt_tail(
            invocation["target_root"], prior_head, curr_head, invocation, receipt)
        if not is_tail:
            print(f"jog: refusing gate retry for GH-{gh_num} — head is {curr_head[:8]} "
                  f"but the execution ran on {str(prior_head or '')[:8]}; the head moved between "
                  f"runs (use jog retry-build)", file=sys.stderr)
            sys.exit(2)
        prior_head = curr_head

    if published == prior_head and receipt.get("outcome") == "approved":
        print("jog: approved gate receipt is already published; no gate retry needed")
        return 0

    state = jog_load_state(root, gid)
    entry = next((e for e in state.get("executions") or []
                  if e.get("execution_id") == record["execution_id"]), None)
    if entry is None:
        print(f"jog: ledger lost execution {record['execution_id']} — refusing to gate-retry",
              file=sys.stderr)
        sys.exit(2)
    gate_retries = entry.setdefault("gate_retries", [])
    attempt_no = len(gate_retries) + 1
    retry_dir = os.path.join(_jog_exec_dir(root, gid, record), f"gate-retry-{attempt_no}")
    os.makedirs(retry_dir, exist_ok=True)
    argv = _marathon_argv_from_invocation(invocation, args.builder, args.reviewer)
    argv += ["--execution-id", f"{record['execution_id']}-gateretry{attempt_no}",
             "--result-file", os.path.join(retry_dir, "marathon-result.json")]

    env = _marathon_env_from_invocation(invocation)
    env.pop("RELAY_DRIVER_LOCKED", None)
    print(f"jog: gate-only retry for GH-{gh_num} against head {prior_head} "
          f"(no builder turn; satisfied-lane path)")
    result_path = os.path.join(retry_dir, "marathon-result.json")
    retry = {"execution_id": f"{record['execution_id']}-gateretry{attempt_no}",
             "attempt": attempt_no, "status": "dispatched", "result_path": result_path}
    gate_retries.append(retry)
    jog_save_state(root, gid, state)
    proc = subprocess.run(argv, cwd=invocation["target_root"], env=env)
    try:
        new_receipt = load_marathon_result(result_path)
    except ContractError as exc:
        retry.update(status="no-valid-result", drive_exit=proc.returncode)
        jog_save_state(root, gid, state)
        print(f"jog: gate retry exited {proc.returncode} without a valid receipt: {exc}",
              file=sys.stderr)
        sys.exit(2)
    _jog_result_identity(new_receipt, gh_num, retry["execution_id"])
    retry["status"] = new_receipt.get("outcome")
    jog_save_state(root, gid, state)

    if _ledger_bytes(invocation["target_root"]) != ledger_before:
        raise ContractError("gate retry changed execution clone ledger")
    if new_receipt.get("outcome") == "approved":
        gate_retries[-1]["committed_receipt"] = publish_jog_receipt(
            invocation["target_root"], new_receipt, result_path, base_ref="development",
            accounting_root=root)
        gate_retries[-1]["published_head"] = _git(invocation["target_root"], "rev-parse", "HEAD").decode().strip()
        jog_save_state(root, gid, state)
    action, reason = jog_project_marathon_outcome(
        root, gh_num, new_receipt,
        auto_merge=getattr(args, "auto_merge", False),
        execution_id=f"{record['execution_id']}-gateretry{attempt_no}",
        result_path=_ledger_rel_path(root, gid, result_path))
    jog_set_status(root, gh_num, action, failure_reason=reason)
    print(f"jog: gate retry result: {new_receipt.get('outcome')} → queue {action} — {reason}")
    return 0 if new_receipt.get("outcome") == "approved" else 1


def jog_retry_build(root, gh_num, args):
    """`jog retry-build <GH>` — a fresh Marathon attempt on a fresh execution id.

    Marathon's namespaced attempt record is the sole retry cap: the lane key is unchanged, so
    attempts accumulate and the cap parks the lane exactly as an ordinary marathon caller
    would experience. All prior Tick history and execution records are preserved."""
    _require_jog_primary(root)
    _execution_root(root, getattr(args, "target_root", None))
    error = validate_marathon_executor(args)
    if error:
        print(f"jog: {error}", file=sys.stderr)
        sys.exit(2)
    # GH-300 (B2): same supervisor lock as the run executor — see jog_retry_gate.
    supervisor_lock = JogSupervisorLock(root, conservative=True)
    supervisor_lock.acquire()
    try:
        return _jog_retry_build_locked(root, gh_num, args)
    finally:
        supervisor_lock.release()


def _jog_retry_build_locked(root, gh_num, args):
    gid = jog_resolve_ledger_gid(root, gh_num) or jog_current_gid(root, gh_num)
    if not gid:
        print(f"jog: GH-{gh_num} is not in the jog queue", file=sys.stderr)
        sys.exit(2)
    conn = sqlite3.connect(os.path.join(root, "releases.db"))
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute("SELECT status FROM jog_queue WHERE global_id = ?", (gid,)).fetchone()
        if row and row["status"] == "running":
            print(f"jog: GH-{gh_num} has a live lease — resume or wait; retry-build refused",
                  file=sys.stderr)
            sys.exit(2)
    finally:
        conn.close()

    exec_root = _execution_root(root, getattr(args, "target_root", None))
    _, prior_receipt = _jog_latest_receipt(root, gid)
    branch = _git(exec_root, "branch", "--show-current").decode().strip()
    # A receipt-backed rebuild stays on its existing lane; publication uses that branch.
    if not (prior_receipt and branch and branch not in ("development", "main", "master")
            and prior_receipt.get("head_branch") == branch
            and os.path.realpath(prior_receipt["target_repo"].get("path") or "") == exec_root):
        _jog_align_target(exec_root)
        _validate_execution_target(root, exec_root)
    held = hold_refusal(exec_root, gh_num) or stale_evidence_refusal(exec_root, gh_num)
    if isinstance(held, HoldDeferred):  # GH-1727: quota/transient lookup failure: no park, no lease, exit 2
        print(f"jog: retry-build GH-{gh_num} not started — {held}", file=sys.stderr)
        sys.exit(2)
    if held:  # GH-1476 holds / GH-1664 stale evidence: same refusal as `jog run`, before the lease
        jog_set_status(root, gh_num, "parked", failure_reason=held)
        print(f"jog: retry-build GH-{gh_num} → parked — {held}")
        return 0
    jog_acquire_lease(root, gh_num, os.getpid())
    _, err = _jog_promote_if_inbox(root, exec_root, gh_num)
    if err:
        jog_set_status(root, gh_num, "parked", failure_reason=err)
        print(f"jog: retry-build GH-{gh_num} → parked — {err}")
        return 0
    action, reason = run_marathon_phase(
        root, gh_num, gid,
        builder=getattr(args, "builder", "agy"), reviewer=args.reviewer,
        auto_merge=getattr(args, "auto_merge", False), mode="retry-build",
        target_root=exec_root)
    jog_set_status(root, gh_num, action, failure_reason=reason)
    print(f"jog: retry-build GH-{gh_num} → {action} — {reason}")
    return 0 if action in ("completed", "parked") else 1


def _gh_pr_view(root, pr_number):
    cmd = ["gh", "pr", "view", str(pr_number), "--json",
           "number,url,state,baseRefName,headRefName,headRefOid,mergedAt,mergeCommit,title,body"]
    slug = github_slug_from_origin(root)
    if slug:
        cmd += ["--repo", slug]
    out = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    if out.returncode != 0:
        return None, (out.stderr or "gh pr view failed").strip()
    try:
        value = json.loads(out.stdout)
        if not isinstance(value, dict):
            return None, "gh pr view returned a non-object"
        return value, None
    except ValueError as exc:
        return None, f"gh pr view returned unparseable JSON: {exc}"


def _git(root, *args, env=None, input=None):
    proc = subprocess.run(["git", "-C", root, *args], capture_output=True,
                          env=env, input=input)
    if proc.returncode:
        raise ContractError(f"git {' '.join(args[:3])} failed: {proc.stderr.decode(errors='replace').strip()}")
    return proc.stdout


def _require_gate_wired(clone):
    """GH-1576: refuse to push from a clone whose pre-push gate is not installed.

    The authority is the clone's own `githooks/install.sh --check`. A missing installer is not
    proof of a downstream host: only the harness's own vendored layout (`is_vendored()`) leaves
    the hook policy to the host, as express does. Never fall back to --no-verify.
    """
    installer = os.path.join(clone, "githooks", "install.sh")
    if not os.path.isfile(installer):
        if is_vendored():
            return
        raise ContractError("refusing push: githooks/install.sh is missing, so this clone's pre-push "
                            "gate cannot be proven (GH-1576)")
    chk = subprocess.run(["bash", installer, "--check"], cwd=clone, capture_output=True, text=True)
    if chk.returncode:
        raise ContractError("refusing push: this clone's pre-push gate is not installed; run "
                            "`bash githooks/install.sh` in it, then retry (GH-1576): "
                            + (chk.stderr or chk.stdout).strip())


def publish_jog_receipt(target, receipt, result_path, base_ref=None, pr=None, push=True,
                        accounting_root=None):
    """Publish exact terminal evidence on the existing lane; never touch its ledger."""
    from gate_receipt import check_receipt
    issue, execution = str(receipt["issue"]), receipt["execution_id"]
    if not issue.isdigit() or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", execution):
        raise ContractError("invalid issue/execution identity for committed receipt")
    if receipt.get("outcome") != "approved" or receipt.get("gate", {}).get("result") != "green":
        raise ContractError("only an approved green result can be published")
    ok, gate = check_receipt(target, receipt["head_sha"])
    if not ok:
        raise ContractError(str(gate))
    branch = _git(target, "symbolic-ref", "--short", "HEAD").decode().strip()
    if push and (branch != receipt.get("head_branch") or branch == "development"):
        raise ContractError("receipt publication requires its existing lane branch")
    original = Path(result_path).read_bytes()
    result = _validate_marathon_result(json.loads(original))
    if result != receipt:
        raise ContractError("publication result differs from original receipt")
    date = str(receipt.get("generated_at") or receipt["timestamps"].get("finished_at"))[:10]
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        raise ContractError("receipt has no publication date")
    rel = f"TESTS-RESULTS/{date}+GH-{issue}/jog/{execution}"
    directory = os.path.join(target, rel)
    gate_path = os.path.join(target, ".xyz", "receipts", f"{receipt['head_sha']}.json")
    gate_bytes = (Path(gate_path).read_bytes() if os.path.isfile(gate_path)
                  else (json.dumps(gate, indent=2) + "\n").encode())
    provenance = (json.dumps({"source": "approved Marathon result", "execution_id": execution,
                              "approved_sha": receipt["head_sha"],
                              "result_sha256": hashlib.sha256(original).hexdigest(),
                              "gate_sha256": hashlib.sha256(gate_bytes).hexdigest()}) + "\n").encode()
    files = {"marathon-result.json": original, "gate-receipt.json": gate_bytes,
             "provenance.jsonl": provenance}
    binding = pr or receipt.get("pr") or {}
    manifest = {"schema": "jog/receipt-bundle@1", "issue": int(issue),
                "execution_id": execution, "repository": primary_config_key(target),
                "base_branch": receipt.get("base_branch") or base_ref,
                "head_branch": receipt.get("head_branch"), "pr_number": binding.get("number"),
                "result": "marathon-result.json", "gate_receipt": "gate-receipt.json",
                "files": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()}}
    files["receipt.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    os.makedirs(directory, exist_ok=True)
    for name, data in files.items():
        path = os.path.join(directory, name)
        if os.path.exists(path) and Path(path).read_bytes() != data:
            raise ContractError(f"refusing to replace existing committed execution evidence: {rel}/{name}")
    for name, data in files.items():
        with open(os.path.join(directory, name), "wb") as stream:
            stream.write(data)
    paths = [f"{rel}/{name}" for name in files]
    if push:
        live_head = _git(target, "rev-parse", "HEAD").decode().strip()
        if live_head != receipt["head_sha"]:
            _landing_tail_proof(target, receipt["head_sha"], live_head,
                                f"refs/remotes/origin/{manifest['base_branch']}", rel)
        _git(target, "add", "--", *paths)
        needs_commit = bool(subprocess.run(["git", "-C", target, "diff", "--cached", "--quiet"],
                                           capture_output=True).returncode)
        if needs_commit:
            # Refuse to sweep a pre-existing staged path into the evidence commit.
            staged = set(_git(target, "diff", "--cached", "--name-only", "-z").decode().split("\0")) - {""}
            if staged != set(paths):
                raise ContractError("receipt publication has unrelated staged changes")
        _require_gate_wired(target)
        _jog_publish_under_attempt(
            target, accounting_root or target, issue, branch,
            bundle_committed=not needs_commit and live_head != receipt["head_sha"],
            commit=(lambda: _git(target, "commit", "-m",
                                 f"jog: publish {execution} approved execution receipts"))
            if needs_commit else None)
    return rel


def _jog_remote_ref(target, branch):
    """Exact live lane ref: SHA, or None when absent; a transport failure refuses."""
    proc = subprocess.run(["git", "-C", target, "ls-remote", "origin", f"refs/heads/{branch}"],
                          capture_output=True)
    if proc.returncode:
        raise ContractError(f"cannot read live lane ref {branch}: "
                            f"{proc.stderr.decode(errors='replace').strip()}")
    wanted = f"refs/heads/{branch}"
    for line in proc.stdout.decode().splitlines():
        fields = line.split()
        if len(fields) == 2 and fields[1] == wanted:  # exact refname; ls-remote also glob-matches suffixes
            return fields[0]
    return None


def _jog_live_publication_row(record, key):
    """The live last row when it is this key's manual publication reservation, else None."""
    try:
        with open(record) as stream:
            lines = [line for line in stream.read().splitlines() if line.strip()]
        row = json.loads(lines[-1]) if lines else None
    except (OSError, ValueError):
        return None
    if isinstance(row, dict) and row.get("kind") == "manual" and row.get("task") == key:
        return row
    return None


def jog_publication_record(accounting_root, issue):
    """Canonical live record of GH-<n>-jog-publish under the coordinator accounting root."""
    return os.path.join(os.path.realpath(accounting_root), ".tick", "attempts", f"GH-{issue}-jog-publish")


def jog_settle_publication_attempt(target, accounting_root, issue, branch, head_is_bundle,
                                   need_published=True):
    """GH-1653: close a publication reservation an interrupted finish left live.

    A completed row whose archive failed is archived as-is, read and renamed under the
    canonical attempt lock. An active row is finished as completed only when HEAD is the
    committed bundle and the exact live lane ref equals it (the receipt is already
    published). Returns True when the receipt is already published (the remote is only
    queried when need_published or an active row needs the proof). Never books or pushes;
    without proof an active row stays a consumed attempt."""
    from gate_receipt import manual_attempt_finish
    from rtl import ATTEMPT_CONTEXT_ENV, archive_lane_attempts, lane_attempt_lock
    key = f"GH-{issue}-jog-publish"
    record = jog_publication_record(accounting_root, issue)
    published = None

    def is_published():
        nonlocal published
        if published is None:
            head = _git(target, "rev-parse", "HEAD").decode().strip()
            published = bool(head_is_bundle) and _jog_remote_ref(target, branch) == head
        return published

    saved = os.environ.pop(ATTEMPT_CONTEXT_ENV, None)
    try:
        row = _jog_live_publication_row(record, key)
        if row and row.get("state") == "completed":
            with lane_attempt_lock(record):
                current = _jog_live_publication_row(record, key)
                if current and current.get("id") == row["id"] and current.get("state") == "completed":
                    archive_lane_attempts(record, _locked=True)
        elif row and row.get("state") == "active" and row.get("branch") == branch and is_published():
            # Bound to the reserved branch: the exact-ref proof covers only that lane.
            # lane_attempt_finish re-takes the lock and refuses a superseded row.
            manual_attempt_finish(target, {"kind": "manual", "record": record, "id": row["id"]},
                                  "completed")
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        raise ContractError(f"publication accounting for {key} cannot be settled: {exc}") from exc
    finally:
        os.environ.pop(ATTEMPT_CONTEXT_ENV, None)
        if saved is not None:
            os.environ[ATTEMPT_CONTEXT_ENV] = saved
    return is_published() if need_published else bool(published)


def _jog_publish_under_attempt(target, accounting_root, issue, branch, bundle_committed, commit):
    """GH-1653: book, push and finish the receipt push through gate_receipt's manual writer.

    The key GH-<n>-jog-publish is the canonical publication identity: retries and restarts
    draw on the same LANE_MAX_ATTEMPTS budget, a failed push keeps its consumed row, and an
    exhausted budget refuses. The pre-push gate is unchanged; it admits this reservation."""
    from gate_receipt import manual_attempt_start, manual_attempt_finish
    from rtl import ATTEMPT_CONTEXT_ENV
    if jog_settle_publication_attempt(target, accounting_root, issue, branch, bundle_committed):
        print(f"jog: GH-{issue} receipt already published on {branch}; no attempt booked")
        return
    key = f"GH-{issue}-jog-publish"
    saved = os.environ.get(ATTEMPT_CONTEXT_ENV)
    try:
        try:
            count, context = manual_attempt_start(target, key, accounting_root)
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            raise ContractError(f"gate-attempt reservation for {key} refused: {exc}") from exc
        if context is None:
            raise ContractError(f"gate-attempt budget exhausted after {count} consumed rounds for {key}; "
                                "publication not attempted")
        try:
            if commit is not None:
                commit()
            _git(target, "push", "origin", f"HEAD:refs/heads/{branch}",
                 env={**os.environ, ATTEMPT_CONTEXT_ENV: json.dumps(context)})
        except BaseException:
            try:
                manual_attempt_finish(target, context, "failed")
            except Exception:  # noqa: BLE001 — the row stays consumed either way
                pass
            raise
        try:
            manual_attempt_finish(target, context, "completed")
        except (ValueError, OSError, subprocess.CalledProcessError) as exc:
            print(f"jog: GH-{issue} receipt pushed; attempt accounting pending: {exc}", file=sys.stderr)
    finally:
        os.environ.pop(ATTEMPT_CONTEXT_ENV, None)
        if saved is not None:
            os.environ[ATTEMPT_CONTEXT_ENV] = saved


def _committed_jog_receipt(root, gh_num, pr_number=None):
    from gate_receipt import valid_pass_receipt
    paths = _git(root, "ls-tree", "-r", "--name-only", "-z", "HEAD", "--", "TESTS-RESULTS").decode().split("\0")
    candidates = []
    for path in paths:
        if not re.fullmatch(rf"TESTS-RESULTS/\d{{4}}-\d{{2}}-\d{{2}}\+GH-{gh_num}/jog/[A-Za-z0-9][A-Za-z0-9_.-]*/receipt.json", path):
            continue
        base = path.rsplit("/", 1)[0]
        manifest = json.loads(_git(root, "show", f"HEAD:{path}"))
        if manifest.get("schema") != "jog/receipt-bundle@1" or manifest.get("issue") != gh_num:
            raise ContractError("invalid committed Jog bundle identity")
        if manifest.get("repository") != primary_config_key(root):
            raise ContractError("committed receipt belongs to another repository")
        if pr_number and manifest.get("pr_number") not in (None, int(pr_number)):
            continue
        if set(manifest.get("files", {})) != {"marathon-result.json", "gate-receipt.json", "provenance.jsonl"}:
            raise ContractError("committed bundle has unexpected files")
        data = {}
        for name, digest in manifest["files"].items():
            raw = _git(root, "show", f"HEAD:{base}/{name}")
            if not raw or hashlib.sha256(raw).hexdigest() != digest:
                raise ContractError(f"missing or changed committed evidence: {base}/{name}")
            data[name] = raw
        receipt = _validate_marathon_result(json.loads(data["marathon-result.json"]))
        if not re.fullmatch(r"[0-9a-f]{40}", receipt.get("head_sha") or ""):
            raise ContractError("committed receipt has no full approved commit SHA")
        gate = json.loads(data["gate-receipt.json"])
        provenance = [json.loads(line) for line in data["provenance.jsonl"].splitlines() if line.strip()]
        provenance_ok = bool(provenance) and provenance[0] == {
            "source": "approved Marathon result", "execution_id": receipt.get("execution_id"),
            "approved_sha": receipt.get("head_sha"),
            "result_sha256": hashlib.sha256(data["marathon-result.json"]).hexdigest(),
            "gate_sha256": hashlib.sha256(data["gate-receipt.json"]).hexdigest()}
        if (not provenance_ok or receipt.get("outcome") != "approved"
                or receipt.get("gate", {}).get("result") != "green"
                or not valid_pass_receipt(gate, receipt.get("head_sha"))
                or str(receipt.get("issue")) != str(gh_num)
                or manifest.get("execution_id") != receipt.get("execution_id")
                or manifest.get("head_branch") != receipt.get("head_branch")
                or manifest.get("result") != "marathon-result.json"
                or manifest.get("gate_receipt") != "gate-receipt.json"):
            raise ContractError("committed receipt approval/gate/identity verification failed")
        candidates.append((receipt.get("generated_at") or "", manifest, receipt, base))
    if not candidates:
        raise ContractError(f"GH-{gh_num} has no committed approved Jog receipt bundle")
    _, manifest, receipt, base = max(candidates, key=lambda row: row[0])
    return manifest, receipt, base


def _stripped_tree(root, revision):
    os.makedirs(os.path.join(root, "temp"), exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="jog-tree-", dir=os.path.join(root, "temp")) as temp:
        env = {**os.environ, "GIT_INDEX_FILE": os.path.join(temp, "index")}
        _git(root, "read-tree", revision, env=env)
        _git(root, "update-index", "--force-remove", "--", *sorted(LEDGER_REPAIR_PATHS), env=env)
        return _git(root, "write-tree", env=env).decode().strip()


def _landing_tail_proof(root, approved, head, integration, bundle):
    _git(root, "merge-base", "--is-ancestor", approved, head)
    cursor, proof, publication = head, [], False
    bundle_paths = {f"{bundle}/{name}" for name in
                    ("receipt.json", "marathon-result.json", "gate-receipt.json", "provenance.jsonl")}
    while cursor != approved:
        parents = _git(root, "show", "-s", "--format=%P", cursor).decode().split()
        if not parents:
            raise ContractError("approved SHA is not on the lane's first-parent chain")
        changed = set(_git(root, "diff", "--name-only", "--no-renames", "-z", parents[0], cursor, "--").decode().split("\0")) - {""}
        if len(parents) == 1:
            if not changed <= LEDGER_REPAIR_PATHS:
                added = set(_git(root, "diff", "--diff-filter=A", "--name-only", "-z", parents[0], cursor).decode().split("\0")) - {""}
                if publication or changed != bundle_paths or added != bundle_paths:
                    raise ContractError(f"unapproved nonledger tail commit: {cursor}")
                publication = True
            proof.append({"commit": cursor, "kind": "receipt-publication" if changed == bundle_paths else "ledger-only"})
        elif len(parents) == 2:
            _git(root, "merge-base", "--is-ancestor", parents[1], integration)
            inputs = [_stripped_tree(root, parent) for parent in parents]
            env = {**os.environ, "GIT_AUTHOR_NAME": "Jog merge proof", "GIT_COMMITTER_NAME": "Jog merge proof",
                   "GIT_AUTHOR_EMAIL": "jog-proof@example.invalid", "GIT_COMMITTER_EMAIL": "jog-proof@example.invalid"}
            commits = [_git(root, "commit-tree", tree, "-p", parent, env=env,
                            input=b"Jog stripped merge proof\n").decode().strip()
                       for tree, parent in zip(inputs, parents)]
            recomputed = _git(root, "merge-tree", "--write-tree", *commits).decode().splitlines()[0]
            recorded = _stripped_tree(root, cursor)
            if recomputed != recorded:
                raise ContractError(f"upstream merge tree differs outside ledger paths: {cursor}")
            proof.append({"commit": cursor, "kind": "upstream-merge", "parents": parents,
                          "stripped_input_trees": inputs, "recomputed_tree": recomputed,
                          "recorded_stripped_tree": recorded, "excluded_paths": sorted(LEDGER_REPAIR_PATHS)})
        else:
            raise ContractError("octopus merge cannot preserve Jog approval")
        cursor = parents[0]
    return list(reversed(proof))


def _markdown_shipped(root, gh_num, pr_number):
    """Markdown-roadmap repos only: wave_reconcile writes `SHIPPED <date> (PR #N)` into ROADMAP.md.

    A releases-mode repo (.pdda-mode ROADMAP_SOURCE=releases) keeps its badge in roadmap_items, so a
    leftover ROADMAP.md there is never evidence."""
    mode = Path(root, ".pdda-mode")
    if mode.is_file() and re.search(r"^\s*ROADMAP_SOURCE=releases\b", mode.read_text(encoding="utf-8"), re.M):
        return False
    roadmap_md = Path(root, "ROADMAP.md")
    if not roadmap_md.is_file():
        return False
    badge = re.compile(rf"^-\s+\*\*GH-{int(gh_num)}\b.*\bSHIPPED \S+ \(PR #{int(pr_number)}\)", re.M)
    return bool(badge.search(roadmap_md.read_text(encoding="utf-8")))


def _close_delivered_issue(root, gh_num, pr_number, head, receipt):
    """Close only with whole-issue proof; otherwise leave one stable reason comment."""
    slug = github_slug_from_origin(root)
    if not slug:
        raise ContractError("cannot qualify landing issue repository")
    command = ["gh", "issue", "view", str(gh_num), "--repo", slug,
               "--json", "state,stateReason,body,comments"]
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    if result.returncode:
        raise ContractError("could not read landing issue proof: " + result.stderr.strip())
    issue = json.loads(result.stdout)
    if issue.get("state") == "CLOSED":
        if issue.get("stateReason") != "COMPLETED":
            raise ContractError("landing issue was closed without completion")
        return True
    if issue.get("state") != "OPEN":
        raise ContractError("invalid landing issue state")
    body = re.sub(r"```.*?```|~~~.*?~~~", "", issue.get("body") or "", flags=re.S)
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    sections = re.findall(r"^## Acceptance[^\n]*\n(.*?)(?=^#{1,2} |\Z)", body, re.M | re.S)
    checks = [check for section in sections for check in re.findall(
        r"(?:^\s*(?:>\s*)*(?:[-*+]|\d+[.)])\s+|\|\s*)\[([^]\n]*)\][ \t]*([^|\n]*)", section, re.M)]
    complete = bool(checks) and all(c.lower() == "x" and text.strip() for c, text in checks)
    # This assertion must be recorded by the independent review producer, tied to the approved head
    # and issue. Lane-closing intent and an ordinary gate receipt are never coverage proof.
    coverage = receipt.get("whole_issue_coverage") or {}
    independent = (isinstance(coverage, dict) and coverage.get("issue") == gh_num
                   and bool(receipt.get("head_sha")) and coverage.get("head_sha") == receipt.get("head_sha")
                   and coverage.get("covers_whole_issue") is True and bool(receipt.get("builder"))
                   and bool(coverage.get("reviewer")) and bool(coverage.get("evidence_path"))
                   and coverage.get("reviewer") != receipt.get("builder"))
    if complete or independent:
        command = ["gh", "issue", "close", str(gh_num), "--repo", slug]
    else:
        marker = f"<!-- jog-delivered-open:{gh_num} -->"
        if any((c.get("body") or "").splitlines()[:1] == [marker]
               for c in issue.get("comments", [])):
            return False
        reason = "Acceptance checklist is absent, empty or incomplete and no independent whole-issue coverage assertion is recorded"
        command = ["gh", "issue", "comment", str(gh_num), "--repo", slug, "--body",
                   f"{marker}\ndelivered, left open because {reason}. Delivery: PR #{pr_number}."]
    result = subprocess.run(command, cwd=root, capture_output=True, text=True)
    if result.returncode:
        raise ContractError("could not record issue landing disposition: " + result.stderr.strip())
    return bool(complete or independent)


def jog_land(root, gh_num, pr_arg=None):
    """Land committed evidence in the primary after hosted lifecycle reconciliation.

    Queue completion and landing evidence are published by merge-cleanup's existing final
    post-merge commit, or the documented manual checkpoint until delivery 2 lands.
    No local execution cache or task-clone path is required.
    """
    _require_jog_primary(root)
    try:
        pr_number = None
        if pr_arg:
            match = re.fullmatch(r"(?:https://[^/]+/[^/]+/[^/]+/pull/|#?)(\d+)", str(pr_arg).strip())
            if not match:
                raise ContractError("--pr expects a PR number or URL")
            pr_number = int(match.group(1))
        manifest, receipt, bundle = _committed_jog_receipt(root, gh_num, pr_number)
        pr_number = pr_number or manifest.get("pr_number")
        if not pr_number:
            raise ContractError("committed receipt has no PR identity; pass --pr")
        pr, error = _gh_pr_view(root, pr_number)
        if pr is None:
            raise ContractError(f"could not verify PR #{pr_number}: {error}")
        base, head, merged = pr.get("baseRefName"), pr.get("headRefOid"), (pr.get("mergeCommit") or {}).get("oid")
        checks = [("state MERGED", pr.get("state") == "MERGED"),
                  (f"base {manifest.get('base_branch')}", base == manifest.get("base_branch")),
                  (f"head {manifest.get('head_branch')}", pr.get("headRefName") == manifest.get("head_branch")),
                  ("head/merge SHA present", bool(head and merged)),
                  ("receipt base", receipt.get("base_branch") in (None, base)),
                  ("receipt PR", (receipt.get("pr") or {}).get("number") in (None, int(pr_number)))]
        failed = [name for name, ok in checks if not ok]
        if failed:
            raise ContractError("failed verification: " + ", ".join(failed))
        _git(root, "check-ref-format", f"refs/heads/{base}")
        integration = f"refs/remotes/origin/{base}"
        _git(root, "fetch", "--no-tags", "origin", f"+refs/heads/{base}:{integration}")
        try:
            _git(root, "merge-base", "--is-ancestor", merged, integration)
        except ContractError as exc:
            raise ContractError(f"merge commit {merged[:8]} not reachable from {integration}") from exc
        _git(root, "merge-base", "--is-ancestor", merged, "HEAD")
        # Completion records delivery, not approval of the final PR head (GH-1365).
        # Bind a moved head to this PR without requiring ancestry to the historical approval.
        if receipt.get("head_sha") != head:
            pr_ref = f"refs/remotes/origin/jog-pr-{int(pr_number)}"
            _git(root, "fetch", "--no-tags", "origin", f"+refs/pull/{int(pr_number)}/head:{pr_ref}")
            if _git(root, "rev-parse", f"{pr_ref}^{{commit}}").decode().strip() != head:
                raise ContractError("head SHA differs from the fetched PR head")
        # A gate receipt on the approved candidate does not qualify a repaired ledger.
        checked = subprocess.run([sys.executable, resolve_tool(root, "utils/py/releases_app.py"),
                                  "--root", root, "check"], cwd=root, capture_output=True, text=True)
        if checked.returncode:
            raise ContractError(f"releases check is not clean: {(checked.stderr or checked.stdout).strip()}")
        hosted_cmd = ["gh", "run", "list", "--workflow", "wave-reconcile.yml",
                      "--commit", head, "--limit", "20", "--json",
                      "databaseId,headSha,status,conclusion,url"]
        slug = github_slug_from_origin(root)
        if slug:
            hosted_cmd += ["--repo", slug]
        hosted = subprocess.run(hosted_cmd, cwd=root, capture_output=True, text=True)
        runs = json.loads(hosted.stdout) if hosted.returncode == 0 else []
        if not isinstance(runs, list) or any(not isinstance(run, dict) for run in runs):
            raise ContractError("invalid hosted reconciliation evidence")
        matching = [run for run in runs if run.get("headSha") in (head, merged)]
        hosted_green = bool(matching) and matching[0].get("status") == "completed" \
            and matching[0].get("conclusion") == "success"
        conn = connect(os.path.join(root, "releases.db"), readonly=True)
        try:
            rows = conn.execute("SELECT global_id,status FROM jog_queue WHERE gh_number=? LIMIT 2", (gh_num,)).fetchall()
            # GH-1208 / GH-1127: development merges reconcile LOCALLY and the hosted wave-reconcile lane is
            # dispatch-only, so a green hosted run is one acceptable evidence, not the only one. The other is
            # the local reconciler's own ledger write for this PR: wave_reconcile.py moves the issue's row to
            # Completed with the badge `SHIPPED <date> (PR #N)`. merge-cleanup calls jog land after that write
            # and before committing it, so the row (not a reconcile commit) is what exists at the call site.
            local_rows = conn.execute("SELECT global_id,raw_text FROM roadmap_items WHERE gh_number=? "
                                      "AND section='Completed'", (gh_num,)).fetchall()
        finally:
            conn.close()
        local_reconcile = None
        for local_gid, raw_text in local_rows:
            if f"(PR #{int(pr_number)})" in (raw_text or ""):
                local_reconcile = {"roadmap_gid": local_gid, "raw_text": raw_text}
                break
        if local_reconcile is None and _markdown_shipped(root, gh_num, pr_number):
            local_reconcile = {"roadmap_md": "ROADMAP.md", "pr_number": int(pr_number)}
        shipped_reconcile = local_reconcile
        doc = find_issue_doc(root, gh_num)
        merge_evidence = (doc and re.search(
            rf"^## Merge evidence\s*\n(?:(?!^## ).)*?^- PR \#{int(pr_number)} merged ",
            Path(doc).read_text(encoding="utf-8"), re.M | re.S))
        if merge_evidence and local_reconcile is None:
            local_reconcile = {"doc_path": os.path.relpath(doc, root), "pr_number": int(pr_number)}
        if not hosted_green and local_reconcile is None:
            raise ContractError(
                f"no reconciliation evidence for PR #{pr_number}: hosted wave-reconcile is not green for the "
                f"landed head and the GH-{gh_num} roadmap row is not SHIPPED (PR #{pr_number}) — run "
                f"wave_reconcile.py --pr {pr_number} locally (GH-1127) or dispatch the hosted lane")
        if len(rows) != 1:
            raise ContractError("landing requires exactly one canonical Jog queue row")
        # Check the exact closeout contract before any remote issue closure.
        from wave_reconcile import extract_linked_issues
        closers, mentions = extract_linked_issues(pr, repo_slug=github_slug_from_origin(root))
        if shipped_reconcile is None and gh_num not in closers + mentions:
            raise ContractError("delivery closeout requires the merged PR to reference the issue")
        closed = _close_delivered_issue(root, gh_num, int(pr_number), head, receipt)
        if closed and shipped_reconcile is None:
            reconciled = subprocess.run(
                [sys.executable, resolve_tool(root, "utils/py/wave_reconcile.py"),
                 "--root", root, "--pr", str(pr_number), "--base", base,
                 "--delivered-issue", str(gh_num)],
                cwd=root, capture_output=True, text=True)
            if reconciled.returncode:
                raise ContractError("closed issue requires reconciliation: " +
                                    (reconciled.stderr or reconciled.stdout).strip())
            conn = connect(os.path.join(root, "releases.db"), readonly=True)
            try:
                shipped = conn.execute("SELECT global_id,raw_text FROM roadmap_items WHERE gh_number=? "
                                       "AND section='Completed'", (gh_num,)).fetchall()
            finally:
                conn.close()
            local_reconcile = next(({"roadmap_gid": gid, "raw_text": raw} for gid, raw in shipped
                                    if f"(PR #{int(pr_number)})" in (raw or "")), None)
            if local_reconcile is None and _markdown_shipped(root, gh_num, pr_number):
                local_reconcile = {"roadmap_md": "ROADMAP.md", "pr_number": int(pr_number)}
            if local_reconcile is None:
                raise ContractError("closed issue has no SHIPPED reconciliation badge for this PR")
    except (ContractError, OSError, ValueError, KeyError, sqlite3.Error) as exc:
        print(f"jog: refusing to land GH-{gh_num}: {exc}", file=sys.stderr)
        return 2

    # Complete before the evidence marker; a failed writer is safe to retry from queue truth.
    gid, status = rows[0]
    if status != "completed":
        jog_set_status(root, gh_num, "completed",
                       failure_reason=f"landed via PR #{pr_number} (merged {merged[:8]})")
    landing = {"issue": gh_num, "queue_gid": gid, "execution_id": receipt["execution_id"],
               "pr_number": int(pr_number), "merged_sha": merged,
               "approved_head_sha": receipt["head_sha"], "landed_head_sha": head,
               "reviewed_head_sha": receipt.get("reviewed_head"),
               "reviewed_candidate_sha": receipt.get("reviewed_candidate"),
               "tested_head_sha": receipt["head_sha"],  # validated gate binding
               "completion_policy": "merged-pr",
               "hosted_reconcile": matching[0] if hosted_green else None,
               "local_reconcile": local_reconcile}
    path = os.path.join(root, bundle, "landing.json")
    encoded = json.dumps(landing, indent=2) + "\n"
    if not os.path.isfile(path) or Path(path).read_text(encoding="utf-8") != encoded:
        with open(path, "w", encoding="utf-8") as stream:
            stream.write(encoded)
    print(f"jog: GH-{gh_num} landed from committed receipt — PR #{pr_number}, {merged[:8]}; "
          "publish owned post-merge writes before continuing")
    return 0


class JogSupervisorLock(DriverLock):
    """Apply Jog's admission and exit policy to the shared driver lock."""

    def __init__(self, root, conservative=False):
        super().__init__(*driver_lock_path(root))
        self.conservative = conservative

    def acquire(self):
        try:
            super().acquire(
                conservative=self.conservative,
                on_stale=lambda holder: print(
                    f"jog: reclaiming stale relay-driver.lock (holder pid {holder or 'none'} not running).",
                    file=sys.stderr,
                ),
            )
        except DriverLockUnknownOwner as exc:
            raise ContractError(str(exc)) from exc
        except DriverLockBusy as exc:
            print(f"jog: {exc}\n"
                  "jog: Concurrent runs in the same clone are unsafe (GH-42 / GH-354).",
                  file=sys.stderr)
            sys.exit(4)
        except (OSError, ValueError, OverflowError) as exc:
            print(f"jog: could not acquire relay-driver.lock: {exc}", file=sys.stderr)
            sys.exit(4)


def lint_probe(root, probe_cmd):
    """Lint a probe command to ensure it is non-trivial and resolves to a real target."""
    cmd = probe_cmd.strip()
    if not cmd:
        return False, "empty probe command"
    for pat in TRIVIAL_PROBE_PATTERNS:
        if pat.match(cmd):
            return False, f"trivial probe pattern rejected: {cmd!r}"

    # Verify referenced file/glob resolves if command specifies a test path
    tokens = cmd.split()
    if len(tokens) >= 2 and tokens[0] in ("bash", "sh", "python3", "pytest"):
        target_path = tokens[1]
        # Resolve target relative to root
        full_pattern = os.path.join(root, target_path)
        matches = glob.glob(full_pattern)
        if not matches and not os.path.exists(full_pattern):
            return False, f"probe target path does not resolve: {target_path}"

    return True, "ok"


def find_issue_doc(root, gh_num):
    """Use reconciliation's canonical issue identity resolver."""
    from wave_reconcile import find_issue_doc as resolve_issue_doc
    return resolve_issue_doc(root, gh_num)


_DEFER_PREFIX = "hold-check-deferred: "


class HoldDeferred(str):
    """GH-1727: a hold check that could not be answered for a transient reason (quota, timeout,
    network). A non-empty str, so `hold_refusal(...) or stale_evidence_refusal(...)` still chains;
    callers test the type and stop WITHOUT parking or leasing the row."""


def _is_issue_url(url):
    """True for `https://github.com/<owner>/<repo>/issues/<n>` by its route segment (a repo named
    `issues` or a PR URL must not match, as a bare `"/issues/" in url` would)."""
    parts = str(url).split("/")
    return len(parts) >= 6 and parts[5] == "issues"


_GH_DEFERRABLE = ("rate_limited", "timeout", "network")
_GH_REASON_RANK = ("auth", "rate_limited", "timeout", "network", "other")  # strongest first
_GH_REASON_PATTERNS = (  # first match wins; `gh` prints these on stderr
    ("rate_limited", re.compile(r"rate limit|RATE_LIMIT|HTTP 429", re.I)),
    ("auth", re.compile(r"HTTP 401|gh auth login|authentication", re.I)),
    ("network", re.compile(r"dial tcp|no such host|i/o timeout|tls:|connection (refused|reset)|"
                           r"error connecting|network is unreachable", re.I)),
)


def _gh_failure_reason(text):
    """Classify a failed `gh` call from its output; unmatched text is `other` (fails closed)."""
    for reason, pattern in _GH_REASON_PATTERNS:
        if pattern.search(text or ""):
            return reason
    return "other"


def _gh_run_json(cmd, target):
    """One `gh` call as (parsed JSON or None, failure reason or None)."""
    try:
        r = subprocess.run(cmd, cwd=target, capture_output=True, text=True, timeout=45)
    except subprocess.TimeoutExpired:
        return None, "timeout"
    except Exception:
        return None, "other"
    if r.returncode != 0:
        return None, _gh_failure_reason(r.stderr + r.stdout)
    try:
        return json.loads(r.stdout), None
    except ValueError:
        return None, "other"


_GH_TIMESTAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})")


def _is_timestamp(value):
    """A real, full, timezone-qualified ISO timestamp (what GitHub emits), nothing looser."""
    if not isinstance(value, str) or _GH_TIMESTAMP.fullmatch(value) is None:
        return False
    try:
        _dt.datetime.fromisoformat(value.replace("Z", "+00:00"))  # rejects Feb 30, hour 25, ...
        return True
    except ValueError:
        return False


def _gh_rest_issue(value):
    """GH-1727: a REST issue/PR payload in the GraphQL shape the hold check reads, or None when
    it is malformed (the caller then falls back to GraphQL). `state` is open/closed; a merged PR
    is `MERGED` only with positive evidence (`pull_request.merged_at`); `url` is `html_url`, never
    the API URL (a closed-unmerged PR's API URL contains `/issues/` and would count as done)."""
    if not isinstance(value, dict) or value.get("state") not in ("open", "closed") or "body" not in value:
        return None
    labels, body = value.get("labels"), value["body"]
    if (not isinstance(labels, list) or not all(isinstance(x, dict) and isinstance(x.get("name"), str) for x in labels)
            or not (body is None or isinstance(body, str)) or not isinstance(value.get("html_url"), str)):
        return None
    pr = value.get("pull_request")
    if pr is not None and not (isinstance(pr, dict) and (pr.get("merged_at") is None or _is_timestamp(pr["merged_at"]))):
        return None  # a PR object whose merge timestamp is neither null nor a parseable timestamp is malformed
    state = "MERGED" if isinstance(pr, dict) and pr.get("merged_at") else value["state"].upper()
    return {"state": state, "body": body or "", "labels": labels, "url": value["html_url"]}


def _gh_issue_json(target, number, fields):
    """GH-1727: `(issue dict, None, "")` or `(None, reason, reset_hint)`. Reads over REST first
    (its own quota), falls back to `gh issue view --json` (GraphQL). Both failing reports the
    strongest reason (auth > rate_limited > timeout > network > other); a successful fallback
    always wins. `reset_hint` is `; resets <UTC>` for a rate_limited reason when known."""
    failed = []  # (reason, quota resource) per failed attempt
    slug = github_slug_from_origin(target)
    if slug:
        value, reason = _gh_run_json(["gh", "api", f"repos/{slug}/issues/{number}"], target)
        issue = _gh_rest_issue(value) if reason is None else None
        if issue is not None:
            return issue, None, ""
        failed.append((reason or "other", "core"))  # a malformed REST success is a failed read
    value, reason = _gh_run_json(["gh", "issue", "view", str(number), "--json", fields], target)
    if reason is None and isinstance(value, dict):
        return value, None, ""
    failed.append((reason or "other", "graphql"))
    reason = min((r for r, _ in failed), key=_GH_REASON_RANK.index)
    hint = _gh_reset_hint([res for r, res in failed if r == "rate_limited"]) if reason == "rate_limited" else ""
    return None, reason, hint


def _gh_reset_hint(resources):
    """`; resets <UTC>` for the earliest exhausted quota window among `resources`, else ''.
    Best effort: one bounded `gh api rate_limit` (not counted against quota); never raises."""
    try:
        r = subprocess.run(["gh", "api", "rate_limit"], capture_output=True, text=True, timeout=10)
        windows = json.loads(r.stdout)["resources"]
        resets = [int(windows[x]["reset"]) for x in resources if int(windows[x]["remaining"]) == 0]
        return "; resets " + _dt.datetime.fromtimestamp(min(resets), _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if resets else ""
    except Exception:
        return ""


def _admission_captures(target, gh_num):
    """Every capture this issue's admission could execute, sorted (shared by the pre-lease checks).

    Preflight (`swarm_preflight.py` --gh-issue) takes the first GH-N-*.md in 2-WORKING, the
    resolver may prefer another capture when several declare the issue: include every capture
    either could execute (any inbox copy Jog would promote, and the canonical find_issue_doc pick),
    so a refusal in any of them refuses. Raises on an unreadable tree; callers refuse.
    """
    from wave_reconcile import find_issue_doc_candidates
    docs = set(find_issue_doc_candidates(target, gh_num, ("2-WORKING", "1-INBOX")))
    docs |= set(glob.glob(os.path.join(target, "PROJECT", "2-WORKING", f"GH-{gh_num}-*.md")))
    selected = find_issue_doc(target, gh_num)  # the canonical selector also reaches 3-COMPLETED/4-MISC
    if selected:
        docs.add(selected)
    return sorted(docs)


def hold_refusal(target, gh_num):
    """GH-1476 (holds only): why this task must not start, or None when no hold applies.

    Reads the live issue and the capture/preparation document through Kickstart's existing
    `issue_hold_reason` (status:held label, HELD: line, Blocked by #N, active/conditional
    `after #N`). The recognizer's conditional `after #N` needs the open referenced numbers:
    every number its own AFTER pattern finds in the issue body and capture is looked up once,
    and anything not confirmed done (open, closed-unmerged PR, lookup failure) is open.
    A check that cannot be made refuses: "hold-check-unavailable: ...", never a pass.
    GH-1727: a quota/timeout/network failure (issue or dependency lookup) is not a hold: it returns
    a `HoldDeferred` ("hold-check-deferred: ...") that callers must not park. A hold the issue or
    capture already shows (label, HELD:, Blocked by) is definitive and parks even when a dependency
    lookup would have been deferred, so those are decided first with no references resolved.
    """
    import importlib.util
    path = Path(__file__).resolve().parents[2] / "skills" / "1-hourly" / "kickstart" / "scripts" / "build_queue.py"
    try:
        spec = importlib.util.spec_from_file_location("jog_hold_rules", path)
        rules = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rules)
    except Exception as exc:
        return f"hold-check-unavailable: hold rules not loadable ({type(exc).__name__})"

    def deferred(reason, hint, what):
        return HoldDeferred(f"{_DEFER_PREFIX}{reason} reading {what}; GH-{gh_num} not started; no row changed{hint}")

    issue, reason, hint = _gh_issue_json(target, gh_num, "body,labels,state")
    if issue is None:
        if reason in _GH_DEFERRABLE:
            return deferred(reason, hint, f"issue #{gh_num}")
        return "hold-check-unavailable: live issue lookup failed"
    if (not isinstance(issue.get("body"), str) or not isinstance(issue.get("labels"), list)
            or not all(isinstance(lab, dict) and isinstance(lab.get("name"), str) for lab in issue["labels"])):
        return "hold-check-unavailable: live issue response incomplete"
    captures = []
    try:
        for doc in _admission_captures(target, gh_num):
            text = Path(doc).read_text(encoding="utf-8")
            if text.startswith("---") and len(text.split("---", 2)) >= 3:
                text = text.split("---", 2)[2]
            captures.append(text)
    except Exception:
        return "hold-check-unavailable: capture document unreadable"
    try:
        bodies = (issue["body"], *captures)
        definitive = any(rules.issue_hold_reason(x, set())  # holds that need no reference resolved
                         for x in (issue, *({"body": text, "labels": []} for text in captures)))
        refs = set() if definitive else {
            int(n) for text in bodies for n in rules.AFTER.findall(rules._sanitize_body(text))}
        open_refs = set()
        for n in refs:
            dep, dep_reason, dep_hint = _gh_issue_json(target, n, "state,url")
            if dep is None and dep_reason in _GH_DEFERRABLE:
                return deferred(dep_reason, dep_hint, f"dependency #{n}")
            dep = dep or {}
            done = dep.get("state") == "MERGED" or (dep.get("state") == "CLOSED" and _is_issue_url(dep.get("url")))
            if not done:
                open_refs.add(n)
        reason = rules.issue_hold_reason(issue, open_refs)
        if reason:
            return f"hold: issue {reason}"
        for text in captures:
            reason = rules.issue_hold_reason({"body": text, "labels": []}, open_refs)
            if reason:
                return f"hold: capture {reason}"
    except Exception as exc:
        return f"hold-check-unavailable: hold rules failed ({type(exc).__name__})"
    return None


def stale_evidence_refusal(target, gh_num, deadline=None):
    """GH-1664 (OL-10): why a prepared packet's cited evidence is stale, or None when it is not.

    A capture's Swarm Preflight Contract may record `prepared_commit`: the full SHA of the
    integration ref its recon and probes were grounded at (Conveyor writes it; a refresh rewrites
    it). Cited evidence is the contract's stripped `artifacts` plus every non-command
    `fix_probes[].path` (literal, as Preflight reads them). If any changed between `prepared_commit`
    and `target.ref`, admission refuses and names the paths. Live admission and target-aware
    dry-run both resolve the ref after the same fetch Preflight runs.
    Every capture `_admission_captures` lists is checked. A capture recording no
    `prepared_commit` makes no freshness claim and is skipped with a note (legacy captures admit as
    before). A recorded one that cannot be checked refuses: "stale-check-unavailable: ...".
    Git runs through `_jog_process`, so a supervised `deadline` bounds it the way it bounds Preflight
    (ContractError at the deadline, before any lease).
    """
    try:
        docs = _admission_captures(target, gh_num)
    except Exception:
        return "stale-check-unavailable: capture document unreadable"

    def git(*args):
        try:
            return _jog_process(["git", "-C", target, *args], deadline=deadline,
                                capture_output=True, text=True)
        except (OSError, ValueError) as exc:  # e.g. a NUL byte in a contract-supplied ref or path
            return subprocess.CompletedProcess(args, 125, "", f"{type(exc).__name__}: {exc}")

    fetched = False
    for doc in docs:
        rel = os.path.relpath(doc, target)
        try:
            text = Path(doc).read_text(encoding="utf-8")
        except OSError:
            return f"stale-check-unavailable: capture {rel} unreadable"
        # Same heading rule and line splitting as swarm_preflight.extract_contract (splitlines).
        if not any(re.match(r'^#{1,6}\s+.*preflight\s+contract', line, re.IGNORECASE)
                   for line in text.splitlines()):
            continue  # no contract: Preflight refuses it after the lease, as before
        try:
            from swarm_preflight import extract_contract
            contract = extract_contract(doc)
        except (SystemExit, Exception):
            continue  # malformed contract: Preflight's exit 3 parks it, as before
        if not isinstance(contract, dict):
            continue
        if "prepared_commit" not in contract:
            print(f"jog: GH-{gh_num} stale-evidence check skipped for {rel}: no prepared_commit recorded")
            continue
        prepared = contract["prepared_commit"]
        if not isinstance(prepared, str) or not re.fullmatch(r"[0-9a-f]{40}", prepared):
            return f"stale-check-unavailable: {rel} prepared_commit is not a full 40-hex commit SHA"
        tgt = contract.get("target")
        ref = tgt.get("ref") if isinstance(tgt, dict) else None
        if not isinstance(ref, str) or not ref.strip():
            return f"stale-check-unavailable: {rel} has no contract target.ref"
        if not fetched:
            if git("fetch", "--prune", "--quiet").returncode != 0:
                return f"stale-check-unavailable: fetch failed in {target}"
            fetched = True
        ref_commit = git("rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}").stdout.strip()
        if not ref_commit:
            return f"stale-check-unavailable: target.ref {ref!r} does not resolve in {target}"
        if git("rev-parse", "--verify", "--quiet", f"{prepared}^{{commit}}").returncode != 0:
            return f"stale-check-unavailable: prepared_commit {prepared[:12]} not found in {target}"
        paths = []
        for a in contract.get("artifacts") or []:
            a = a.strip() if isinstance(a, str) else ""
            if a and a not in paths:
                paths.append(a)
        for probe in contract.get("fix_probes") or []:
            p = probe.get("path") if isinstance(probe, dict) and probe.get("type") != "command" else None
            if isinstance(p, str) and p and p not in paths:
                paths.append(p)
        if not paths:
            continue
        icase = git("config", "--bool", "core.ignorecase").stdout.strip() == "true"
        magic = ":(literal,icase)" if icase else ":(literal)"
        diff = git("diff", "--name-only", prepared, ref_commit, "--", *(magic + p for p in paths))
        if diff.returncode != 0:
            return f"stale-check-unavailable: git diff failed in {target}"
        changed = sorted({line for line in diff.stdout.splitlines() if line.strip()})
        if changed:
            shown = ", ".join(changed[:10]) + (f" (+{len(changed) - 10} more)" if len(changed) > 10 else "")
            return (f"stale-evidence: cited paths changed since prepared_commit {prepared[:12]} "
                    f"(target.ref {ref} at {ref_commit[:12]}) in {rel}: {shown}")
    return None


def extract_probes_from_doc(doc_path):
    """Extract fix_probes from doc frontmatter or body."""
    if not os.path.isfile(doc_path):
        return []
    try:
        with open(doc_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception:
        return []

    probes = []
    fm_match = re.search(r"^---\n(.*?)\n---", content, re.DOTALL)
    if fm_match:
        fm_text = fm_match.group(1)
        probes_match = re.search(r"fix_probes:\s*\n((?:\s+-\s+.*\n?)+)", fm_text)
        if probes_match:
            for line in probes_match.group(1).splitlines():
                line = line.strip()
                if line.startswith("- "):
                    p = line[2:].strip().strip("\"'")
                    if p:
                        probes.append(p)
    return probes


_CONTRACT_PROBE_TYPES = ("path_absent", "path_present", "grep_present", "grep_absent", "command")


def contract_probes_from_doc(root, doc_path):
    """GH-1232: the Preflight Contract's JSON fix_probes, checked for shape only.

    Returns (labels, reason). Nothing is evaluated: whether a probe still reads "unfixed" is
    preflight's verdict, made next in its ref-pinned worktree. Running the probes here would judge
    the mutable checkout instead and execute shell `command` probes twice (plan QA round 1).
    """
    try:
        with open(doc_path, "r", encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return [], None
    # extract_contract sys.exit(3)s on a doc without the heading; check first (marathon_drive idiom).
    if not re.search(r'^#{1,6}\s+.*preflight\s+contract', text, re.IGNORECASE | re.MULTILINE):
        return [], None
    try:
        from swarm_preflight import extract_contract
    except Exception as e:
        return [], f"could not load the preflight contract parser ({e})"
    try:
        contract = extract_contract(doc_path)
    except (SystemExit, Exception):
        # SystemExit(3) on a contract error; a non-object JSON value raises inside its validation.
        contract = None
    if not isinstance(contract, dict):
        return [], "contract did not parse"
    labels = []
    for n, p in enumerate(contract.get("fix_probes") or [], 1):
        if not isinstance(p, dict):
            return [], f"contract probe {n} malformed: not an object"
        ptype = p.get("type")
        if ptype not in _CONTRACT_PROBE_TYPES:
            return [], f"contract probe {n} malformed: unknown type {ptype!r}"
        if ptype == "command":
            cmd = p.get("cmd")
            if not isinstance(cmd, str) or not cmd.strip():
                return [], f"contract probe {n} malformed: command needs a non-empty cmd"
            ok, why = lint_probe(root, cmd)
            if not ok:
                return [], f"contract probe {n}: {why}"
            labels.append(f"command:{cmd}")
            continue
        path = p.get("path")
        if not isinstance(path, str) or not path.strip():
            return [], f"contract probe {n} malformed: {ptype} needs a non-empty path"
        if ptype.startswith("grep_"):
            pattern = p.get("pattern")
            if not isinstance(pattern, str) or not pattern:
                return [], f"contract probe {n} malformed: {ptype} needs a non-empty pattern"
        labels.append(f"{ptype}:{path}")
    return labels, None


def promotion_probes(root, doc_path):
    """Shared read-only promotion admission: valid legacy probes precede contract fallback."""
    valid = [probe for probe in extract_probes_from_doc(doc_path) if lint_probe(root, probe)[0]]
    return (valid, None) if valid else contract_probes_from_doc(root, doc_path)


def promote_contract_to_working(root, gh_num, doc_path, interactive=True, primary=None):
    """Promote a 1-INBOX doc to 2-WORKING/ with verified status table and probes."""
    _require_jog_primary(primary or root)
    basename = os.path.basename(doc_path)
    new_doc_path = os.path.join(root, "PROJECT", "2-WORKING", basename)
    rel_new_path = os.path.relpath(new_doc_path, root)

    with open(doc_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Ensure status table exists
    status_table = ""
    if "## Status" not in content:
        status_table = (
            "\n## Status\n\n"
            "| What was just completed | What's next |\n"
            "|---|---|\n"
            "| Promoted to active working contract via jog | Execute implementation and verify probes |\n\n"
        )
    # GH-1098 A2: a 2-WORKING doc must carry title/status/created/updated/owner/goal
    # (utils/pdda/pdda.sh REQUIRED_KEYS); 1-INBOX docs often lack the last three, and a
    # verbatim copy then fails the PDDA gate after the build (observed 2026-10-16). Fill only
    # the absent keys; never overwrite an existing owner/goal.
    parts = content.split("---", 2)
    if content.startswith("---") and len(parts) >= 3:
        fm = re.sub(r"(?m)^status:\s*.*$", "status: Active", parts[1])
        today = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
        fm = re.sub(r"(?m)^updated:\s*.*$", f"updated: {today}", fm)
        if not re.search(r"(?m)^updated:", fm):
            fm = fm.rstrip("\n") + f"\nupdated: {today}\n"
        if not re.search(r"(?m)^owner:", fm):
            owner = subprocess.run(["git", "config", "user.name"], cwd=root,
                                   capture_output=True, text=True).stdout.strip() or "operator"
            fm = fm.rstrip("\n") + f"\nowner: {owner}\n"
        if not re.search(r"(?m)^goal:", fm):
            title = re.search(r"(?m)^title:\s*(.*)$", fm)
            goal = (title.group(1).strip().strip('"') if title else f"GH-{gh_num}").replace('"', "'")
            fm = fm.rstrip("\n") + f'\ngoal: "{goal}"\n# jog: goal auto-filled from title; refine\n'
        content = f"---{fm}---{status_table}{parts[2].lstrip() if status_table else parts[2]}"
    elif status_table:
        content = status_table + content

    valid_probes, contract_reason = promotion_probes(root, doc_path)

    if not valid_probes:
        if not interactive:
            detail = f"; {contract_reason}" if contract_reason else ""
            return None, f"unreviewed-probe-contract (no valid probes in unattended mode{detail})"

    if interactive and sys.stdin.isatty():
        print(f"\n[jog] Auto-promoted contract for GH-{gh_num}:")
        print(f"      Source: {doc_path}")
        print(f"      Target: {new_doc_path}")
        print(f"      Probes: {valid_probes or '(none declared)'}")
        resp = input(f"Proceed with preflight for GH-{gh_num}? [Y/n] ").strip().lower()
        if resp in ("n", "no"):
            return None, "promotion-cancelled-by-operator"

    # Move doc to 2-WORKING
    os.makedirs(os.path.dirname(new_doc_path), exist_ok=True)
    with open(new_doc_path, "w", encoding="utf-8") as f:
        f.write(content)

    # Use git mv or clean deletion
    try:
        git_res = subprocess.run(["git", "rm", "-f", doc_path], cwd=root, capture_output=True)
        if git_res.returncode != 0 and os.path.exists(doc_path):
            os.remove(doc_path)
    except Exception:
        if os.path.exists(doc_path):
            os.remove(doc_path)

    try:
        subprocess.run(["git", "add", new_doc_path], cwd=root, capture_output=True)
    except Exception:
        pass

    # Primary pointer changes when this clone doc lands, through wave_reconcile.
    if primary and os.path.realpath(primary) != os.path.realpath(root):
        jog_commit_execution_contract(root, gh_num)
        return new_doc_path, None
    # Repoint roadmap item
    ledger_root = primary or root
    _require_jog_primary(ledger_root)
    rp_res = subprocess.run(
        [
            sys.executable,
            os.path.join(ledger_root, "utils", "py", "releases_app.py"),
            "--root", ledger_root,
            "roadmap",
            "repoint",
            "--issue-num",
            str(gh_num),
            "--doc-path",
            rel_new_path,
        ],
        cwd=ledger_root,
        capture_output=True,
        text=True,
    )
    if rp_res.returncode != 0:
        # GH-1340 / GH-1345 Task 3: If no roadmap row exists at pickup, create it via roadmap pickup
        pk_res = subprocess.run(
            [
                sys.executable,
                os.path.join(ledger_root, "utils", "py", "releases_app.py"),
                "--root", ledger_root,
                "roadmap",
                "pickup",
                "--issue-num",
                str(gh_num),
                "--doc-path",
                rel_new_path,
            ],
            cwd=ledger_root,
            capture_output=True,
            text=True,
        )
        if pk_res.returncode != 0:
            print(f"jog: warning: roadmap repoint/pickup returned code {pk_res.returncode}: {pk_res.stderr.strip()}", file=sys.stderr)

    return new_doc_path, None


def _jog_promote_if_inbox(root, target, gh_num):
    doc_path = find_issue_doc(target, gh_num)
    if doc_path and "/PROJECT/1-INBOX/" in doc_path:
        print(f"jog: promoting 1-INBOX contract for GH-{gh_num} to 2-WORKING...")
        return promote_contract_to_working(
            target, gh_num, doc_path, interactive=sys.stdin.isatty(), primary=root
        )
    return doc_path, None


def run_single_phase_drive(root, gh_num, builder="agy", reviewer=None, simulate=False):
    """Execute a single-phase drive for a task using relay-drive.

    GH-505: the drive is a builder turn followed by a REVIEWER turn; relay-drive attests only the
    reviewer's approval. Same reviewer policy as the marathon executor (explicit, different agent).
    """
    if simulate:
        print(f"jog: [simulate] simulated single-phase drive on GH-{gh_num} with builder={builder}")
        return 0
    if not reviewer:
        print("jog: --reviewer <agent> is required for the relay executor too — relay-drive accepts a terminal STATUS only from the named reviewer (GH-505)", file=sys.stderr)
        return 2
    if reviewer == builder:
        print(f"jog: --reviewer must differ from --builder (both are '{reviewer}')", file=sys.stderr)
        return 2

    # Locate relay-drive and turn runner shims
    drive_candidates = [
        os.path.join(root, "relay-automation", "relay-drive.sh"),
        os.path.join(root, ".xyz", "relay-automation", "relay-drive.sh"),
    ]
    drive_script = None
    for c in drive_candidates:
        if os.path.isfile(c) and os.access(c, os.X_OK):
            drive_script = c
            break

    # GH-505: two agents take turns, so dispatch through the shared per-actor router (the same one
    # marathon uses) instead of a single builder shim.
    shim_candidates = [
        os.path.join(root, "relay-automation", "marathon-agent.sh"),
        os.path.join(root, ".xyz", "relay-automation", "marathon-agent.sh"),
    ]
    shim_script = None
    for c in shim_candidates:
        if os.path.isfile(c) and os.access(c, os.X_OK):
            shim_script = c
            break

    if not drive_script or not shim_script:
        print(
            f"jog: runner scripts not found or not executable (drive={drive_script}, shim={shim_script})",
            file=sys.stderr,
        )
        return 2

    # Scaffold single-phase relay review thread file if absent
    today_str = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%d")
    relay_dir = os.path.join(root, "relay-system", today_str)
    os.makedirs(relay_dir, exist_ok=True)
    relay_file = os.path.join(relay_dir, f"gh{gh_num}-jog-drive.md")

    if not os.path.isfile(relay_file):
        with open(relay_file, "w", encoding="utf-8") as f:
            f.write(
                f"# RELAY · GH-{gh_num} Jog Serial Drive\n\n"
                f"NEXT: {builder}\n"
                f"STATUS: Open\n"
                f"ROUND: 1 / 2\n\n"
                f"## Setup\n"
                f"- Issue: GH-{gh_num}\n"
                f"- Builder: {builder}\n"
                f"- Reviewer: {reviewer}\n"
                f"- Started: {today_str}\n\n"
                f"## Log\n\n"
                f"### Round 1 — Producer (jog) — {today_str}\n"
                f"Dispatched task GH-{gh_num} for execution.\n\n"
                f"NEXT: {builder}\n"
            )

    task_name = f"RELAY-gh{gh_num}-jog-drive"
    tick_bin = os.path.join(root, "bin", "tick")
    if os.path.isfile(tick_bin) and os.access(tick_bin, os.X_OK):
        subprocess.run([tick_bin, "log", "task.created", task_name, "--agent", "jog"], cwd=root, capture_output=True)
        subprocess.run([tick_bin, "claim", task_name, "--agent", "jog", "--paths", relay_file], cwd=root, capture_output=True)
        subprocess.run([tick_bin, "release", task_name, "--agent", "jog", "--to", builder], cwd=root, capture_output=True)

    cmd = [
        drive_script,
        "--relay-file",
        relay_file,
        "--agent-cmd",
        shim_script,
        "--relay-task",
        task_name,
        "--reviewer", reviewer,
        "--builder", builder,
    ]
    env = _marathon_env_from_invocation({"argv": [drive_script],
                                          "harness_root": root, "env": {}})
    # The primary supervisor lock grants no ownership of this full clone's lock.
    env.pop("RELAY_DRIVER_LOCKED", None)
    env["XYZ_ROOT"] = root
    env["MARATHON_BUILDER"] = builder
    env["MARATHON_REVIEWER"] = reviewer
    env[f"{reviewer.upper()}_AGENT"] = reviewer
    env.setdefault(f"{reviewer.upper()}_LOG",
                   os.path.join(tempfile.gettempdir(), f"{reviewer}-turn-jog-{os.getpid()}.log"))
    # Turn-taker shim env contract (relay-xyz Path A): <BUILDER>_AGENT selects the
    # dispatching actor (must match the tick token's handoff target above), ALLOW_PATHS
    # (comma-separated) grants the contract's artifact paths for a build turn, and
    # <BUILDER>_LOG keeps concurrent runs from sharing one log. Without these the shim
    # dies at startup ("AGY_AGENT required") before any turn runs.
    env[f"{builder.upper()}_AGENT"] = builder
    env.setdefault(f"{builder.upper()}_LOG",
                   os.path.join(tempfile.gettempdir(), f"{builder}-turn-jog-{os.getpid()}.log"))
    doc = find_issue_doc(root, gh_num)
    artifacts = []
    if doc:
        m = re.search(r"##\s*Swarm Preflight Contract\s*\n+```json\n(.*?)\n```", open(doc).read(), re.S)
        if m:
            try:
                artifacts = [a for a in json.loads(m.group(1)).get("artifacts", []) if isinstance(a, str)]
            except Exception:
                pass
    env["ALLOW_PATHS"] = ",".join(artifacts)

    proc = subprocess.run(cmd, cwd=root, env=env)
    # GH-505: the driver's exit IS the verdict. The override that used to live here read the
    # relay file's STATUS word and turned a non-zero driver exit into 0 when it said Approved —
    # the exact word a builder turn can write. Deleted; relay-drive now attests approvals itself.
    return proc.returncode


def _verify_legacy_pr_before_merge(root, pr_num):
    """GH-300: minimal pre-merge guard for the relay-path landing boundary.

    The legacy path has no marathon receipt to verify against — it discovers its PR by
    branch-name convention — so the guard is the subset that convention can support: the
    discovered PR must be OPEN and based on development before it is merged. Returns None
    when the merge may proceed, else the failed-check names.
    """
    pr, err = _gh_pr_view(root, pr_num)
    if pr is None:
        return [f"pr view failed: {err}"]
    return [name for name, ok in [
        ("state OPEN", pr.get("state") == "OPEN"),
        ("base development", pr.get("baseRefName") == "development"),
    ] if not ok]


def _tick_bin(root):
    for cand in (os.environ.get("TICK_BIN"), os.path.join(root, "bin", "tick"),
                 os.path.join(harness_home(), "bin", "tick")):
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return None


def _token_done(root, task):
    """GH-505: the relay token must READ done in the pinned tick root — a record alone is not a
    verdict. Returns (ok, reason)."""
    tick = _tick_bin(root)
    if not tick:
        return False, "tick CLI not found"
    # The token lives in the repo jog operates on — never an ambient TICK_REPO_ROOT from a parent shell.
    env = dict(os.environ); env["TICK_REPO_ROOT"] = root
    info = subprocess.run([tick, "info", task], cwd=root, env=env, capture_output=True, text=True)
    if info.returncode != 0:
        return False, f"token {task} unreadable ({(info.stderr or '').strip() or 'tick info failed'})"
    for line in (info.stdout or "").splitlines():
        if line.startswith("status:"):
            st = line.split(":", 1)[1].strip()
            return (st == "done"), (None if st == "done" else f"token {task} reads {st or 'unknown'}, not done")
    return False, f"token {task} not found"


def _merge_reviewed_pr(root, pr_num, record, expected_candidate=None):
    """GH-505/GH-509/GH-510: the ONE merge step for every jog landing branch.

    Merges only the revision the reviewer's attestation covers: the PR head must be the reviewed
    revision plus transcript-only commits (`candidate_ok`), it must equal `expected_candidate` when
    the caller has one (marathon's validated `reviewed_candidate`), and the merge is bound to that
    exact SHA with --match-head-commit so the checked object is the merged object. A refused or
    failed merge PARKS — never "completed" (GH-510).

    Returns (merged: bool, reason: str or None).
    """
    if record is None:
        return False, "merge refused: no valid reviewer attestation for this task (GH-505)"
    if record.get("status") == relay_attest.ADJUDICATED:
        # GH-1637: a consult tie-break is not a reviewer approval; landing it is the operator's call.
        return False, "merge refused: consult-adjudicated lane (not a reviewer approval) awaits the operator's merge (GH-1637)"
    done, why = _token_done(root, record["task"])
    if not done:
        return False, f"merge refused: {why} (GH-505)"
    view = subprocess.run(["gh", "pr", "view", str(pr_num), "--json", "headRefOid"],
                          cwd=root, capture_output=True, text=True)
    try:
        candidate = (json.loads(view.stdout or "{}").get("headRefOid") or "").strip() if view.returncode == 0 else ""
    except ValueError:
        candidate = ""
    if not candidate:
        return False, f"merge refused: could not read PR #{pr_num} head ({(view.stderr or view.stdout or '').strip() or 'empty'})"
    if expected_candidate and candidate != expected_candidate:
        return False, (f"merge refused: PR #{pr_num} head {candidate[:12]} is not the validated candidate "
                       f"{expected_candidate[:12]} (candidate-drifted-from-reviewed-head)")
    ok, why = relay_attest.candidate_ok(record, candidate, root)
    if not ok:
        return False, f"merge refused: {why} (candidate-drifted-from-reviewed-head)"
    merge = subprocess.run(["gh", "pr", "merge", str(pr_num), "--merge", "--auto=false",
                            "--match-head-commit", candidate],
                           cwd=root, capture_output=True, text=True)
    if merge.returncode != 0:
        return False, f"merge failed (gh exit {merge.returncode}): {(merge.stderr or merge.stdout or '').strip()}"
    return True, None


def _legacy_attestation(root, gh_num, reviewer):
    task = f"RELAY-gh{gh_num}-jog-drive"
    relay_file = None
    for d in sorted(glob.glob(os.path.join(root, "relay-system", "*")), reverse=True):
        cand = os.path.join(d, f"gh{gh_num}-jog-drive.md")
        if os.path.isfile(cand):
            relay_file = cand
            break
    if not relay_file:
        return None, f"no relay file found for GH-{gh_num}"
    return relay_attest.load(task, expected_reviewer=reviewer, relay_file=relay_file, target_repo=root)


def handle_landing_boundary(root, gh_num, auto_merge=False, reviewer=None, simulate=False):
    """Handle landing confirmation, PR merge, and development re-anchoring.

    Returns:
        (success: bool, status: str, failure_reason: str or None)
    """
    if simulate:
        # GH-505: nothing was driven and nothing is merged; say so instead of pretending a PR landed.
        print(f"jog: [simulate] simulated landing for GH-{gh_num} (no PR, no merge)")
        return True, "completed", None
    record, why = _legacy_attestation(root, gh_num, reviewer)
    if auto_merge:
        print(f"jog: task GH-{gh_num} passed; auto-merging into development...")
        # Check for active PR via gh
        pr_view = subprocess.run(
            ["gh", "pr", "list", "--head", f"feat/gh{gh_num}", "--json", "number,state", "--jq", ".[0].number"],
            cwd=root,
            capture_output=True,
            text=True,
        )
        pr_num = pr_view.stdout.strip()
        if pr_num and pr_num.isdigit():
            failures = _verify_legacy_pr_before_merge(root, pr_num)
            if failures:
                print(f"jog: auto-merge refused (verification failed: {', '.join(failures)})",
                      file=sys.stderr)
                return False, "parked", f"auto-merge refused (verification failed: {', '.join(failures)})"
            merged, reason = _merge_reviewed_pr(root, pr_num, record)
            if not merged:
                print(f"jog: auto-merge refused/failed: {reason}", file=sys.stderr)
                return False, "parked", f"auto-{reason}"
        else:
            # GH-510: no PR is not a landed task.
            return False, "parked", f"awaiting-landing (no open PR found for feat/gh{gh_num})"

        # Re-anchor on development
        subprocess.run(["git", "checkout", "development"], cwd=root, capture_output=True)
        subprocess.run(["git", "pull", "--ff-only", "origin", "development"], cwd=root, capture_output=True)
        return True, "completed", None

    if not sys.stdin.isatty():
        print(f"jog: unattended run without --auto-merge -> parking GH-{gh_num} awaiting landing confirmation.")
        return False, "parked", "awaiting-landing (unattended run without --auto-merge)"

    print(f"\n[jog] Task GH-{gh_num} completed drive pass.")
    resp = input(f"Confirm merge into development and advance to next item? [Y/n] ").strip().lower()
    if resp in ("n", "no"):
        print(f"jog: operator paused merge for GH-{gh_num}; parking item in awaiting-landing state.")
        return False, "parked", "awaiting-landing (operator paused merge)"

    # Operator confirmed merge
    pr_view = subprocess.run(
        ["gh", "pr", "list", "--head", f"feat/gh{gh_num}", "--json", "number,state", "--jq", ".[0].number"],
        cwd=root,
        capture_output=True,
        text=True,
    )
    pr_num = pr_view.stdout.strip()
    if pr_num and pr_num.isdigit():
        failures = _verify_legacy_pr_before_merge(root, pr_num)
        if failures:
            print(f"jog: merge refused (verification failed: {', '.join(failures)}) — parking; "
                  f"the discovered PR is not mergeable into development as confirmed",
                  file=sys.stderr)
            return False, "parked", f"merge refused (verification failed: {', '.join(failures)})"
        merged, reason = _merge_reviewed_pr(root, pr_num, record)
        if not merged:
            # GH-510: this branch used to discard the merge result and report completed.
            print(f"jog: {reason} — parking GH-{gh_num}", file=sys.stderr)
            return False, "parked", reason
    else:
        return False, "parked", f"awaiting-landing (no open PR found for feat/gh{gh_num})"

    subprocess.run(["git", "checkout", "development"], cwd=root, capture_output=True)
    subprocess.run(["git", "pull", "--ff-only", "origin", "development"], cwd=root, capture_output=True)
    return True, "completed", None


class JogCheckpoint:
    """Opt-in publication around one existing Jog invocation (GH-1207/1358/1453).

    The primary owns the two ledger artifacts and the views a write refreshes. Push hooks run in
    a dedicated, disposable full clone. A retained journal makes a failed publication retry
    before another queue effect; interrupted execution still uses Jog cold recovery.

    GH-1453: the wake depends on local state only. It contacts origin/development at publication,
    and a development that moved meanwhile is reconciled there as a normal outcome: merge it,
    take the remote ledger, replay this wake's own Jog writes through the canonical writers.
    """
    paths = ("releases.db", "releases.sql")
    # perform_write's refresh_preview rewrites these two when the repo adopts them.
    refreshed_views = ("RELEASES-PREVIEW.html", "LEADERBOARD.html")
    # Every path a reconcile merge may rewrite; the resolver also regenerates LEADERBOARD.md.
    merge_paths = paths + refreshed_views + ("LEADERBOARD.md",)
    replay_statuses = ("completed", "parked", "failed", "pending")
    reconcile_subject = "jog: reconcile wake checkpoint "
    attempts = 3

    def __init__(self, root, publication_root):
        self.root = root
        self.publication = os.path.realpath(publication_root)
        self.journal = Path(root, ".tick", "jog", "checkpoint.json")
        if (self.publication == os.path.realpath(root)
                or not Path(self.publication, ".git").is_dir()
                or primary_config_key(root) != primary_config_key(self.publication)):
            raise ContractError("checkpoint root must be a separate full clone with the same origin")
        self.state = None

    def save(self):
        self.journal.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.journal.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.state, indent=2) + "\n")
        os.replace(temporary, self.journal)

    def dirty(self, root):
        # Porcelain -z avoids quoting/whitespace ambiguity. Renames are foreign too.
        return _git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all").decode().split("\0")

    def owned(self):
        return self.paths + tuple(v for v in self.refreshed_views if Path(self.root, v).exists())

    def check_owned(self):
        owned = self.owned()
        foreign = [r for r in self.dirty(self.root) if r and r[3:] not in owned]
        if foreign:
            raise ContractError("checkpoint refuses unrelated changes: " + repr(foreign))

    def _try(self, *args):
        return subprocess.run(["git", "-C", self.root, *args], capture_output=True)

    def _merging(self):
        return self._try("rev-parse", "-q", "--verify", "MERGE_HEAD").returncode == 0

    def _queue(self, db_path):
        """gh_number -> [status, attempt_count, failure_reason], read-only."""
        conn = connect(str(db_path), readonly=True)
        try:
            if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='jog_queue'").fetchone():
                return {}
            return {str(gh): [status, attempts, reason] for gh, status, attempts, reason in conn.execute(
                "SELECT gh_number, status, attempt_count, failure_reason FROM jog_queue")}
        finally:
            conn.close()

    def _anchor(self):
        conn = connect(os.path.join(self.root, "releases.db"), readonly=True)
        try:
            row = conn.execute("SELECT txn_id FROM op_receipts ORDER BY id DESC LIMIT 1").fetchone()
            return row[0] if row else None
        finally:
            conn.close()

    def check_publication(self):
        """Static clone checks only; no freshness, recovery or fast-forward guarantee."""
        if any(self.dirty(self.publication)):
            raise ContractError("checkpoint publication clone is dirty; preserve it before retry")
        if _git(self.publication, "symbolic-ref", "--short", "HEAD").decode().strip() != "development":
            raise ContractError("checkpoint publication clone must be on development")

    def begin(self, recover=None):
        _require_jog_primary(self.root)
        if self.journal.exists():
            self.state = json.loads(self.journal.read_text())
            if self.state.get("phase") == "committed":
                # A committed checkpoint only retries publication. After a reconcile merge the
                # primary holds the remote's queue, whose running rows rebuild with a NULL lease
                # PID; the orphan scan below would reset rows this wake never touched.
                self.finish()
                return False
            self.check_owned()
            if self.state.get("phase") != "published":
                # Never dispatch a new task to recover an interrupted wake.
                if recover:
                    recover()
                else:
                    reconciled = jog_reconcile_orphan_leases(self.root)
                    jog_reconcile_cold_start(self.root, reconciled)
                self.finish()
                return False
        self.check_owned()
        if any(self.dirty(self.root)):
            raise ContractError("checkpoint refuses pre-existing ledger changes without an active journal")
        # Local state only: no fetch, and no demand that the primary equal the remote.
        if self._try("rev-parse", "-q", "--verify", "refs/remotes/origin/development").returncode:
            raise ContractError("checkpoint requires a local origin/development ref")
        if _git(self.root, "rev-list", "--count", "refs/remotes/origin/development..HEAD").strip() != b"0":
            raise ContractError("checkpoint refuses unpublished local commits")
        head = _git(self.root, "rev-parse", "HEAD").decode().strip()
        self.state = {"base": head, "phase": "running", "anchor": self._anchor(),
                      "queue": self._queue(Path(self.root, "releases.db"))}
        self.save()
        return True

    def finish(self):
        head = _git(self.root, "rev-parse", "HEAD").decode().strip()
        if self._merging():
            # Only a merge this wake recorded before opening it is restored: same merge target,
            # and HEAD still at the journal's commit. Anything else is someone's work in progress.
            target = _git(self.root, "rev-parse", "MERGE_HEAD").decode().strip()
            if not self.state.get("merging") or self.state["merging"] != target \
                    or head != self.state.get("commit"):
                raise ContractError("checkpoint refuses a merge in progress that this wake did not start")
            self._abort_merge()
            del self.state["merging"]
            self.save()
        self.check_owned()
        expected = self.state.get("commit", self.state["base"])
        if head != expected:
            # A crash immediately after a commit is recognized by its exact parent/message.
            parent = _git(self.root, "rev-parse", "HEAD^").decode().strip()
            message = _git(self.root, "log", "-1", "--format=%s").decode().strip()
            ours = message == self.message() if "commit" not in self.state else (
                message.startswith(self.reconcile_subject + self.state["base"] + " onto "))
            if parent != expected or not ours:
                raise ContractError("checkpoint primary HEAD changed outside this wake")
        if any(self.dirty(self.root)):
            if self.state.get("commit"):
                raise ContractError("checkpoint has new changes after its recorded commit")
            owned = self.owned()
            _git(self.root, "add", "--", *owned)
            _git(self.root, "commit", "-m", self.message(), "--", *owned)
        self.state["commit"] = _git(self.root, "rev-parse", "HEAD").decode().strip()
        if "anchor" in self.state:
            self.state.setdefault("source", self.state["commit"])
        self.state["phase"] = "committed"
        self.save()
        reconciles = 0
        while True:
            commit = self.state["commit"]
            _git(self.root, "fetch", "origin", "development")
            live = _git(self.root, "rev-parse", "refs/remotes/origin/development").decode().strip()
            if live == commit or not self._try("merge-base", "--is-ancestor", commit, live).returncode:
                break  # published already, or this wake has nothing the remote lacks
            if not self._try("merge-base", "--is-ancestor", live, commit).returncode:
                try:
                    self._push(commit)
                    break
                except ContractError:
                    # A rejection is a reason to reconcile only when development really moved.
                    _git(self.root, "fetch", "origin", "development")
                    if _git(self.root, "rev-parse", "refs/remotes/origin/development").decode().strip() == live:
                        raise
                    continue
            if "source" not in self.state:
                raise ContractError("development moved and this checkpoint journal predates automatic reconcile")
            if reconciles == self.attempts:
                raise ContractError("development kept moving through %d reconcile attempts; "
                                    "rerun the same command" % self.attempts)
            reconciles += 1
            self._reconcile(live)
        _git(self.root, "fetch", "origin", "development")
        self.state["phase"] = "published"
        self.save()
        print("jog: published primary checkpoint " + self.state["commit"])

    def _push(self, commit):
        pub = self.publication
        self.check_publication()
        _git(pub, "fetch", self.root, commit)
        _git(pub, "merge", "--ff-only", commit)
        if _git(pub, "rev-parse", "HEAD").decode().strip() != commit:
            raise ContractError("publication clone contains commits beyond this checkpoint")
        # An empty wake or a crash after successful push needs no second push gate.
        # Read the live ref, not a potentially stale local tracking ref.
        published = _git(pub, "ls-remote", "--exit-code", "origin",
                         "refs/heads/development").decode().split()[0]
        if published != commit:
            # Normal push: never bypass the clone's configured gate or force a ref.
            _require_gate_wired(pub)
            _git(pub, "push", "origin", commit + ":refs/heads/development")

    def _app(self, *args):
        app = os.path.join(os.path.dirname(os.path.abspath(__file__)), "releases_app.py")
        proc = subprocess.run([sys.executable, app, "--root", self.root, *args],
                              cwd=self.root, capture_output=True, text=True)
        if proc.returncode:
            raise ContractError("checkpoint ledger command failed: releases %s: %s" % (
                " ".join(args), (proc.stderr.strip() or proc.stdout.strip())[-400:]))

    def _abort_merge(self):
        """Restore the pre-merge head. Staging the full write set first leaves the abort nothing
        unstaged to trip on: rebuild and the view generators write without staging."""
        for path in self.merge_paths:
            self._try("add", "-A", "--", path)
        _git(self.root, "merge", "--abort")
        Path(self.root, "releases.db.bak").unlink(missing_ok=True)

    def _reconcile(self, live):
        """Merge the moved development into the primary and commit once; the journal's commit
        becomes that merge. Any failure while the merge is open restores the pre-merge head."""
        merge_base = _git(self.root, "merge-base", "HEAD", live).decode().strip()
        self.state["merging"] = live  # recorded before the merge opens, so a rerun can own it
        self.save()
        started = self._try("merge", "--no-commit", "--no-ff", live)
        if not self._merging():
            # No merge is open, so nothing may claim one later: clear the ownership marker.
            del self.state["merging"]
            self.save()
            raise ContractError("checkpoint reconcile could not merge development: "
                                + started.stderr.decode(errors="replace").strip()[-300:])
        try:
            unmerged = set(filter(None, _git(
                self.root, "diff", "--name-only", "--diff-filter=U", "-z").decode().split("\0")))
            foreign = sorted(unmerged - set(self.merge_paths))
            if foreign:
                raise ContractError("development moved and conflicts outside the ledger: " + ", ".join(foreign))
            remote_ledger = bool(self._try("diff", "--quiet", merge_base, live, "--", "releases.sql").returncode)
            if remote_ledger:
                self._replay(live)
            if remote_ledger or unmerged:
                resolver = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                        "releases-merge-resolve.sh")
                proc = subprocess.run(["bash", resolver, "--root", self.root],
                                      cwd=self.root, capture_output=True, text=True)
                if proc.returncode:
                    raise ContractError("ledger merge resolver refused: "
                                        + (proc.stderr.strip() or proc.stdout.strip())[-400:])
                self._app("check")
                Path(self.root, "releases.db.bak").unlink(missing_ok=True)
            for path in self.merge_paths:
                self._try("add", "-A", "--", path)
            if _git(self.root, "ls-files", "-u").strip() or self._try("diff", "--quiet").returncode:
                raise ContractError("unmerged or unstaged changes remain after the ledger merge resolver")
            _git(self.root, "commit", "-q", "-m", self.reconcile_subject + self.state["base"] + " onto " + live)
        except (ContractError, OSError, sqlite3.Error, subprocess.SubprocessError, SystemExit) as exc:
            # SystemExit: the ledger gateway and writers refuse by exiting (releases_app.refuse).
            self._abort_merge()
            del self.state["merging"]
            self.save()
            if isinstance(exc, SystemExit):
                raise ContractError("checkpoint ledger command failed: the ledger gateway refused "
                                    "(exit %s)" % exc.code) from exc
            raise ContractError(str(exc)) from exc
        self.state["commit"] = _git(self.root, "rev-parse", "HEAD").decode().strip()
        del self.state["merging"]
        self.save()
        print("jog: reconciled wake checkpoint onto moved development " + live)

    def _replay(self, live):
        """Put the remote ledger in place and replay this wake's own Jog writes onto it through
        the canonical writers. The writes are the source commit's receipts after the start anchor."""
        Path(self.root, "releases.sql").write_bytes(_git(self.root, "show", live + ":releases.sql"))
        _git(self.root, "add", "--", "releases.sql")
        self._app("check", "--rebuild")
        with tempfile.TemporaryDirectory() as tmp:
            source_db = Path(tmp, "source.db")
            source_db.write_bytes(_git(self.root, "show", self.state["source"] + ":releases.db"))
            final = self._queue(source_db)
            conn = connect(str(source_db), readonly=True)
            try:
                floor = 0
                if self.state.get("anchor"):
                    row = conn.execute("SELECT id FROM op_receipts WHERE txn_id = ?",
                                       (self.state["anchor"],)).fetchone()
                    if row is None:
                        raise ContractError("checkpoint cannot replay this wake onto a moved development: "
                                            "its start receipt is missing from the wake's ledger")
                    floor = row[0]
                receipts = conn.execute("SELECT op, target_gid FROM op_receipts WHERE id > ? ORDER BY id",
                                        (floor,)).fetchall()
            finally:
                conn.close()
        plan = []
        for op, target in receipts:
            match = re.fullmatch(r"GH-(\d+)", target or "")
            kind = op[4:] if op.startswith("jog-") else None
            if not match or (kind != "lease" and kind not in self.replay_statuses):
                # jog-reconcile is a global orphan scan: replayed against another ledger it can
                # reset rows this wake never touched, so it is a stop, never a replay.
                raise ContractError("checkpoint cannot replay this wake onto a moved development: "
                                    "it wrote %s %s" % (op, target))
            plan.append((kind, match.group(1)))
        touched = sorted({gh for _, gh in plan}, key=int)
        db = Path(self.root, "releases.db")
        remote = self._queue(db)
        start = self.state.get("queue") or {}
        overlap = [gh for gh in touched if remote.get(gh) != start.get(gh)]
        if overlap:
            raise ContractError("development changed the same Jog queue row(s) as this wake: "
                                + ", ".join("GH-" + gh for gh in overlap))
        last_status = {gh: i for i, (kind, gh) in enumerate(plan) if kind != "lease"}
        for i, (kind, gh) in enumerate(plan):
            try:
                if kind == "lease":
                    jog_acquire_lease(self.root, int(gh), os.getpid())
                else:
                    reason = (final.get(gh) or [None, None, None])[2] if last_status[gh] == i else None
                    jog_set_status(self.root, int(gh), kind, failure_reason=reason)
            except SystemExit as exc:
                raise ContractError("canonical writer refused the replay of jog-%s GH-%s (exit %s)"
                                    % (kind, gh, exc.code)) from exc
        after = self._queue(db)
        wrong = [gh for gh in touched if after.get(gh) != final.get(gh)]
        wrong += [gh for gh, row in remote.items() if gh not in touched and after.get(gh) != row]
        if wrong:
            raise ContractError("checkpoint replay did not reproduce the wake's queue state: "
                                + ", ".join("GH-" + gh for gh in sorted(wrong, key=int)))

    def message(self):
        return "jog: publish wake checkpoint " + self.state["base"]


def validate_checkpoint_options(args, target):
    """Share existing live option checks with explicit-target readiness."""
    checkpoint = getattr(args, "checkpoint_root", None)
    if not checkpoint:
        return
    if (not args.max_tasks or args.max_tasks < 1 or getattr(args, "simulate", False)
            or (getattr(args, "executor", "marathon") or "marathon") != "marathon"):
        raise ContractError("--checkpoint-root requires positive --max-tasks and the real Marathon executor")
    if os.path.realpath(checkpoint) == os.path.realpath(target):
        raise ContractError("publication and execution clones must be distinct")


def _dry_run_preflight(target, gh_num):
    """GH-1426: preflight's own --dry-run for one queued item against the execution clone, as the
    live call runs it (cwd + SWARM_PREFLIGHT_ROOT pinned, explicit never-created --out). It writes
    no Jog state; preflight's target-side effects (fetch, transient ref worktree, contract command
    probes) are the same as an operator's manual `swarm-preflight.sh --dry-run`."""
    preflight_py = _resolve_preflight_py(target)
    if not os.path.isfile(preflight_py):
        return 2, f"not evaluated — swarm_preflight not found at {preflight_py}"
    argv = [sys.executable, preflight_py, "--gh-issue", str(gh_num)]
    label = ""
    doc_path = find_issue_doc(target, gh_num)
    if doc_path and "/PROJECT/1-INBOX/" in doc_path:
        # A live run promotes a 1-INBOX doc before preflight; dry-run must not. Evaluate the doc in
        # place only when preflight's own frontmatter reader yields the same issue (plan QA r2).
        from swarm_preflight import doc_frontmatter_issue
        if str(doc_frontmatter_issue(doc_path) or "") != str(gh_num):
            return 2, (f"not evaluated — 1-INBOX doc {os.path.relpath(doc_path, target)} has no numeric "
                    f"gh_issue: {gh_num}, so readiness cannot be evaluated before promotion")
        probes, reason = promotion_probes(target, doc_path)
        if not probes:
            return 2, "unreviewed-probe-contract: " + (reason or "no valid probes in unattended mode")
        argv = [sys.executable, preflight_py, "--project-doc", doc_path]
        label = " (1-INBOX doc; live run promotes it first)"
    out_dir = os.path.join(tempfile.gettempdir(), f"jog-dry-run-preflight-gh{gh_num}-{os.getpid()}")
    proc = subprocess.run(argv + ["--dry-run", "--out", out_dir], cwd=target, capture_output=True,
                          text=True, env={**os.environ, "SWARM_PREFLIGHT_ROOT": target,
                                          "PYTHONDONTWRITEBYTECODE": "1"})
    return proc.returncode, _preflight_summary(proc) + label


def _jog_result_identity(receipt, gh_num, execution_id):
    if str(receipt.get("issue")) != str(gh_num) or receipt.get("execution_id") != execution_id:
        raise ContractError("result receipt does not match the selected issue/execution")


def _jog_set_aside_stale_result(path):
    """Keep, never delete: a receipt already at this execution's result path was not written by the
    drive about to start (ordinal execution ids can reuse a path), so move it out of the way. After
    the drive returns, a file at `path` can then only have been written by that drive (GH-1633)."""
    # Only a regular file (or a link to one) is a receipt; anything else, such as a directory, stays in
    # place so Marathon's own invalid-result-path refusal still fires.
    if os.path.isfile(path):
        os.replace(path, f"{path}.prior-{time.time_ns()}")


def _jog_projected_receipt(root, gh_num, gid, prior_executions, status, outcome):
    """(latest execution record, its receipt) for the execution just projected, else None.

    Only the one execution this wake just ran counts, and its receipt must load and match the
    selected issue and execution id; anything else is a shared stop for the caller."""
    try:
        executions = jog_load_state(root, gid).get("executions") or []
        latest = executions[-1] if executions else {}
        if (len(executions) != prior_executions + 1 or latest.get("status") != status
                or latest.get("outcome") != outcome):
            return None
        receipt = load_marathon_result(_ledger_abs_path(root, gid, latest.get("result_path")))
        _jog_result_identity(receipt, gh_num, latest.get("execution_id"))
    except (ContractError, OSError, TypeError, ValueError, AttributeError):
        return None
    # The receipt on disk must still be the one Jog projected: it recorded the outcome and reason at
    # projection time, so a file rewritten afterwards cannot reclassify the execution (GH-1633).
    if latest.get("reason") != receipt.get("reason"):
        return None
    return latest, receipt


def _jog_no_gate_no_pr(receipt):
    """True only for a receipt that EXPLICITLY records no gate run and no PR, and a real clone path.

    MACHINE-CONTRACTS.md: PR fields are all-null when no PR exists and the gate block carries an
    explicit null exit when it never ran. An absent block or key, an empty `{}`, a falsey number such as 0,
    or an empty clone path is a partial receipt and is never read as task-local."""
    gate, pr, repo = receipt.get("gate"), receipt.get("pr"), receipt.get("target_repo")
    if not all(isinstance(block, dict) for block in (gate, pr, repo)):
        return False
    return (gate.get("result") == "not-run" and "exit" in gate and gate["exit"] is None
            and all(key in pr and pr[key] is None for key in ("number", "url", "state"))
            and isinstance(repo.get("path"), str) and bool(repo["path"].strip()))


def _jog_receipt_is_current(root, gid, latest, drive_exit):
    """True when the receipt at this execution's result path was written by the drive this wake just ran.

    Execution ids are ordinal and a reused output directory can still hold an older receipt, and
    Marathon keeps its exit status when writing the new receipt fails. So the drive's own exit status
    must be the expected one AND the receipt file must be newer than the dispatch instant Jog recorded
    (older files at the path are also set aside before dispatch by `_jog_set_aside_stale_result`)."""
    dispatched = latest.get("dispatched_epoch")
    try:
        written = os.stat(_ledger_abs_path(root, gid, latest.get("result_path"))).st_mtime
    except (OSError, TypeError, ValueError):
        return False
    return not (latest.get("drive_exit") != drive_exit or isinstance(dispatched, bool)
                or not isinstance(dispatched, (int, float)) or written < dispatched)


def _jog_review_cap_stalled(root, target, gh_num, gid, prior_executions):
    """Reason when the execution just projected stalled at its reviewer round cap, else None.

    Operator decision (#1610, 2026-11-26): an identity-matched, current `cap-stalled` receipt
    (escalated, exit 4, gate not run, no PR, same execution clone) is a task-local outcome: the row stays
    `failed` with its reason and receipt, is never retried by the wake, and the next ready row starts.
    Anything else stays a shared stop."""
    found = _jog_projected_receipt(root, gh_num, gid, prior_executions, "projected-failed", "escalated")
    if not found:
        return None
    latest, receipt = found
    if not _jog_receipt_is_current(root, gid, latest, 4):
        return None
    if (receipt.get("outcome") != "escalated" or receipt.get("reason") != "cap-stalled"
            or receipt.get("exit_code") != 4 or receipt.get("approval_preserved")
            or not _jog_no_gate_no_pr(receipt)
            or os.path.realpath((receipt.get("target_repo") or {}).get("path") or "")
            != os.path.realpath(target)):
        return None
    return f"{receipt['reason']}, exit 4; result: {latest.get('result_path')}"


def _jog_lane_exhausted(root, target, gh_num, gid, prior_executions):
    """Reason when the execution just projected was refused at its native lane-attempt cap, else None.

    Fail closed: only a valid, identity-matched receipt written after this execution was dispatched, by
    Marathon parking the lane at its cap BEFORE any worker was dispatched (the drive itself exited 8,
    attempt count at the cap, gate not run, no PR), is task-local. The row stays parked with its receipt
    and native history untouched; it is never pending again, so it cannot be selected twice."""
    found = _jog_projected_receipt(root, gh_num, gid, prior_executions, "projected-parked", "parked")
    if not found:
        return None
    latest, receipt = found
    attempt = receipt.get("attempt") or {}
    count, cap = attempt.get("count"), attempt.get("max")
    if not _jog_receipt_is_current(root, gid, latest, 8):
        return None
    if (receipt.get("outcome") != "parked" or receipt.get("reason") != "lane parked at the attempt cap"
            or receipt.get("exit_code") != 8 or receipt.get("approval_preserved")
            or not all(isinstance(n, int) and not isinstance(n, bool) for n in (count, cap))
            or count < cap
            or not _jog_no_gate_no_pr(receipt)
            or os.path.realpath((receipt.get("target_repo") or {}).get("path") or "")
            != os.path.realpath(target)):
        return None
    return f"{receipt['reason']}, attempts {count}/{cap}; result: {latest.get('result_path')}"


def _jog_task_local_failure(root, target, gh_num, gid, prior_executions):
    """Reason when the execution just projected failed only because its own gate ran red, else None.

    Fail closed: anything but a valid, identity-matched `pre-advance-failed` receipt whose gate
    ran and exited nonzero (never the resource guard's 108) is treated as a shared stop."""
    found = _jog_projected_receipt(root, gh_num, gid, prior_executions, "projected-failed", "escalated")
    if not found:
        return None
    latest, receipt = found
    from marathon_drive import GATE_GUARD_KILL_EXIT
    gate = receipt.get("gate") or {}
    gate_exit = gate.get("exit")
    if (receipt.get("outcome") != "escalated" or receipt.get("reason") != "pre-advance-failed"
            or receipt.get("exit_code") != 5 or gate.get("result") != "red"
            or not isinstance(gate_exit, int) or isinstance(gate_exit, bool)
            or gate_exit in (0, GATE_GUARD_KILL_EXIT) or receipt.get("approval_preserved")
            or os.path.realpath((receipt.get("target_repo") or {}).get("path") or "")
            != os.path.realpath(target)):
        return None
    return f"{receipt['reason']}, gate exit {gate_exit}; result: {latest.get('result_path')}"


def _jog_process(argv, *, deadline=None, **kwargs):
    if deadline is None:
        return subprocess.run(argv, **kwargs)
    from proc_group import run_bounded
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise ContractError("supervision dispatch deadline reached; no further process started")
    captured = kwargs.pop("capture_output", False)
    kwargs.pop("text", None)
    result = run_bounded(argv, timeout=remaining, **kwargs)
    if not captured:
        print(result.stdout, end="")
        print(result.stderr, end="", file=sys.stderr)
    if result.timed_out:
        raise ContractError("supervision deadline reached; owned process group stopped; result requires recovery")
    return subprocess.CompletedProcess(argv, result.rc, result.stdout, result.stderr)


def _jog_align_target(target):
    lock = JogSupervisorLock(target, conservative=True)
    lock.acquire()
    try:
        if len(_git(target, "worktree", "list", "--porcelain").decode().split("worktree ")) != 2:
            raise ContractError("execution clone has dependent worktrees; alignment held")
        if _git(target, "status", "--porcelain=v1", "--untracked-files=no").strip():
            raise ContractError("execution clone has tracked changes; preserve them before alignment")
        attached = subprocess.run(["git", "-C", target, "symbolic-ref", "-q", "HEAD"],
                                  capture_output=True, text=True)
        if attached.returncode != 0:
            raise ContractError("execution clone has detached HEAD; preserve it on a branch before alignment")
        _git(target, "fetch", "origin", "development")
        base = _git(target, "rev-parse", "refs/remotes/origin/development").decode().strip()
        local = subprocess.run(["git", "-C", target, "rev-parse", "--verify", "refs/heads/development"],
                               capture_output=True, text=True)
        if local.returncode == 0:
            head = local.stdout.strip()
            ahead = _git(target, "rev-list", "--count", f"{base}..{head}").strip() != b"0"
            if ahead:
                preserved = f"jog-preserved-development-{head}"
                _git(target, "branch", "-m", "development", preserved)
                print(f"jog: preserved local development at {preserved}")
                _git(target, "switch", "--no-overwrite-ignore", "-c", "development", "--no-track", base)
            else:
                _git(target, "switch", "--no-overwrite-ignore", "development")
                _git(target, "merge", "--no-overwrite-ignore", "--ff-only", base)
        else:
            _git(target, "switch", "--no-overwrite-ignore", "-c", "development", "--no-track", base)
        if _git(target, "rev-parse", "HEAD").decode().strip() != base:
            raise ContractError("execution clone alignment did not reach fetched development")
        print(f"jog: execution clone aligned at {base}; other branches and untracked files retained")
    finally:
        lock.release()


def _jog_supervise_recover(root, target):
    lock = JogSupervisorLock(target, conservative=True)
    lock.acquire()
    try:
        conn = connect(os.path.join(root, "releases.db"), readonly=True)
        try:
            rows = conn.execute("SELECT gh_number, global_id, status, lease_pid FROM jog_queue "
                                "WHERE status IN ('running', 'pending') ORDER BY position, id").fetchall()
        finally:
            conn.close()
        for gh_num, gid, status, pid in rows:
            if status == "running" and pid:
                try:
                    os.kill(pid, 0)
                except ProcessLookupError:
                    pass
                else:
                    raise ContractError(f"GH-{gh_num} still has a live or stopped lease owner {pid}")
            resolved = jog_resolve_ledger_gid(root, gh_num) or gid
            state = jog_load_state(root, resolved)
            executions = state["executions"]
            if not executions:
                if status == "running":
                    jog_set_status(root, gh_num, "parked", failure_reason="supervision held: orphan lease without execution evidence")
                continue
            latest = executions[-1]
            if not isinstance(latest, dict) or state.get("gh_number") != gh_num:
                raise ContractError(f"GH-{gh_num} execution history identity is invalid")
            try:
                retries = latest.get("gate_retries") or []
                if not isinstance(retries, list) or any(not isinstance(entry, dict) for entry in retries):
                    raise ContractError("invalid gate retry history")
                publication = retries[-1] if retries else latest
                result_path = _ledger_abs_path(root, resolved, publication.get("result_path"))
                if not result_path:
                    raise ContractError("latest execution has no result path; explicit retry decision required")
                receipt = load_marathon_result(result_path)
                _jog_result_identity(receipt, gh_num, publication.get("execution_id"))
                if os.path.realpath(receipt.get("target_repo", {}).get("path") or "") != os.path.realpath(target):
                    raise ContractError("result receipt names a different execution target")
                if receipt.get("outcome") != "approved":
                    raise ContractError("latest execution is not approved; explicit retry decision required")
                invocation = load_marathon_invocation(os.path.join(
                    _ledger_abs_path(root, resolved, latest.get("packet_dir")) or "", "marathon-invocation.json"))
                if os.path.realpath(invocation["target_root"]) != os.path.realpath(target):
                    raise ContractError("recovery target differs from recorded invocation")
                _jog_resume_locked(root, gh_num)
                print(f"jog: recovered GH-{gh_num} without a new builder turn")
            except ContractError as exc:
                jog_set_status(root, gh_num, "parked", failure_reason=f"supervision held: {exc}")
                print(f"jog: GH-{gh_num} held: {exc}")
    finally:
        lock.release()


def jog_run_main(args=None):
    """Main execution loop for jog supervisor."""
    if args is None:
        parser = argparse.ArgumentParser(description="Jog serial execution runner")
        parser.add_argument("--root", default=None, help="repository root path")
        parser.add_argument("--target-root", help="disposable full execution clone")
        parser.add_argument("--auto-merge", action="store_true", help="auto-merge passing PRs")
        parser.add_argument("--builder", default="agy", help="builder turn-taker (agy, codex, aider)")
        parser.add_argument("--reviewer", default=None,
                            help="reviewer agent — REQUIRED with --executor marathon (the "
                                 "default executor; no default is selected; must differ from "
                                 "--builder)")
        parser.add_argument("--executor", choices=["relay", "marathon"], default="marathon",
                            help="per-task executor (GH-280 Phase 5): 'marathon' is the default — "
                                 "the reviewed one-phase driver via the structured contracts, "
                                 "requires --reviewer; 'relay' is the legacy rollback path kept "
                                 "for a documented compatibility window")
        parser.add_argument("--checkpoint-root", help="dedicated disposable publication clone; bounded serial run")
        parser.add_argument("--max-tasks", type=int, default=None, help="max tasks to process")
        parser.add_argument("--supervise-until", type=int, help="opt-in composed wake; absolute UTC epoch dispatch deadline")
        parser.add_argument("--simulate", action="store_true", help="simulate drive execution (test mode)")
        parser.add_argument("--dry-run", action="store_true", help="simulate queue run without mutations")
        args = parser.parse_args()

    # GH-280 Phase 5: marathon is the default executor. A namespace without an `executor`
    # attribute (programmatic callers) resolves to the same default as the CLI.
    executor = getattr(args, "executor", "marathon") or "marathon"
    simulate = getattr(args, "simulate", False)
    dry_run = getattr(args, "dry_run", False)
    until = getattr(args, "supervise_until", None)
    supervised = until is not None
    deadline = None
    if supervised:
        if not args.max_tasks or args.max_tasks < 1 or simulate or executor != "marathon":
            raise ContractError("--supervise-until requires positive --max-tasks and the real Marathon executor")
        if until <= time.time():
            raise ContractError("supervision deadline already expired; no work started")
        deadline = time.monotonic() + until - time.time()

    # Delivery 1 needs an explicit primary publication checkpoint before landing,
    # regardless of executor. Refuse before any supervisor state mutation.
    target_readiness = dry_run and bool(getattr(args, "target_root", None))
    if not simulate and (not dry_run or target_readiness) and getattr(args, "auto_merge", False):
        print(f"jog: {JOG_AUTO_MERGE_CHECKPOINT}", file=sys.stderr)
        sys.exit(2)

    # GH-280: reviewer/executor validation happens BEFORE the driver lock or any lease — an
    # invalid configuration must not mutate queue state at all. Bare preview and simulation
    # stay exempt; explicit-target readiness uses the same static route/binary checks.
    if executor == "marathon" and not simulate and (not dry_run or target_readiness):
        executor_error = validate_marathon_executor(args)
        if executor_error:
            print(f"jog: {executor_error}", file=sys.stderr)
            sys.exit(2)

    # GH-280 Phase 5: anything still on the relay machinery is legacy — explicit
    # `--executor relay` (THE documented rollback path) or `--simulate` (which stays on the
    # relay machinery by design). --dry-run dispatches nothing, so it stays silent.
    if not dry_run and (executor == "relay" or simulate):
        print(JOG_RELAY_DEPRECATION_NOTICE, file=sys.stderr)

    root = os.path.abspath(getattr(args, "root", None) or os.getcwd())
    db_path = os.path.join(root, "releases.db")

    if not os.path.exists(db_path):
        print(f"jog: releases.db not found at {db_path}", file=sys.stderr)
        sys.exit(1)

    # Dry-run writes no Jog ledger/queue/state and takes no Jog locks or leases.
    if getattr(args, "dry_run", False):
        print(f"jog: [dry-run] simulating queue execution (root: {root})")
        # GH-1426: with --target-root, validate the target without a primary pin, then check
        # admission and run preflight per item. Both may fetch in the execution clone.
        dry_target = getattr(args, "target_root", None)
        if dry_target:
            try:
                dry_target = _validate_execution_target(root, dry_target)
                validate_checkpoint_options(args, dry_target)
                if getattr(args, "checkpoint_root", None):
                    JogCheckpoint(root, args.checkpoint_root).check_publication()
            except (ContractError, OSError, subprocess.CalledProcessError) as exc:
                print(f"jog: [dry-run] live run would refuse preparation: {exc}", file=sys.stderr)
                sys.exit(2)
        if dry_target:
            print("jog: [dry-run] not verified: live provider capacity, gate environment/services, "
                  "primary/checkpoint remote freshness or checkpoint recovery eligibility")
        failed = False
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        try:
            if not _table_exists(conn, "jog_queue"):
                print("jog: [dry-run] queue is empty (not initialized).")
                return
            rows = conn.execute(
                "SELECT gh_number, position, attempt_count FROM jog_queue WHERE status = 'pending' ORDER BY position ASC"
            ).fetchall()
            if not rows:
                print("jog: [dry-run] queue is empty (0 pending items).")
                return
            max_t = getattr(args, "max_tasks", None)
            limit_str = f" (capped at {max_t})" if max_t is not None else ""
            print(f"jog: [dry-run] would process {len(rows)} pending item(s){limit_str}:")
            for idx, r in enumerate(rows):
                if max_t is not None and idx >= max_t:
                    break
                gh_num = r["gh_number"]
                print(f"  {r['position']}. GH-{gh_num} (builder={args.builder}, auto_merge={args.auto_merge})")
                if dry_target:
                    refusal = hold_refusal(dry_target, gh_num) or stale_evidence_refusal(
                        dry_target, gh_num, deadline=deadline,
                    )
                    if refusal:
                        print(f"     {refusal}")
                        failed = True
                        continue
                    status, summary = _dry_run_preflight(dry_target, gh_num)
                    print(f"     preflight: {summary}")
                    failed = failed or status != 0
        finally:
            conn.close()
        if failed:
            sys.exit(2)
        return

    _require_jog_primary(root)
    try:
        target = _execution_root(root, getattr(args, "target_root", None))
    except (ContractError, OSError, subprocess.CalledProcessError) as exc:
        print(f"jog: {exc}", file=sys.stderr)
        sys.exit(2)
    checkpoint_root = getattr(args, "checkpoint_root", None)
    try:
        validate_checkpoint_options(args, target)
    except ContractError as exc:
        print(f"jog: {exc}", file=sys.stderr)
        sys.exit(2)
    supervisor_lock = JogSupervisorLock(root, conservative=supervised)
    supervisor_lock.acquire()

    def _cleanup():
        supervisor_lock.release()

    atexit.register(_cleanup)

    def _signal_handler(signum, frame):
        print("\njog: interrupted by signal; cleaning up leases and locks.", file=sys.stderr)
        sys.exit(130)

    signal.signal(signal.SIGINT, _signal_handler)
    signal.signal(signal.SIGTERM, _signal_handler)

    checkpoint = None
    try:
        if checkpoint_root:
            try:
                checkpoint = JogCheckpoint(root, checkpoint_root)
                recover = (lambda: _jog_supervise_recover(root, target)) if supervised else None
                started = checkpoint.begin(recover=recover)
                if supervised and not started:
                    started = checkpoint.begin(recover=recover)
            except ContractError as exc:
                # GH-1453: a checkpoint stop is a message and exit 2, never a traceback.
                print(f"jog: checkpoint held: {exc}", file=sys.stderr)
                sys.exit(2)
            if not started:
                checkpoint = None
                return
        if supervised:
            _jog_supervise_recover(root, target)
        # Reconcile orphan leases via perform_write on startup
        reconciled = jog_reconcile_orphan_leases(root)
        if reconciled:
            print(f"jog: reconciled orphan lease(s) for: {', '.join('GH-%d' % n for n in reconciled)}")
            if executor == "marathon" and not simulate:
                # GH-280 cold start: a dispatched Marathon execution on a crashed row is
                # reconciled from its durable result BEFORE the loop can lease and refire.
                jog_reconcile_cold_start(root, reconciled)

        tasks_processed = 0
        deferred_stop = None  # GH-1727: a HoldDeferred that stopped this wake before any lease
        while True:
            if deadline is not None and time.monotonic() >= deadline:
                print("jog: stopped at supervision dispatch deadline; publication/cleanup retain their own clocks")
                break
            if args.max_tasks is not None and tasks_processed >= args.max_tasks:
                print(f"jog: reached max-tasks limit ({args.max_tasks}); pausing queue.")
                break

            # Query next pending task
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            try:
                _ensure_jog_schema(conn)
                row = conn.execute(
                    """SELECT id, global_id, gh_number, position, attempt_count
                       FROM jog_queue
                       WHERE status = 'pending'
                       ORDER BY position ASC, id ASC
                       LIMIT 1"""
                ).fetchone()
            finally:
                conn.close()

            if not row:
                print("jog: no pending tasks; held outcomes remain below." if supervised
                      else "jog: queue complete (0 pending tasks).")
                break

            if supervised:
                _jog_align_target(target)
                _validate_execution_target(root, target)
            elif checkpoint:
                # A previous lane stays on its branch. Start the next scheduled task
                # from the prepared base so Marathon owns branch selection and PR creation.
                runner_lock = JogSupervisorLock(target)
                runner_lock.acquire()
                try:
                    branch = _git(target, "symbolic-ref", "--short", "HEAD").decode().strip()
                    if _git(target, "status", "--porcelain=v1", "--untracked-files=all").strip():
                        raise ContractError("checkpoint execution clone is dirty; preserve it before dispatch")
                    if branch != "development":
                        _git(target, "switch", "development")
                finally:
                    runner_lock.release()

            gh_num = row["gh_number"]
            att = row["attempt_count"] + 1

            # GH-1476 (holds only): a hold in the issue or capture, or unfinished work it comes
            # after, refuses BEFORE the lease (no attempt), promotion and any execution record.
            # --simulate starts no worker, so it is not gated. GH-1664: so does stale cited evidence.
            held = None if simulate else (hold_refusal(target, gh_num)
                                          or stale_evidence_refusal(target, gh_num, deadline=deadline))
            if isinstance(held, HoldDeferred):  # GH-1727: no park, no lease, no count; stop the wake
                print(f"jog: GH-{gh_num} not started: {held}", file=sys.stderr)
                deferred_stop = held
                break
            if held:
                print(f"jog: GH-{gh_num} not started: {held}; parking item.")
                jog_set_status(root, gh_num, "parked", failure_reason=held)
                if checkpoint or supervised:
                    tasks_processed += 1
                if checkpoint:
                    break
                continue

            # Acquire lease via perform_write
            jog_acquire_lease(root, gh_num, os.getpid(),
                              expected_global_id=row["global_id"] if supervised else None)
            if checkpoint or supervised:
                tasks_processed += 1

            print(f"\n{'=' * 60}")
            print(f"jog: processing GH-{gh_num} (attempt {att}) at position {row['position']}")
            print(f"{'=' * 60}")

            doc_path, err = _jog_promote_if_inbox(root, target, gh_num)
            if err:
                print(f"jog: contract promotion failed: {err}")
                jog_set_status(root, gh_num, "parked", failure_reason=err)
                if checkpoint:
                    break
                continue

            # GH-280 Phase 5: the DEFAULT Marathon executor — Jog leases the row, delegates
            # execution to the reviewed one-phase driver through the structured contracts, and
            # projects the receipt's outcome. No Tick seeding, relay rendering, branch choice,
            # gate, or PR discovery happens here; the legacy relay path below is reached only
            # via --executor relay or --simulate during the compatibility window.
            if executor == "marathon" and not simulate:
                ledger_gid = jog_resolve_ledger_gid(root, gh_num) or row["global_id"]
                prior_executions = len(jog_load_state(root, ledger_gid).get("executions") or [])
                action, reason = run_marathon_phase(
                    root, gh_num, ledger_gid,
                    builder=args.builder, reviewer=args.reviewer,
                    mode="retry-build" if row["attempt_count"] else "run",
                    auto_merge=getattr(args, "auto_merge", False), target_root=target,
                    **({"deadline": deadline} if supervised else {}))
                jog_set_status(root, gh_num, action, failure_reason=reason)
                if action == "completed":
                    if not checkpoint and not supervised:
                        tasks_processed += 1
                    continue
                if (checkpoint or supervised) and action == "parked":
                    # Only the execution just projected may authorize independent work.
                    # Earlier approved results must not mask a failed latest attempt.
                    executions = jog_load_state(root, ledger_gid).get("executions") or []
                    latest = executions[-1] if executions else {}
                    if (len(executions) == prior_executions + 1
                            and latest.get("status") == "projected-parked"
                            and latest.get("committed_receipt") and latest.get("published_head")):
                        try:
                            result = load_marathon_result(_ledger_abs_path(root, ledger_gid, latest.get("result_path")))
                        except ContractError as exc:
                            jog_set_status(root, gh_num, "parked", failure_reason=f"continuation refused: {exc}")
                            print(f"jog: continuation refused: {exc}", file=sys.stderr)
                            break
                        if result.get("outcome") == "approved" and (result.get("pr") or {}).get("number"):
                            print(f"jog: GH-{gh_num} published awaiting approval; continuing independent pending work.")
                            continue
                    exhausted = supervised and _jog_lane_exhausted(
                        root, target, gh_num, ledger_gid, prior_executions)
                    if exhausted:
                        print(f"jog: GH-{gh_num} lane exhausted ({exhausted}); retained parked without "
                              "retry; continuing independent pending work.")
                        continue
                if action == "failed":
                    local = supervised and (
                        _jog_task_local_failure(root, target, gh_num, ledger_gid, prior_executions)
                        or _jog_review_cap_stalled(root, target, gh_num, ledger_gid, prior_executions))
                    if local:
                        print(f"jog: GH-{gh_num} failed task-locally ({local}); retained without "
                              "retry; continuing independent pending work.")
                        continue
                    print("jog: stopping queue execution on task failure.")
                else:
                    # GH-1426: a park is not always a landing boundary (preflight refusal, invalid
                    # invocation, unpublished receipt); the reason says which one it was.
                    print(f"jog: advancing halted: GH-{gh_num} parked — {reason}")
                break

            # Swarm Preflight check
            preflight_py = os.path.join(target, "utils", "py", "swarm_preflight.py")
            if os.path.isfile(preflight_py) and not getattr(args, "simulate", False):
                pf_res = subprocess.run(
                    # swarm_preflight.py has no --root flag (it resolves the repo from cwd,
                    # which this subprocess already pins below); passing one is a usage error
                    # that parked every queue item on the first real run.
                    [sys.executable, preflight_py, "--gh-issue", str(gh_num)],
                    cwd=target,
                    capture_output=True,
                    text=True,
                    env={**os.environ, "SWARM_PREFLIGHT_ROOT": target},  # GH-1098 A1
                )
                if pf_res.returncode == 4:
                    print(f"jog: GH-{gh_num} preflight reported already-landed (auto-dropping).")
                    jog_set_status(root, gh_num, "completed", failure_reason="preflight: already-landed")
                    tasks_processed += 1
                    continue
                elif pf_res.returncode != 0:
                    summary = _preflight_summary(pf_res)  # GH-1426
                    print(f"jog: GH-{gh_num} preflight failed (exit {pf_res.returncode}): {summary}; parking item.")
                    jog_set_status(root, gh_num, "parked",
                                   failure_reason=f"preflight-refused (exit {pf_res.returncode}): {summary}")
                    continue

            # Execute single-phase drive, retaining the same lane-ledger invariant.
            ledger_before = _ledger_bytes(target)
            drive_rc = run_single_phase_drive(
                target,
                gh_num,
                builder=args.builder,
                reviewer=args.reviewer,
                simulate=getattr(args, "simulate", False),
            )

            if _ledger_bytes(target) != ledger_before:
                print("jog: execution changed the clone's releases artifacts; preserve and reconcile before continuing",
                      file=sys.stderr)
                drive_rc = 2
            if drive_rc != 0:
                print(f"jog: drive execution failed for GH-{gh_num} (exit {drive_rc}).")
                jog_set_status(root, gh_num, "failed", failure_reason=f"drive failed (exit {drive_rc})")
                print("jog: stopping queue execution on task failure.")
                break

            # Real legacy execution needs the same primary publication checkpoint as
            # Marathon. A TTY merge prompt cannot establish that durability boundary.
            if not getattr(args, "simulate", False):
                landed, status, reason = False, "parked", JOG_AUTO_MERGE_CHECKPOINT
            else:
                landed, status, reason = handle_landing_boundary(
                    target, gh_num, auto_merge=args.auto_merge, reviewer=args.reviewer,
                    simulate=True)
            jog_set_status(root, gh_num, status, failure_reason=reason)

            if landed:
                tasks_processed += 1
            else:
                print("jog: advancing halted at landing boundary.")
                break

        if supervised:
            conn = connect(db_path, readonly=True)
            try:
                for gh_num, status, reason in conn.execute(
                        "SELECT gh_number, status, failure_reason FROM jog_queue "
                        "WHERE status IN ('parked', 'failed', 'running') ORDER BY gh_number"):
                    print(f"jog: GH-{gh_num} {status}: {reason or 'execution owner/result unresolved'}")
            finally:
                conn.close()
        if checkpoint:
            try:
                checkpoint.finish()
            except ContractError as exc:
                print(f"jog: checkpoint held: {exc}", file=sys.stderr)
                sys.exit(2)
        if deferred_stop:  # after finish(): earlier owned work publishes; a publication stop wins above
            detail = deferred_stop[len(_DEFER_PREFIX):]
            print(f"jog: {'checkpoint ' if checkpoint else ''}held: hold check deferred: {detail}", file=sys.stderr)
            sys.exit(2)
    finally:
        _cleanup()


if __name__ == "__main__":
    try:
        jog_run_main()
    except ContractError as exc:
        print(f"jog: held: {exc}", file=sys.stderr)
        sys.exit(2)
