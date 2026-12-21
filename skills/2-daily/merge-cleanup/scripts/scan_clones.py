#!/usr/bin/env python3
"""scan_clones.py — Discover and inspect Git checkouts, worktrees, and clones.

Strictly follows WORKTREE-SAFETY.md:
- Component-aware containment checking (safe roots vs protected roots).
- Differentiates linked worktrees (.git is a file) from standalone clones (.git is a directory).
- Verifies active locks (.git/relay-driver.lock), active processes, git status, stashes, and unpushed refs.
"""

import os
import re
import sys
import json
import subprocess
import shutil
import signal
import stat
import tempfile
import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

# GH-534 A.1: this list is the SAME list WORKTREE-SAFETY.md §16.1 shows as `SAFE_ROOTS`, and a
# test pins the parity. `~/marathon-clones` is where /start-task, /jog and the marathon flows
# create task clones (skills/3-weekly/10days, skills/2-daily/marathon-triage); leaving it out meant the one
# directory the repo's own workflow fills was the one this skill could never clean.
DEFAULT_SAFE_ROOTS = [
    Path.home() / "Documents" / "GH Repos",
    Path.home() / "agent-workspaces",
    Path.home() / "Documents" / "agent-workspaces",
    Path.home() / "marathon-clones",
]

# Optional test seams. Production callers never set these; fixtures use them to substitute a
# stub `gh` / `lsof` / `tick` without patching module internals (the same shape as
# RELEASES_GH_BIN in releases_app.py).
GH_BIN_ENV = "MERGE_CLEANUP_GH_BIN"
LSOF_BIN_ENV = "MERGE_CLEANUP_LSOF_BIN"
TICK_BIN_ENV = "MERGE_CLEANUP_TICK_BIN"
LSOF_TIMEOUT_S = 10 if sys.platform == "darwin" else 120
# A stalled mount can block every path. Remember failures only for this CLI process.
_timed_out_lsof = set()

DEFAULT_NEVER_DELETE = {
    Path.home(),
    Path.home() / "Documents",
    Path.home() / "Desktop",
    Path.home() / "Downloads",
    Path("/"),
    Path("/System"),
    Path("/usr"),
    Path("/Library"),
}


def sibling_root(primary: Path) -> Optional[Path]:
    """GH-722: the primary's parent folder, where start-task's GH-970 rule puts task clones; None
    when that parent is a NEVER_DELETE root, or contains one (GH-1308: a primary at /Users/X made
    /Users, and so all of $HOME, a safe root), which must never become a scan or safe root."""
    parent = primary.resolve().parent
    never = {r.resolve() for r in DEFAULT_NEVER_DELETE if r.exists()}
    if parent in never or any(_within(r, parent) for r in never):
        return None
    return parent


def primary_safe_roots(primary: Path) -> List[Path]:
    """GH-1193/GH-722: DEFAULT_SAFE_ROOTS plus the primary's parent folder (unless NEVER_DELETE).
    inspect_checkout grants the parent only to checkouts with the primary's origin."""
    parent = sibling_root(primary)
    return DEFAULT_SAFE_ROOTS + [parent] if parent else list(DEFAULT_SAFE_ROOTS)


def default_scan_roots(primary: Path) -> Tuple[List[Path], Optional[Path], str]:
    """GH-722: roots for a scan without --root, the sibling root to origin-filter (None when it is
    NEVER_DELETE or already a default root), and the header line naming what was scanned."""
    parent = sibling_root(primary)
    defaults = {r.resolve() for r in DEFAULT_SAFE_ROOTS if r.exists()}
    sib = parent if parent and parent not in defaults else None
    roots = DEFAULT_SAFE_ROOTS + ([sib] if sib else [])
    line = "Scanned roots: " + ", ".join(str(r) for r in roots)
    if sib:
        line += f" (only checkouts with the primary's origin from {sib})"
    elif parent is None:
        line += f" (skipped {primary.resolve().parent}: NEVER_DELETE root)"
    return roots, sib, line


def standalone_scan_roots(primary: Path) -> Tuple[List[Path], Optional[Path], str]:
    """GH-1662: the scan roots for `--standalone` without --root. Only the primary's parent folder, always
    through the origin filter (even when it is also a default root), and only when `sibling_root` allows it;
    the fixed original-operator roots are not scanned. Same return shape as `default_scan_roots`."""
    parent = sibling_root(primary)
    if parent is None:
        return [], None, (f"Scanned roots: none (standalone: {primary.resolve().parent} is a NEVER_DELETE root; "
                          "pass --root to scan elsewhere)")
    return [parent], parent, (f"Scanned roots: {parent} (standalone: only checkouts with the primary's origin; "
                              "the fixed default roots are not scanned)")


def _within(child: Path, parent: Path) -> bool:
    """True only if child is STRICTLY inside parent (rejects child == parent)."""
    if child == parent:
        return False
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def is_safe_deletable_path(path: Path, safe_roots: Optional[List[Path]] = None, never_delete: Optional[set] = None) -> Tuple[bool, str]:
    """Verifies that a path is safe to delete according to WORKTREE-SAFETY.md §16.1."""
    if safe_roots is None:
        safe_roots = DEFAULT_SAFE_ROOTS
    if never_delete is None:
        never_delete = DEFAULT_NEVER_DELETE

    try:
        p = path.resolve()
    except Exception as exc:
        return False, f"Failed to resolve path: {exc}"

    resolved_never_delete = {r.resolve() for r in never_delete if r.exists()}
    if p in resolved_never_delete:
        return False, f"Refusing: path is in NEVER_DELETE protected roots ({p})"

    resolved_safe_roots = [r.resolve() for r in safe_roots if r.exists()]
    if not any(_within(p, r) for r in resolved_safe_roots):
        return False, f"Refusing: path is not strictly within SAFE_ROOTS ({p})"

    return True, "OK"


def run_git(cwd: Path, args: List[str], timeout: Optional[float] = None, env=None) -> subprocess.CompletedProcess:
    """Runs a git command in the target directory.

    Callers treat a non-zero return code as "git said no". A git that cannot be LAUNCHED at all
    (missing binary, unreadable cwd, OS refusal) is the same answer as far as they are concerned,
    so it is reported the same way rather than escaping as an exception (R1-F5).

    `timeout` is additive (GH-623) and defaults to None = unbounded, so every existing scan and
    ledger caller keeps today's behavior; network call sites pass a finite value (see
    merge_cleanup._net_git). A timeout is reported as a non-zero exit — the same "git said no"
    shape — never as an exception.

    A bounded call runs in its own process group and the WHOLE group is ended on expiry: a push's
    pre-push hook (and the gate it runs) are git's children, and killing git alone left them
    running after merge-cleanup had already reported failure (PR #880 review, P1).
    """
    argv = ["git", "-C", str(cwd)] + args
    env_kwargs = {"env": env} if env is not None else {}
    try:
        if timeout is None:
            return subprocess.run(argv, capture_output=True, text=True, check=False, **env_kwargs)
        proc = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                start_new_session=True, **env_kwargs)
    except OSError as exc:
        return subprocess.CompletedProcess(args=args, returncode=127, stdout="", stderr=f"{exc}")
    try:
        out, err = proc.communicate(timeout=timeout)
        return subprocess.CompletedProcess(args=args, returncode=proc.returncode, stdout=out, stderr=err)
    except BaseException as exc:
        # Its own session means a terminal Ctrl-C no longer reaches git, so an interrupt (or any other
        # escape) must end the group too before it propagates, or a cancelled push still lands.
        _kill_group(proc.pid)
        if not isinstance(exc, subprocess.TimeoutExpired):
            raise
        try:
            proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            pass
        return subprocess.CompletedProcess(args=args, returncode=124, stdout="",
                                           stderr=f"timed out after {timeout}s: git {' '.join(args)}")


def _kill_group(pgid: int, grace: float = 5.0) -> None:
    """TERM the group, wait out a grace window, then KILL. Same sequence as utils/py/proc_group.py
    kill_existing, which this skill does not import: it ships standalone (Deployed Skills), and
    .xyz/ installs vendored before utils/ was mirrored carry no utils/py/proc_group.py."""
    try:
        os.killpg(pgid, signal.SIGTERM)
    except OSError:
        return
    deadline = time.monotonic() + grace
    while time.monotonic() < deadline:
        try:
            os.killpg(pgid, 0)
        except OSError:
            return
        time.sleep(0.1)
    try:
        os.killpg(pgid, signal.SIGKILL)
    except OSError:
        pass


def is_pid_alive(pid: int) -> bool:
    """Checks if a process ID is currently alive."""
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def inspect_driver_lock(repo_path: Path) -> Dict[str, Any]:
    """Inspects .git/relay-driver.lock or .relay-driver.lock."""
    lock_candidates = [
        repo_path / ".git" / "relay-driver.lock",
        repo_path / ".relay-driver.lock",
    ]
    # In a linked worktree, .git is a file, so .git/relay-driver.lock doesn't exist directly,
    # but the parent common dir might have one.
    git_file = repo_path / ".git"
    if git_file.is_file():
        res = run_git(repo_path, ["rev-parse", "--git-common-dir"])
        if res.returncode == 0 and res.stdout.strip():
            common_dir = Path(res.stdout.strip())
            if not common_dir.is_absolute():
                common_dir = (repo_path / common_dir).resolve()
            lock_candidates.append(common_dir / "relay-driver.lock")

    for lock in lock_candidates:
        if lock.is_file() or lock.is_dir():
            try:
                content = (lock / "pid" if lock.is_dir() else lock).read_text().strip()
                pid = None
                for line in content.splitlines():
                    if line.startswith("pid="):
                        try:
                            pid = int(line.split("=", 1)[1])
                        except ValueError:
                            pass
                    elif line.isdigit():
                        pid = int(line)
                
                alive = is_pid_alive(pid) if pid else True
                return {
                    "locked": True,
                    "lock_path": str(lock),
                    "pid": pid,
                    "alive": alive,
                    "content": content
                }
            except Exception as exc:
                return {"locked": True, "lock_path": str(lock), "error": str(exc), "alive": True}

    return {"locked": False}


def coordination_root(repo_path: Path) -> Optional[Path]:
    """The checkout whose `.tick/` governs `repo_path`.

    A linked worktree's `.tick/` is its parent clone's: the event log lives beside the git
    common dir, so the worktree must be judged by the parent's claims. Returns None when git
    cannot answer — the caller treats that as an unverifiable session (fail closed).
    """
    res = run_git(repo_path, ["rev-parse", "--git-common-dir"])
    if res.returncode != 0 or not res.stdout.strip():
        return None
    common = Path(res.stdout.strip())
    if not common.is_absolute():
        common = (repo_path / common).resolve()
    return common.parent if common.name == ".git" else common


def _tick_binary() -> Optional[str]:
    """Resolve trusted installation/configuration, never the audited checkout's cwd."""
    override = os.environ.get(TICK_BIN_ENV)
    if override:
        return override
    explicit = os.environ.get("XYZ_HARNESS")
    if explicit:
        tick = Path(explicit).expanduser() / "bin" / "tick"
        if tick.is_absolute() and tick.is_file() and os.access(tick, os.X_OK):
            return str(tick)
    for parent in Path(__file__).resolve().parents:  # skills/<tier>/merge-cleanup/scripts/ (GH-744)
        own = parent / "bin" / "tick"
        if own.is_file() and os.access(own, os.X_OK):
            return str(own)
    # Same per-device contract as relay-xyz/find-harness.sh, without its caller/vendored
    # discovery: the audited tree must not supply the program judging its own claims.
    config_home = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    try:
        configured = (config_home / "xyz" / "harness").read_text().splitlines()[0]
        harness = Path(configured)
        tick = harness / "bin" / "tick"
        if configured and harness.is_absolute() and tick.is_file() and os.access(tick, os.X_OK):
            origin = run_git(harness, ["remote", "get-url", "origin"])
            if origin.returncode == 0 and re.fullmatch(
                r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)"
                r"HiQS-Labs/XYZ-forge(?:\.git)?/?", origin.stdout.strip(), re.I
            ):
                return str(tick)
    except (OSError, IndexError, ValueError):
        pass
    return shutil.which("tick")


def inspect_tick_claims(repo_path: Path) -> Dict[str, Any]:
    """GH-534 A.4: active-session evidence from the tick EVENT LOG, never from STATE.md.

    `.tick/STATE.md` is a derived snapshot written by `tick project`; a readable-but-stale or
    missing one proves nothing about current claims (and the old parser here matched the wrong
    "none" spelling anyway). The authoritative fold is exposed read-only by `tick claims --json`,
    run with TICK_REPO_ROOT pinned to the coordination root so the verb can never resolve a
    different repo from the CWD.

    Returns {"has_claims": bool, "verified": bool, "details": str, "claims": [...]}.
    `verified` False means the question could not be answered — the caller must PRESERVE.
    """
    coord = coordination_root(repo_path)
    if coord is None:
        return {"has_claims": False, "verified": False,
                "details": "cannot resolve the git common dir to locate .tick/"}
    tick_dir = coord / ".tick"
    if not tick_dir.exists():
        # No coordination root at all: nothing can be claimed here. (A `.tick/` that exists
        # but cannot be read is the verified=False case below, not this one.)
        return {"has_claims": False, "verified": True, "details": "no .tick/ coordination root", "claims": []}

    # A lock directory entry of ANY shape counts — `os.mkdir` locks are directories.
    locks_dir = tick_dir / "locks"
    if locks_dir.exists():
        try:
            locks = sorted(p.name for p in locks_dir.iterdir())
        except OSError as exc:
            return {"has_claims": False, "verified": False, "details": f".tick/locks unreadable: {exc}"}
        if locks:
            return {"has_claims": True, "verified": True,
                    "details": f"{len(locks)} entr{'y' if len(locks) == 1 else 'ies'} in .tick/locks: {', '.join(locks)}",
                    "claims": []}

    tick = _tick_binary()
    if not tick:
        # GH-1567: the vendored `.xyz/bin/tick` is never trusted here (GH-1362), so name the per-Mac fix.
        cfg = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "xyz" / "harness"
        return {"has_claims": False, "verified": False,
                "details": f"tick binary not found; save the XYZ-forge clone path to {cfg} "
                           "or set XYZ_HARNESS (relay-xyz/find-harness.sh --check prints the command)"}
    env = dict(os.environ)
    env["TICK_REPO_ROOT"] = str(coord)
    try:
        proc = subprocess.run([tick, "claims", "--json"], cwd=tempfile.gettempdir(), env=env,
                              capture_output=True, text=True, check=False, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"has_claims": False, "verified": False, "details": f"tick claims did not run: {exc}"}
    if proc.returncode != 0:
        return {"has_claims": False, "verified": False,
                "details": f"tick claims exit {proc.returncode}: {proc.stderr.strip() or 'no diagnostic'}"}
    try:
        payload = json.loads(proc.stdout)
        claims = payload["claimed"]
        assert isinstance(claims, list)
        for c in claims:
            assert isinstance(c["task"], str) and isinstance(c["agent"], str)
    except (ValueError, KeyError, TypeError, AssertionError) as exc:
        return {"has_claims": False, "verified": False, "details": f"tick claims output malformed: {exc}"}
    if claims:
        names = ", ".join(f"{c['task']} by {c['agent']}" for c in claims)
        return {"has_claims": True, "verified": True, "details": names, "claims": claims}
    return {"has_claims": False, "verified": True, "details": "no claimed tasks", "claims": []}


def _ancestor_pids() -> set:
    """This process and its ancestors: the probing shell is itself listed by an idle-dir lsof."""
    pids = {os.getpid()}
    pid = os.getppid()
    for _ in range(64):
        if pid <= 1 or pid in pids:
            break
        pids.add(pid)
        try:
            out = subprocess.run(["ps", "-o", "ppid=", "-p", str(pid)], capture_output=True, text=True, check=False).stdout.strip()
            pid = int(out) if out.isdigit() else 0
        except (OSError, ValueError):
            break
    return pids


def _classify_lsof_stderr(stderr: str, repo_path: Path, resolved_repo: Path) -> Optional[str]:
    """Classifies lsof stderr lines (GH-1597).

    Tolerates benign warnings about unstatable filesystems (e.g. Docker overlay2 mounts)
    strictly when the warned path is unrelated to the repository checkout (neither equal,
    within, nor an ancestor, taking canonical paths into account).
    Tolerates companion disclaimer 'Output information may be incomplete.' only after a
    preceding unrelated warning.

    Returns None if stderr contains only tolerated unrelated warnings.
    Returns the first problematic/unclassified line if any warning is related or unclassified
    (failing closed so incomplete enumeration is not treated as idle).
    """
    saw_unrelated_warning = False
    targets = (repo_path, resolved_repo)

    for raw_line in stderr.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        if line == "Output information may be incomplete.":
            if saw_unrelated_warning:
                continue
            return raw_line

        # Match filesystem warnings: e.g. "lsof: WARNING: can't stat() overlay file system /path"
        m_fs = re.match(r"^lsof:\s+WARNING:\s+can't stat\(\)\s+.*?\s+file system\s+(.+)$", line)
        # Match path warnings: e.g. "lsof: WARNING: can't stat(/path)" or "lsof: WARNING: can't opendir(/path)"
        m_path = re.match(r"^lsof:\s+WARNING:\s+can't (?:stat|opendir)\((.+)\)", line)

        warn_path_str = None
        if m_fs:
            warn_path_str = m_fs.group(1).strip()
        elif m_path:
            warn_path_str = m_path.group(1).strip()

        if warn_path_str is not None:
            warn_path = Path(warn_path_str)
            try:
                warn_resolved = warn_path.resolve()
            except OSError:
                warn_resolved = warn_path

            is_related = False
            for p in (warn_path, warn_resolved):
                for t in targets:
                    if p == t or _within(p, t) or _within(t, p):
                        is_related = True
                        break
                if is_related:
                    break

            if is_related:
                return raw_line
            saw_unrelated_warning = True
            continue

        # Unclassified stderr line fails closed
        return raw_line

    return None


def inspect_open_handles(repo_path: Path) -> Dict[str, Any]:
    """GH-534 A.4: process evidence via `lsof -F pcn +D <checkout>` — three outcomes, not two.

    Probed on macOS 2026-09-09: `lsof +D` exits 1 in EVERY case (idle, held, missing path,
    unreadable subdir), so the exit code cannot separate idle from held. It can separate "ran"
    from "did not finish", which is all it is used for here:
      1. absent binary / timeout / launch failure            -> incomplete
      2. not a normal exit with return code 0 or 1           -> incomplete (signal-killed etc.)
      3. stderr with related or unclassified warnings -> incomplete: the tree was not covered.
         Benign unrelated warnings (e.g. Docker overlay2 mounts) and companion disclaimers are
         tolerated strictly when paths are unrelated to the checkout (GH-1597).
      4. completed + empty stderr -> parse records; keep `n` paths at or within the checkout,
         drop our own PID and ancestors; matches -> ACTIVE_PROCESS.
      5. no match, but a record names no file (GH-1980) -> incomplete: the unnamed file may be ours.
         Otherwise -> verified idle.
    Returns {"verified": bool, "active": bool, "details": str, "holders": [{"pid","command","paths"}]}.
    """
    lsof = os.environ.get(LSOF_BIN_ENV) or shutil.which("lsof")
    if not lsof:
        return {"verified": False, "active": False, "details": "lsof not found", "holders": []}
    if lsof in _timed_out_lsof:
        return {"verified": False, "active": False, "details": "lsof timed out earlier in this run", "holders": []}
    try:
        # Both run() and Popen.__exit__ can wait forever after SIGKILL on a stalled mount.
        proc = subprocess.Popen([lsof, "-F", "pcn", "+D", str(repo_path)], cwd=tempfile.gettempdir(),
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
        try:
            stdout, stderr = proc.communicate(timeout=LSOF_TIMEOUT_S)
        except BaseException:
            _kill_group(proc.pid, grace=0)
            for stream in (proc.stdout, proc.stderr):
                if stream:
                    stream.close()
            try:
                proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                pass  # An uninterruptible kernel wait can outlive this scan.
            raise
    except subprocess.TimeoutExpired:
        _timed_out_lsof.add(lsof)
        return {"verified": False, "active": False, "details": f"lsof timed out after {LSOF_TIMEOUT_S}s", "holders": []}
    except OSError as exc:
        return {"verified": False, "active": False, "details": f"lsof did not run: {exc}", "holders": []}
    if proc.returncode not in (0, 1):
        how = f"killed by signal {-proc.returncode}" if proc.returncode < 0 else f"exit {proc.returncode}"
        return {"verified": False, "active": False, "details": f"lsof did not complete ({how})", "holders": []}
    try:
        resolved_repo = repo_path.resolve()
    except OSError:
        resolved_repo = repo_path

    if stderr.strip():
        incomplete_line = _classify_lsof_stderr(stderr, repo_path, resolved_repo)
        if incomplete_line is not None:
            return {"verified": False, "active": False, "details": f"lsof enumeration incomplete: {incomplete_line.strip()}", "holders": []}

    skip = _ancestor_pids()
    # lsof reports canonical paths (/private/var/... for a /var/... checkout on macOS); compare
    # against both the given and the resolved checkout path.
    holders: Dict[int, Dict[str, Any]] = {}
    pid = None
    cmd = ""
    unnamed = ""  # the open `p` or `f` record that no `n` line has named yet
    incomplete = False
    for line in stdout.splitlines():
        if not line:
            continue
        tag, val = line[0], line[1:]
        if tag == "p" or (tag == "f" and unnamed != "p"):
            incomplete |= bool(unnamed) and pid not in skip
        if tag in "pf":
            unnamed = tag
        elif tag == "n":
            unnamed = ""
            incomplete |= pid is None  # a file no process record owns
        if tag == "p":
            pid = int(val) if val.isdigit() else None
            cmd = ""
        elif tag == "c":
            cmd = val
        elif tag == "n" and pid is not None and pid not in skip:
            # GH-1475: the checkout root itself counts (a shell whose cwd is the clone holds it);
            # `_within` alone is strictly-inside and missed that holder.
            name = Path(val)
            if name in (repo_path, resolved_repo) or _within(name, repo_path) or _within(name, resolved_repo):
                holders.setdefault(pid, {"pid": pid, "command": cmd, "paths": []})["paths"].append(val)
    if holders:
        names = ", ".join(f"PID {h['pid']} ({h['command'] or '?'})" for h in holders.values())
        return {"verified": True, "active": True, "details": names, "holders": list(holders.values())}
    if incomplete or (unnamed and pid not in skip):
        return {"verified": False, "active": False, "details": "lsof enumeration incomplete: a process record names no file", "holders": []}
    return {"verified": True, "active": False, "details": "no open handles", "holders": []}


# --- GH-534 A.2: provenance of every local ref -----------------------------------------------

_merged_pr_cache: Dict[str, Dict[str, Any]] = {}


def _gh_bin() -> str:
    return os.environ.get(GH_BIN_ENV) or "gh"


def _normalize_remote(url: str) -> str:
    """owner/repo for any GitHub URL form; otherwise the URL itself minus `.git` and slashes."""
    u = url.strip().rstrip("/")
    if u.endswith(".git"):
        u = u[:-4]
    m = re.search(r"github\.com[:/]([^/]+/[^/]+)$", u)
    return m.group(1).lower() if m else u


def same_origin(a: Path, b: Path) -> bool:
    """GH-722: both checkouts report a non-empty origin URL naming the same repository. Any failed
    or empty lookup is "not the same" — absence of identity is never proof of identity."""
    urls = []
    for repo in (a, b):
        r = run_git(repo, ["remote", "get-url", "origin"])
        if r.returncode != 0 or not r.stdout.strip():
            return False
        urls.append(_normalize_remote(r.stdout))
    return urls[0] == urls[1]


def merged_pr_index(repo_path: Path, integration_branch: str) -> Dict[str, Any]:
    """Merged PRs of the repo `origin` points at, keyed by headRefOid. Cached per origin URL.

    {"ok": bool, "reason": str, "by_head": {sha: pr}, "truncated": bool}
    Identity is bound: the clone's origin URL must name the repo `gh` answered for.
    """
    origin = run_git(repo_path, ["remote", "get-url", "origin"])
    if origin.returncode != 0 or not origin.stdout.strip():
        return {"ok": False, "reason": "no origin remote", "by_head": {}, "truncated": False}
    key = _normalize_remote(origin.stdout)
    if key in _merged_pr_cache:
        return _merged_pr_cache[key]
    result: Dict[str, Any] = {"ok": False, "reason": "", "by_head": {}, "truncated": False}
    try:
        view = subprocess.run([_gh_bin(), "repo", "view", "--json", "url"], cwd=str(repo_path),
                              capture_output=True, text=True, check=False, timeout=120)
        if view.returncode != 0:
            result["reason"] = f"gh repo view failed: {view.stderr.strip() or 'no diagnostic'}"
            return result
        repo_url = json.loads(view.stdout)["url"]
        if not isinstance(repo_url, str) or not repo_url.strip():
            raise ValueError("repository identity is missing")
        answered = _normalize_remote(repo_url)
        if answered != key:
            result["reason"] = f"gh answered for {answered}, origin is {key}"
            return result
        limit = 500
        lst = subprocess.run([_gh_bin(), "pr", "list", "--state", "merged", "--base", integration_branch,
                              "--json", "number,state,headRefOid,mergeCommit,baseRefName", "--limit", str(limit)],
                             cwd=str(repo_path), capture_output=True, text=True, check=False, timeout=180)
        if lst.returncode != 0:
            result["reason"] = f"gh pr list failed: {lst.stderr.strip() or 'no diagnostic'}"
            return result
        prs = json.loads(lst.stdout)
        if not isinstance(prs, list):
            raise ValueError("pr list is not a list")
        for pr in prs:
            if not isinstance(pr, dict):
                raise ValueError("merged PR entry is not an object")
            if pr.get("state") != "MERGED" or pr.get("baseRefName") != integration_branch:
                continue
            merge_commit = pr.get("mergeCommit")
            if not isinstance(merge_commit, dict):
                raise ValueError("merged PR entry lacks merge-commit evidence")
            mc = merge_commit.get("oid")
            head = pr.get("headRefOid")
            if not all(isinstance(oid, str) and re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", oid)
                       for oid in (head, mc)):
                raise ValueError("merged PR entry has an invalid head or merge commit OID")
            result["by_head"][head] = {"number": pr.get("number"), "mergeCommit": mc}
        result["truncated"] = len(prs) >= limit
        result["ok"] = True
    except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError) as exc:
        result["reason"] = f"gh output unusable: {exc}"
        result["by_head"] = {}
        result["ok"] = False
    _merged_pr_cache[key] = result
    return result


def _raw_diff(repo_path: Path, a: str, b: str) -> Optional[List[Tuple[str, str, str, str]]]:
    """(path, status, new_mode, new_blob) for every path changed between a and b.

    Blob ids are exact content identity — whitespace, modes and binaries included — which is
    what "the branch's content is in the merge commit" has to mean. The OLD side is deliberately
    not compared: the integration branch legitimately moves under a PR between its merge-base
    and its landing, and that motion is not evidence the branch's own work was dropped.
    """
    d = run_git(repo_path, ["diff", "--raw", "--no-renames", "--full-index", "-z", a, b])
    if d.returncode != 0:
        return None
    fields = d.stdout.split("\0")
    out = []
    i = 0
    while i + 1 < len(fields) and fields[i]:
        meta = fields[i].split()
        if len(meta) != 5 or not fields[i].startswith(":"):
            return None
        _old_mode, new_mode, _old_blob, new_blob, status = meta
        out.append((fields[i + 1], status[0], new_mode, new_blob))
        i += 2
    return sorted(out)


_CANONICAL_GITHUB_ORIGIN = re.compile(
    r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)[\w.-]+/[\w.-]+/?")


def canonical_github_slug(url: str) -> Optional[str]:
    """GH-1726: owner/repo (lowercase) only for an anchored canonical github.com origin (https, scp
    or ssh form); None otherwise. Unlike `_normalize_remote`, `mirror-github.com/a/b` is not `a/b`."""
    u = url.strip()
    return _normalize_remote(u) if _CANONICAL_GITHUB_ORIGIN.fullmatch(u) else None


def published_pr_head(repo_path: Path, number: int, integration_branch: str) -> Dict[str, Any]:
    """Prove an exact, same-origin PR head is recoverable before pre-merge retirement."""
    result = {"ok": False, "head": "", "reason": ""}
    origin = run_git(repo_path, ["remote", "get-url", "origin"])
    repo = None if origin.returncode else canonical_github_slug(origin.stdout)
    if not repo:
        result["reason"] = "canonical GitHub origin is unavailable or unsupported"
        return result
    try:
        view = subprocess.run(
            [_gh_bin(), "pr", "view", str(number), "--repo", repo, "--json",
             "number,url,state,isDraft,isCrossRepository,baseRefName,headRefName,headRefOid"],
            cwd=str(repo_path), capture_output=True, text=True, check=False, timeout=120,
        )
        if view.returncode:
            raise ValueError(view.stderr.strip() or "gh pr view failed")
        pr = json.loads(view.stdout)
        if (pr.get("number") != number
                or str(pr.get("url", "")).lower() != f"https://github.com/{repo}/pull/{number}"
                or pr.get("state") not in ("OPEN", "MERGED")
                or pr.get("isDraft") is not False or pr.get("isCrossRepository") is not False
                or pr.get("baseRefName") != integration_branch):
            raise ValueError("PR must be a non-draft OPEN/MERGED same-origin PR targeting the integration branch")
        head = pr.get("headRefOid", "")
        branch = pr.get("headRefName", "")
        if not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40,64}", head):
            raise ValueError("PR head SHA is missing or malformed")
        if not isinstance(branch, str) or not branch or run_git(
            repo_path, ["check-ref-format", f"refs/heads/{branch}"]
        ).returncode:
            raise ValueError("PR head branch is missing or malformed")
        fetched = run_git(repo_path, ["fetch", "--quiet", "origin", f"refs/heads/{branch}"], timeout=180)
        actual = run_git(repo_path, ["rev-parse", "FETCH_HEAD"]) if not fetched.returncode else None
        if actual is None or actual.returncode or actual.stdout.strip() != head:
            raise ValueError("origin branch cannot be fetched at the exact live PR head")
        result.update(ok=True, head=head)
    except (OSError, subprocess.TimeoutExpired, ValueError, TypeError, AttributeError) as exc:
        result["reason"] = str(exc)
    return result


def classify_local_refs(repo_path: Path, integration_branch: str = "development",
                        published_pr: int = 0) -> Dict[str, Any]:
    """Every local ref tip is LANDED or UNLANDED, by provenance — or the query failed.

    Tags: exact name and unpeeled object ID on origin -> recoverable; otherwise preserve.
    Rule 1 (non-tags): reachable from origin/<integration_branch> -> landed.
    Rule 2: tip == headRefOid of a MERGED PR whose mergeCommit is reachable, AND the branch's
            aggregate raw diff (merge-base..tip) equals the merge commit's (parent..merge) —
            blob ids, modes, paths; whitespace is not normalised away -> landed.
    Rule 3: anything else -> unlanded, naming the ref, the commit and the reason.
    `git cherry` is not consulted: it drops whitespace, so its equality is not behavioural equality.
    Incomplete squash proof still holds the affected refs but labels the audit count incomplete.
    """
    out: Dict[str, Any] = {"ok": False, "failed_query": "", "unlanded": [], "landed": [], "incomplete": False}
    published = None
    if published_pr:
        published = published_pr_head(repo_path, published_pr, integration_branch)
        if not published["ok"]:
            out["failed_query"] = f"published PR #{published_pr}: {published['reason']}"
            return out
        out["published"] = []
    remote_ref = f"origin/{integration_branch}"
    fetched = run_git(repo_path, ["fetch", "--quiet", "origin", integration_branch], timeout=180)  # GH-852
    if fetched.returncode != 0:
        out["failed_query"] = f"git fetch origin {integration_branch}: {fetched.stderr.strip() or 'failed'}"
        return out

    refs = run_git(repo_path, ["for-each-ref", "--format=%(refname)%00%(objectname)", "refs/"])
    if refs.returncode != 0:
        out["failed_query"] = f"git for-each-ref: {refs.stderr.strip() or 'failed'}"
        return out
    tips: List[Tuple[str, str]] = []
    for line in refs.stdout.splitlines():
        if not line.strip():
            continue
        parts = line.split("\0")
        if len(parts) != 2 or not re.fullmatch(r"[0-9a-f]{40,64}", parts[1]):
            out["failed_query"] = f"git for-each-ref: malformed line {line!r}"
            return out
        name, sha = parts
        if name.startswith("refs/remotes/") or name == "refs/stash":
            continue
        tips.append((name, sha))
    sym = run_git(repo_path, ["symbolic-ref", "-q", "HEAD"])
    if sym.returncode != 0:  # detached HEAD is a local ref like any other
        head = run_git(repo_path, ["rev-parse", "HEAD"])
        if head.returncode != 0 or not re.fullmatch(r"[0-9a-f]{40,64}", head.stdout.strip()):
            out["failed_query"] = "git rev-parse HEAD (detached): failed"
            return out
        tips.append(("HEAD (detached)", head.stdout.strip()))

    remote_tags: Dict[str, str] = {}
    if any(name.startswith("refs/tags/") for name, _ in tips):
        advertised = run_git(repo_path, ["ls-remote", "--refs", "--tags", "origin"], timeout=180)
        if advertised.returncode:
            out["failed_query"] = f"git ls-remote --tags origin: {advertised.stderr.strip() or 'failed'}"
            return out
        for line in advertised.stdout.splitlines():
            fields = line.split()
            if (len(fields) != 2 or not re.fullmatch(r"[0-9a-f]{40,64}", fields[0])
                    or not fields[1].startswith("refs/tags/") or fields[1] in remote_tags):
                out["failed_query"] = "git ls-remote --tags origin: malformed tag advertisement"
                return out
            remote_tags[fields[1]] = fields[0]

    index: Optional[Dict[str, Any]] = None
    for name, sha in tips:
        if name.startswith("refs/tags/"):
            if remote_tags.get(name) == sha:
                out["landed"].append(f"{name} @ {sha[:10]} (exact tag object recoverable from origin)")
            else:
                out["unlanded"].append(f"{name} @ {sha[:10]}: tag absent from origin or object differs")
            continue
        anc = run_git(repo_path, ["merge-base", "--is-ancestor", sha, remote_ref])
        if anc.returncode == 0:
            out["landed"].append(f"{name} @ {sha[:10]} (reachable from {remote_ref})")
            continue
        if anc.returncode != 1:
            out["failed_query"] = f"git merge-base --is-ancestor {sha[:10]} {remote_ref}: {anc.stderr.strip() or 'failed'}"
            return out
        if published is not None:
            remote_ancestor = run_git(repo_path, ["merge-base", "--is-ancestor", sha, published["head"]])
            if remote_ancestor.returncode == 0:
                out["published"].append(f"{name} @ {sha[:10]} (published in PR #{published_pr}, not necessarily merged)")
                continue
            if remote_ancestor.returncode != 1:
                out["failed_query"] = f"published-ref ancestry query failed for {name} @ {sha[:10]}"
                return out
        if index is None:
            index = merged_pr_index(repo_path, integration_branch)
        if not index["ok"]:
            out["incomplete"] = True
            out["unlanded"].append(f"{name} @ {sha[:10]}: not reachable from {remote_ref}; merged-PR lookup unavailable ({index['reason']})")
            continue
        pr = index["by_head"].get(sha)
        if pr is None:
            why = "no merged PR has this head"
            if index["truncated"]:
                out["incomplete"] = True
                why += " within the first 500 merged PRs"
            out["unlanded"].append(f"{name} @ {sha[:10]}: not reachable from {remote_ref}; {why}")
            continue
        mc = pr["mergeCommit"]
        mc_anc = run_git(repo_path, ["merge-base", "--is-ancestor", mc, remote_ref])
        if mc_anc.returncode != 0:
            if mc_anc.returncode != 1:
                out["incomplete"] = True
            out["unlanded"].append(f"{name} @ {sha[:10]}: PR #{pr['number']} merge commit {mc[:10]} is not on {remote_ref}")
            continue
        mb = run_git(repo_path, ["merge-base", sha, f"{mc}^"])
        if mb.returncode != 0 or not mb.stdout.strip():
            out["incomplete"] = True
            out["unlanded"].append(f"{name} @ {sha[:10]}: PR #{pr['number']}: cannot compute the merge-base against {mc[:10]}^")
            continue
        branch_diff = _raw_diff(repo_path, mb.stdout.strip(), sha)
        merge_diff = _raw_diff(repo_path, f"{mc}^", mc)
        if branch_diff is None or merge_diff is None:
            out["incomplete"] = True
            out["unlanded"].append(f"{name} @ {sha[:10]}: PR #{pr['number']}: diff query failed")
            continue
        if branch_diff == merge_diff:
            out["landed"].append(f"{name} @ {sha[:10]} (squash-merged as PR #{pr['number']}, {mc[:10]}, content equal)")
        else:
            out["unlanded"].append(f"{name} @ {sha[:10]}: PR #{pr['number']} merged {mc[:10]} but its content differs from this branch — review before discarding")
    out["ok"] = True
    return out


# --- Activity Window Ladder & Completion Scan Heuristics --------------------

IGNORE_ACTIVITY_DIRS = {
    ".git", "node_modules", ".venv", "venv", ".build", "build", "dist",
    ".next", ".turbo", ".cache", "__pycache__", ".claude", ".gemini", ".codex"
}

IGNORE_ACTIVITY_FILES = {
    ".DS_Store", ".relay-driver.lock"
}

IGNORE_ACTIVITY_SUFFIXES = (
    ".sqlite-shm", ".sqlite-wal", ".pyc"
)


def inspect_file_activity(repo_path: Path, max_depth: int = 4, now_ts: Optional[float] = None) -> Dict[str, Any]:
    """Inspects recent file modification times within 10m and 60m windows.

    Prunes ephemeral directories (.git, node_modules, .venv, etc.) and ignores
    SQLite WAL/SHM touch timestamps.
    """
    now = now_ts if now_ts is not None else time.time()
    res: Dict[str, Any] = {
        "activity_tier": "DORMANT",
        "modified_10m_count": 0,
        "modified_10m_files": [],
        "modified_60m_count": 0,
        "modified_60m_files": [],
        "latest_mtime": 0.0,
        "latest_file": "",
    }

    try:
        root_path = repo_path.resolve()
        root_depth = len(root_path.parts)
    except Exception:
        return res

    mod_10m = []
    mod_60m = []
    latest_mtime = 0.0
    latest_file = ""

    try:
        for root, dirs, files in os.walk(str(root_path), topdown=True):
            curr_path = Path(root)
            depth = len(curr_path.parts) - root_depth
            if depth >= max_depth:
                dirs.clear()
                continue

            # Prune ignored directories in-place
            dirs[:] = [
                d for d in dirs
                if d not in IGNORE_ACTIVITY_DIRS and not d.startswith(".git")
            ]

            for f in files:
                if f in IGNORE_ACTIVITY_FILES:
                    continue
                if any(f.endswith(suf) for suf in IGNORE_ACTIVITY_SUFFIXES):
                    continue

                full_path = curr_path / f
                try:
                    st = full_path.stat()
                    mtime = st.st_mtime
                    if mtime > latest_mtime:
                        latest_mtime = mtime
                        try:
                            latest_file = str(full_path.relative_to(root_path))
                        except ValueError:
                            latest_file = str(full_path)

                    age_s = now - mtime
                    if 0 <= age_s <= 600.0:  # 10 minutes
                        try:
                            rel = str(full_path.relative_to(root_path))
                        except ValueError:
                            rel = str(full_path)
                        mod_10m.append(rel)
                    elif 0 <= age_s <= 3600.0:  # 60 minutes
                        try:
                            rel = str(full_path.relative_to(root_path))
                        except ValueError:
                            rel = str(full_path)
                        mod_60m.append(rel)
                except (OSError, PermissionError):
                    continue
    except Exception:
        pass

    res["modified_10m_count"] = len(mod_10m)
    res["modified_10m_files"] = mod_10m[:10]
    res["modified_60m_count"] = len(mod_10m) + len(mod_60m)
    res["modified_60m_files"] = (mod_10m + mod_60m)[:10]
    res["latest_mtime"] = latest_mtime
    res["latest_file"] = latest_file

    if mod_10m:
        res["activity_tier"] = "ACTIVE_WRITING"
    elif mod_60m:
        res["activity_tier"] = "RECENT_IDLE"
    else:
        res["activity_tier"] = "DORMANT"

    return res


QA_APPROVAL_PATTERNS = [
    re.compile(r"relay-drive:\s*attest\s+.*approved", re.IGNORECASE),
    re.compile(r"status\s*—\s*final\s+qa\s+approved", re.IGNORECASE),
    re.compile(r"final\s+qa\s+approved", re.IGNORECASE),
    re.compile(r"qa\s+approved", re.IGNORECASE),
    re.compile(r"\blgtm\b", re.IGNORECASE),
]


def inspect_completion_confidence(repo_path: Path, inspect_data: Dict[str, Any]) -> Dict[str, Any]:
    """Evaluates whether work in a clone appears completed via Medium Scan heuristics."""
    res = {
        "confidence": "HIGH",
        "completed": True,
        "summary": "Clean working tree and landed refs",
        "qa_attestation": False,
        "qa_commit": "",
        "pdda_open_tasks": 0,
        "pdda_done_tasks": 0,
        "recommend_deep_scan": False,
    }

    # 1. Inspect recent commit logs for QA attestations
    log_res = run_git(repo_path, ["log", "-n", "10", "--format=%h %s"])
    if log_res.returncode == 0:
        for line in log_res.stdout.splitlines():
            for pat in QA_APPROVAL_PATTERNS:
                if pat.search(line):
                    res["qa_attestation"] = True
                    res["qa_commit"] = line.strip()
                    break
            if res["qa_attestation"]:
                break

    # 2. Inspect PDDA checklists under PROJECT/2-WORKING/ if present
    pdda_dir = repo_path / "PROJECT" / "2-WORKING"
    if pdda_dir.exists() and pdda_dir.is_dir():
        for doc in pdda_dir.glob("*.md"):
            try:
                content = doc.read_text(encoding="utf-8", errors="replace")
                res["pdda_open_tasks"] += len(re.findall(r"^-\s*\[\s*\]", content, re.MULTILINE))
                res["pdda_done_tasks"] += len(re.findall(r"^-\s*\[[xX]\]", content, re.MULTILINE))
            except Exception:
                continue

    dirty_count = inspect_data.get("dirty_count", 0)
    has_unpushed = inspect_data.get("has_unpushed", False)
    is_clean = inspect_data.get("is_clean", False)

    if res["qa_attestation"] and is_clean:
        res["confidence"] = "HIGH"
        res["completed"] = True
        res["summary"] = f"QA approval attestation found ('{res['qa_commit']}'); code complete"
    elif dirty_count > 0:
        res["confidence"] = "HIGH"
        res["completed"] = False
        res["summary"] = f"In-flight uncommitted modifications ({dirty_count} dirty files); code incomplete"
    elif res["pdda_open_tasks"] > 0 and not res["qa_attestation"]:
        res["confidence"] = "HIGH"
        res["completed"] = False
        res["summary"] = f"Open task checklists ({res['pdda_open_tasks']} remaining); code incomplete"
    elif has_unpushed:
        if res["qa_attestation"]:
            res["confidence"] = "HIGH"
            res["completed"] = True
            res["summary"] = "Unlanded commits carry QA approval attestation; ready for PR/landing"
        else:
            res["confidence"] = "MEDIUM"
            res["completed"] = False
            res["recommend_deep_scan"] = True
            res["summary"] = "Unlanded commits present without QA attestation; recommend deeper scan (/recon or /debug-mantra)"
    else:
        res["confidence"] = "HIGH"
        res["completed"] = True
        res["summary"] = "100% clean and landed"

    return res


def derive_agent_followup(repo_path: Path, inspect_data: Dict[str, Any], completion_data: Dict[str, Any]) -> Optional[str]:
    """Generates an actionable follow-up recommendation if work is incomplete."""
    if completion_data.get("completed") is True:
        return None

    agent = None
    # 1. Tick claim holder
    tick = inspect_data.get("tick_claims", {})
    if tick.get("has_claims"):
        details = tick.get("details", "")
        m = re.search(r"by\s+([a-zA-Z0-9_\-]+)", details)
        if m:
            agent = f"@{m.group(1)}"

    # 2. Process holders
    if not agent:
        handles = inspect_data.get("open_handles", {}).get("holders", [])
        if handles:
            cmds = [h.get("command") for h in handles if h.get("command")]
            if cmds:
                agent = f"active process ({', '.join(set(cmds))})"

    # 3. Last commit author
    if not agent:
        author_res = run_git(repo_path, ["log", "-1", "--format=%an"])
        if author_res.returncode == 0 and author_res.stdout.strip():
            agent = f"last author ({author_res.stdout.strip()})"

    agent_str = agent if agent else "the owning agent"
    return f"Follow up with {agent_str} in `{repo_path.name}` to close or finish remaining tasks."


def resolve_canonical_issue(repo_path: Path, branch_name: str = "") -> Optional[int]:
    """Resolves the canonical GitHub issue number linked to a clone or branch."""
    # 1. Branch name pattern (e.g. feat/gh593-..., fix/gh-440-...)
    if branch_name:
        m = re.search(r"(?:gh-?|issue-?|pr-?)(\d+)", branch_name, re.IGNORECASE)
        if m:
            return int(m.group(1))

    # 2. Repo path directory name (e.g. XYZ-forge-gh595, gh592-express-receipt)
    m = re.search(r"(?:gh-?|issue-?)(\d+)", repo_path.name, re.IGNORECASE)
    if m:
        return int(m.group(1))

    # 3. Recent commit messages (e.g. GH-593, gh-440, #593)
    log_res = run_git(repo_path, ["log", "-n", "5", "--format=%s"])
    if log_res.returncode == 0:
        for line in log_res.stdout.splitlines():
            m = re.search(r"(?:GH-|gh-|#)(\d+)", line)
            if m:
                return int(m.group(1))

    return None


def format_issue_marker_body(checkout_info: Dict[str, Any]) -> str:
    """Formats a structured status marker comment for a canonical GitHub issue."""
    act = checkout_info.get("activity", {})
    comp = checkout_info.get("completion", {})
    clean_str = "✅ Clean" if checkout_info.get("is_clean") else f"❌ Dirty ({checkout_info.get('dirty_count')} modified paths)"
    last_file = act.get("latest_file") or "none"
    tier = act.get("activity_tier", "UNKNOWN")

    body = [
        "### 🔍 Automated Merge-Cleanup Status Marker",
        "",
        f"- **Checkout**: `{checkout_info.get('name')}`",
        f"- **Branch**: `{checkout_info.get('current_branch')}` (@ `{checkout_info.get('head_sha')}`)",
        f"- **Working Tree**: {clean_str}",
        f"- **Activity Window**: `{tier}` (10m modified: {act.get('modified_10m_count', 0)}, 60m: {act.get('modified_60m_count', 0)}, latest: `{last_file}`)",
        f"- **Completion Assessment**: {comp.get('summary', 'N/A')}",
    ]
    followup = checkout_info.get("agent_followup")
    if followup:
        body.append(f"- **Recommended Next Action**: {followup}")
    return "\n".join(body)


def inspect_checkout(repo_path: Path, primary_repo_path: Optional[Path] = None,
                     exclude_patterns: Optional[List[str]] = None,
                     integration_branch: str = "development", published_pr: int = 0) -> Dict[str, Any]:
    """Inspects a single git checkout for status, locks, stashes, and disposition.

    GH-534: every safety query FAILS CLOSED. A git/tick/lsof command that exits non-zero or
    returns something unparseable is recorded in `query_failures` and the checkout is preserved
    naming that query — never defaulted to "clean", "no stash", "no claims" or "idle".
    """
    path = repo_path.resolve()
    name = path.name
    res: Dict[str, Any] = {
        "path": str(path),
        "name": name,
        "is_git": False,
        "checkout_type": "unknown",
        "current_branch": "",
        "head_sha": "",
        "is_clean": False,
        "dirty_count": 0,
        "dirty_files": [],
        "stash_count": 0,
        "unpushed_branches": [],
        "landed_refs": [],
        "has_unpushed": False,
        "linked_worktrees": [],
        "parent_clone": None,
        "driver_lock": {"locked": False},
        "tick_claims": {"has_claims": False, "verified": False},
        "open_handles": {"verified": False, "active": False},
        "activity": {"activity_tier": "DORMANT", "modified_10m_count": 0, "modified_60m_count": 0},
        "completion": {"confidence": "HIGH", "completed": True, "summary": ""},
        "agent_followup": None,
        "canonical_issue": None,
        "query_failures": [],
        "safe_deletable": False,
        "safe_deletable_reason": "",
        "disposition": "UNKNOWN",
        "disposition_reason": "",
    }

    git_entry = path / ".git"
    if not git_entry.exists():
        res["disposition"] = "NOT_A_GIT_REPO"
        res["disposition_reason"] = "Directory does not contain .git"
        return res

    res["is_git"] = True
    if git_entry.is_file():
        res["checkout_type"] = "linked_worktree"
        common_res = run_git(path, ["rev-parse", "--git-common-dir"])
        if common_res.returncode == 0:
            p_dir = Path(common_res.stdout.strip())
            if not p_dir.is_absolute():
                p_dir = (path / p_dir).resolve()
            res["parent_clone"] = str(p_dir.parent if p_dir.name == ".git" else p_dir)
    elif git_entry.is_dir():
        res["checkout_type"] = "standalone_clone"
    else:
        res["checkout_type"] = "unusual"

    # Check deletable boundary
    # GH-722: the primary's parent folder counts only for a checkout of the primary's own repository.
    roots = primary_safe_roots(primary_repo_path) if primary_repo_path and same_origin(path, primary_repo_path) else None
    is_safe, safe_msg = is_safe_deletable_path(path, safe_roots=roots)
    res["safe_deletable"] = is_safe
    res["safe_deletable_reason"] = safe_msg

    # Current branch and HEAD
    b_res = run_git(path, ["branch", "--show-current"])
    res["current_branch"] = b_res.stdout.strip() if b_res.returncode == 0 else ""
    head_res = run_git(path, ["rev-parse", "HEAD"])
    res["head_sha"] = head_res.stdout.strip()[:8] if head_res.returncode == 0 else ""

    # Status check — the COMPLETE NUL-safe porcelain, every file named (A.3). No regenerable
    # allowance: harnesses.db carries invocation data, *.db.bak may be the last pre-rebuild copy.
    files, status_error = checkout_status(path)
    res.update(is_clean=not files and not status_error,
               dirty_count=len(files) if not status_error else -1, dirty_files=files)
    if status_error:
        res["query_failures"].append(f"git status: {status_error}")

    # Native worktree removal deletes ignored files, unlike whole-clone Trash relocation.
    # Neither landed nor published refs establish recovery for those files.
    if res["checkout_type"] == "linked_worktree":
        ignored = run_git(path, ["ls-files", "--others", "--ignored", "--exclude-standard", "-z"])
        # Git can warn about an unreadable directory yet exit 0 with an empty list.
        if ignored.returncode or ignored.stderr.strip():
            res["query_failures"].append(f"ignored worktree files: {ignored.stderr.strip() or 'enumeration failed'}")
        else:
            res["ignored_files"] = [name for name in ignored.stdout.split("\0") if name]

    # Stash check — a failed enumeration is NOT zero stashes.
    stash_res = run_git(path, ["stash", "list"])
    if stash_res.returncode == 0:
        res["stash_count"] = len([l for l in stash_res.stdout.splitlines() if l.strip()])
    else:
        res["stash_count"] = -1
        res["query_failures"].append(f"git stash list: {stash_res.stderr.strip() or 'failed'}")

    # Landed-vs-unlanded by provenance, after a verified fetch (A.2).
    prov = classify_local_refs(path, integration_branch=integration_branch,
                               **({"published_pr": published_pr} if published_pr else {}))
    if published_pr:
        res["published_refs"] = prov.get("published", [])
    res["ref_proof"] = ("incomplete" if prov.get("incomplete") else "complete") if prov["ok"] else "unknown"
    if prov["ok"]:
        res["unpushed_branches"] = prov["unlanded"]
        res["landed_refs"] = prov["landed"]
    else:
        res["query_failures"].append(prov["failed_query"])
    res["has_unpushed"] = len(res["unpushed_branches"]) > 0

    # Linked worktrees (if standalone clone) — a failed listing is NOT "no dependents".
    if res["checkout_type"] == "standalone_clone":
        wt_res = run_git(path, ["worktree", "list", "--porcelain"])
        if wt_res.returncode == 0:
            for line in wt_res.stdout.splitlines():
                if line.startswith("worktree "):
                    wt_path = line[len("worktree "):].strip()
                    if Path(wt_path).resolve() != path:
                        res["linked_worktrees"].append(wt_path)
        else:
            res["query_failures"].append(f"git worktree list: {wt_res.stderr.strip() or 'failed'}")

    # Driver lock check
    res["driver_lock"] = inspect_driver_lock(path)

    # Activity window & Completion heuristics
    res["activity"] = inspect_file_activity(path)
    res["canonical_issue"] = resolve_canonical_issue(path, res["current_branch"])
    res["completion"] = inspect_completion_confidence(path, res)
    res["agent_followup"] = derive_agent_followup(path, res, res["completion"])

    # Check exclusions
    if exclude_patterns:
        for pat in exclude_patterns:
            if pat in name or pat in str(path):
                res["disposition"] = "PRESERVED_USER_EXCLUDE"
                res["disposition_reason"] = f"Matches user exclusion pattern: '{pat}'"
                return res

    # Primary checkout check
    if primary_repo_path and path == primary_repo_path.resolve():
        res["disposition"] = "PRIMARY_CHECKOUT"
        res["disposition_reason"] = "This is the active primary repository checkout"
        return res

    # Check .wiki repository
    if name.endswith(".wiki"):
        res["disposition"] = "PRESERVE_WIKI"
        res["disposition_reason"] = "GitHub wiki repository"
        return res

    # Check active lock
    if res["driver_lock"].get("locked") and res["driver_lock"].get("alive"):
        res["disposition"] = "ACTIVE_LOCKED"
        res["disposition_reason"] = f"Active relay/marathon driver lock held by PID {res['driver_lock'].get('pid')}"
        return res

    # Session evidence (A.4): the tick event fold, then live file handles. Both binding.
    res["tick_claims"] = inspect_tick_claims(path)
    if res["tick_claims"].get("has_claims"):
        res["disposition"] = "ACTIVE_TICK_CLAIM"
        res["disposition_reason"] = f"Active task claim in .tick: {res['tick_claims'].get('details')}"
        return res
    if not res["tick_claims"].get("verified"):
        res["disposition"] = "PRESERVE_UNVERIFIED_SESSION"
        res["disposition_reason"] = f"Cannot verify tick claims: {res['tick_claims'].get('details')}"
        return res

    res["open_handles"] = inspect_open_handles(path)
    if res["open_handles"].get("active"):
        tier = res["activity"].get("activity_tier", "DORMANT")
        if tier == "ACTIVE_WRITING":
            act_note = f" (Active writing: {res['activity'].get('modified_10m_count')} file(s) in last 10m)"
        elif tier == "RECENT_IDLE":
            act_note = f" (Recent idle: {res['activity'].get('modified_60m_count')} file(s) in last 60m)"
        else:
            act_note = " (Dormant handle: 0 files modified in >60m)"

        res["disposition"] = "ACTIVE_PROCESS"
        res["disposition_reason"] = f"Open file handles inside the checkout: {res['open_handles'].get('details')}{act_note}"
        return res
    if not res["open_handles"].get("verified"):
        res["disposition"] = "PRESERVE_UNVERIFIED_SESSION"
        res["disposition_reason"] = f"Cannot verify the checkout is idle: {res['open_handles'].get('details')}"
        return res

    # Definite evidence first: a dirty tree is preserved as DIRTY whatever else failed.
    if res["is_clean"] is False and res["dirty_count"] > 0:
        res["disposition"] = "PRESERVE_DIRTY"
        res["disposition_reason"] = (f"Working tree is dirty ({res['dirty_count']} modified/untracked files): "
                                     + ", ".join(res["dirty_files"]))
        return res

    # Any safety query that could not answer preserves, naming the query (A.5).
    if res["query_failures"]:
        res["disposition"] = "PRESERVE_UNVERIFIED_QUERY"
        res["disposition_reason"] = "Safety query failed: " + "; ".join(res["query_failures"])
        return res

    if res.get("ignored_files"):
        res["disposition"] = "PRESERVE_IGNORED"
        res["disposition_reason"] = (f"Linked worktree has {len(res['ignored_files'])} ignored file(s) "
                                     "not proven recoverable from published Git history")
        return res

    if res["stash_count"] > 0:
        res["disposition"] = "PRESERVE_STASH"
        res["disposition_reason"] = f"Checkout has {res['stash_count']} unpopped stash entries"
        return res

    if res["has_unpushed"]:
        res["disposition"] = "PRESERVE_UNPUSHED"
        res["disposition_reason"] = "Unlanded local refs: " + "; ".join(res["unpushed_branches"])
        return res

    if res["checkout_type"] == "standalone_clone" and len(res["linked_worktrees"]) > 0:
        res["disposition"] = "PRESERVE_PARENT_CLONE"
        res["disposition_reason"] = f"Has {len(res['linked_worktrees'])} linked worktree(s) depending on it"
        return res

    if not res["safe_deletable"]:
        res["disposition"] = "PRESERVE_UNSAFE_ROOT"
        res["disposition_reason"] = res["safe_deletable_reason"]
        return res

    # If all safe:
    if res["checkout_type"] == "linked_worktree":
        res["disposition"] = "SAFE_REMOVE_WORKTREE"
        res["disposition_reason"] = "Clean linked worktree, safe to remove via `git worktree remove`"
    elif res["checkout_type"] == "standalone_clone":
        res["disposition"] = "SAFE_REMOVE_CLONE"
        res["disposition_reason"] = "100% clean standalone clone (0 dirty, 0 stashes, 0 unpushed, 0 dependent worktrees)"

    return res


def scan_directories(search_roots: List[Path], prefix_filter: Optional[str] = None, primary_repo: Optional[Path] = None, excludes: Optional[List[str]] = None, integration_branch: str = "development", sibling_root: Optional[Path] = None) -> List[Dict[str, Any]]:
    """Scans root directories for candidate git checkouts. Under `sibling_root` (GH-722) only
    checkouts with the primary's origin are inspected, so unrelated repos are never fetched."""
    results = []
    seen = set()

    for root in search_roots:
        if not root.exists() or not root.is_dir():
            continue

        try:
            for entry in sorted(root.iterdir()):
                if not entry.is_dir():
                    continue
                if prefix_filter and prefix_filter.lower() not in entry.name.lower():
                    continue
                resolved = entry.resolve()
                if resolved in seen:
                    continue
                seen.add(resolved)
                if sibling_root and root == sibling_root and not (primary_repo and same_origin(resolved, primary_repo)):
                    continue

                info = inspect_checkout(resolved, primary_repo_path=primary_repo, exclude_patterns=excludes, integration_branch=integration_branch)
                if info.get("is_git"):
                    results.append(info)
        except PermissionError:
            continue

    # Phase 0: the primary on-disk checkout is inspected because it IS the primary, never
    # because a --prefix or a SAFE_ROOT happened to sweep it up. It is the checkout every PR
    # lands into and every reconciliation runs in, so a scan that silently omits it reports a
    # clean audit for the one tree whose state can break the landing. A primary living outside
    # SAFE_ROOTS, or in a directory whose name does not match --prefix, used to vanish here
    # while Phase 5 went on merging into it.
    if primary_repo:
        try:
            resolved_primary = primary_repo.resolve()
        except OSError:
            resolved_primary = None
        if resolved_primary is not None:
            existing = [c for c in results if Path(c["path"]) == resolved_primary]
            if existing:
                # Discovered by the walk too — promote it, do not duplicate it. Appending in
                # root/name order left a sibling repo above the operator's own tree (R1-F4).
                results.remove(existing[0])
                results.insert(0, existing[0])
            else:
                info = inspect_checkout(resolved_primary, primary_repo_path=primary_repo, exclude_patterns=excludes, integration_branch=integration_branch)
                if info.get("is_git"):
                    results.insert(0, info)

    return results


def checkout_status(path: Path) -> Tuple[List[str], str]:
    """Count individual porcelain entries; rename/copy source fields aren't extra entries."""
    try:
        result = run_git(path, ["status", "--porcelain", "-z", "--untracked-files=all"],
                         env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"))
    except UnicodeError:
        return [], "working-tree paths could not be decoded"
    if result.returncode or result.stderr.strip():
        return [], result.stderr.strip() or "failed"
    entries = iter(result.stdout.rstrip("\0").split("\0")) if result.stdout else iter(())
    files = []
    for entry in entries:
        files.append(entry)
        if "R" in entry[:2] or "C" in entry[:2]:
            next(entries, None)
    return files, ""


TRANSCRIPT_ROOTS = ("relay-system/", "marathon-system/", "consult/", "consult-receipts/",
                    "TESTS-RESULTS/", "evidence/")
GITHUB_SLUG = r"[a-z\d][a-z\d-]*/[a-z\d_.-]+"
GITHUB_REMOTE = r"(?:https?://|ssh://git@|git@)github\.com[:/]"
TRANSCRIPT_REPOSITORY = re.compile(
    rf"(?<![\w@]){GITHUB_REMOTE}({GITHUB_SLUG})|"
    rf"^\s*(?:repository|repo|repo_slug|target_repo):[ \t]*[\"`']?({GITHUB_SLUG})(?=[\s\"`']|$)",
    re.IGNORECASE | re.MULTILINE,
)
PARKING_REFUSED = (
    "Remote temp-merge-cleanup-* parking refused. Keep the material local: verify a bundle/ZIP "
    "backup, preserve the tip on a renamed local branch, recreate integration from origin when "
    "safe, and record the local backup and ref in temp-docs.md for the operator."
)


def transcript_parking_problem(path: Path, baseline: str, tips: List[str],
                               *, require_origin: bool = False) -> str:
    """Read local history and this checkout's index/worktree without fetching or writing."""
    def git_output(args: List[str]) -> str:
        result = run_git(path, ["--no-optional-locks", *args])
        if result.returncode or result.stderr.strip():
            raise ValueError("incomplete transcript inspection")
        return result.stdout

    def blob_ids(raw: str) -> set:
        # With --no-renames each raw record is metadata NUL path NUL.
        ids = set()
        for record in raw.split("\0")[::2]:
            if not record.strip():
                continue
            old_mode, new_mode, old, new, _ = record.strip().split()
            for mode, oid in ((old_mode, old), (new_mode, new)):
                if mode.lstrip(":") != "000000":
                    if mode.lstrip(":") not in ("100644", "100755"):
                        raise ValueError("non-regular transcript blob")
                    if oid.strip("0"):
                        ids.add(oid)
        return ids

    def inspect_content(content: str) -> None:
        slugs = {(a or b).lower().removesuffix(".git") for a, b in TRANSCRIPT_REPOSITORY.findall(content)}
        if not slugs or "\0" in content:
            raise ValueError("transcript repository identity is missing")
        foreign.update(slugs - {origin})

    try:
        origin_url = git_output(["remote", "get-url", "origin"]).strip()
        origin_match = re.fullmatch(rf"{GITHUB_REMOTE}({GITHUB_SLUG})/?", origin_url, re.IGNORECASE)
        origin = origin_match[1].lower().removesuffix(".git") if origin_match else ""
        if require_origin and not origin:
            return "Could not establish the parking origin repository identity."
        foreign: set = set()
        raw = ["--raw", "--no-abbrev", "--no-renames", "-z"]
        scoped = ["--", *TRANSCRIPT_ROOTS]
        ids = blob_ids(git_output(["log", "--format=", "--no-show-signature", "--root", "--full-history",
                                  "--diff-merges=separate", *raw, *tips, f"^{baseline}", *scoped]))
        ids.update(blob_ids(git_output(["diff", "--cached", *raw, "HEAD", *scoped])))
        for oid in ids:
            inspect_content(git_output(["cat-file", "blob", oid]))
        # Diff against HEAD to include files added to the index. The separate staged probe
        # still sees staged content overwritten or removed in the working tree.
        changed = git_output(["diff", "--name-only", "--no-renames", "-z", "HEAD", *scoped])
        untracked = git_output(["ls-files", "--others", "--exclude-standard", "-z", *scoped])
        root = path.resolve()
        for name in set((changed + untracked).split("\0")) - {""}:
            file = root / name
            if file.is_symlink() or not _within(file.resolve(), root):
                raise ValueError("non-regular transcript path")
            try:
                if not stat.S_ISREG(file.stat().st_mode):
                    raise ValueError("non-regular transcript path")
                inspect_content(file.read_text(encoding="utf-8"))
            except FileNotFoundError:
                continue  # deleted worktree file; any staged blob is inspected above
    except UnicodeError:
        return "Transcript text or paths could not be decoded."
    except (OSError, RuntimeError, ValueError):
        return "Could not verify transcript content or repository identity."
    for slug in sorted(foreign):
        try:
            lookup = subprocess.run(
                [_gh_bin(), "repo", "view", f"https://github.com/{slug}", "--json", "nameWithOwner,visibility"],
                cwd=path, capture_output=True, text=True, check=False, timeout=15,
            )
            if lookup.returncode:
                return "Foreign transcript repository visibility could not be verified."
            result = json.loads(lookup.stdout)
            if result["nameWithOwner"].lower() != slug or result["visibility"] != "PUBLIC":
                return "Foreign transcript repository is private or its public visibility could not be verified."
        except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError, AttributeError):
            return "Foreign transcript repository visibility could not be verified."
    return ""


def inspect_primary_landing(primary_repo: Path, integration_branch: str = "development") -> Dict[str, Any]:
    """Phase 0: can the primary on-disk checkout actually RECEIVE the landing?

    Phase 5 merges PRs remotely and then fast-forwards this tree and runs reconciliation in it.
    Every one of those steps assumes a checkout that is on the integration branch, clean, free of
    a half-finished git operation, and provably an ancestor of the remote tip. None of that was
    ever asserted, so the failure mode was to merge every PR, then discover the local tree could
    not be fast-forwarded and the reconciliation commands were running over uncommitted work.

    Readiness is affirmative: every fact must be positively established. A git query that FAILS
    is unknown state, never a pass — a checkout with no `origin/<branch>` at all used to satisfy
    every condition and be declared ready (R1-F1).

    Never raises. A bad path, an unreadable directory, or a git that will not launch is reported
    as not-ready with the reason (R1-F5).
    """
    res: Dict[str, Any] = {
        "path": str(primary_repo),
        "integration_branch": integration_branch,
        "current_branch": "",
        "is_clean": False,
        "dirty_count": -1,
        "stash_count": -1,
        "behind_integration": None,
        "parking_problem": "",
        "on_integration_branch": False,
        "unpushed_on_integration": 0,
        "can_ff": False,
        "operation_in_progress": "",
        "operation_evidence_ok": True,
        "evidence_complete": False,
        "landing_ready": False,
        "blockers": [],
    }
    try:
        path = Path(primary_repo).expanduser().resolve()
    except (OSError, RuntimeError) as exc:  # ~unknown-user raises RuntimeError, not OSError (R2-4)
        res["blockers"].append(f"cannot resolve primary path {primary_repo}: {exc}")
        return res

    if not (path / ".git").exists():
        res["blockers"].append(f"{path} is not a git checkout")
        return res

    remote_ref = f"origin/{integration_branch}"

    branch = run_git(path, ["rev-parse", "--abbrev-ref", "HEAD"])
    if branch.returncode != 0:
        res["blockers"].append(f"cannot read the current branch: {branch.stderr.strip() or 'git failed'}")
    else:
        res["current_branch"] = branch.stdout.strip()
        res["on_integration_branch"] = res["current_branch"] == integration_branch
        if not res["on_integration_branch"]:
            res["blockers"].append(
                f"on '{res['current_branch'] or 'unknown'}', not the integration branch '{integration_branch}' — "
                f"`git merge --ff-only {remote_ref}` will not land here"
            )

    dirty, status_error = checkout_status(path)
    if status_error:
        res["blockers"].append(f"cannot read working-tree status: {status_error}")
    else:
        res["dirty_count"] = len(dirty)
        res["is_clean"] = not dirty
        if dirty:
            res["blockers"].append(
                f"{len(dirty)} uncommitted path(s) — preserve them before landing; "
                "reconciliation would otherwise run over unsaved work"
            )
    stashes = run_git(path, ["stash", "list", "--format=%gd"])
    if stashes.returncode == 0:
        res["stash_count"] = len(stashes.stdout.splitlines())

    # A half-finished merge/rebase/cherry-pick can leave porcelain empty while the operation is
    # still open, and the next merge will refuse. Fail closed; never abort it for the operator.
    for marker, label in (
        ("MERGE_HEAD", "merge"),
        ("rebase-merge", "rebase"),
        ("rebase-apply", "rebase"),
        ("sequencer", "sequencer"),
        ("CHERRY_PICK_HEAD", "cherry-pick"),
        ("REVERT_HEAD", "revert"),
        ("BISECT_LOG", "bisect"),
    ):
        probe = run_git(path, ["rev-parse", "--git-path", marker])
        if probe.returncode != 0:
            # Failing open here would let an unfinished operation ride through as READY (R2-3).
            res["operation_evidence_ok"] = False
            res["blockers"].append(
                f"cannot check for an in-progress {label} ({marker}): "
                f"{probe.stderr.strip() or 'git failed'} — readiness is unknown"
            )
            continue
        marker_path = Path(probe.stdout.strip())
        if not marker_path.is_absolute():
            marker_path = path / marker_path
        if marker_path.exists():
            res["operation_in_progress"] = label
            res["blockers"].append(
                f"an unfinished {label} is in progress ({marker} present) — finish or abort it yourself; "
                "the landing merge will refuse while it is open"
            )
            break

    # REBASE_HEAD can outlive a rebase. Inspection stays read-only; only the orchestrator
    # may remove a valid orphan after every other readiness condition is affirmative.
    res["stale_rebase_head"] = ""
    probe = run_git(path, ["rev-parse", "--git-path", "REBASE_HEAD"])
    if probe.returncode != 0 or not probe.stdout.strip():
        res["operation_evidence_ok"] = False
        res["blockers"].append("cannot locate REBASE_HEAD — readiness is unknown")
    else:
        marker = Path(probe.stdout.strip())
        if not marker.is_absolute():
            marker = path / marker
        if marker.exists() and not res["operation_in_progress"]:
            oid = run_git(path, ["rev-parse", "--verify", "REBASE_HEAD^{commit}"])
            if oid.returncode == 0 and oid.stdout.strip():
                res["stale_rebase_head"] = oid.stdout.strip()
                res["blockers"].append("orphaned REBASE_HEAD remains; execute landing can prune it")
            else:
                res["operation_evidence_ok"] = False
                res["blockers"].append("invalid REBASE_HEAD — readiness is unknown")

    # Local commits the remote does not have would be silently skipped by a squash-merge landing.
    # A FAILED count is unknown state, not zero.
    counts = run_git(path, ["rev-list", "--left-right", "--count", f"{remote_ref}...{integration_branch}"])
    divergence = counts.stdout.split()
    ref_evidence = counts.returncode == 0 and len(divergence) == 2 and all(n.isdigit() for n in divergence)
    if ref_evidence:
        behind, ahead = map(int, divergence)
        res.update(unpushed_on_integration=ahead, behind_integration=behind)
        if ahead:
            res["blockers"].append(
                f"{ahead} local commit(s) on '{integration_branch}' are not on origin — "
                "preserve or explicitly dispose of them before landing"
            )
    else:
        res["blockers"].append(
            f"cannot compare '{integration_branch}' against '{remote_ref}' — the landing target could not be "
            "resolved, so readiness is unknown (fetch the remote, or check that the branch and remote exist)"
        )

    if dirty or status_error or res["unpushed_on_integration"] or not res["on_integration_branch"]:
        tips = [integration_branch, "HEAD"] if ref_evidence else ["HEAD"]
        res["parking_problem"] = transcript_parking_problem(path, remote_ref, tips)

    # Positive ancestry proof against the tip we would fast-forward to.
    ff = run_git(path, ["merge-base", "--is-ancestor", "HEAD", remote_ref])
    res["can_ff"] = ff.returncode == 0
    if not res["can_ff"] and ref_evidence and not res["unpushed_on_integration"]:
        res["blockers"].append(
            f"HEAD is not an ancestor of {remote_ref} — `git merge --ff-only` would refuse"
        )

    res["evidence_complete"] = bool(ref_evidence and res["can_ff"] and res["operation_evidence_ok"])
    res["ready_except_stale_rebase"] = bool(
        res["on_integration_branch"]
        and res["is_clean"]
        and not res["unpushed_on_integration"]
        and not res["operation_in_progress"]
        and res["evidence_complete"]
    )
    res["landing_ready"] = res["ready_except_stale_rebase"] and not res["stale_rebase_head"]
    return res


def show_count(value: Optional[int]) -> str:
    return str(value) if value is not None and value >= 0 else "unknown"


def format_ref_count(checkout: Dict[str, Any]) -> str:
    proof = checkout.get("ref_proof", "complete")
    count = len(checkout["unpushed_branches"])
    if proof == "unknown":
        return "unknown"
    return f"{count} (incomplete proof)" if proof == "incomplete" else str(count)


def format_primary_findings(info: Dict[str, Any]) -> List[str]:
    behind = info.get("behind_integration")
    ahead = info.get("unpushed_on_integration") if behind is not None else None
    stashes = info.get("stash_count")
    lines = []
    if not info["landing_ready"] or behind or stashes != 0 or info.get("parking_problem"):
        lines.append(f"  dirty paths: {show_count(info['dirty_count'])}; stashes: {show_count(stashes)} (advisory); "
                     f"integration commits ahead: {show_count(ahead)}, behind: {show_count(behind)} (behind alone is advisory)")
    if info["blockers"]:
        lines.append("  blockers: " + " | ".join(" ".join(b.split()) for b in info["blockers"]))
    if info.get("parking_problem"):
        lines.append(f"  {info['parking_problem']} {PARKING_REFUSED}")
    return lines


def format_primary_landing(info: Dict[str, Any]) -> str:
    """One-glance Phase 0 verdict for the primary checkout."""
    verdict = "READY" if info["landing_ready"] else "NOT READY"
    lines = [
        f"Primary checkout: {info['path']}",
        f"  branch: {info['current_branch'] or '(unknown)'}  (integration: {info['integration_branch']})",
        "  clean: " + ("yes" if info["is_clean"] else f"no ({show_count(info['dirty_count'])} path(s))"),
        f"  landing: {verdict}",
    ]
    return "\n".join(lines + format_primary_findings(info))


def format_scan_table(checkouts: List[Dict[str, Any]],
                      primary_landing: Optional[Dict[str, Any]] = None) -> str:
    """Format checkout preservation evidence alongside the primary's Phase 0 snapshot."""
    lines = [
        "| Directory | Type | Branch | Clean | Activity | Stashes | Refs to preserve | Integration commits (ahead/behind) | Disposition | Reason |",
        "|---|---|---|:---:|:---:|:---:|:---:|:---:|---|---|",
    ]
    for c in checkouts:
        primary = primary_landing if primary_landing and c["path"] == primary_landing["path"] else None
        state = primary or c
        clean_str = "✅" if state["is_clean"] else f"❌ ({show_count(state['dirty_count'])})"
        stash_str = show_count(state.get("stash_count", c["stash_count"]))
        commits = "—"
        if primary:
            behind = primary.get("behind_integration")
            ahead = primary.get("unpushed_on_integration") if behind is not None else None
            commits = f"{show_count(ahead)}/{show_count(behind)}"
        act = c.get("activity", {})
        tier = act.get("activity_tier", "DORMANT")
        if tier == "ACTIVE_WRITING":
            act_str = f"🔥 Active ({act.get('modified_10m_count', 0)} in 10m)"
        elif tier == "RECENT_IDLE":
            act_str = f"⏳ Idle ({act.get('modified_60m_count', 0)} in 60m)"
        else:
            act_str = "💤 Dormant"

        lines.append(
            f"| `{c['name']}` | {c['checkout_type']} | `{state['current_branch']}` | {clean_str} | {act_str} | {stash_str} | {format_ref_count(c)} | {commits} | **{c['disposition']}** | {c['disposition_reason']} |"
        )
    return "\n".join(lines)


def format_completion_and_followup_summary(checkouts: List[Dict[str, Any]]) -> str:
    """Formats actionable recommendations for incomplete or in-flight checkouts."""
    sections = []
    for c in checkouts:
        comp = c.get("completion", {})
        followup = c.get("agent_followup")
        rec_deep = comp.get("recommend_deep_scan", False)
        issue = c.get("canonical_issue")
        issue_str = f" (Linked Issue: GH-#{issue})" if issue else ""

        if followup or rec_deep or (comp.get("completed") is False and c.get("disposition") != "PRIMARY_CHECKOUT"):
            block = [f"#### `{c['name']}`{issue_str}"]
            block.append(f"- **Completion Status**: {comp.get('summary', 'In-flight')}")
            if rec_deep:
                block.append("- **Assessment Confidence**: Low / Ambiguous — *recommend deeper scan (`/recon` or `/debug-mantra`)*")
            if followup:
                block.append(f"- **Actionable Next Step**: {followup}")
            sections.append("\n".join(block))

    if not sections:
        return ""

    header = "### 📋 In-Flight Checkouts & Follow-up Guidance\n\n"
    return header + "\n\n".join(sections) + "\n"


def main():
    import argparse
    # GH-852: abort a stalled HTTP transfer instead of waiting on a dead socket (see merge_cleanup.main).
    os.environ.setdefault("GIT_HTTP_LOW_SPEED_LIMIT", "1000")
    os.environ.setdefault("GIT_HTTP_LOW_SPEED_TIME", "120")
    parser = argparse.ArgumentParser(description="Scan and audit Git worktrees and clones.")
    parser.add_argument("--root", action="append", help="Root directory to scan (defaults to standard repo roots)")
    parser.add_argument("--prefix", default="", help="Filter checkouts by name prefix/substring")
    parser.add_argument("--primary", default=None, help="Path to the primary working repo")
    parser.add_argument("--exclude", action="append", default=[], help="Pattern to exclude from teardown")
    parser.add_argument("--json", action="store_true", help="Output results as JSON")
    parser.add_argument("--integration-branch", default="development", help="Branch local refs must have landed on (default: development)")

    parser.add_argument("--check-transcript-parking", metavar="CHECKOUT",
                        help="Read-only transcript check before remote docs parking")
    parser.add_argument("--parking-tip", metavar="COMMIT",
                        help="Exact commit to inspect for transcript parking (default: HEAD)")
    args = parser.parse_args()

    if args.parking_tip and not args.check_transcript_parking:
        parser.error("--parking-tip requires --check-transcript-parking")
    if args.check_transcript_parking:
        path = Path(args.check_transcript_parking).expanduser()
        if args.parking_tip and not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", args.parking_tip):
            parser.error("--parking-tip must be an exact commit OID")
        tip = run_git(path, ["rev-parse", "--verify", (args.parking_tip or "HEAD") + "^{commit}"])
        if not (path / ".git").exists() or tip.returncode:
            print(f"Cannot resolve the candidate checkout and commit. {PARKING_REFUSED}")
            return 1
        baseline = f"refs/remotes/origin/{args.integration_branch}"
        problem = transcript_parking_problem(path, baseline, [tip.stdout.strip()], require_origin=True)
        if problem:
            print(f"{problem} {PARKING_REFUSED}")
            return 1
        print(f"No transcript parking refusal for inspected commit {tip.stdout.strip()}.")
        return 0

    primary_repo = Path(args.primary).expanduser() if args.primary else Path.cwd()
    if args.root:
        search_roots, sib = [Path(r).expanduser() for r in args.root], None
        roots_line = "Scanned roots: " + ", ".join(str(r) for r in search_roots)
    else:
        search_roots, sib, roots_line = default_scan_roots(primary_repo)

    checkouts = scan_directories(search_roots, prefix_filter=args.prefix, primary_repo=primary_repo, excludes=args.exclude, integration_branch=args.integration_branch, sibling_root=sib)

    if args.json:
        print(roots_line, file=sys.stderr)  # stdout stays machine-readable
        print(json.dumps(checkouts, indent=2))
    else:
        print(f"### Git Checkout Audit ({len(checkouts)} found)\n")
        print(roots_line + "\n")
        print(format_scan_table(checkouts) + "\n")
        summary = format_completion_and_followup_summary(checkouts)
        if summary:
            print(summary)


if __name__ == "__main__":
    sys.exit(main())
