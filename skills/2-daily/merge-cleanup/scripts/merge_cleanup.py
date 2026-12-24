#!/usr/bin/env python3
"""merge_cleanup.py — Master orchestrator for the /merge-cleanup skill.

Implements the 6-phase ladder:
1. Discover & Inventory checkouts.
2. Active Process & Session Inspection.
3. Git Safety & Worktree Verification.
4. PR Matrix & Topological Sorting.
5. Safe Execution & Post-Merge Reconciliation.
6. Safe Teardown conforming strictly to WORKTREE-SAFETY.md.
"""

import json
import re
import os
import sys

if "--plan" in sys.argv[1:]:  # GH-1904: a read-only plan leaves no bytecode cache beside the driver either
    sys.dont_write_bytecode = True
import argparse
import subprocess
import shutil
import stat
import time
import signal
import shlex
from pathlib import Path
from typing import List, Dict, Any, Optional, Set, Tuple

from scan_clones import (
    _within,
    sibling_root,
    same_origin,
    is_safe_deletable_path,
    default_scan_roots,
    standalone_scan_roots,
    primary_safe_roots,
    scan_directories,
    inspect_checkout,
    inspect_primary_landing,
    format_primary_landing,
    format_primary_findings,
    format_ref_count,
    format_scan_table,
    format_completion_and_followup_summary,
    format_issue_marker_body,
    run_git,
    _normalize_remote,
)
from toposort_prs import (
    fetch_open_prs,
    toposort_prs,
    format_pr_table,
    FetchError,
    extract_touched_files,
)
import scan_clones
from scan_clones import GH_BIN_ENV
import attempt_record
import batch_record
import ledger_merge
import merge_plan
from ledger_merge import (
    LEDGER_DUMP,
    pre_merge_ledger_gate,
    resolve_ledger_conflict,
    tool_path,
)
import json
import tempfile

# Labels that mean "do not land this" (#444): the merge loop never touches a PR carrying one.
HOLD_LABEL_TOKENS = ("hold", "do not merge", "do-not-merge", "blocked", "wip")
_TITLE_HOLD_RE = re.compile(r"\b(do\.?\s?not\.?\s?merge|do-not-merge|dnm|wip|hold|blocked|no\s+merge)\b", re.I)
# GH-1903: the one hold a --slow-path-receipt landing may pass, and the receipt comment's two checked fields.
SLOW_PATH_HOLD = "hold: slow-path"
SLOW_PATH_RECEIPT_MARKER = "SHA-Bound Slow Path Receipt"
_RECEIPT_HEAD_RE = re.compile(r"^[ \t]*Head SHA:[ \t]*(?:`([0-9a-fA-F]{40})`|([0-9a-fA-F]{40}))[ \t]*$")
HOSTED_WAIT_ENV = "MERGE_CLEANUP_HOSTED_WAIT_S"
HOSTED_POLL_ENV = "MERGE_CLEANUP_HOSTED_POLL_S"
# GH-629: the run for a just-pushed head can take a few seconds to appear in `gh run list`; an
# empty answer inside this window is "not yet", not "no hosted workflow". Only after it elapses
# does an empty list select the local writer.
HOSTED_GRACE_ENV = "MERGE_CLEANUP_HOSTED_GRACE_S"
# GH-1127 / #1131: reconcile locally by default. The hosted lane is on-demand (pre-promotion
# dispatch), so waiting for it after a merge only burns the grace window. Set this to 1 to wait for
# a hosted run you dispatched deliberately; the old hosted-first behavior is otherwise unchanged.
USE_HOSTED_ENV = "MERGE_CLEANUP_USE_HOSTED"

# GH-1066 / GH-1158: landing plan required for queues of 3+ PRs before any mutation
EXIT_LANDING_PLAN_REQUIRED = 5


def _gh_bin() -> str:
    return os.environ.get(GH_BIN_ENV) or "gh"


def _gh(args: List[str], cwd: Path, timeout: int = 180) -> subprocess.CompletedProcess:
    try:
        return subprocess.run([_gh_bin()] + args, cwd=str(cwd), capture_output=True, text=True, check=False, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return subprocess.CompletedProcess(args=args, returncode=127, stdout="", stderr=str(exc))

# --- GH-1597: Tool version checks (Git >= 2.38.0, GitHub CLI >= 2.18.0) ---
_GH_VERSION_CHECKED: Optional[Tuple[bool, str]] = None
_GH_WARNED: bool = False
_GIT_VERSION_CHECKED: Optional[Tuple[bool, str]] = None
_GIT_WARNED: bool = False


def _parse_version(v_str: str) -> Optional[Tuple[int, int, int]]:
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", v_str)
    if not m:
        return None
    major = int(m.group(1))
    minor = int(m.group(2))
    patch = int(m.group(3)) if m.group(3) else 0
    return (major, minor, patch)


def check_gh_version() -> Optional[str]:
    """Checks gh version against minimum 2.18.0 (required for headRefOid field).
    Memoized to prevent duplicate checks."""
    global _GH_VERSION_CHECKED
    if _GH_VERSION_CHECKED is not None:
        ok, msg = _GH_VERSION_CHECKED
        return msg if not ok else None
    res = _gh(["--version"], Path("."))
    out = res.stdout.strip() or res.stderr.strip()
    ver = _parse_version(out)
    if ver is None:
        _GH_VERSION_CHECKED = (True, "")
        return None
    if ver < (2, 18, 0):
        ver_str = f"{ver[0]}.{ver[1]}.{ver[2]}"
        msg = (f"gh version {ver_str} is below the required 2.18.0 minimum for PR discovery (headRefOid field); "
               "upgrade gh (e.g. https://cli.github.com or release .deb on Ubuntu/Debian).")
        _GH_VERSION_CHECKED = (False, msg)
        return msg
    _GH_VERSION_CHECKED = (True, "")
    return None


def warn_gh_version_if_needed() -> Optional[str]:
    """Emits gh version warning once if gh is below minimum 2.18.0."""
    global _GH_WARNED
    msg = check_gh_version()
    if msg and not _GH_WARNED:
        _GH_WARNED = True
        log_err(f"PRE-FLIGHT: {msg}")
        return msg
    return None


def check_git_version() -> Optional[str]:
    """Checks git version against minimum 2.38.0 (required for git merge-tree --write-tree).
    Memoized to prevent duplicate checks."""
    global _GIT_VERSION_CHECKED
    if _GIT_VERSION_CHECKED is not None:
        ok, msg = _GIT_VERSION_CHECKED
        return msg if not ok else None
    res = run_git(Path("."), ["--version"], timeout=5)
    out = res.stdout.strip() or res.stderr.strip()
    ver = _parse_version(out)
    if ver is None:
        _GIT_VERSION_CHECKED = (True, "")
        return None
    if ver < (2, 38, 0):
        ver_str = f"{ver[0]}.{ver[1]}.{ver[2]}"
        msg = (f"git version {ver_str} is below the required 2.38.0 minimum for landing forecast (git merge-tree --write-tree); "
               "upgrade git (e.g. ppa:git-core/ppa on Ubuntu/Debian).")
        _GIT_VERSION_CHECKED = (False, msg)
        return msg
    _GIT_VERSION_CHECKED = (True, "")
    return None


def warn_git_version_if_needed() -> Optional[str]:
    """Emits git version warning once if git is below minimum 2.38.0."""
    global _GIT_WARNED
    msg = check_git_version()
    if msg and not _GIT_WARNED:
        _GIT_WARNED = True
        log_warn(f"PRE-FLIGHT: {msg}")
        return msg
    return None



# --- GH-623: network resilience — bounded calls, transient-only retry, defer instead of stop ----
# The incident run lost 3 of 7 PRs to one DNS failure and never retried anything. The contract,
# pinned by TestGh623Resilience: a TRANSIENT network failure is retried 3 times total (sleeps of
# 2s then 4s between the three calls) and, at the two pre-decision call sites, DEFERS that one PR
# while the rest of the queue continues; anything non-transient stops exactly as before. A hung
# call reaches this machinery because every retry-site git call is bounded in time (_net_git).

RETRY_ATTEMPTS = 3
RETRY_BACKOFF_S = (2, 4)      # sleeps BETWEEN attempts: 3 calls, 2 sleeps
MERGEABLE_POLL_ATTEMPTS = 6   # UNKNOWN mergeability right after a landing: poll up to 6 × 15s
MERGEABLE_POLL_S = 15
NET_TIMEOUT_S = 180           # bound for network git calls (_gh bounds its own subprocess)
PUSH_GATE_TIMEOUT_S = 3600    # a push to the integration branch runs the pre-push hook, which can run a gate
GATE_PROBE_TIMEOUT_S = 60     # GH-1606: validate.sh --print-mode toolchain probe (no suites run)
DEFAULT_CANARY_TIMEOUT_S = 300  # bound for intermediate canary execution in disposable clone

# GH-1226: every PR this run merged, for the post-run merged ⊆ --prs assertion (batch or not).
_MERGED_THIS_RUN: set[int] = set()
# GH-1226: the pinned head each PR may merge at, passed to `gh pr merge --match-head-commit` so GitHub
# rejects a head pushed after the final refresh. A module map keeps
# execute_pr_merge's signature for the Phase-A stubs.
_MATCH_HEAD: Dict[int, str] = {}
# GH-1226 (from #1231): a pinned head whose required checks are still running is waited for, bounded,
# before it is deferred.
CHECKS_WAIT_ENV = "MERGE_CLEANUP_CHECKS_WAIT_S"
CHECKS_POLL_ENV = "MERGE_CLEANUP_CHECKS_POLL_S"


def _off_pin(info: Dict[str, Any], match_head: Optional[str]) -> bool:
    """GH-1226: a MERGED read counts as this run's landing only at the pinned head. Both merge
    confirmation paths use this one predicate so they cannot drift apart again."""
    return bool(match_head) and info.get("headRefOid") != match_head

TRANSIENT_RE = re.compile(
    r"could not resolve host|connection refused|connection timed out|timed out|TLS|SSL|rate limit"
    r"|operation too slow|connection reset"
    r"|cannot lock ref|unable to create .*\.lock",  # GH-1475 (F5): a concurrent fetch's ref lock
    re.I,
)

_sleep = time.sleep  # module alias so tests can record the schedule without waiting for it


def _transient(err: str) -> bool:
    return bool(TRANSIENT_RE.search(err or ""))


def _net_git(cwd: Path, args: List[str], timeout: float = NET_TIMEOUT_S, env=None) -> subprocess.CompletedProcess:
    """run_git with a finite timeout for network call sites. A hung git call becomes the same
    non-zero failure shape as any other error (rc 124, "timed out" diagnostic) so the retry
    loop can classify it; a plain run_git call with no timeout stays unbounded by default."""
    try:
        return run_git(cwd, args, timeout=timeout, **({"env": env} if env is not None else {}))
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args=args, returncode=124, stdout="",
                                           stderr=f"timed out after {timeout}s: git {' '.join(args)}")


def _retry_call(attempt_fn, describe: str):
    """Run `attempt_fn() -> CompletedProcess` up to RETRY_ATTEMPTS times, sleeping
    RETRY_BACKOFF_S between attempts, retrying only transient failures. Returns the last
    CompletedProcess; callers keep their existing non-zero handling."""
    result = None
    for attempt in range(RETRY_ATTEMPTS):
        result = attempt_fn()
        if result.returncode == 0:
            return result
        if not _transient(result.stderr):
            return result
        if attempt < RETRY_ATTEMPTS - 1:
            wait = RETRY_BACKOFF_S[min(attempt, len(RETRY_BACKOFF_S) - 1)]
            log(f"{describe}: transient network failure ({result.stderr.strip()[:120]}) — "
                f"retry {attempt + 2}/{RETRY_ATTEMPTS} in {wait}s")
            _sleep(wait)
    return result


def run_command_in_session(cmd: str, cwd: Path, timeout: Optional[int] = None) -> Tuple[int, str, str]:
    """Bound a check's session, terminate its remaining group, and reap the direct child."""
    p = subprocess.Popen(["bash", "-c", cmd], cwd=str(cwd), stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, start_new_session=True)

    def stop_group():
        try:
            os.killpg(p.pid, signal.SIGTERM)
        except ProcessLookupError:
            return
        time.sleep(0.1)
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        except PermissionError:
            # macOS can refuse a signal to a group containing only adopted zombies.
            # Suppress that case only after observing no live group members.
            members = subprocess.run(["ps", "-axo", "pgid=,stat="],
                                     capture_output=True, text=True, timeout=2)
            if members.returncode or any(
                    len(row) == 2 and row[0] == str(p.pid) and not row[1].startswith("Z")
                    for row in (line.split() for line in members.stdout.splitlines())):
                raise

    try:
        stdout, stderr = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        stop_group()
        try:
            stdout, stderr = p.communicate(timeout=2)
        except subprocess.TimeoutExpired as exc:
            # A descendant that escaped the session may retain a pipe. Do not wait forever.
            for stream in (p.stdout, p.stderr):
                if stream:
                    stream.close()
            p.wait(timeout=2)
            raise subprocess.TimeoutExpired(cmd, timeout, output=exc.output, stderr=exc.stderr)
        raise subprocess.TimeoutExpired(cmd, timeout, output=stdout, stderr=stderr)
    except BaseException:
        stop_group()
        p.wait(timeout=2)
        raise
    else:
        # A completed/nonzero leader can leave redirected descendants alive too.
        stop_group()
        return p.returncode, stdout, stderr


def _scratch_keep_reason(path: Path) -> Optional[str]:
    """GH-1475 (P2.3 QA): why a tool scratch folder must stay, or None when it may go. Kept when a
    process holds it (or lsof cannot tell), or when a clone inside has untracked files, a stash, a
    linked worktree, or tracked changes outside an in-progress merge. The tool's own simulations
    leave tracked changes only under MERGE_HEAD, so anything else is someone's work."""
    handles = scan_clones.inspect_open_handles(path)
    if not handles.get("verified") or handles.get("active"):
        return f"in use or unverifiable ({handles.get('details') or 'lsof'})"
    for git_dir in [path / ".git", *path.glob("*/.git"), *path.glob("*/*/.git")]:
        if not git_dir.exists():
            continue
        repo = git_dir.parent
        st = run_git(repo, ["status", "--porcelain", "--untracked-files=normal"])
        stash = run_git(repo, ["stash", "list"])
        if st.returncode or stash.returncode:
            return f"cannot read git state of {repo.name}"
        lines = st.stdout.splitlines()
        if any(line.startswith("??") for line in lines) or stash.stdout.strip():
            return f"untracked files or a stash in {repo.relative_to(path)}"
        merging = run_git(repo, ["rev-parse", "-q", "--verify", "MERGE_HEAD"]).returncode == 0
        if lines and not merging:
            return f"tracked changes outside a merge in {repo.relative_to(path)}"
        wt = run_git(repo, ["worktree", "list", "--porcelain"])
        if wt.returncode or sum(l.startswith("worktree ") for l in wt.stdout.splitlines()) > 1:
            return f"linked worktree or unreadable worktree list in {repo.relative_to(path)}"
        # GH-1726 (#1578): landing (`pr-*/repo`) and verify clones may hold a repair no remote has.
        # `merge-check-*` clones track the local primary, so they keep today's policy.
        if repo.name.startswith("verify-") or (repo.name == "repo" and repo.parent.name.startswith("pr-")):
            lost = _unpublished_reason(repo)
            if lost:
                return f"{lost} in {repo.relative_to(path)}"
    return None


def _unpublished_reason(repo: Path) -> Optional[str]:
    """GH-1726 (#1578): why this landing/verify clone holds a commit no remote-tracking ref has (a git
    error counts), else None. A verify clone's detached HEAD is the repair fetched from the landing
    clone, so it is published only when a sibling `pr-*/repo` in the same holder has that exact
    commit's history under its remote-tracking refs (the repair was pushed from there)."""
    branches = run_git(repo, ["rev-list", "--max-count=1", "--branches", "--not", "--remotes"])
    if branches.returncode or branches.stdout.strip():
        return "a local branch holds a commit no remote has (or git could not tell)"
    head = run_git(repo, ["rev-list", "--max-count=1", "HEAD", "--not", "--remotes"])
    if head.returncode:
        return "git could not tell whether HEAD is published"
    if not head.stdout.strip():
        return None
    if repo.name.startswith("verify-"):
        oid = run_git(repo, ["rev-parse", "HEAD"]).stdout.strip()
        for sibling in sorted(repo.parent.glob("pr-*/repo")):
            seen = run_git(sibling, ["rev-list", "--max-count=1", oid, "--not", "--remotes"])
            if oid and seen.returncode == 0 and not seen.stdout.strip():
                return None
    return "HEAD holds a commit no remote has"


def _remove_own_scratch(path: Path, prefix: str, root: Optional[Path] = None) -> bool:
    """GH-1475 (F1): delete a tool-created scratch directory. Proven first (GH-567): a real,
    non-symlink directory directly under the resolved `root` (default: the temp root), named with
    `prefix`. Anything else, or any error, keeps it and returns False."""
    try:
        root = (root or Path(tempfile.gettempdir())).resolve()
        if (not path.name.startswith(prefix) or path.is_symlink() or not path.is_dir()
                or path.resolve().parent != root):
            log_warn(f"Not removing {path}: not a {prefix}* directory under {root}")
            return False
        reason = _scratch_keep_reason(path)
        if reason:
            log(f"Keeping {path}: {reason}")
            return False
        shutil.rmtree(path)
        return True
    except OSError as exc:
        log_warn(f"Could not remove {path}: {exc}")
        return False


def _release_landed_scratch(landed: List[Tuple[Path, str]], workdir: Path) -> List[str]:
    """GH-1475 (P2.3) exit-3 release of landed PRs' clones. GH-1726: `verify-*` entries go first, because a
    verify clone's HEAD is judged published only while its sibling landing clone (the one that pushed the
    repair) still exists."""
    return [d.name for d, prefix in sorted(landed, key=lambda e: e[1] != "verify-")
            if d.exists() and _remove_own_scratch(d, prefix, root=workdir)]


KEEP_SCRATCH_ENV = "MERGE_CLEANUP_KEEP_WORKDIRS"
SCRATCH_PREFIXES = ("merge-cleanup-", "merge-check-")
SCRATCH_MIN_AGE_S = 3600
# tempfile.mkdtemp names (8 chars) and the only entries the tool writes inside each folder.
_SCRATCH_SHAPE = {p: re.compile(rf"^{p}[a-z0-9_]{{8}}$") for p in SCRATCH_PREFIXES}
_SCRATCH_CHILD = {"merge-cleanup-": re.compile(r"^(pr-\d+-[0-9a-f]{8}-[a-z0-9_]{8}|verify-[0-9a-f]{8})$"),
                  "merge-check-": re.compile(r"^repo$")}


def _tool_shaped(d: Path, prefix: str) -> bool:
    try:
        return bool(_SCRATCH_SHAPE[prefix].match(d.name)) and all(
            _SCRATCH_CHILD[prefix].match(c.name) for c in d.iterdir())
    except OSError:
        return False


def _other_merge_cleanup_running() -> Optional[bool]:
    """True/False from `pgrep -f merge_cleanup.py` (ignoring this process and its wrappers); None
    when the probe cannot answer, which callers treat as "maybe"."""
    try:
        res = subprocess.run(["pgrep", "-f", r"merge_cleanup\.py"], capture_output=True, text=True,
                             timeout=5, check=False)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None
    if res.returncode == 1:
        return False
    if res.returncode != 0:
        return None
    mine = scan_clones._ancestor_pids()
    return any(p.isdigit() and int(p) not in mine for p in res.stdout.split())


_PR_CHILD = re.compile(r"^pr-(\d+)-[0-9a-f]{8}-[a-z0-9_]{8}$")


def _prune_merged_children(holder: Path, primary_repo: Path, branch: str, reconciled) -> List[str]:
    """GH-1726: inside an idle retained holder, remove each `pr-N-*` landing clone whose PR was merged
    and reconciled by THIS process, whatever the keep count or age floor says. Everything must hold:
    both origins are the same canonical GitHub repo; live GitHub says that PR is MERGED into `branch`
    at the primary's exact repo URL; its merge commit is in the primary's `origin/<branch>`; and the
    child's full HEAD is the PR's final head (so a never-pushed repair keeps it). The shared keep
    reason still runs inside `_remove_own_scratch`. Any failed check leaves the child to the old rules."""
    primary_slug = scan_clones.canonical_github_slug(origin_url(primary_repo) or "")
    handles = scan_clones.inspect_open_handles(holder)
    if not primary_slug or not handles.get("verified") or handles.get("active"):
        return []
    # A verify clone whose HEAD no ref of its own covers is judged published only through a sibling landing
    # clone (`_unpublished_reason`). Deleting that sibling early would strand it, so such a holder is left to
    # the ordinary rules, which remove both together.
    for verify in holder.glob("verify-*"):
        own = run_git(verify, ["rev-list", "--max-count=1", "HEAD", "--not", "--remotes"])
        if own.returncode or own.stdout.strip():
            return []
    removed = []
    for child in sorted(holder.iterdir()):
        m = _PR_CHILD.match(child.name)
        if not m or int(m.group(1)) not in reconciled:
            continue
        n = int(m.group(1))
        repo = child / "repo"
        theirs = run_git(repo, ["remote", "get-url", "origin"])
        head = run_git(repo, ["rev-parse", "HEAD"])
        if (theirs.returncode or scan_clones.canonical_github_slug(theirs.stdout) != primary_slug
                or head.returncode or not head.stdout.strip()):
            continue
        info = refresh_pr(n, primary_repo)
        merge_oid = (info.get("mergeCommit") or {}).get("oid")
        if (info.get("error") or info.get("state") != "MERGED" or info.get("baseRefName") != branch
                or str(info.get("url", "")).lower() != f"https://github.com/{primary_slug}/pull/{n}"
                or not merge_oid or info.get("headRefOid") != head.stdout.strip()):
            continue
        if run_git(primary_repo, ["merge-base", "--is-ancestor", merge_oid, f"origin/{branch}"]).returncode:
            continue
        if _remove_own_scratch(child, f"pr-{n}-", root=holder):
            removed.append(child.name)
    return removed


def prune_retained_scratch(current: Optional[Path] = None, primary_repo: Optional[Path] = None,
                           integration_branch: Optional[str] = None, reconciled=()) -> None:
    """GH-1475 (P2.3, F1): bound retained landing and check clones. Per prefix, keep the newest
    MERGE_CLEANUP_KEEP_WORKDIRS (default 3) and anything touched in the last hour; remove older ones
    only when `lsof` verifies nothing holds them. Skipped while another merge_cleanup.py may run.
    GH-1726: with `primary_repo`, `integration_branch` and `reconciled` (PR numbers merged and
    reconciled by this process), their proven-published landing clones go first, floors aside."""
    try:
        keep = int(os.environ.get(KEEP_SCRATCH_ENV, "3"))
        keep = keep if keep >= 0 else 3
    except ValueError:
        keep = 3
    other = _other_merge_cleanup_running()
    if other is not False:
        log(f"Scratch pruning skipped: {'another merge_cleanup.py is running' if other else 'process check unavailable'}")
        return
    root = Path(tempfile.gettempdir()).resolve()
    now = time.time()
    pruned, kept = [], []
    for prefix in SCRATCH_PREFIXES:
        found = []
        try:
            for d in root.iterdir():
                try:
                    st = d.lstat()
                except OSError:
                    continue
                if (d.name.startswith(prefix) and stat.S_ISDIR(st.st_mode) and st.st_uid == os.getuid()
                        and (current is None or d != current.resolve())):
                    found.append((st.st_mtime, d))
        except OSError as exc:
            log_warn(f"Scratch pruning skipped: cannot list {root} ({exc})")
            return
        if prefix == "merge-cleanup-" and reconciled and primary_repo is not None and integration_branch:
            for _mtime, d in list(found):
                if not _tool_shaped(d, prefix):
                    continue
                gone = _prune_merged_children(d, primary_repo, integration_branch, reconciled)
                pruned += [f"{d.name}/{name}" for name in gone]
                try:
                    if gone and not any(d.iterdir()):
                        d.rmdir()
                        found = [(t, x) for t, x in found if x != d]
                except OSError:
                    pass
        found.sort(reverse=True)
        for mtime, d in found[keep:]:
            if now - mtime < SCRATCH_MIN_AGE_S:
                continue
            if not _tool_shaped(d, prefix):
                kept.append(f"{d.name} (not a tool-shaped folder)")
            elif _remove_own_scratch(d, prefix):
                pruned.append(d.name)
            else:
                kept.append(d.name)
    if pruned or kept:
        log(f"Scratch pruning: removed {len(pruned)} old retained clone folder(s) under {root}"
            + (f"; kept {len(kept)}: " + ", ".join(kept) if kept else ""))


def run_isolated_check(primary_repo: Path, command: str, timeout: int) -> Tuple[int, str, str]:
    """Run a bounded check in a retained independent full clone, never in primary."""
    raw = tempfile.mkdtemp(prefix="merge-check-")
    if not raw or not Path(raw).is_dir():
        raise OSError("check clone allocation failed")
    holder = Path(raw).resolve()
    if holder == primary_repo.resolve():
        raise OSError("check clone allocation resolved to primary")
    clone = holder / "repo"
    log(f"Check clone retained at {clone}")
    copied = _net_git(holder, ["clone", "--quiet", "--no-local", str(primary_repo), str(clone)])
    if copied.returncode:
        return copied.returncode, copied.stdout, copied.stderr
    return run_command_in_session(command, cwd=clone, timeout=timeout)


def log(msg: str):
    print(f"merge-cleanup: {msg}")


def log_warn(msg: str):
    print(f"merge-cleanup: WARNING — {msg}", file=sys.stderr)


# GH-1064: while a batch is landing, the errors logged for the PR in hand are kept so a hard stop
# can be recorded against that PR with its own diagnostic, whichever of the loop's returns fired.
_ERR_SINK: Optional[Dict[str, Any]] = None

# GH-1797: an off-pin plan reads per-PR repair history (attempt records) from the pinned coordinator, the
# only checkout that holds it. Reads only: every record write needs --execute, which the pin refuses off-pin.
_REPAIR_HISTORY_ROOT: Optional[Path] = None


def repair_history_root(primary: Path) -> Path:
    return _REPAIR_HISTORY_ROOT or primary


def log_err(msg: str):
    print(f"merge-cleanup: ERROR — {msg}", file=sys.stderr)
    if _ERR_SINK is not None:
        _ERR_SINK["errs"].append(msg.strip())


def resolve_merge_policy(repo_path: Path, strategy: Optional[str] = None) -> Dict[str, Any]:
    """Read the maintainer's target-project policy, never the installed harness's policy."""
    policy_path = repo_path / ".merge-cleanup.json"
    try:
        data = json.loads(policy_path.read_text(encoding="utf-8"))
        source = str(policy_path)
    except FileNotFoundError as exc:
        if policy_path.is_symlink() or not repo_path.is_dir():
            raise ValueError(f"cannot read merge policy {policy_path}: {exc}") from exc
        data, source = {}, "legacy default (no .merge-cleanup.json)"
    except (OSError, ValueError) as exc:
        raise ValueError(f"cannot read merge policy {policy_path}: {exc}") from exc
    if not isinstance(data, dict) or set(data) - {"preserve_commit_history", "qualification", "group_build",
                                                  "default_landing_plan"}:
        raise ValueError(f"{policy_path}: expected an object with only preserve_commit_history, "
                         "qualification, group_build and default_landing_plan")
    # GH-1894: the opt-in for `--build` (one gated group branch and one aggregate PR); a strict JSON boolean.
    if "group_build" in data and type(data["group_build"]) is not bool:
        raise ValueError(f"{policy_path}: group_build must be a JSON boolean")
    # GH-1383: the plan a merging run of 2+ PRs uses when it names none; an explicit --landing-plan wins.
    if "default_landing_plan" in data and data["default_landing_plan"] not in ("direct", "local"):
        raise ValueError(f"{policy_path}: default_landing_plan must be \"direct\" or \"local\"")
    preserve = data.get("preserve_commit_history", False)
    if type(preserve) is not bool:
        raise ValueError(f"{policy_path}: preserve_commit_history must be a JSON boolean")
    # GH-1159: the repo's own batch-sweep cadence; absent means no sweep command is printed.
    qual = data.get("qualification")
    if qual is not None:
        if (not isinstance(qual, dict)
                or set(qual) - {"full_suite", "sweep_command", "canary_command", "wait_for_checks"}
                or qual.get("full_suite") not in ("promotion", "per_batch", "none")):
            raise ValueError(f"{policy_path}: qualification must be an object with full_suite "
                             "promotion|per_batch|none and optional sweep_command / canary_command / "
                             "wait_for_checks")
        cmd = qual.get("sweep_command")
        if cmd is not None and (not isinstance(cmd, str) or not cmd.strip()
                                or qual["full_suite"] == "none"):
            raise ValueError(f"{policy_path}: qualification.sweep_command must be a non-empty "
                             "string, and is not allowed with full_suite none")
        canary = qual.get("canary_command")
        if canary is not None and (not isinstance(canary, str) or not canary.strip()):
            raise ValueError(f"{policy_path}: qualification.canary_command must be a non-empty string")
        # GH-1475 (F6): named checks to wait for even when the repo requires none.
        names = qual.get("wait_for_checks")
        if names is not None and (not isinstance(names, list) or not names
                                  or not all(isinstance(n, str) and n.strip() for n in names)):
            raise ValueError(f"{policy_path}: qualification.wait_for_checks must be a non-empty list of "
                             "check names")
    if strategy not in (None, "merge", "squash", "rebase"):
        raise ValueError(f"unsupported merge strategy: {strategy!r}")
    if preserve and strategy not in (None, "merge"):
        raise ValueError(f"{policy_path}: preserve_commit_history=true requires --strategy merge; "
                         f"--strategy {strategy} is not permitted")
    result = {"preserve_commit_history": preserve,
              "strategy": strategy or ("merge" if preserve else "squash"), "source": source,
              "qualification": qual}
    if "group_build" in data:  # absent stays absent, so --show-merge-policy output is unchanged without it
        result["group_build"] = data["group_build"]
    if "default_landing_plan" in data:  # likewise printed only when set
        result["default_landing_plan"] = data["default_landing_plan"]
    return result


def check_merge_capability(repo_path: Path, policy: Dict[str, Any]) -> None:
    """An opted-in project must support merge commits; never change hosting settings."""
    if not policy["preserve_commit_history"]:
        return
    result = _gh(["repo", "view", "--json", "mergeCommitAllowed"], repo_path)
    try:
        info = json.loads(result.stdout) if result.returncode == 0 else {}
    except ValueError:
        info = {}
    if not isinstance(info, dict) or info.get("mergeCommitAllowed") is not True:
        raise ValueError("history preservation requires GitHub merge commits, but availability "
                         "was not confirmed; no fallback or settings change. "
                         + (result.stderr.strip() or "Check the repository's merge settings."))


def execute_pr_merge(pr_num: int, repo_path: Path, strategy: Optional[str] = None,
                     dry_run: bool = True) -> Tuple[bool, str]:
    """Merge through the project policy even when called without the CLI orchestrator.
    GH-1140/#1084: returns the merge OID it verified, so the caller records evidence it holds
    instead of re-querying fallibly after the fact."""
    try:
        policy = resolve_merge_policy(repo_path, strategy)
        check_merge_capability(repo_path, policy)
    except ValueError as exc:
        log_err(f"PR #{pr_num}: {exc}")
        return False, ""
    strategy = policy["strategy"]
    # GH-1381: merging never authorizes branch/worktree cleanup; teardown owns it.
    if dry_run:
        log(f"[DRY RUN] Would merge PR #{pr_num} via `gh pr merge {pr_num} --{strategy}`")
        return True, ""

    merge_args = ["pr", "merge", str(pr_num), f"--{strategy}"]
    match_head = _MATCH_HEAD.pop(pr_num, None)
    if match_head:
        merge_args += ["--match-head-commit", match_head]
    log(f"Merging PR #{pr_num} via `gh {' '.join(merge_args)}`...")
    res = _gh(merge_args, repo_path, timeout=600)
    if res.returncode != 0:
        # GH-852: gh can fail or be killed after GitHub has merged (#810). Only GitHub's own
        # MERGED + merge commit counts, the same evidence the zero-exit path requires below.
        info = refresh_pr(pr_num, repo_path)
        oid = (info.get("mergeCommit") or {}).get("oid")
        if info.get("state") == "MERGED" and oid and _off_pin(info, match_head):
            # GH-1226: merged, but not at the pinned head (--match-head-commit refused ours and
            # someone else merged a moved head). Never record or reconcile it as this run's landing.
            log_err(f"PR #{pr_num}: merged outside this run at head {str(info.get('headRefOid'))[:10]}, "
                    f"not the pinned {match_head[:10]} — not counted as this run's landing")
            return False, ""
        if info.get("state") == "MERGED" and oid:
            log_warn(f"`gh pr merge` exited {res.returncode} but PR #{pr_num} reads MERGED as {oid[:10]} — continuing")
            return True, oid
        log_err(f"Failed to merge PR #{pr_num}: {res.stderr.strip()}")
        return False, ""
    # E: a zero exit is not a landing (#510 class). The remote must say MERGED.
    for _ in range(6):
        info = refresh_pr(pr_num, repo_path)
        if info.get("state") == "MERGED" and (info.get("mergeCommit") or {}).get("oid"):
            if _off_pin(info, match_head):  # GH-1226: the same rule as the failed-command fallback
                log_err(f"PR #{pr_num}: reads MERGED at head {str(info.get('headRefOid'))[:10]}, not the pinned "
                        f"{match_head[:10]} — not counted as this run's landing")
                return False, ""
            log(f"✅ PR #{pr_num} is MERGED as {info['mergeCommit']['oid'][:10]}")
            return True, info["mergeCommit"]["oid"]
        time.sleep(2)
    log_err(f"PR #{pr_num}: `gh pr merge` exited 0 but the PR does not read MERGED on re-query — treating as failed")
    return False, ""


def refresh_pr(pr_num: int, repo_path: Path) -> Dict[str, Any]:
    """Live PR state, re-fetched before every decision (E). Any failure -> {"error": ...}.
    GH-1140/#444: `title` is fetched so the hold-marker scan can see title-carried vetoes; GH-1498: `body`
    so pr-minder's pre-write check can re-evaluate body-carried holds."""
    res = _gh(["pr", "view", str(pr_num), "--json",
               "number,state,isDraft,title,body,mergeable,headRefOid,headRefName,baseRefName,labels,mergeCommit,url,"
               "reviewDecision"], repo_path)
    if res.returncode != 0:
        return {"error": f"gh pr view #{pr_num} failed: {res.stderr.strip() or 'no diagnostic'}"}
    try:
        info = json.loads(res.stdout)
        assert isinstance(info, dict) and info.get("number") == pr_num
    except (ValueError, AssertionError) as exc:
        return {"error": f"gh pr view #{pr_num} returned unusable output: {exc}"}
    return info


def refresh_pr_with_retry(pr_num: int, repo_path: Path) -> Dict[str, Any]:
    """refresh_pr, retried on transient network failures (GH-623). A transient failure that
    survives the retries is still an {"error": ...} — the caller decides (pre-decision sites
    defer; anything non-transient stops as before)."""
    info: Dict[str, Any] = {"error": "not attempted"}
    for attempt in range(RETRY_ATTEMPTS):
        info = refresh_pr(pr_num, repo_path)
        err = info.get("error") or ""
        if not err or not _transient(err):
            return info
        if attempt < RETRY_ATTEMPTS - 1:
            wait = RETRY_BACKOFF_S[min(attempt, len(RETRY_BACKOFF_S) - 1)]
            log(f"PR #{pr_num}: transient refresh failure ({err[:120]}) — "
                f"retry {attempt + 2}/{RETRY_ATTEMPTS} in {wait}s")
            _sleep(wait)
    return info


def fetch_open_prs_with_retry(repo_path: str) -> List[Dict[str, Any]]:
    """Phase 4 discovery, retried on transient network failures (GH-623). Raises toposort
    FetchError after the retries are exhausted; an empty list now can only mean EMPTY."""
    last: Optional[FetchError] = None
    for attempt in range(RETRY_ATTEMPTS):
        try:
            return fetch_open_prs(repo_path)
        except FetchError as exc:
            last = exc
            if not _transient(str(exc)):
                raise
            if attempt < RETRY_ATTEMPTS - 1:
                wait = RETRY_BACKOFF_S[min(attempt, len(RETRY_BACKOFF_S) - 1)]
                log(f"PR discovery: transient network failure ({str(exc)[:120]}) — "
                    f"retry {attempt + 2}/{RETRY_ATTEMPTS} in {wait}s")
                _sleep(wait)
    raise last  # type: ignore[misc]


def _protect_stacked_dependents(info: Dict[str, Any], open_prs: List[Dict[str, Any]],
                                repo_path: Path, integration_branch: str) -> bool:
    """Retarget open stacked dependents before merging their base."""
    pr_num = info["number"]
    head = info.get("headRefName") or ""
    # GH-1662: a fork's head branch is not a branch of this repository, so a fork PR is nobody's stacked parent
    # (the sorter already says so). The live read carries no identity; the discovery list does.
    cross = info.get("isCrossRepository")
    if cross is None:
        cross = next((p.get("isCrossRepository") for p in open_prs if p.get("number") == pr_num), None)
    if cross:
        return True
    dependents = [p for p in open_prs
                  if p.get("number") != pr_num and (p.get("baseRefName") or "") == head]
    if not dependents:
        return True
    for dependent in dependents:
        dep_num = dependent["number"]
        res = _gh(["pr", "edit", str(dep_num), "--base", integration_branch], repo_path)
        if res.returncode != 0:
            log_warn(f"PR #{pr_num}: open stacked PR #{dep_num} could not be retargeted "
                     f"({res.stderr.strip() or 'gh pr edit failed'}); branches remain preserved")
            return False
        log(f"PR #{pr_num}: retargeted open stacked PR #{dep_num} from '{head}' to "
            f"'{integration_branch}' before merging the base PR")
    return True


def hold_label(info: Dict[str, Any]) -> Optional[str]:
    """The merge veto (#444): a hold LABEL by substring (repo convention), or a hold marker in the
    TITLE by word boundary — prose titles would false-positive on substrings like 'wipe'."""
    for lab in info.get("labels") or []:
        name = (lab.get("name") if isinstance(lab, dict) else str(lab)) or ""
        low = name.lower()
        if any(tok in low for tok in HOLD_LABEL_TOKENS):
            return name
    title = info.get("title") or ""
    if _TITLE_HOLD_RE.search(title):
        return f"title: {title.strip()[:80]}"
    return None


def changes_requested(info: Dict[str, Any]) -> bool:
    """A standing human CHANGES_REQUESTED vetoes a landing. A missing field (no reviews) does not."""
    return info.get("reviewDecision") == "CHANGES_REQUESTED"


def _hold_token_labels(info: Dict[str, Any]) -> List[str]:
    names = [((lab.get("name") if isinstance(lab, dict) else str(lab)) or "") for lab in info.get("labels") or []]
    return [n for n in names if any(tok in n.lower() for tok in HOLD_LABEL_TOKENS)]


def slow_path_receipt_problem(pr_num: int, head: str, repo_path: Path) -> str:
    """'' when a PR comment is a Slow Path receipt for `head`: its first non-blank line is the marker
    (a Markdown heading is fine, trailing text is not) and its single `Head SHA:` line names `head`.
    Anything else, including an unreadable comment list, is a problem: fail closed. Who posted the
    receipt and what the review found stay with the caller recipe; this binds the landing to a head."""
    res = _gh(["pr", "view", str(pr_num), "--json", "comments"], repo_path)
    if res.returncode != 0:
        return f"PR comments unreadable ({res.stderr.strip()[:120] or 'gh pr view failed'})"
    try:
        comments = json.loads(res.stdout).get("comments")
        assert isinstance(comments, list)
    except (ValueError, AttributeError, AssertionError):
        return "PR comments unreadable (unusable output)"
    for comment in comments:
        body = (comment.get("body") if isinstance(comment, dict) else "") or ""
        # Only CR/LF end a line: str.splitlines() also splits on \x0b, \x0c and others, which would let
        # trailing text hide behind a control character on the marker or the head line.
        lines = [ln for ln in re.split(r"\r\n|\r|\n", body) if ln.strip(" \t")]
        if not lines or lines[0].strip(" \t").lstrip("#").strip(" *\t") != SLOW_PATH_RECEIPT_MARKER:
            continue
        heads = [(m.group(1) or m.group(2)).lower() for m in map(_RECEIPT_HEAD_RE.match, lines) if m]
        if heads == [head.lower()]:
            return ""
    return f"no '{SLOW_PATH_RECEIPT_MARKER}' comment declares `Head SHA: {head}`"


def slow_path_landing_problem(info: Dict[str, Any], receipt_sha: str, repo_path: Path) -> str:
    """'' when a PR flagged with --slow-path-receipt may land past its hold on this snapshot: its only
    hold-token label is the canonical Slow Path hold, the title carries no hold marker, the live head is
    the receipt's, and a receipt comment declares that head. Every other state keeps the PR unlanded."""
    holds = _hold_token_labels(info)
    if not holds:
        return f"the PR does not carry '{SLOW_PATH_HOLD}'; a receipt never lands a PR un-held by hand"
    if len(holds) != 1 or holds[0].strip().lower() != SLOW_PATH_HOLD:
        return f"hold label(s) {', '.join(repr(h) for h in holds)} are not solely '{SLOW_PATH_HOLD}'"
    title = info.get("title") or ""
    if _TITLE_HOLD_RE.search(title):
        return f"the title carries a hold marker ({title.strip()[:80]})"
    if (info.get("headRefOid") or "").lower() != receipt_sha.lower():
        return f"live head {str(info.get('headRefOid'))[:10]} is not the receipt's {receipt_sha[:10]}"
    return slow_path_receipt_problem(int(info.get("number") or 0), receipt_sha, repo_path)


def clear_slow_path_hold(pr_num: int, info: Dict[str, Any], repo_path: Path) -> None:
    """Remove the Slow Path hold from a PR this run has just confirmed MERGED. Never called on an open
    PR: the merge runs with the hold on, so no interruption leaves an open PR unheld. Best effort."""
    name = next((h for h in _hold_token_labels(info) if h.strip().lower() == SLOW_PATH_HOLD), SLOW_PATH_HOLD)
    res = _gh(["pr", "edit", str(pr_num), "--remove-label", name], repo_path)
    if res.returncode != 0:
        log_warn(f"PR #{pr_num}: merged, but removing '{name}' failed ({res.stderr.strip()[:120] or 'gh pr edit failed'}); "
                 "remove the label from the merged PR by hand")
    else:
        log(f"PR #{pr_num}: removed '{name}' after the confirmed merge")


def parse_slow_path_receipt(value: str) -> Tuple[int, str]:
    """`--slow-path-receipt N@<40-hex head>`: the full head SHA the Slow Path receipt covers."""
    m = re.fullmatch(r"#?(\d+)@([0-9a-fA-F]{40})", value.strip())
    if not m:
        raise argparse.ArgumentTypeError(
            f"--slow-path-receipt needs N@<full 40-hex head SHA>, got {value!r}")
    return int(m.group(1)), m.group(2).lower()


def parse_pr_list(value: str) -> List[Tuple[int, Optional[str]]]:
    """`--prs 783,811` or `--prs 783@<sha>,811@<sha>` (repeatable; `#` optional). A bare number is
    pinned by the dry run's record; `N@sha` (7-40 hex, a prefix is enough) carries its own pin."""
    entries = []
    for tok in value.replace(" ", ",").split(","):
        tok = tok.strip()
        if not tok:
            continue
        m = re.fullmatch(r"#?(\d+)(?:@([0-9a-fA-F]{7,40}))?", tok)
        if not m or int(m.group(1)) <= 0:
            raise argparse.ArgumentTypeError(f"not N or N@<head sha, 7-40 hex>: {tok!r}")
        entries.append((int(m.group(1)), m.group(2).lower() if m.group(2) else None))
    if not entries:
        raise argparse.ArgumentTypeError("empty PR list")
    return entries


def selection_path(primary: Path, origin: str, integration: str) -> Path:
    """GH-1226: the dry run's pin of the --prs list, beside the attempt records (untracked .tick/)."""
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", integration)
    return attempt_record.record_path(primary, origin, 0).parent / f"selection-{safe}.json"


def _listed_open(listed: List[int], open_prs: List[Dict[str, Any]]) -> Tuple[Dict[int, Dict[str, Any]], List[str]]:
    """Listed PRs found open in discovery, and a problem line for each that is absent or a draft."""
    by_num = {int(p.get("number", 0)): p for p in open_prs}
    found, problems = {}, []
    for n in listed:
        p = by_num.get(n)
        if p is None:
            problems.append(f"#{n} is not an open PR")
        elif p.get("isDraft"):
            problems.append(f"#{n} is a draft")
        elif not p.get("headRefOid"):
            problems.append(f"#{n}: discovery returned no head SHA")
        else:
            found[n] = p
    return found, problems


def pin_selection(primary: Path, integration: str, listed: Dict[int, Optional[str]],
                  open_prs: List[Dict[str, Any]], forecast: Optional[Dict[str, Any]] = None,
                  persist: bool = True) -> bool:
    """Dry run: record each listed PR's head so --execute can refuse if anything moved, and print the
    same pins as a self-contained `--prs N@sha` list (from #1231) for a run from another checkout.

    GH-1452: this stays the single writer of the selection file. `forecast` (computed by the caller from
    the same `open_prs` before this call) is published in the same snapshot as the pins, written to a
    temp file and atomically replaced under the record lock, so a concurrent dry run can never leave a
    forecast attached to another run's selection. Without a forecast the file is exactly as before, so
    an older forecast is never left behind next to new pins."""
    found, problems = _listed_open(list(listed), open_prs)
    if problems:
        log_err("--prs: nothing pinned — " + "; ".join(problems))
        return False
    pins = {str(n): found[n]["headRefOid"] for n in sorted(found)}
    if persist:
        path = selection_path(primary, origin_url(primary) or "", integration)
        path.parent.mkdir(parents=True, exist_ok=True)
        snapshot: Dict[str, Any] = {"integration": integration, "pinned_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                    "prs": pins}
        if forecast is not None:
            snapshot["forecast"] = forecast
        try:
            with attempt_record.RecordLock(path):
                tmp = path.with_name(path.name + ".tmp")
                tmp.write_text(json.dumps(snapshot, indent=1) + "\n")
                os.replace(tmp, path)
        except (attempt_record.RecordError, OSError) as exc:
            log_err(f"--prs: nothing pinned — could not publish the selection snapshot ({exc})")
            return False
    else:
        # GH-1797: an off-pin plan leaves no selection snapshot; the inline list below is the only pin it hands on.
        log("--prs: no selection snapshot from an unpinned --primary; pass the inline list below to --execute "
            "from the pinned primary")
    stale = [f"#{n} (given {sha[:10]}, now {found[n]['headRefOid'][:10]})"
             for n, sha in listed.items() if sha and not found[n]["headRefOid"].lower().startswith(sha)]
    if stale:
        log_warn("--prs: inline pin(s) no longer match; pinned the live head instead: " + ", ".join(stale))
    if persist:
        log(f"--prs pinned for --execute ({path}): " + ", ".join(f"#{n} @ {sha[:10]}" for n, sha in pins.items()))
    log("Pinned for --execute: --prs " + ",".join(f"{n}@{sha}" for n, sha in pins.items()))
    return True


def verify_selection(primary: Path, integration: str, listed: Dict[int, Optional[str]],
                     open_prs: List[Dict[str, Any]]) -> Optional[Dict[int, str]]:
    """--execute: each listed PR must be pinned (inline `N@sha`, or a bare N found in the dry run's
    record), still open, not a draft, and at its pinned head. Returns {N: full live head}, or None
    after logging why the run is refused."""
    pinned: Dict[int, str] = {}
    if any(sha is None for sha in listed.values()):
        path = selection_path(primary, origin_url(primary) or "", integration)
        try:
            pinned = {int(n): sha for n, sha in json.loads(path.read_text())["prs"].items()}
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            log_err(f"REFUSING to merge: no usable dry-run pin at {path} ({exc.__class__.__name__}). "
                    f"Run the same command without --execute first, or pass the `--prs N@sha` list it prints.")
            return None
    want = {n: (sha or pinned.get(n)) for n, sha in listed.items()}
    problems = [f"#{n} was not in the dry run's --prs" for n, sha in want.items() if not sha]
    found, absent = _listed_open([n for n, sha in want.items() if sha], open_prs)
    problems += absent
    problems += [f"#{n} head moved {want[n][:10]} -> {p['headRefOid'][:10]}"
                 for n, p in found.items() if not p["headRefOid"].lower().startswith(want[n].lower())]
    if problems:
        log_err("REFUSING to merge: the --prs selection no longer matches the dry run:")
        for line in problems:
            log_err(f"  - {line}")
        log_err("Re-run the dry run to re-pin (drop merged or closed PRs from --prs), then --execute.")
        return None
    return {n: found[n]["headRefOid"] for n in listed}


def deferred_closure(all_ordered: List[Dict[str, Any]], eligible: Set[int]) -> Set[int]:
    """PRs Phase 4 will not sequence: those outside `eligible`, plus any PR that hard-depends on one,
    transitively. Phase 4 and the landing forecast (GH-1452) both read this, so they see one queue."""
    deferred = {int(p["number"]) for p in all_ordered if int(p["number"]) not in eligible}
    changed = True
    while changed:
        changed = False
        for p in all_ordered:
            n = int(p["number"])
            if n not in deferred and {int(d) for d in (p.get("_hard_deps") or [])} & deferred:
                deferred.add(n)
                changed = True
    return deferred


def effective_sequence(open_prs: List[Dict[str, Any]], listed: Set[int],
                       integration: Optional[str] = None) -> List[Dict[str, Any]]:
    """The order Phase 4 will land the listed PRs in: every open PR is sorted so dependency and
    collision edges through unlisted PRs stay visible, then deferrals are applied (GH-1226, GH-1452)."""
    all_ordered, _, _ = toposort_prs(open_prs, integration)
    deferred = deferred_closure(all_ordered, listed)
    return hard_ordered([p for p in all_ordered if int(p["number"]) not in deferred])


def hard_ordered(prs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """GH-1905: `prs` with every hard dependency among them ahead of its dependent. toposort_prs appends every
    unresolved PR in numeric order when the queue holds a cycle, so filtering its output can leave a dependent
    ahead of its prerequisite; this restores the order with the existing helper and is otherwise stable."""
    nums = [int(p["number"]) for p in prs]
    by_num = {int(p["number"]): p for p in prs}
    hard = {n: {int(d) for d in by_num[n].get("_hard_deps") or []} & set(nums) for n in nums}
    return [by_num[n] for n in _hard_order(nums, hard)]


def build_landing_forecast(primary_repo: Path, integration: str, ordered: List[Dict[str, Any]],
                           standalone: bool = False,
                           propose_files: Optional[Dict[int, Set[str]]] = None) -> Dict[str, Any]:
    """GH-1452: the planning-time landing forecast for a dry run over 3+ PRs, in dependency order.

    This side owns the network and the clone: one disposable clone with no working tree (never the
    primary, GH-564), one frozen base SHA, each PR fetched as `pull/<N>/head` and checked against the
    head the dry run pins. `ledger_merge.landing_forecast` then does only the `git merge-tree` work.
    Advisory: a failure here is reported inside the forecast as `unknown` (which withholds the
    recommendation) and never blocks pinning."""
    nums = [int(p["number"]) for p in ordered]
    heads = {int(p["number"]): p["headRefOid"] for p in ordered}
    sa = {"standalone": True} if standalone else {}  # GH-1662: Forge-mode calls keep their exact arguments
    # GH-1470: a PR that hard-depends on a set-aside hub cannot land in the clean-first pass
    deps = {int(p["number"]): {int(d) for d in (p.get("_hard_deps") or [])} for p in ordered}
    try:
        url = origin_url(primary_repo)
        if not url:
            raise RuntimeError("primary has no origin remote")
        with tempfile.TemporaryDirectory(prefix="merge-cleanup-forecast-") as holder:
            hold = Path(holder)
            clone = hold / "repo"
            r = _retry_call(lambda: _net_git(hold, ["clone", "--quiet", "--no-checkout", url, str(clone)]), "forecast clone")
            if r.returncode != 0:
                raise RuntimeError(f"forecast clone failed: {r.stderr.strip()[:200]}")
            r = _retry_call(lambda: _net_git(clone, ["fetch", "--quiet", "origin", integration]), "forecast base fetch")
            base = run_git(clone, ["rev-parse", f"origin/{integration}"]) if r.returncode == 0 else r
            if r.returncode != 0 or base.returncode != 0 or not base.stdout.strip():
                raise RuntimeError(f"could not freeze the base origin/{integration}: {(base.stderr or r.stderr).strip()[:200]}")
            base_sha = base.stdout.strip()
            unknown: Dict[int, str] = {}
            consumed: Dict[int, int] = {}
            for n in nums:
                f = _retry_call(lambda n=n: _net_git(clone, ["fetch", "--quiet", "origin", f"+pull/{n}/head:refs/forecast/{n}"]),
                                f"PR #{n} forecast fetch")
                if f.returncode != 0:
                    unknown[n] = f"fetch of pull/{n}/head failed: {f.stderr.strip()[:120]}"
                    continue
                got = run_git(clone, ["rev-parse", f"refs/forecast/{n}"]).stdout.strip()
                if got.lower() != heads[n].lower():
                    unknown[n] = f"fetched head {got[:10]} differs from the pinned {heads[n][:10]}"
                    continue
                try:
                    rec_path = attempt_record.record_path(repair_history_root(primary_repo), url, n)
                    consumed[n] = attempt_record.repair_count(attempt_record.load(rec_path)) if rec_path.exists() else 0
                except attempt_record.RecordError as exc:
                    unknown[n] = f"attempt record unreadable: {str(exc)[:100]}"
            fc = ledger_merge.landing_forecast(clone, base_sha, nums, heads, unknown, consumed, hard_deps=deps, **sa)
            if propose_files is not None:  # GH-1894: proposals reuse this clone, base and forecast
                fc["proposal"] = ledger_merge.propose_groups(clone, fc, propose_files, deps)
            return fc
    except Exception as exc:  # advisory only: nothing here may stop the dry run from pinning
        why = f"forecast did not run: {str(exc)[:160]}"
        fc = ledger_merge.landing_forecast(Path(tempfile.gettempdir()), "", nums, heads, {n: why for n in nums}, {}, **sa)
        if propose_files is not None:
            fc["proposal"] = {"base_sha": "", "groups": [], "direct": [], "held": [], "waiting": [],
                              "incomplete": fc.get("reason") or why, "incomplete_parts": []}
        return fc


def format_landing_forecast(fc: Dict[str, Any], integration: str, inline_pins: bool = False) -> str:
    """The Landing forecast block printed by the dry run: one row per PR, then pair overlaps, the
    deferral count, the recommendation and the stated blind spots."""
    base = (fc.get("base_sha") or "unknown")[:10]
    out = [f"Landing forecast (GH-1452, advisory; origin/{integration} @ {base}):",
           "| PR | alone | in sequence | potentially B1-eligible paths | needs-review paths | repairs used | churn risk |",
           "|---|---|---|---|---|---|---|"]
    for n in fc.get("order", []):
        e = (fc.get("prs") or {}).get(str(n), {})
        alone, seq = e.get("alone") or {}, e.get("sequence") or {}
        a = "unknown" if e.get("status") == "unknown" else ("conflict" if alone.get("conflict") else "clean")
        s = seq.get("state", "—")
        if s == "conditional":
            s = f"conditional (not simulated after #{seq.get('after')}: {seq.get('why')})"
        eligible = sorted(set(alone.get("b1_eligible") or []) | set(seq.get("b1_eligible") or []))
        review = sorted(set(alone.get("needs_review") or []) | set(seq.get("needs_review") or []))
        out.append(f"| #{n} | {a} | {s} | {', '.join(eligible) or '—'} | {', '.join(review) or '—'} | "
                   f"{e.get('repairs_consumed', 0)} | {e.get('churn_risk', 'unknown')} |")
    for p in fc.get("pairs") or []:
        paths = ", ".join((p.get("needs_review") or []) + (p.get("b1_eligible") or [])) or "—"
        out.append(f"Members #{p['a']} and #{p['b']} conflict with each other on: {paths}")
    for p in fc.get("pair_unknown") or []:
        out.append(f"Members #{p['a']} and #{p['b']}: pair simulation did not run ({p['reason']})")
    for n in fc.get("order", []):
        e = (fc.get("prs") or {}).get(str(n), {})
        if e.get("status") == "unknown":
            out.append(f"#{n}: unknown — {e.get('reason') or 'not simulated'}")
    if fc.get("standalone"):  # GH-1662: no B1 here; a PR that conflicts with the base is handed off
        out.append(f"PRs that conflict with the base (standalone: handed off, no automatic repair): "
                   f"{fc.get('repair_deferrals', 0)}")
    else:
        out.append(f"PRs needing a B1 repair (each lands in the same run once its new head's checks pass, "
                   f"else defers): {fc.get('repair_deferrals', 0)}")
    nums = lambda ns: ", ".join(f"#{n}" for n in ns) or "none"
    hubs = fc.get("hubs")
    if hubs:  # GH-1470: who holds the conflicts, and whether the rest really fold clean without them
        total, clean = len(fc.get("order") or []), hubs.get("clean_set") or []
        out.append(f"Conflict hubs (GH-1470): {len(hubs.get('members') or [])} — conflict with the base: {nums(hubs.get('base'))}; "
                   f"picked by conflict degree (greedy heuristic, not a proven minimum): {nums(hubs.get('greedy'))}")
        if hubs.get("dependents"):
            out.append(f"Hard-depend on a hub, so they wait for it: {nums(hubs['dependents'])}")
        out.append(f"Clean once hubs are set aside: {len(clean)} of {total} — {nums(clean)}")
        fold = hubs.get("fold") or {}
        if fold.get("state") == "clean":
            out.append(f"Clean-set fold (hubs set aside, sequence order): clean through all {len(clean)}")
        else:
            paths = ", ".join((fold.get("needs_review") or []) + (fold.get("b1_eligible") or [])) or fold.get("reason") or "—"
            out.append(f"Clean-set fold (hubs set aside, sequence order): {fold.get('state', 'unknown')} at #{fold.get('at')} "
                       f"({paths}); later members not simulated")
    passes = fc.get("passes")
    out.append(f"Recommendation: {fc.get('recommendation') or 'none'}{' in passes' if passes else ''} — {fc.get('reason', '')}")
    if passes:
        csv = lambda ns: ",".join(str(n) for n in ns)
        if inline_pins:  # GH-1797: an off-pin plan saved no snapshot, so pass 1 carries its heads inline
            heads = {int(n): (e or {}).get("head") for n, e in (fc.get("prs") or {}).items()}
            pins = ",".join(f"{n}@{heads[int(n)]}" if heads.get(int(n)) else str(n) for n in passes[0])
            out.append(f"  pass 1: --prs {pins}   (the clean set; `direct`, with this dry run's heads inline)")
        else:
            out.append(f"  pass 1: --prs {csv(passes[0])}   (the clean set; `direct`, using the pins from this dry run)")
        out.append(f"  pass 2: --prs {csv(passes[1])}   (after pass 1 has landed: dry run again to re-pin and re-forecast; "
                   f"each hub expects one B1 repair, a new head, fresh checks and a re-pin)")
    out += [f"Blind spot: {a}" for a in fc.get("assumptions") or []]
    return "\n".join(out)


def forecast_comparison(primary: Path, integration: str, decision: str, pins: Dict[int, str],
                        order: List[int]) -> Optional[Dict[str, Any]]:
    """GH-1452: how the operator's explicit decision compares with the stored forecast, or None when
    the dry run stored none. Annotation only: it never supplies, changes or blocks the decision.
    `stale` names what differs from the forecast: pinned heads, sequence, or a moved base."""
    data = _read_selection(primary, integration)
    fc = (data or {}).get("forecast")
    if not isinstance(fc, dict):
        return None
    stale: List[str] = []
    fc_heads = {int(n): (e or {}).get("head") for n, e in (fc.get("prs") or {}).items()}
    # GH-1470: a run over exactly one pass of a passes plan follows the forecast; compare that pass only.
    passes = [[int(n) for n in p] for p in (fc.get("passes") or [])]
    this_pass = next((i + 1 for i, p in enumerate(passes) if p == [int(n) for n in order]), None)
    if this_pass:
        fc_heads = {n: h for n, h in fc_heads.items() if n in passes[this_pass - 1]}
    # Only the forecast's own queue is compared: a listed PR deferred by an unlisted prerequisite is not in it.
    if fc_heads != {n: {int(k): v for k, v in pins.items()}.get(n) for n in fc_heads}:
        stale.append("pinned heads differ from the forecast's")
    if not this_pass and [int(n) for n in fc.get("order") or []] != [int(n) for n in order]:
        stale.append("sequence differs from the forecast's")
    # The early checkpoint runs before any fetch, so a cached origin/<integration> would hide drift:
    # ask the remote (bounded, read-only). A failed lookup makes no drift claim either way.
    tip = _net_git(primary, ["ls-remote", "origin", f"refs/heads/{integration}"], timeout=30)
    base_now = tip.stdout.split()[0] if tip.returncode == 0 and tip.stdout.split() else ""
    if base_now and fc.get("base_sha") and base_now != fc["base_sha"]:
        stale.append(f"base moved {fc['base_sha'][:10]} -> {base_now[:10]}")
    rec = fc.get("recommendation")
    # With a passes plan, `direct` over the whole queue in one run is not what was recommended.
    state = "no-recommendation" if rec is None else ("match" if rec == decision and (this_pass or not passes) else "override")
    out = {"state": state, "recommendation": f"{rec} in passes" if rec and passes else rec, "stale": bool(stale),
           "stale_reasons": stale, "forecast_base": fc.get("base_sha"), "forecast_pinned_at": (data or {}).get("pinned_at")}
    if this_pass:
        out["pass"] = this_pass
    return out


def _read_selection(primary: Path, integration: str) -> Optional[Dict[str, Any]]:
    """The dry run's selection snapshot, or None if absent or unreadable."""
    try:
        data = json.loads(selection_path(primary, origin_url(primary) or "", integration).read_text())
    except (OSError, ValueError, TypeError):
        return None
    return data if isinstance(data, dict) else None


def required_checks_state(pr_num: int, repo_path: Path) -> Tuple[str, str]:
    """GH-1226: ('ok' | 'pending' | 'failing' | 'unknown', detail) for the PR's REQUIRED checks.
    Decided from the JSON buckets, not the exit code (gh exits 8 on pending, 1 on failure or error).
    Only gh's own "no required checks reported" counts as none; any other unreadable answer is
    'unknown', which the caller defers — it never merges on a guess."""
    res = _gh(["pr", "checks", str(pr_num), "--required", "--json", "name,bucket"], repo_path)
    try:
        checks = json.loads(res.stdout) if res.stdout.strip() else None
    except ValueError:
        checks = None
    if not isinstance(checks, list):
        err = (res.stderr or "").strip()
        if res.returncode != 0 and "no required checks reported" in err:
            return "ok", "no required checks"
        return "unknown", (err or f"gh pr checks exited {res.returncode} with no JSON")[:200]
    names = lambda buckets: [c.get("name") or "?" for c in checks if c.get("bucket") in buckets]
    failing, pending = names(("fail", "cancel")), names(("pending",))
    odd = [c.get("name") or "?" for c in checks if c.get("bucket") not in ("pass", "skipping", "fail", "cancel", "pending")]
    if failing:
        return "failing", ", ".join(failing)
    if pending or odd:
        return "pending", ", ".join(pending + odd)
    return "ok", f"{len(checks)} required check(s) green"


NO_REQUIRED = "no required checks"
_CHECK_RANK = {"ok": 0, "pending": 1, "unknown": 2, "failing": 3}


def checks_state(pr_num: int, repo_path: Path, declared: Optional[List[str]] = None,
                 had_required: bool = False) -> Tuple[str, str]:
    """GH-1475: the merge's check verdict. The required part is `required_checks_state`, unchanged,
    except that `had_required` (the head before this run's B1 repair reported required checks) reads
    gh's "no required checks" as not yet registered (pending). `declared` (policy
    `qualification.wait_for_checks`) adds one read of all checks: a declared name that fails is failing,
    one absent or not finished is pending. The worse of the two parts wins."""
    state, detail = required_checks_state(pr_num, repo_path)
    if had_required and detail == NO_REQUIRED:
        state, detail = "pending", "required checks not yet registered on the repaired head"
    if not declared:
        return state, detail
    res = _gh(["pr", "checks", str(pr_num), "--json", "name,bucket"], repo_path)
    try:
        checks = json.loads(res.stdout) if res.stdout.strip() else None
    except ValueError:
        checks = None
    if not isinstance(checks, list):
        err = (res.stderr or "").strip()
        if res.returncode != 0 and ("no checks reported" in err or "no required checks reported" in err):
            checks = []
        else:
            d_state, d_detail = "unknown", (err or f"gh pr checks exited {res.returncode} with no JSON")[:200]
            checks = None
    if checks is not None:
        buckets: Dict[str, Set[str]] = {}
        for c in checks:
            if isinstance(c, dict):
                buckets.setdefault(c.get("name") or "?", set()).add(c.get("bucket") or "")
        failing = [n for n in declared if buckets.get(n, set()) & {"fail", "cancel"}]
        waiting = [n + ("" if n in buckets else " (not reported)") for n in declared
                   if n not in buckets or not buckets[n] <= {"pass", "skipping"}]
        if failing:
            d_state, d_detail = "failing", ", ".join(failing)
        elif waiting:
            d_state, d_detail = "pending", ", ".join(waiting)
        else:
            d_state, d_detail = "ok", f"{len(declared)} declared check(s) green"
    if detail == NO_REQUIRED:
        return d_state, d_detail
    worst = state if _CHECK_RANK.get(state, 2) >= _CHECK_RANK.get(d_state, 2) else d_state
    return worst, f"{detail}; {d_detail}"


def post_issue_marker(repo_path: Path, issue_num: int, body: str, dry_run: bool = True) -> bool:
    """Posts a status marker comment to the specified GitHub issue."""
    if dry_run:
        log(f"[DRY RUN] Would post status marker comment to GitHub issue #{issue_num}")
        return True
    log(f"Posting status marker comment to GitHub issue #{issue_num}...")
    res = _gh(["issue", "comment", str(issue_num), "--body", body], repo_path, timeout=60)
    if res.returncode == 0:
        log(f"✅ Posted status marker to GH-#{issue_num}")
        return True
    else:
        log_warn(f"Failed to post marker to GH-#{issue_num}: {res.stderr.strip()}")
        return False


def origin_url(repo_path: Path) -> Optional[str]:
    r = run_git(repo_path, ["remote", "get-url", "origin"])
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def vendored_host_hook_policy(root: Path) -> bool:
    """GH-1753: True when this script runs from the vendored `.xyz/` harness copy inside a host repository.

    The detection is `harness_paths.is_vendored`, the check Jog's `_require_gate_wired` uses
    (utils/py/jog_run.py), loaded through this installation's shared path policy. It is given this
    script's own lexical install root (symlinked `.xyz/` keeps its identity), so the XYZ_VENDORED and
    XYZ_HARNESS overrides cannot widen it. Only then does a missing `githooks/install.sh` leave the hook
    policy to the host (BinoidCBD/LTVera-Pandas ships no installer). A Forge checkout, a skill deployed
    outside a harness tree, or a repository carrying the overlay natively is not vendored and keeps the
    GH-1576 refusal; an installer that is present is always checked.
    """
    parents = Path(os.path.abspath(__file__)).parents
    if len(parents) <= 4:
        return False
    policy = ledger_merge.harness_paths_module(Path(root))
    is_vendored = getattr(policy, "is_vendored", None)
    return bool(is_vendored and is_vendored(str(parents[4])))


def gate_unwired_reason(clone: Path, install: bool = False) -> str:
    """GH-1576: '' when the clone's pre-push gate is installed, else why a push must not happen.

    The authority is the clone's own `githooks/install.sh --check`. With install=True (only for a
    clone this tool just made) `bash githooks/install.sh` runs first. A missing installer is not
    proof of a downstream host, so it refuses too, unless this run's harness is vendored (GH-1753,
    `vendored_host_hook_policy`); never fall back to --no-verify.
    """
    installer = Path(clone) / "githooks" / "install.sh"
    if not installer.is_file():
        if vendored_host_hook_policy(Path(clone)):
            return ""
        return "githooks/install.sh is missing, so this clone's pre-push gate cannot be proven (GH-1576)"
    if install:
        done = subprocess.run(["bash", str(installer)], cwd=str(clone), capture_output=True, text=True)
        if done.returncode != 0:
            return f"githooks/install.sh failed in the clone: {(done.stderr or done.stdout).strip()[-300:]}"
    chk = subprocess.run(["bash", str(installer), "--check"], cwd=str(clone), capture_output=True, text=True)
    if chk.returncode != 0:
        return ("this clone's pre-push gate is not installed; run `bash githooks/install.sh` in it "
                f"(GH-1576): {(chk.stderr or chk.stdout).strip()[-300:]}")
    return ""


def gate_toolchain_fault_reason(clone: Path) -> str:
    """GH-1606: '' unless the clone's own `validate.sh --print-mode` reports a blocking toolchain fault.

    The pre-push gate's first act is validate.sh's toolchain probe: an old interpreter or missing
    modules exit 3 before any suite runs. `--print-mode` is that same probe with no suites and no
    accounting, run under the PATH the push will inherit, so a B1 repair slot is not spent on a push
    the gate will refuse at once. Foresight, not a second gate: a clone with no validate.sh (a consumer
    repo, whose own qualification applies) and a probe that cannot answer (spawn error, timeout) give
    '' and the pre-push hook stays the enforcing authority. Advisory diagnostics (php) exit 0 and are
    not a fault here. A nonzero exit with no ENVIRONMENT FAULT line (an unrelated failure, or a validate.sh
    that does not know --print-mode) is likewise not a toolchain fault: '' and the hook decides.
    """
    script = Path(clone) / "validate.sh"
    if not script.is_file():
        return ""
    try:
        res = subprocess.run(["bash", str(script), "--print-mode"], cwd=str(clone), capture_output=True,
                             text=True, timeout=GATE_PROBE_TIMEOUT_S, check=False)
    except (OSError, subprocess.SubprocessError, ValueError):
        return ""
    if res.returncode == 0:
        return ""
    out = ((res.stdout or "") + (res.stderr or "")).strip()
    # Every fault line, in order: the gate prints each fault it detects (an advisory php line can precede the
    # blocking python line that exits 3), so naming only the first could hide the cause that refuses the push.
    faults = [ln.strip() for ln in out.splitlines() if "ENVIRONMENT FAULT" in ln]
    return " | ".join(faults)


def prepare_landing_clone(pr: Dict[str, Any], primary_repo: Path, integration_branch: str,
                          workdir: Path, standalone: bool = False) -> Dict[str, Any]:
    """A disposable full clone at the PR head with `git merge origin/<branch>` attempted (E.6/B1).

    Returns {"clone": Path|None, "merge_rc": int|None, "error": str}. merge_rc 0 = clean."""
    url = origin_url(primary_repo)
    if not url:
        return {"clone": None, "merge_rc": None, "error": "primary has no origin remote"}
    clone = None
    # Retain partial attempts; a retry gets a fresh target instead of deleting evidence.
    def _clone_once():
        nonlocal clone
        raw = tempfile.mkdtemp(prefix=f"pr-{pr['number']}-{pr['headRefOid'][:8]}-", dir=str(workdir))
        if not raw or not Path(raw).is_dir():
            raise OSError("landing clone allocation failed")
        clone = Path(raw) / "repo"
        return _net_git(workdir, ["clone", "--quiet", url, str(clone)])
    r = _retry_call(_clone_once, f"PR #{pr['number']} clone")
    if r.returncode != 0:
        return {"clone": None, "merge_rc": None, "error": f"git clone failed: {r.stderr.strip()[:300]}"}
    for k, v in (("user.name", "merge-cleanup"), ("user.email", "merge-cleanup@local")):
        run_git(clone, ["config", k, v])
    # GH-1576: this clone is made here, so wiring its pre-push gate is this tool's job; a repair
    # push from it must never run ungated.
    # GH-1662: only an explicit --standalone declaration tolerates a clone with no installer at all (a
    # repository without the overlay); the missing file alone never skips it. An installer that exists
    # still runs and still refuses on failure, and push_resolved_head re-checks the gate before any push.
    if standalone and not (Path(clone) / "githooks" / "install.sh").is_file():
        log(f"PR #{pr['number']}: standalone — landing clone has no githooks/install.sh; nothing is pushed "
            "from it, and any push stays refused without a proven gate hook")
        unwired = ""
    else:
        unwired = gate_unwired_reason(clone, install=True)
    if unwired:
        return {"clone": clone, "merge_rc": None, "error": f"landing clone gate wiring failed: {unwired}"}
    r = _retry_call(lambda: _net_git(clone, ["fetch", "--quiet", "origin",
                                                    f"pull/{pr['number']}/head:refs/remotes/origin/pull/{pr['number']}/head",
                                                    integration_branch]),  # GH-1726: head is a real tracking ref
                    f"PR #{pr['number']} fetch")
    if r.returncode != 0:
        # Some remotes (a bare fixture) have no pull/N/head; the branch name is the fallback.
        r = _retry_call(lambda: _net_git(clone, ["fetch", "--quiet", "origin", pr.get("headRefName") or "", integration_branch]),
                        f"PR #{pr['number']} fetch (branch fallback)")
        if r.returncode != 0:
            return {"clone": clone, "merge_rc": None, "error": f"fetch of PR #{pr['number']} head failed: {r.stderr.strip()[:300]}"}
    r = run_git(clone, ["checkout", "--quiet", "--detach", pr["headRefOid"]])
    if r.returncode != 0:
        return {"clone": clone, "merge_rc": None, "error": f"checkout {pr['headRefOid'][:10]} failed: {r.stderr.strip()[:300]}"}
    # --no-commit keeps MERGE_HEAD on a clean merge, which the three-way ledger read and the
    # resolver's generation floor both need (E.6). A squash would drop it; so would a commit.
    m = run_git(clone, ["merge", "--no-ff", "--no-commit", f"origin/{integration_branch}"])
    return {"clone": clone, "merge_rc": m.returncode, "error": "", "merge_stderr": m.stderr.strip()}


def validate_head_in_second_clone(primary_repo: Path, source_clone: Path, sha: str, workdir: Path) -> Tuple[bool, str]:
    """B1.5: the resolved head must check clean in a SECOND disposable clone whose identity is
    verified before and after (origin URL unchanged, HEAD is the sha we fetched)."""
    url = origin_url(primary_repo)
    second = workdir / f"verify-{sha[:8]}"
    r = _net_git(workdir, ["clone", "--quiet", url or "", str(second)])
    if r.returncode != 0:
        return False, f"second clone failed: {r.stderr.strip()[:200]}"
    ident_before = origin_url(second)
    r = run_git(second, ["fetch", "--quiet", str(source_clone), sha])
    if r.returncode != 0:
        return False, f"fetch of {sha[:10]} into the second clone failed: {r.stderr.strip()[:200]}"
    r = run_git(second, ["checkout", "--quiet", "--detach", sha])
    if r.returncode != 0:
        return False, f"checkout in the second clone failed: {r.stderr.strip()[:200]}"
    chk = subprocess.run([sys.executable, str(tool_path(second, "releases_app.py")), "--root", str(second), "check"],
                         capture_output=True, text=True, check=False)
    if chk.returncode != 0:
        return False, "releases check red in the second clone: " + (chk.stderr.strip() or chk.stdout.strip())[-300:]
    head_after = run_git(second, ["rev-parse", "HEAD"]).stdout.strip()
    if origin_url(second) != ident_before or head_after != sha:
        return False, "second clone identity drifted during validation"
    return True, "clean in a second clone"


DRAFT_REFUSAL = "draft"  # push_resolved_head's reason when the live PR is a draft


def push_resolved_head(pr: Dict[str, Any], clone: Path, sha: str, primary_repo: Path) -> Tuple[bool, str]:
    """Push the B1 result to the PR branch only if the remote head is still the SHA we resolved."""
    live = refresh_pr(pr["number"], primary_repo)
    if live.get("error"):
        return False, live["error"]
    if live.get("state") != "OPEN":
        return False, "PR is no longer open — not pushing repaired head"
    if live.get("isDraft"):
        # A positively observed draft is an expected skip, not a failed landing (GH-789 F2):
        # the caller names it and moves on; every other refusal here still stops the run.
        return False, DRAFT_REFUSAL
    if live.get("headRefOid") != pr["headRefOid"]:
        return False, f"remote head moved from {pr['headRefOid'][:10]} to {str(live.get('headRefOid'))[:10]} during resolution — not pushing"
    env = dict(os.environ)
    env["XYZ_ATTEMPT_CONTEXT"] = json.dumps({
        "kind": "merge-repair", "record": str(attempt_record.record_path(
            primary_repo, origin_url(primary_repo) or "", pr["number"]))})
    unwired = gate_unwired_reason(clone)
    if unwired:
        return False, f"push refused before pushing: {unwired}"
    # GH-1576: the clone's hook now runs on this push, so it gets the gate-length bound.
    r = _net_git(clone, ["push", "origin", f"{sha}:refs/heads/{pr['headRefName']}"], timeout=PUSH_GATE_TIMEOUT_S, env=env)
    if r.returncode != 0:
        return False, f"push refused: {r.stderr.strip()[-400:]}"
    return True, f"pushed {sha[:10]} to {pr['headRefName']}"


LOCAL_MERGE_RUNG = "local-merge"


def land_via_local_merge(info: Dict[str, Any], clone: Path, primary_repo: Path, branch: str,
                         pin: str, confirmed: Optional[str] = None, members=None) -> Tuple[str, str, str]:
    """GH-1656: GitHub reads CONFLICTING, but the landing clone's merge of the pinned head onto
    origin/<branch> was clean and passed the ledger gate. Publish exactly that merge as a merge
    commit through the clone's pre-push gate, leased on the gated base, then wait for GitHub to
    confirm the PR MERGED at that commit.

    Returns (outcome, candidate, reason). outcome: "merged" (confirmed; candidate is the merge
    commit), "dirty" (reason lists the conflicted files; nothing pushed), "refused" (nothing
    pushed), "unknown" (the push result cannot be read), "unconfirmed" / "mismatch" (published,
    GitHub has not confirmed this landing)."""
    def git(*a):
        return run_git(clone, list(a))
    tree = git("write-tree")
    base = git("rev-parse", f"origin/{branch}")
    if tree.returncode or base.returncode or not tree.stdout.strip() or not base.stdout.strip():
        return "refused", "", "cannot read the gated tree or base in the landing clone"
    tree, base = tree.stdout.strip(), base.stdout.strip()
    # A pin that already contains the base simulates as "up to date" with no MERGE_HEAD to abort.
    if git("rev-parse", "-q", "--verify", "MERGE_HEAD").returncode == 0 and git("merge", "--abort").returncode:
        return "refused", "", "could not abort the simulated merge in the landing clone"
    if git("checkout", "--quiet", "--detach", base).returncode:
        return "refused", "", f"could not check out the gated base {base[:10]}"
    m = git("merge", "--no-ff", "--no-edit", "-m", f"Merge pull request #{info['number']} from {info.get('headRefName') or pin[:10]}",
            "-m", f"Landed by merge-cleanup's {LOCAL_MERGE_RUNG} rung (GH-1656): GitHub reported CONFLICTING; "
            f"the local merge of pinned head {pin} onto {branch} was clean.", pin)
    if m.returncode:
        files = sorted(set(git("diff", "--name-only", "--diff-filter=U").stdout.split()))
        git("merge", "--abort")
        return "dirty", "", ", ".join(files) or (m.stderr.strip() or m.stdout.strip())[-200:]
    cand = git("rev-parse", "HEAD").stdout.strip()
    got = (git("rev-parse", "HEAD^1").stdout.strip(), git("rev-parse", "HEAD^2").stdout.strip(),
           git("rev-parse", "HEAD^{tree}").stdout.strip())
    if got != (base, pin, tree):
        return "refused", "", (f"the base-first merge is not what was gated (parents {got[0][:10]}/{got[1][:10]}, "
                               f"tree {got[2][:10]}; gated {base[:10]}/{pin[:10]}, tree {tree[:10]}) — nothing pushed")
    # Publish from the local integration branch, as commit_and_push_phase5_writes does from the primary:
    # the pre-push gate admits a commit on an administrative branch, never a detached task head.
    if git("checkout", "--quiet", "-B", branch, cand).returncode or git("rev-parse", "HEAD").stdout.strip() != cand:
        return "refused", "", f"could not put local {branch} at the candidate {cand[:10]} — nothing pushed"
    unwired = gate_unwired_reason(clone)
    if unwired:
        return "refused", "", f"push refused before pushing: {unwired}"
    env = {k: v for k, v in os.environ.items() if k != "XYZ_SKIP_PREPUSH"}  # the hook is the gate; never bypassed
    refusal = closing_keyword_refusal(clone, base, cand, info, confirmed=confirmed, members=members)
    if refusal:
        return "refused", "", refusal
    push = _net_git(clone, ["push", f"--force-with-lease=refs/heads/{branch}:{base}", "origin",
                            f"refs/heads/{branch}:refs/heads/{branch}"], timeout=PUSH_GATE_TIMEOUT_S, env=env)
    if push.returncode:
        # Rejected, or the acknowledgement was lost (rc 124). Read the destination before deciding.
        fetched = _net_git(clone, ["fetch", "--quiet", "origin", branch])
        tip = git("rev-parse", f"origin/{branch}").stdout.strip() if fetched.returncode == 0 else ""
        contains = git("merge-base", "--is-ancestor", cand, tip).returncode if tip else None
        if contains == 1:
            return "refused", cand, f"push refused (origin/{branch} is {tip[:10]}): {push.stderr.strip()[-400:]}"
        if contains != 0:
            return "unknown", cand, f"push exited {push.returncode} and origin/{branch} cannot be read back"
        log_warn(f"PR #{info['number']}: push exited {push.returncode} but origin/{branch} contains {cand[:10]} — published")
    log(f"PR #{info['number']}: {LOCAL_MERGE_RUNG} rung published {cand[:10]} to origin/{branch}; waiting for GitHub to confirm")
    for attempt in range(MERGEABLE_POLL_ATTEMPTS + 1):
        live = refresh_pr_with_retry(info["number"], primary_repo)
        if live.get("state") == "MERGED":
            oid = (live.get("mergeCommit") or {}).get("oid")
            if live.get("headRefOid") == pin and live.get("baseRefName") == branch and oid == cand:
                return "merged", cand, ""
            return "mismatch", cand, (f"GitHub reads MERGED at head {str(live.get('headRefOid'))[:10]}, base "
                                      f"{live.get('baseRefName')}, merge commit {str(oid)[:10]}")
        if attempt < MERGEABLE_POLL_ATTEMPTS:
            _sleep(MERGEABLE_POLL_S)
    return "unconfirmed", cand, "GitHub has not confirmed the PR MERGED"


CLOSES_RE = re.compile(r"\b(?:closes|fixes|resolves)\s+#(\d+)", re.I)

# The landing guard (GH-1785) refuses every closing keyword a commit adds that the PR has not linked for closure.
# The merge report and wave reconciliation keep their own linkage rules (CLOSES_RE above).
_CLOSER_RE = re.compile(
    r"\b(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?):?[ \t]+"
    r"(?:(?P<qualified>[\w.-]+/[\w.-]+)?#|https://github\.com/(?P<url_repo>[\w.-]+/[\w.-]+)/issues/)"
    r"(?P<number>[0-9]+)\b",
    re.IGNORECASE,
)
_CLOSING_REFS_QUERY = (
    "query($owner:String!,$repo:String!,$number:Int!,$endCursor:String){repository(owner:$owner,name:$repo)"
    "{nameWithOwner pullRequest(number:$number){closingIssuesReferences(first:100,after:$endCursor)"
    "{nodes{number repository{nameWithOwner}} pageInfo{hasNextPage endCursor}}}}}")


def pr_closing_refs(number: int, repo: Path) -> Tuple[str, Set[str]]:
    """This repository's canonical owner/repo and ALL issues PR #number links for closure (GitHub's paginated
    closingIssuesReferences: description keywords and manual links; a title keyword does not link). Raises
    ValueError on a failed or malformed lookup, so every caller refuses."""
    res = _gh(["api", "graphql", "--paginate", "-F", "owner={owner}", "-F", "repo={repo}",
               "-F", f"number={number}", "-f", f"query={_CLOSING_REFS_QUERY}"], repo)
    if res.returncode:
        raise ValueError(f"gh api graphql failed: {res.stderr.strip() or 'no diagnostic'}")
    slug, linked, text, pos, pending = "", set(), res.stdout, 0, False
    try:
        while text[pos:].strip():  # --paginate prints one JSON document per page
            page, pos = json.JSONDecoder().raw_decode(text, len(text) - len(text[pos:].lstrip()))
            node = page["data"]["repository"]
            current = node["nameWithOwner"].lower()
            if (page.get("errors") or not re.fullmatch(r"[\w.-]+/[\w.-]+", current)
                    or (slug and slug != current)):
                raise ValueError("invalid or inconsistent repository identity")
            slug = current
            connection = node["pullRequest"]["closingIssuesReferences"]
            pending = connection["pageInfo"]["hasNextPage"]
            if (not isinstance(connection["nodes"], list) or type(pending) is not bool
                    or (pending and not connection["pageInfo"].get("endCursor"))):
                raise ValueError("invalid closing-reference pagination")
            for issue in connection["nodes"]:
                if type(issue["number"]) is not int or issue["number"] <= 0:
                    raise ValueError("invalid issue number")
                linked.add(f"{issue['repository']['nameWithOwner'].lower()}#{issue['number']}")
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError(f"malformed closingIssuesReferences response ({exc})") from exc
    if not slug or pending:
        raise ValueError("empty or incomplete closingIssuesReferences response")
    if any(not re.fullmatch(r"[\w.-]+/[\w.-]+#[1-9][0-9]*", ref) for ref in linked):
        raise ValueError("malformed closing issue identity")
    return slug, linked


def commit_message_closers(repo: Path, base: str, head: str, slug: str,
                           preview_parent: Optional[str] = None) -> Dict[str, List[str]]:
    """Map every closing keyword (no code stripping) to the commits newly reachable from head. Raise on an
    incomplete scan."""
    revisions = [f"{base}..{head}"]
    if preview_parent:
        revisions.append(f"^{preview_parent}")
    try:
        result = run_git(repo, ["log", "--no-notes", "--no-show-signature", "--no-color", "-z",
                                "--format=tformat:%H%x00%B", "--end-of-options", *revisions, "--"])
    except UnicodeError as exc:
        raise ValueError("commit log contains unreadable text") from exc
    if result.returncode:
        raise ValueError(result.stderr.strip() or f"git log exited {result.returncode}")
    if not result.stdout:
        return {}
    fields = result.stdout.split("\0")
    if fields[-1] or len(fields) % 2 != 1:
        raise ValueError("git log returned incomplete commit records")
    closers: Dict[str, List[str]] = {}
    for oid, message in zip(fields[0:-1:2], fields[1::2]):
        if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", oid):
            raise ValueError("git log returned an invalid commit ID")
        for m in _CLOSER_RE.finditer(message):
            issue = f"{(m['qualified'] or m['url_repo'] or slug).lower()}#{int(m['number'])}"
            if oid[:10] not in closers.setdefault(issue, []):
                closers[issue].append(oid[:10])
    return closers


def closure_confirmation_refusal(slug: str, linked: Set[str], confirmed: Optional[str]) -> str:
    """GH-1858: links are effects, not operator authorization. Compare the exact set."""
    display = ",".join(sorted(linked)) or "none"
    log(f"Landing will close: {display}")
    expected: Set[str] = set()
    if confirmed is not None and confirmed.lower() != "none":
        for item in confirmed.split(","):
            item = item.strip().lower()
            if re.fullmatch(r"[1-9][0-9]*", item):
                item = f"{slug}#{item}"
            if not re.fullmatch(r"[\w.-]+/[\w.-]+#[1-9][0-9]*", item):
                return f"invalid --closes identity {item!r}; expected {display}"
            expected.add(item)
    if confirmed is None or expected != linked:
        return f"closure confirmation required: --closes {display} must equal the full landing set (received {confirmed!r})"
    return ""


def landing_closing_refs(repo: Path, numbers) -> Tuple[str, Dict[int, Set[str]]]:
    """Fresh read of every selected member; never cache links by PR head SHA."""
    slug, members = "", {}
    for number in sorted(set(numbers)):
        try:
            current, refs = pr_closing_refs(number, repo)
            if slug and slug != current:
                raise ValueError("inconsistent repository identity between members")
            slug, members[number] = current, refs
        except ValueError as exc:
            raise ValueError(f"closing-issue lookup for PR #{number} failed: {exc} "
                             "(links can lag a PR body edit by a few seconds)") from exc
    if not members:
        raise ValueError("no selected PRs for closure confirmation")
    return slug, members


def closing_keyword_refusal(repo: Path, base: str, head: str, pr: Dict[str, Any],
                            preview_parent: Optional[str] = None, confirmed: Optional[str] = None,
                            members=None, scan_commits: bool = True) -> str:
    try:
        slug, refs = landing_closing_refs(repo, members or [int(pr["number"])])
    except ValueError as exc:
        return str(exc)
    linked = set().union(*refs.values())
    confirmation = closure_confirmation_refusal(slug, linked, confirmed)
    allowed = {ref for ref in refs[int(pr["number"])] if ref.startswith(slug + "#")}
    try:
        closers = commit_message_closers(repo, base, head, slug, preview_parent) if scan_commits else {}
    except ValueError as exc:
        return f"incomplete closing-keyword scan of {base}..{head}: {exc}"
    unintended = closers.keys() - allowed
    for issue, commits in sorted(closers.items()):
        if issue not in unintended:
            log(f"PR #{pr['number']}: closing keyword for {issue} in {', '.join(commits)} is also in the PR")
    if unintended:
        details = "; ".join(f"{issue} in {', '.join(closers[issue])}" for issue in sorted(unintended))
        return (f"unintended closing keyword: {details}. Link the issue for closure in the PR description if intended, "
                "or reword the commit and pin the new head")
    return confirmation


def run_check_closers(primary: Path, spec: str, pins: Dict[int, Optional[str]], confirmed: Optional[str] = None) -> int:
    """Read-only group-path check (GH-1785): report the closing keywords in `base..candidate` against the
    union of the verified member PRs' closing links and explicit confirmation. Writes nothing; nonzero on an unintended closer
    or on any unresolved input, so a group candidate is never published on an unread range."""
    base_ref, sep, cand_ref = spec.partition("..")
    if not sep or not base_ref or not cand_ref or ".." in cand_ref or "." in cand_ref[:1]:
        log_err(f"--check-closers needs <frozen-integration-oid>..<final-candidate-oid>, got {spec!r}")
        return 2
    if not pins or any(not sha or not re.fullmatch(r"[0-9a-f]{40}", sha) for sha in pins.values()):
        log_err("--check-closers needs --prs N@<full-40-char-sha> for every member PR (the verified pins)")
        return 2
    oids = []
    for ref in (base_ref, cand_ref):
        res = run_git(primary, ["rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}"])
        if res.returncode or not re.fullmatch(r"[0-9a-f]{40}", res.stdout.strip()):
            log_err(f"unresolved input: {ref!r} is not a commit in {primary}")
            return 2
        oids.append(res.stdout.strip())
    base, cand = oids
    slug, allowed, linked_all = "", set(), set()
    for number, sha in sorted(pins.items()):
        info = refresh_pr(number, primary)
        if info.get("error"):
            log_err(f"unresolved input: member PR #{number}: {info['error']}")
            return 2
        if info.get("headRefOid") != sha:
            log_err(f"unresolved input: member PR #{number} head {str(info.get('headRefOid'))[:10]} is not its pin {sha[:10]}")
            return 2
        try:
            current, linked = pr_closing_refs(number, primary)
            if slug and slug != current:
                raise ValueError("inconsistent repository identity between members")
            slug = current
        except ValueError as exc:
            log_err(f"unresolved input: member PR #{number} closing-issue lookup failed: {exc} "
                    "(links can lag a PR body edit by a few seconds)")
            return 2
        linked_all |= linked
        allowed |= {ref for ref in linked if ref.startswith(slug + "#")}
    confirmation = closure_confirmation_refusal(slug, linked_all, confirmed)
    try:
        closers = commit_message_closers(primary, base, cand, slug)
    except ValueError as exc:
        log_err(f"incomplete closing-keyword scan of {base[:10]}..{cand[:10]}: {exc}")
        return 2
    unintended = closers.keys() - allowed
    log(f"closing keywords in {base[:10]}..{cand[:10]} against {len(pins)} pinned member PR(s):")
    for issue, commits in sorted(closers.items()):
        log(f"  {issue} in {', '.join(commits)}: " + ("UNINTENDED (no member PR links it for closure)" if issue in unintended else "also closed by a member PR"))
    if not closers:
        log("  none")
    if unintended:
        log_err("unintended closing keyword: link each intended closure in a member PR description, or reword the "
                "commit, then re-run this check on the new candidate; nothing was published")
        return 2
    if confirmation:
        log_err(confirmation)
        return 2
    return 0


def linked_issues(pr):
    """Issue numbers a PR closes, from its own body and title.

    Local on purpose: merge_cleanup does not import wave_reconcile, and a merge report must not
    acquire a new cross-module dependency to name its issue.
    """
    text = "%s\n%s" % (pr.get("title") or "", pr.get("body") or "")
    seen, out = set(), []
    for m in CLOSES_RE.finditer(text):
        n = int(m.group(1))
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def emit_pr_merged(repo_path, pr, dry_run=False):
    """GH-549: report a merge this process actually WITNESSED.

    Placed here, and only here, for a reason the plan review made explicit: a completed roadmap
    marker does not prove a PR merged, and neither does a generic reconcile. The only honest
    source for `merged` is the caller's `if merged:` — a `gh pr merge` whose PR then reads MERGED
    with a merge commit, whether gh exited 0 or failed after GitHub had merged (GH-852).

    Deliberately NOT emitted from --reconcile-pr. That mode now verifies the PR is MERGED before
    reconciling (GH-852), but it did not witness the merge; that path is covered by
    `releases work reconcile`.

    Keyed on the issues the PR closes, not the PR number — the board tracks issues, so emitting
    a PR number would create a card for something that is not on the board. A PR that closes
    nothing emits nothing, which is correct: there is no work item whose state changed.

    Never blocks and never fails the merge: the merge has already happened by the time this
    runs, so a reporting failure must not be mistaken for a merge failure.
    """
    if dry_run or not pr:
        return 0
    app = str(tool_path(Path(repo_path), "releases_app.py"))
    if not os.path.isfile(app):
        return 0
    emitted = 0
    for issue in linked_issues(pr):
        try:
            r = subprocess.run(
                [sys.executable, app, "--root", repo_path, "work", "emit",
                 "--event", "pr_merged", "--gh-number", str(issue),
                 "--payload-json", json.dumps({"pr": pr.get("number"),
                                               "base": pr.get("baseRefName")})],
                capture_output=True, text=True, timeout=60, check=False)
            if r.returncode == 0:
                emitted += 1
            else:
                print(f"  (work event not recorded for #{issue}: {r.stderr.strip()[:120]})")
        except Exception as exc:
            print(f"  (work event not recorded for #{issue}: {exc})")
    return emitted


def _seconds_from_env(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None:
        return default
    try:
        value = float(raw)
        if value < 0:
            raise ValueError
        return value
    except ValueError:
        log_warn(f"Ignoring invalid {name}={raw!r}; using {default:g}s")
        return default


def wait_for_hosted_reconcile(merged_head: str, repo_path: Path,
                              integration_branch: str,
                              pr_head: Optional[str] = None) -> str:
    """Return success, fallback, or active_timeout for this merge head's hosted run.

    Match either the PR head or merge commit. An active run first seen inside the listing grace
    window may be tracked by database id until GitHub populates its headSha. Only a matching
    SHA can attest success; unidentified activity only prevents racing the hosted writer.
    """
    wait_s = _seconds_from_env(HOSTED_WAIT_ENV, 5400)
    poll_s = _seconds_from_env(HOSTED_POLL_ENV, 30)
    grace_s = _seconds_from_env(HOSTED_GRACE_ENV, 60)
    started = time.monotonic()
    deadline = started + wait_s
    query = [
        "run", "list", "--workflow", "wave-reconcile.yml",
        "--json", "databaseId,status,conclusion,headSha,event", "--limit", "20",
    ]
    expected_heads = {head for head in (merged_head, pr_head) if head}
    adopted_run_id = None
    seen_active = None  # GH-852: once a run is seen in flight, losing sight of it is not "no run"
    seen_ours = None    # the in-flight run was identified by this merge's SHA, not adopted unidentified

    while True:
        res = _gh(query, repo_path, timeout=60)
        if res.returncode != 0 and seen_active is not None:
            log_err(f"Hosted wave-reconcile run #{seen_active} was in flight and the lookup is now unavailable "
                    f"({res.stderr.strip() or f'gh exited {res.returncode}'}); refusing to start the local reconciler")
            return "active_timeout"
        if res.returncode != 0:
            log_warn(
                "Hosted wave-reconcile lookup unavailable; using local reconciliation: "
                + (res.stderr.strip() or f"gh exited {res.returncode}")
            )
            return "fallback"
        try:
            runs = json.loads(res.stdout or "[]")
            if not isinstance(runs, list):
                raise ValueError("expected a JSON array")
        except (TypeError, ValueError) as exc:
            if seen_active is not None:
                log_err(f"Hosted wave-reconcile run #{seen_active} was in flight and the lookup returned unusable "
                        f"JSON ({exc}); refusing to start the local reconciler")
                return "active_timeout"
            log_warn(f"Hosted wave-reconcile lookup returned unusable JSON ({exc}); using local reconciliation")
            return "fallback"
        elapsed = time.monotonic() - started
        matching = [run for run in runs if str(run.get("headSha") or "") in expected_heads]
        if not matching and adopted_run_id is not None:
            matching = [run for run in runs if run.get("databaseId") == adopted_run_id
                        and not run.get("headSha")]
        if not matching and (elapsed <= grace_s or grace_s == 0):
            active = [run for run in runs if not run.get("headSha")
                      and str(run.get("status") or "").lower()
                      in {"queued", "in_progress", "waiting", "requested"}]
            if active:
                matching = active
                adopted_run_id = active[0].get("databaseId")

        if not matching:
            grace_left = grace_s - (time.monotonic() - started)
            if grace_left > 0:
                log(f"No hosted wave-reconcile run listed yet for {merged_head[:10]}; "
                    f"waiting up to {grace_left:.0f}s more before assuming there is none")
                time.sleep(min(poll_s, grace_left) or 0.1)
                continue
            if seen_ours is not None:
                log_err(f"Hosted wave-reconcile run #{seen_ours} was in flight and is no longer listed; "
                        "refusing to start the local reconciler")
                return "active_timeout"
            log(f"No hosted wave-reconcile run found for {merged_head[:10]}; using local reconciliation")
            return "fallback"

        run = matching[0]
        status = str(run.get("status") or "").lower()
        conclusion = str(run.get("conclusion") or "").lower()
        run_id = run.get("databaseId") or "unknown"
        if status == "completed":
            if conclusion == "success" and str(run.get("headSha") or "") in expected_heads:
                log(f"✅ Hosted wave-reconcile run #{run_id} succeeded for {merged_head[:10]}")
                return "success"
            log_warn(
                f"Hosted wave-reconcile run #{run_id} completed as {conclusion or 'unknown'}; "
                "using local reconciliation"
            )
            return "fallback"

        seen_active = run_id
        if str(run.get("headSha") or "") in expected_heads:
            seen_ours = run_id
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            log_err(
                f"Hosted wave-reconcile run #{run_id} is still {status or 'active'} after "
                f"{wait_s:g}s; refusing to start the local reconciler while it is in flight"
            )
            return "active_timeout"
        log(f"Hosted wave-reconcile run #{run_id} is {status or 'active'}; waiting")
        time.sleep(min(poll_s, remaining))


def run_local_wave_reconcile(pr_num, repo_path: Path, integration_branch: str = "development") -> bool:
    """Run the local writer after hosted reconciliation is known absent or completed red.

    GH-1876: the writer gets the integration branch, so a `main` trunk is not checked against `development`.
    GH-1383: `pr_num` may be a list, reconciled in one writer run (the writer refuses a dirty tree)."""
    nums = [int(n) for n in pr_num] if isinstance(pr_num, (list, tuple)) else [pr_num]
    label = "PR " + ", ".join(f"#{n}" for n in nums) if len(nums) == 1 else "PRs " + ", ".join(f"#{n}" for n in nums)
    reconcile_script = tool_path(repo_path, "wave_reconcile.py")
    if not reconcile_script.exists():
        return True
    r_cmd = [sys.executable, str(reconcile_script), "--root", str(repo_path), "--pr", *[str(n) for n in nums],
             "--base", integration_branch]
    r_res = subprocess.run(r_cmd, cwd=str(repo_path), capture_output=True, text=True, check=False)
    if r_res.returncode == 0:
        log(f"✅ local wave_reconcile for {label} passed")
        return True
    log_err(
        f"wave_reconcile FAILED for {label} (exit {r_res.returncode}): "
        f"{(r_res.stderr.strip() or r_res.stdout.strip())[-600:]}"
    )
    return False


def jog_open_issues(repo_path: Path) -> Set[int]:
    """Issue numbers of the open (pending/running/failed/parked) Jog rows; empty when the ledger has
    no Jog queue. Read-only. Raises OSError, subprocess.TimeoutExpired, ValueError, TypeError or
    KeyError when the canonical rows cannot be read."""
    if not (repo_path / "releases.db").is_file():
        return set()
    releases_cli = tool_path(repo_path, "releases_app.py")
    # Use the canonical root-bound reader: B1's conservative line classifier
    # deliberately preserves unsupported SQL as `other`, including multiline reasons.
    dump = (repo_path / LEDGER_DUMP).read_text(encoding="utf-8")
    if not dump.strip():
        raise ValueError("canonical releases dump is empty")
    # A qualified pre-Jog ledger has neither surface. This is only a presence
    # check: never use B1's parsed row count to decide that a queue is absent.
    if "-- table: jog_queue" not in dump and "INSERT INTO jog_queue(" not in dump:
        return set()
    listed = subprocess.run([sys.executable, str(releases_cli), "--root", str(repo_path),
                             "jog", "list", "--all", "--json"],
                            cwd=str(repo_path), capture_output=True, text=True, timeout=300)
    if listed.returncode:
        raise ValueError((listed.stderr or listed.stdout).strip())
    rows = json.loads(listed.stdout)
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Jog JSON reader did not return a row list")
    return {int(row["gh_number"]) for row in rows
            if row.get("status") in {"pending", "running", "failed", "parked"}}


def jog_issues_for(pr: Dict[str, Any]) -> Set[int]:
    """Issues a PR may deliver as Jog rows: the ones it closes, plus gh<N> in its branch name."""
    issues = set(linked_issues(pr))
    issues.update(int(n) for n in re.findall(r"(?:^|[/_-])gh[-_]?(\d+)(?=[-_/]|$)", pr.get("headRefName") or "", re.I))
    return issues


PREFLIGHT_MIN_FREE_GB = 20


def _probe_text(cmd: List[str]) -> str:
    """Advisory probe output: text from a zero exit, else "" (missing tool, error or timeout)."""
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError, ValueError):
        return ""
    return res.stdout if res.returncode == 0 and isinstance(res.stdout, str) else ""


def preflight_warnings(primary_repo: Optional[Path] = None) -> List[str]:
    """GH-1475 (F1, F2, F10): read-only hazards for an unattended batch. Warnings only; a probe
    that cannot answer stays silent. GH-1606: with `primary_repo`, also the gate toolchain probe."""
    out = []
    if primary_repo is not None:
        toolchain = gate_toolchain_fault_reason(primary_repo)
        if toolchain:
            out.append(f"the pre-push gate's toolchain probe reports a fault ({toolchain}); advisory and "
                       "specific to the primary checkout. --execute probes each conflicted PR's landing clone and "
                       "defers it (exit 3) before spending a repair slot; fix PATH first")
    try:
        free_gb = shutil.disk_usage(tempfile.gettempdir()).free / 1e9
        if free_gb < PREFLIGHT_MIN_FREE_GB:
            out.append(f"{free_gb:.1f} GB free under {tempfile.gettempdir()} (below {PREFLIGHT_MIN_FREE_GB} GB); "
                       "landing and check clones may fill the disk")
    except OSError:
        pass
    if sys.platform == "darwin" and "'Battery Power'" in _probe_text(["pmset", "-g", "batt"]):
        out.append("running on battery; use wall power and caffeinate for an unattended batch")
    tmp = os.environ.get("TMPDIR")
    if tmp:
        real = os.path.realpath(tmp)
        if real.rstrip("/") != os.path.realpath("/tmp") and not real.startswith(
                (os.path.realpath("/var/folders") + "/", "/var/folders/")):
            out.append(f"TMPDIR is {tmp}; a harness may delete a per-turn temp dir mid-run. Prefer TMPDIR=/tmp")
    others = [pid for pid in _probe_text(["pgrep", "-f", r"merge_cleanup\.py.*--execute"]).split()
              if pid.isdigit() and int(pid) != os.getpid()]
    if others:
        out.append(f"another merge_cleanup.py --execute is running (pid {', '.join(others)}); "
                   "run one landing batch per machine")
    gh_msg = check_gh_version()
    if gh_msg and not _GH_WARNED:
        out.append(gh_msg)
    git_msg = check_git_version()
    if git_msg and not _GIT_WARNED:
        out.append(git_msg)
    return out


# GH-1662: files whose presence contradicts a `--standalone` declaration, i.e. what the skipped steps need.
STANDALONE_OVERLAY_MARKERS = ("releases.sql", "releases.db", "utils/py/releases_app.py",
                              ".xyz/utils/py/releases_app.py", "utils/py/wave_reconcile.py", "utils/pdda/pdda.sh")


def standalone_overlay_found(primary: Path) -> List[str]:
    """Overlay files present in the primary. `--standalone` declares there are none; skipping a ledger gate
    where a ledger exists would land PRs the ledger never saw, so a contradicting declaration is refused."""
    return [m for m in STANDALONE_OVERLAY_MARKERS if (Path(primary) / m).exists()]


def standalone_prerequisites(primary: Path) -> Tuple[List[str], List[str]]:
    """GH-1662: (report lines, hard-unmet names) for `--standalone`, printed before anything is cloned.
    Hard: Python, a launchable git and gh, an origin remote. An old git or gh only withholds the forecast
    or warns (as in default mode); `lsof` and the gate hook are informational."""
    lines: List[str] = []
    hard: List[str] = []

    def row(ok: bool, name: str, detail: str, is_hard: bool = False) -> None:
        lines.append(f"  [{'ok' if ok else 'UNMET'}] {name}: {detail}")
        if not ok and is_hard:
            hard.append(name)

    v = sys.version_info
    row(v >= (3, 9), "Python >= 3.9", f"{v[0]}.{v[1]}.{v[2]}", True)
    g = run_git(Path("."), ["--version"], timeout=5)
    gout = ((g.stdout or "") + (g.stderr or "")).strip()
    if g.returncode != 0:
        row(False, "git launchable", gout or "git could not be run", True)
    else:
        msg = check_git_version()
        row(msg is None, "git >= 2.38", msg or gout)
    h = _gh(["--version"], Path("."), timeout=30)
    hout = ((h.stdout or "") + (h.stderr or "")).strip()
    if h.returncode != 0:
        row(False, "gh launchable", hout or "gh could not be run", True)
    else:
        msg = check_gh_version()
        row(msg is None, "gh >= 2.18", msg or (hout.splitlines() or [""])[0])
    url = origin_url(primary)
    row(bool(url), "origin remote", url or "the primary has none; landing and forecast clones need it", True)
    lsof = shutil.which("lsof")
    lines.append(f"  [{'ok' if lsof else 'info'}] lsof (teardown scan): "
                 f"{lsof or 'not found; checkouts are then preserved, never removed'}")
    hook = (Path(primary) / "githooks" / "install.sh").is_file()
    lines.append(f"  [info] gate hook (only a push needs it): "
                 f"{'githooks/install.sh present; it runs in each landing clone' if hook else 'no githooks/install.sh; the only pushes a standalone run can attempt (the GH-1656 local-merge rung, post-merge writes) are refused'}")
    return lines, hard


def default_mode_preflight(primary: Path) -> List[str]:
    """GH-1662: requirements of the default (Forge overlay) mode that the primary lacks, named before the first
    clone. Report-only: the later guards are unchanged, and a repository with the overlay gets no line."""
    out: List[str] = []
    if not (Path(primary) / "githooks" / "install.sh").is_file() and not vendored_host_hook_policy(Path(primary)):
        out.append("githooks/install.sh is missing in the primary, so every landing clone refuses (GH-1576); "
                   "declare --standalone only for a repository without the XYZ overlay")
    if not (Path(primary) / LEDGER_DUMP).is_file() or not tool_path(Path(primary), "releases_app.py").is_file():
        out.append("no RELEASES ledger (releases.sql with releases_app.py), so the pre-merge ledger gate refuses; "
                   "--standalone skips it for a repository without the overlay")
    return out


def ensure_tick_ignored(primary: Path, *, dry_run: bool) -> Optional[str]:
    """Check that standalone records can be ignored, or return the reason they cannot.

    If a rule is needed, a dry run reports the planned addition and execute appends it
    to the local Git exclude file. Tracked records always cause a refusal.
    """
    probe = ".tick/merge-cleanup/"
    tracked = run_git(primary, ["ls-files", ".tick/merge-cleanup"])
    if tracked.returncode != 0:
        return f"cannot list tracked .tick records: {tracked.stderr.strip() or 'git failed'}"
    if tracked.stdout.strip():
        return "records under .tick/merge-cleanup are tracked, which an ignore rule cannot hide from the post-merge commit"
    chk = run_git(primary, ["check-ignore", "-q", probe])
    if chk.returncode == 0:
        return None
    if chk.returncode != 1:
        return f"git check-ignore failed: {chk.stderr.strip() or 'git failed'}"
    where = run_git(primary, ["rev-parse", "--git-path", "info/exclude"])
    if where.returncode != 0 or not where.stdout.strip():
        return f"cannot resolve the git exclude file: {where.stderr.strip() or 'git failed'}"
    path = Path(primary) / where.stdout.strip()
    if dry_run:
        log(f"standalone: would add /.tick/ to {path} so the primary stays clean (local, untracked)")
        return None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(("" if not existing or existing.endswith("\n") else "\n") + "/.tick/\n")
    except OSError as exc:
        return f"cannot write {path}: {exc}"
    if run_git(primary, ["check-ignore", "-q", probe]).returncode != 0:
        return f"appended /.tick/ to {path}, but {probe} is still not ignored"
    log(f"standalone: added /.tick/ to {path} so the primary stays clean (local, untracked)")
    return None


def jog_primary_precondition(primary_repo: Path, listed: List[Dict[str, Any]]) -> Optional[str]:
    """GH-1470: read-only dry-run check of the Jog primary pin that the post-merge Jog step needs.
    Returns a warning when a listed PR maps to an open Jog row and the primary is not pinned (or
    the check could not run); None when there is nothing to warn about."""
    policy = ledger_merge.harness_paths_module(primary_repo)
    if not policy or not hasattr(policy, "primary_root"):
        return None
    try:
        policy.primary_root(str(primary_repo))
        return None  # pinned; startup refuses (--execute) or warns (dry run) on a --primary that differs (GH-1797)
    except ValueError as exc:
        unpinned = str(exc)
    except (OSError, subprocess.CalledProcessError):
        return None  # no origin identity; Phase 0 owns repository readiness
    try:
        queue = jog_open_issues(primary_repo)
    except (OSError, subprocess.TimeoutExpired, ValueError, TypeError, KeyError) as exc:
        return f"Jog precondition not checked (cannot read Jog rows: {str(exc)[:160]}); {unpinned}"
    mapped = {int(p["number"]): sorted(jog_issues_for(p) & queue) for p in listed}
    mapped = {n: rows for n, rows in mapped.items() if rows}
    if not mapped:
        return None
    which = ", ".join(f"#{n} (GH-{', GH-'.join(str(r) for r in rows)})" for n, rows in sorted(mapped.items()))
    return (f"Jog precondition (GH-1470): {which} map to open Jog rows, and {unpinned}. If such a PR lands a "
            "Jog delivery, the post-merge Jog step refuses (rule=jog-primary) and --execute stops with exit 2 "
            "after that merge. Pin the primary before --execute.")


def run_jog_post_merge_land(pr_num: int, repo_path: Path) -> bool:
    """Complete only positively mapped Jog rows using the committed-receipt primary writer."""
    if not (repo_path / "releases.db").is_file():
        return True
    releases_cli = tool_path(repo_path, "releases_app.py")
    try:
        queue = jog_open_issues(repo_path)
    except (OSError, subprocess.TimeoutExpired, ValueError, TypeError, KeyError) as exc:
        log_err(f"Cannot read canonical Jog rows: {exc}")
        return False
    if not queue:
        return True
    query = ["pr", "view", str(pr_num), "--json", "number,title,body,headRefName"]
    paths_policy = ledger_merge.harness_paths_module(repo_path)
    slug = paths_policy.github_slug_from_origin(str(repo_path)) if paths_policy else None
    if slug:
        query += ["--repo", slug]
    current = _gh(query, repo_path)
    if current.returncode:
        log_err(f"Cannot map PR #{pr_num} to Jog rows: {current.stderr.strip()}")
        return False
    try:
        pr = json.loads(current.stdout)
        if not isinstance(pr, dict):
            raise ValueError("gh pr view returned a non-object")
        if pr.get("number") != pr_num or any(
                not isinstance(pr.get(field), (str, type(None))) for field in ("title", "body", "headRefName")):
            raise ValueError("gh pr view returned an unusable PR object (identity or field types)")
    except ValueError as exc:
        log_err(f"Cannot map PR #{pr_num} to Jog rows: {exc}")
        return False
    mapped = jog_issues_for(pr) & queue
    if not mapped:
        return True
    # A mapped row is a Jog delivery only when the merged tree carries its committed
    # receipt bundle. A row without one (hand-built PR, stale queue row, branch name that
    # merely contains gh<N>) is left as-is with a warning; it must not fail a landing that
    # already happened on the remote. Only a bundle that exists and fails `jog land`'s
    # verification stops the run.
    tree = run_git(repo_path, ["ls-tree", "-r", "--name-only", "-z", "HEAD", "--", "TESTS-RESULTS"])
    if tree.returncode:
        log_err(f"Cannot list committed Jog receipt bundles: {tree.stderr.strip()}")
        return False
    bundled = {int(m.group(1)) for m in re.finditer(
        r"(?:^|\0)TESTS-RESULTS/\d{4}-\d{2}-\d{2}\+GH-(\d+)/jog/[^/\0]+/receipt\.json(?=\0|$)", tree.stdout)}
    for issue in sorted(mapped - bundled):
        log(f"warn: Jog row GH-{issue} is mapped to PR #{pr_num} but the merged tree has no committed "
            f"receipt bundle; not a Jog delivery — row left as-is")
    mapped &= bundled
    # Capability belongs to the exact runtime the subprocess will execute, not
    # the newer copy supplying this skill or B1's shared repair policy.
    runtime_policy = ledger_merge.harness_paths_module(
        repo_path, source=releases_cli.with_name("harness_paths.py"))
    if mapped and (not runtime_policy or not hasattr(runtime_policy, "require_primary")):
        log_err("Mapped Jog landing requires the updated primary/committed-receipt harness; upgrade before continuing")
        return False
    for issue in sorted(mapped):
        result = subprocess.run([sys.executable, str(releases_cli),
                                 "--root", str(repo_path), "jog", "land", str(issue), "--pr", str(pr_num)],
                                cwd=str(repo_path), capture_output=True, text=True)
        if result.returncode:
            log_err(f"Jog landing GH-{issue} / PR #{pr_num} refused: {(result.stderr or result.stdout)[-600:]}")
            return False
        log(result.stdout.strip())
    return True


def run_post_merge_reconcile(pr_num: int, repo_path: Path,
                             integration_branch: str = "development",
                             dry_run: bool = True,
                             pr_head: Optional[str] = None,
                             merged_head: Optional[str] = None,
                             is_intermediate: bool = False) -> bool:
    """Reconcile locally (GH-1127 default; MERGE_CLEANUP_USE_HOSTED=1 waits for a hosted run first), then run governance checks.

    `merged_head`, when given, is the PR's merge commit as GitHub reports it (--reconcile-pr);
    otherwise the primary's HEAD, which the Phase-5 fast-forward has just moved to the merge."""
    use_hosted = os.environ.get(USE_HOSTED_ENV) == "1"
    if dry_run:
        log(f"[DRY RUN] Would {'wait for hosted reconciliation or ' if use_hosted else ''}"
            f"run wave_reconcile.py --pr {pr_num} --base {integration_branch} locally")
        return True

    log(f"Running post-merge reconciliation for PR #{pr_num} in {repo_path}...")

    # E: "Governed Landing" is enforced, not advisory. Every step here is gating; a failure
    # returns False and the orchestrator stops all downstream mutation.
    ok = True

    # 1. The merge fast-forward immediately before this call pins the workflow lookup to the
    # exact triggering head. Hosted success is authoritative; only an absent/completed-red run
    # selects the local writer. An active timeout stops instead of racing that writer.
    if not merged_head:
        head = run_git(repo_path, ["rev-parse", "HEAD"])
        if head.returncode != 0 or not head.stdout.strip():
            log_err(f"Cannot identify the merged head before reconciliation: {head.stderr.strip()}")
            return False
        merged_head = head.stdout.strip()
    # GH-1127: local by default; the child keeps its one hosted in-flight safety query (exit 8).
    hosted = (wait_for_hosted_reconcile(merged_head, repo_path, integration_branch, pr_head=pr_head)
              if use_hosted else "local")
    if hosted == "active_timeout":
        return False
    if hosted == "success":
        fetched = _net_git(repo_path, ["fetch", "origin", integration_branch])
        if fetched.returncode != 0:
            log_err(f"Hosted reconciliation succeeded but fetch of origin/{integration_branch} failed: {fetched.stderr.strip()}")
            return False
        ff = run_git(repo_path, ["merge", "--ff-only", f"origin/{integration_branch}"])
        if ff.returncode != 0:
            log_err(f"Fast-forward onto hosted reconciliation commit failed: {ff.stderr.strip() or 'git refused'}")
            return False
    elif not run_local_wave_reconcile(pr_num, repo_path, integration_branch):
        ok = False

    # 2. releases_app.py check
    releases_app = tool_path(repo_path, "releases_app.py")
    if releases_app.exists():
        c_res = subprocess.run([sys.executable, str(releases_app), "check"], cwd=str(repo_path), capture_output=True, text=True, check=False)
        if c_res.returncode == 0:
            log("✅ RELEASES DB check passed")
        else:
            log_err(f"RELEASES DB check FAILED (exit {c_res.returncode}): {(c_res.stdout.strip() or c_res.stderr.strip())[-400:]}")
            ok = False

    # 3. pdda.sh issue-doc-sync (GH-1383: deferred for intermediate PRs in a batch)
    pdda_sh = repo_path / "utils" / "pdda" / "pdda.sh"
    if pdda_sh.exists():
        if is_intermediate:
            log(f"Intermediate PR #{pr_num} in batch: deferring pdda issue-doc-sync to batch finalization")
        else:
            p_res = subprocess.run(["bash", str(pdda_sh), "issue-doc-sync"], cwd=str(repo_path), capture_output=True, text=True, check=False)
            if p_res.returncode == 0:
                log("✅ pdda issue-doc-sync clean")
            else:
                log_err(f"pdda issue-doc-sync FAILED (exit {p_res.returncode}): {(p_res.stdout.strip() or p_res.stderr.strip())[-400:]}")
                ok = False

    if not ok:
        return False
    if run_jog_post_merge_land(pr_num, repo_path):
        return True
    if commit_and_push_phase5_writes(pr_num, repo_path, integration_branch):
        log_err(
            f"Reconcile writes for PR #{pr_num} were made durable; Jog completion failed "
            "(see the error above) — Jog rows that were not landed are left as they are; "
            "rerun releases jog land after fixing the cause."
        )
    return False


def commit_and_push_phase5_writes(pr_num: int, repo_path: Path, integration_branch: str,
                                 is_intermediate: bool = False,
                                 commit_msg: Optional[str] = None) -> bool:
    """Commit, push, and verify every primary-side write made after a PR lands."""
    label = f"PR #{pr_num}" if pr_num else (commit_msg or "post-merge writes")
    status = run_git(repo_path, ["status", "--porcelain", "--untracked-files=all"])
    if status.returncode != 0:
        log_err(f"{label}: cannot inspect post-merge writes: {status.stderr.strip()}")
        return False

    if status.stdout.strip():
        added = run_git(repo_path, ["add", "-A"])
        if added.returncode != 0:
            log_err(f"{label}: could not stage post-merge writes: {added.stderr.strip()}")
            return False
        ci_tag = " [skip ci]" if is_intermediate else ""
        msg = commit_msg if commit_msg is not None else f"chore: reconcile after PR #{pr_num}"
        committed = run_git(repo_path, ["commit", "-m", f"{msg}{ci_tag}"])
        if committed.returncode != 0:
            log_err(f"{label}: could not commit post-merge writes: {committed.stderr.strip()}")
            return False

    # An up-to-date push supplies no ref pairs to pre-push, which correctly falls
    # back to the full gate. Never trigger that gate in primary for no publication.
    fetched = _net_git(repo_path, ["fetch", "origin", integration_branch])
    if fetched.returncode != 0:
        log_err(f"{label}: could not refresh integration head: {fetched.stderr.strip()}")
        return False
    local = run_git(repo_path, ["rev-parse", "HEAD"])
    remote = run_git(repo_path, ["rev-parse", f"origin/{integration_branch}"])
    if local.returncode or remote.returncode or not local.stdout.strip() or not remote.stdout.strip():
        log_err(f"{label}: cannot prove nonempty local/remote publication heads")
        return False
    if local.stdout.strip() != remote.stdout.strip():
        unwired = gate_unwired_reason(repo_path)
        if unwired:
            log_err(f"{label}: refusing to push post-merge writes: {unwired}")
            return False
        pushed = _net_git(repo_path, ["push", "origin", f"HEAD:{integration_branch}"], timeout=PUSH_GATE_TIMEOUT_S)
        if pushed.returncode != 0:
            log_err(f"{label}: could not push post-merge writes: {pushed.stderr.strip()}")
            return False
        fetched = _net_git(repo_path, ["fetch", "origin", integration_branch])
        if fetched.returncode != 0:
            log_err(f"{label}: could not verify pushed integration head: {fetched.stderr.strip()}")
            return False
    else:
        log(f"{label}: already published at origin/{integration_branch}; no push needed")

    clean = run_git(repo_path, ["status", "--porcelain", "--untracked-files=all"])
    local = run_git(repo_path, ["rev-parse", "HEAD"])
    remote = run_git(repo_path, ["rev-parse", f"origin/{integration_branch}"])
    if (clean.returncode != 0 or clean.stdout.strip() or
            local.returncode != 0 or remote.returncode != 0 or
            not local.stdout.strip() or not remote.stdout.strip() or
            local.stdout.strip() != remote.stdout.strip()):
        log_err(f"{label}: post-merge durability check failed — primary must be clean and match origin/{integration_branch}")
        return False
    log(f"✅ {label} committed; primary is clean at origin/{integration_branch}")
    return True


# Dispositions that are never re-inspected for teardown: the operator's own tree, an explicit
# exclusion, and wiki clones. Everything else — including a scan-time PRESERVE_* — is
# re-inspected fresh in Phase 6, because a PR landing in Phase 5 can turn PRESERVE_UNPUSHED into
# eligible, and anything that changed since the scan can turn eligible into preserved (A.5).
TEARDOWN_EXEMPT = ("PRIMARY_CHECKOUT", "PRESERVED_USER_EXCLUDE", "PRESERVE_WIKI")


def refresh_for_teardown(checkouts: List[Dict[str, Any]], primary_repo: Path,
                         excludes: Optional[List[str]] = None,
                         integration_branch: str = "development", published_pr: int = 0) -> List[Dict[str, Any]]:
    """Re-run inspect_checkout on EVERY non-exempt checkout; the fresh verdict is the only one
    teardown may act on. The scan-time disposition is kept under `scan_disposition` for display."""
    fresh: List[Dict[str, Any]] = []
    for c in checkouts:
        if c["disposition"] in TEARDOWN_EXEMPT:
            continue
        info = inspect_checkout(Path(c["path"]), primary_repo_path=primary_repo, exclude_patterns=excludes,
                                integration_branch=integration_branch,
                                **({"published_pr": published_pr} if published_pr else {}))
        info["scan_disposition"] = c["disposition"]
        if info["disposition"] != c["disposition"]:
            log(f"{info['name']}: {c['disposition']} at scan time -> {info['disposition']} now ({info['disposition_reason']})")
        fresh.append(info)
    return fresh


def teardown_checkout(checkout: Dict[str, Any], dry_run: bool = True,
                      safe_roots: Optional[List[Path]] = None,
                      primary: Optional[Path] = None) -> bool:
    """Safely tears down a worktree or standalone clone in strict compliance with WORKTREE-SAFETY.md.

    `checkout` must be a FRESH inspection from refresh_for_teardown(); a scan-time record is
    refused so a stale SAFE_REMOVE_* can never be acted on (A.5). Phase 6 and published retirement
    pass primary_safe_roots(primary) (GH-1193/GH-722); the fresh inspection already limited the
    primary's parent folder to same-origin checkouts. Omitted, it is DEFAULT_SAFE_ROOTS.
    When `primary` is given, a path that is under the primary's parent folder and outside the default
    roots must also share the primary's origin here (GH-1308 #10): a second check, so teardown does not
    rest on the scan-time disposition alone.
    """
    path = Path(checkout["path"]).resolve()
    c_type = checkout["checkout_type"]
    disp = checkout["disposition"]

    if "scan_disposition" not in checkout:
        log_err(f"Refusing to tear down {path.name}: not a fresh Phase 6 inspection")
        return False

    if disp not in ("SAFE_REMOVE_WORKTREE", "SAFE_REMOVE_CLONE"):
        log(f"Skipping {path.name}: disposition is {disp} ({checkout['disposition_reason']})")
        return False

    is_safe, msg = is_safe_deletable_path(path, safe_roots=safe_roots)
    if not is_safe:
        log_err(f"Safety violation on {path}: {msg}")
        return False

    sib = sibling_root(primary) if primary else None
    if sib and _within(path, sib.resolve()) \
            and not any(_within(path, r.resolve()) for r in scan_clones.DEFAULT_SAFE_ROOTS if r.exists()) \
            and not same_origin(path, primary):
        log_err(f"Safety violation on {path}: not a checkout of the primary's repository")
        return False

    if c_type == "linked_worktree":
        parent_clone = checkout.get("parent_clone")
        if not parent_clone or not Path(parent_clone).exists():
            log_err(f"Cannot remove linked worktree {path}: parent clone not found")
            return False

        parent_path = Path(parent_clone)
        if dry_run:
            log(f"[DRY RUN] Would remove linked worktree via `git -C {parent_path} worktree remove {path}` + prune + repair")
            return True

        log(f"Removing linked worktree {path} from parent {parent_path}...")
        rem_res = run_git(parent_path, ["worktree", "remove", str(path)])
        if rem_res.returncode != 0:
            log_warn(f"`git worktree remove` failed ({rem_res.stderr.strip()}), retrying with prune...")
            run_git(parent_path, ["worktree", "prune"])
            run_git(parent_path, ["worktree", "repair"])
            rem_res = run_git(parent_path, ["worktree", "remove", str(path)])
        else:
            run_git(parent_path, ["worktree", "prune"])
            run_git(parent_path, ["worktree", "repair"])

        if path.exists():
            log_err(f"Failed to remove linked worktree {path}: directory still exists after worktree remove, prune, and repair")
            return False

        log(f"✅ Cleaned linked worktree metadata for {path.name}")
        return True

    elif c_type == "standalone_clone":
        if dry_run:
            log(f"[DRY RUN] Would remove verified standalone clone: {path}")
            return True

        log(f"Removing verified clean standalone clone: {path}...")
        try:
            # Trash is the ONLY removal path (plan: "where Trash is unavailable the skill must
            # refuse, not rmtree"). A wrong eligibility verdict is recoverable from Trash and from
            # nowhere else.
            trash_dir = Path.home() / ".Trash"
            if not (trash_dir.exists() and trash_dir.is_dir()):
                log_err(f"REFUSING to remove {path}: {trash_dir} is unavailable and rmtree is not a permitted removal path")
                return False
            trash_target = trash_dir / f"{path.name}-{os.getpid()}"
            shutil.move(str(path), str(trash_target))
            log(f"✅ Moved clone {path.name} to Trash ({trash_target})")
            return True
        except Exception as exc:
            log_err(f"Failed to remove clone directory {path}: {exc}")
            return False

    return False


# Agent homes whose `skills/` directories hold symlinked skill installs. Each entry is
# GLOBBED, not hardcoded one level down: a fixed list silently skipped
# ~/.gemini/antigravity-cli/skills (a real install dir that simply was not in the list),
# leaving dangling links behind while the run reported a clean prune.
SKILL_SEARCH_GLOBS = [
    (".claude", ["skills", "*/skills"]),
    (".codex", ["skills", "*/skills"]),
    (".gemini", ["skills", "*/skills", "*/*/skills"]),
]


def _iter_skill_dirs():
    """Yield every existing skills/ directory across the agent homes, glob-discovered."""
    seen = set()
    for home_rel, patterns in SKILL_SEARCH_GLOBS:
        base = Path.home() / home_rel
        if not base.is_dir():
            continue
        for pattern in patterns:
            for d in base.glob(pattern):
                # Never descend through a symlinked skills/ dir — that would walk into the
                # source repo and delete real links there rather than the install stubs.
                if d.is_dir() and not d.is_symlink() and d not in seen:
                    seen.add(d)
                    yield d


def prune_dangling_skill_symlinks(dry_run: bool = True):
    """Remove dangling symlinks under every agent home's skills/ directories.

    Walks each skills/ tree recursively rather than only its top level: a dangling link
    can sit INSIDE a real skill directory (e.g. ~/.claude/skills/front-door/SKILL.md ->
    a deleted repo path), which a depth-1 `iterdir()` scan cannot see.
    """
    for d in _iter_skill_dirs():
        try:
            touched_parents = set()
            # rglob does not follow symlinked directories, so the walk stays inside this
            # install tree and cannot wander into the repos the links point at.
            for item in d.rglob("*"):
                if item.is_symlink() and not item.exists():
                    target = os.readlink(item)
                    if dry_run:
                        log(f"[DRY RUN] Would remove dangling skill symlink: {item} -> {target}")
                    else:
                        item.unlink()
                        log(f"✅ Removed dangling skill symlink: {item}")
                    if item.parent != d:
                        touched_parents.add(item.parent)

            # A skill dir whose only content was the dead link is now an empty stub that
            # still advertises itself as an installed skill. Clear it, deepest first, and
            # never the skills root itself.
            for parent in sorted(touched_parents, key=lambda p: len(p.parts), reverse=True):
                if parent == d or d not in parent.parents:
                    continue
                if dry_run:
                    if parent.is_dir() and not any(parent.iterdir()):
                        log(f"[DRY RUN] Would remove empty skill directory: {parent}")
                elif parent.is_dir() and not any(parent.iterdir()):
                    parent.rmdir()
                    log(f"✅ Removed empty skill directory: {parent}")
        except Exception as exc:
            log_warn(f"Error checking skill dir {d}: {exc}")


def _await_mergeable(p_num: int, info: Dict[str, Any], primary_repo: Path) -> Dict[str, Any]:
    """GH-736: GitHub recomputes mergeability for every open PR after each landing on the base, so
    the next PR reads UNKNOWN for a few seconds. Poll (bounded) while it is undecided. A refresh
    error ends the poll at once and is returned, never retried here — the caller applies its own
    GH-623 defer/stop rules. Still undecided after the last poll is returned as-is: the caller's
    fail-closed stop (a PR whose state is unknown is never merged) is unchanged."""
    polls = 0
    while (not info.get("error") and not info.get("isDraft") and info.get("mergeable") not in ("MERGEABLE", "CONFLICTING")
           and polls < MERGEABLE_POLL_ATTEMPTS):
        polls += 1
        log(f"PR #{p_num}: mergeable is {info.get('mergeable')!r} — waiting {MERGEABLE_POLL_S}s for GitHub "
            f"to decide ({polls}/{MERGEABLE_POLL_ATTEMPTS})")
        _sleep(MERGEABLE_POLL_S)
        info = refresh_pr_with_retry(p_num, primary_repo)
    return info


def _pr_files_live(pr_num: int, repo_path: Path) -> List[str]:
    """The PR's current remote file list — the authoritative answer once a repair has pushed a
    new head (GH-1140/#1073 in-run shape)."""
    res = _gh(["pr", "view", str(pr_num), "--json", "files"], repo_path)
    try:
        return sorted(f["path"] for f in json.loads(res.stdout).get("files") or [] if f.get("path"))
    except (ValueError, AttributeError, TypeError):
        return []


def _final_eligibility_veto(live: Dict[str, Any]) -> Optional[str]:
    """GH-1140/#444: the last gate before the merge mutates anything re-checks the veto markers —
    draft state, hold labels and title-carried markers can all arrive after the first check."""
    if live.get("isDraft"):
        return "draft"
    return hold_label(live)


def _record_merge_outcome(batch, pr_num: int, merged_oid: str, primary_repo: Path,
                          rung: Optional[str] = None) -> None:
    """GH-1064: record the remote merge before anything else can stop. GH-1140: the OID verified
    by execute_pr_merge wins; the confirmation re-fetch only fills a gap, never overrides."""
    if batch is None:
        return
    confirm = refresh_pr_with_retry(pr_num, primary_repo)
    oid = merged_oid or (confirm.get("mergeCommit") or {}).get("oid") or ""
    batch_record.set_outcome(batch, pr_num, status="merged", merge_oid=oid,
                             **({"rung": rung, "rung_oid": oid} if rung else {}))  # GH-1656


def _note_external_state(p_num: int, info: Dict[str, Any], batch, track) -> None:
    """A planned PR whose live state is not OPEN. GH-1140: positive MERGED + OID evidence is
    retained as a landing (QA owed), never discarded into an OID-less closed status."""
    oid = (info.get("mergeCommit") or {}).get("oid") or ""
    if info.get("state") == "MERGED" and oid:
        log(f"PR #{p_num}: MERGED outside this run as {oid[:10]} — retaining the landing (GH-1140)")
        if batch is not None:
            batch_record.set_outcome(batch, p_num, status="merged", merge_oid=oid)
    if track is not None:  # GH-1064: positively observed closed/merged is terminal
        track["skips"][p_num] = ("merged outside this run" if info.get("state") == "MERGED"
                                 else "closed" if info.get("state") == "CLOSED"
                                 else f"closed: {str(info.get('state')).lower()} outside this run")


def _note_unmerged(p_num: int, info: Dict[str, Any], closed_unmerged: Dict[int, str]) -> None:
    """GH-1905 final QA: a predecessor seen closed without a merge never lands, so its hard dependents must
    wait. Kept apart from `failed` so a closed PR alone does not change the run's exit code."""
    if not (info.get("state") == "MERGED" and (info.get("mergeCommit") or {}).get("oid")):
        closed_unmerged[p_num] = f"{str(info.get('state') or 'not open').lower()} without merging"


def land_prs(ordered_prs: List[Dict[str, Any]], primary_repo: Path, args, dry_run: bool,
             batch: Optional[Dict[str, Any]] = None) -> int:
    """Phase 5. With a batch record (GH-1064), every PR's outcome is written to it and to the
    batch issue on any return, including each hard stop, which is attributed to the PR in hand."""
    if batch is None:
        return _land_prs_loop(ordered_prs, primary_repo, args, dry_run)
    global _ERR_SINK
    track: Dict[str, Any] = {"current": None, "errs": [], "failed": {}, "skips": {}, "reconciled": set()}
    _ERR_SINK = track
    rc = 2
    try:
        rc = _land_prs_loop(ordered_prs, primary_repo, args, dry_run, track, batch)
        return rc
    finally:
        _ERR_SINK = None
        _record_batch_outcomes(batch, ordered_prs, track, rc, primary_repo)


def _record_batch_outcomes(batch, ordered_prs, track, rc, primary_repo) -> None:
    stopped = "; ".join(track["errs"]) or "stopped"
    for pr in ordered_prs:
        n = pr["number"]
        o = batch["outcomes"].get(str(n), {})
        if n in track["reconciled"]:
            batch_record.set_outcome(batch, n, reconcile="ok")
        elif o.get("status") == "merged" and o.get("reconcile") != "ok":
            if n == track["current"] and rc == 2:  # merged remotely, then a post-merge step stopped
                batch_record.set_outcome(batch, n, reconcile=f"failed: {stopped}")
        elif n in track["failed"]:
            reason = track["failed"][n]
            batch_record.set_outcome(batch, n, status="skipped: draft" if reason == "draft" else reason)
        elif n in track["skips"]:
            batch_record.set_outcome(batch, n, status=track["skips"][n])
        elif n == track["current"] and rc == 2:
            batch_record.set_outcome(batch, n, status=f"stopped: {stopped}")
    _sync_batch(batch, primary_repo)


def _sync_batch(batch, primary_repo) -> None:
    """Refresh the batch's sweep inputs and its issue after outcomes changed."""
    origin = origin_url(primary_repo) or ""
    try:  # GH-1159: a policy that broke mid-run still gets its batch issue, minus any command
        qualification = resolve_merge_policy(primary_repo)["qualification"]
    except ValueError as exc:
        log_warn(f"merge-batch sweep: {exc}; no sweep command recorded")
        qualification = None
    batch_record.finalize_sweep_inputs(batch, primary_repo, origin, qualification)
    batch_record.update(batch, _gh, primary_repo)
    if batch.get("issue_error"):
        log_warn(f"merge-batch issue: {batch['issue_error']} (the landing itself is unaffected)")


def _land_prs_loop(ordered_prs: List[Dict[str, Any]], primary_repo: Path, args, dry_run: bool,
                   track: Optional[Dict[str, Any]] = None, batch: Optional[Dict[str, Any]] = None) -> int:
    """E + E.6 + B1: the Phase 5 feedback loop. Every PR is re-fetched before any decision, gated
    in a disposable clone against the CURRENT integration head, merged only on green, verified
    MERGED on re-query, then reconciled (gating). The first failure stops everything."""
    branch = args.integration_branch
    try:
        policy = resolve_merge_policy(primary_repo, args.strategy)
        check_merge_capability(primary_repo, policy)
    except ValueError as exc:
        log_err(str(exc))
        return 2
    workdir = Path(tempfile.mkdtemp(prefix="merge-cleanup-"))
    keep_workdir = False
    origin = origin_url(primary_repo) or ""
    if getattr(args, "resume", False):
        # GH-623 (Antigravity review): say up front what resume does and does not trust. The
        # live refresh stays authoritative — counts are only known per-PR as the loop reaches
        # them, never pre-skipped from records alone.
        coordinator = attempt_record.record_path(repair_history_root(primary_repo), origin, 0).parent
        log(f"Resume mode: attempt records under {coordinator} are consulted only after each "
            f"PR's live refresh; a repaired, now-mergeable PR still lands.")
    # C: runtime map of predecessor outcomes. toposort only ORDERS; a dependent of a parked or
    # handed-off PR must not be attempted at all.
    failed: Dict[int, str] = {}
    closed_unmerged: Dict[int, str] = {}  # GH-1905: hard dependents of these wait
    deferred_sync_pending = False
    deferred_sync_prs: Set[int] = set()
    clean = False  # GH-1475 (F1): set only on the single clean return below
    deferred_only = False
    no_checks_warned = False
    landed_scratch: List[Tuple[Path, str]] = []  # GH-1475 (P2.3): landed PRs' clones, released on exit 3
    reconciled_prs: Set[int] = set()  # GH-1726: merged AND reconciled by this process (overlay mode only)
    if track is not None:
        track["failed"] = failed
    pending = {pr["number"] for pr in ordered_prs}
    # GH-1662: `--standalone` (a repository without the overlay). `sa` keeps every Forge-mode call exact.
    standalone = getattr(args, "standalone", False) is True
    sa = {"standalone": True} if standalone else {}
    landing_heads: Dict[str, str] = {}  # same-repo branches already previewed, at their validated heads
    # GH-1662 (review): dry-run only. PRs the preview says `--execute` would not land (failing checks; a local-merge
    # rung the gate would refuse), and their hard dependents, so the forecast matches `--execute`'s `NOT attempted`.
    # Never touches `failed` and never changes `--execute`. A skipped dependent no longer runs its own simulation, so a
    # dry run can return 0 where it used to return 3 for that dependent's own conflict handoff (measured, R1-F2).
    dry_unlanded: Dict[int, str] = {}
    receipts: Dict[int, str] = getattr(args, "_slow_path", None) or {}  # GH-1903: PR -> receipt head

    def slow_path_gate(num: int, snap: Dict[str, Any], where: str) -> str:
        """GH-1903, applied to every fresh snapshot the loop acts on. "stop": refused and recorded (the
        caller continues); "waive": a flagged PR whose sole Slow Path hold and receipt hold on this
        snapshot; "": not flagged, the ordinary hold veto decides."""
        if changes_requested(snap):
            log_err(f"PR #{num}: review decision is CHANGES_REQUESTED{where} — not merged; "
                    "resolve it with the reviewer who requested the changes")
            failed[num] = "changes requested"
            return "stop"
        if num not in receipts:
            return ""
        why = slow_path_landing_problem(snap, receipts[num], primary_repo)
        if why:
            log_err(f"PR #{num}: slow-path receipt refused{where} — {why}; not merged, the hold is untouched")
            failed[num] = f"slow-path receipt: {why}"
            return "stop"
        return "waive"

    def hold_skip(num: int, label: str) -> None:
        log(f"PR #{num}: carries hold label '{label}' — skipped (#444)")
        if track is not None:
            track["skips"][num] = f"skipped: hold-label '{label}'"
        # GH-1140 fq2-r2: a held PR stays in the dependency map so its hard dependents
        # are blocked; the end-of-loop filter treats `hold:` entries as expected skips.
        failed[num] = f"hold: {label}"

    try:
        for pr in ordered_prs:
            if track is not None:  # GH-1064: a stop from here on is this PR's, with these errors
                track["current"], track["errs"] = pr["number"], []
            # A prior landing can update the tracked policy. Re-read before any repair/retarget.
            try:
                policy = resolve_merge_policy(primary_repo, args.strategy)
                check_merge_capability(primary_repo, policy)
            except ValueError as exc:
                log_err(str(exc))
                return 2
            strategy = policy["strategy"]
            log(f"Merge policy: preserve_commit_history={policy['preserve_commit_history']}; "
                f"strategy={strategy}; source={policy['source']}")
            p_num = pr["number"]
            own_repair: Optional[str] = None  # GH-1475 (P2.1): the head this run's B1 repair pushed
            had_required = False
            # C + GH-623: only HARD dependencies (explicit "depends on #N") block a PR on a
            # failed predecessor. Collision edges (`_soft_deps`) decide sequence only — a
            # dependent is attempted anyway and the landing simulation decides; a genuinely
            # conflicting successor hands off on its own merits instead of never being tried.
            blocked_by = [d for d in pr.get("_hard_deps", []) if d in failed or d in pending or d in closed_unmerged]
            pending.discard(p_num)
            soft_blocked_by = [d for d in pr.get("_soft_deps", []) if d in failed]
            if soft_blocked_by and not blocked_by:
                why_soft = ", ".join(f"#{d} ({failed[d]})" for d in soft_blocked_by)
                log_err(f"PR #{p_num}: soft predecessor(s) {why_soft} did not land — "
                        f"attempting anyway; the landing simulation decides")
            if blocked_by:
                why = ", ".join(f"#{d} ({failed.get(d) or closed_unmerged.get(d) or 'not yet processed'})" for d in blocked_by)
                log_err(f"PR #{p_num}: NOT attempted — depends on {why}")
                failed[p_num] = f"blocked by {', '.join('#%d' % d for d in blocked_by)}"
                continue
            dry_blocked = [d for d in pr.get("_hard_deps", []) if d in dry_unlanded] if dry_run else []
            if dry_blocked:
                log(f"[DRY RUN] PR #{p_num}: would NOT land in this run — depends on "
                    + ", ".join(f"#{d} ({dry_unlanded[d]})" for d in dry_blocked))
                dry_unlanded[p_num] = "blocked by " + ", ".join("#%d" % d for d in dry_blocked)
                continue
            # E + GH-623: live refresh, retried on transient failures. A TRANSIENT failure that
            # survives the retries defers this PR and the queue continues (the incident's S4:
            # one DNS failure aborted #604/#607/#614 which were never attempted). A failure we
            # cannot attribute to the network still stops the run: unknown state is never merged.
            info = refresh_pr_with_retry(p_num, primary_repo)
            if info.get("error"):
                if _transient(info["error"]):
                    log_err(f"PR #{p_num}: DEFERRED — network unavailable after {RETRY_ATTEMPTS} attempts: "
                            f"{info['error']}")
                    failed[p_num] = f"deferred: network ({info['error'][:120]})"
                    continue
                log_err(f"PR #{p_num}: {info['error']} — stopping; a PR whose state is unknown is never merged")
                return 2
            if info.get("isDraft"):
                log(f"PR #{p_num}: SKIPPED (draft)")
                failed[p_num] = "draft"
                continue
            gate = slow_path_gate(p_num, info, "") if info.get("state") == "OPEN" else ""
            if gate == "stop":
                continue
            label = None if gate == "waive" else hold_label(info)
            if label:
                hold_skip(p_num, label)
                continue
            if info.get("state") != "OPEN":
                _note_external_state(p_num, info, batch, track)
                _note_unmerged(p_num, info, closed_unmerged)
                continue
            if (info.get("baseRefName") or "") != branch:
                if dry_run and (info.get("baseRefName") or "") in landing_heads:
                    # GH-1662: a stacked child whose base PR is previewed above; execute retargets it
                    # (_protect_stacked_dependents) when that base lands, so the preview must not stop here.
                    log(f"[DRY RUN] PR #{p_num} targets '{info.get('baseRefName')}', the branch of a PR previewed "
                        f"above; it would be retargeted to '{branch}' once that PR lands")
                else:
                    log_err(f"PR #{p_num} targets '{info.get('baseRefName')}', not '{branch}' — stopping")
                    return 2
            info = _await_mergeable(p_num, info, primary_repo)
            if info.get("error"):  # a refresh inside the poll failed: same rules as the first read
                if _transient(info["error"]):
                    log_err(f"PR #{p_num}: DEFERRED — network unavailable after {RETRY_ATTEMPTS} attempts: "
                            f"{info['error']}")
                    failed[p_num] = f"deferred: network ({info['error'][:120]})"
                    continue
                log_err(f"PR #{p_num}: {info['error']} — stopping; a PR whose state is unknown is never merged")
                return 2
            if info.get("isDraft"):
                log(f"PR #{p_num}: SKIPPED (draft)")
                failed[p_num] = "draft"
                continue
            # GH-1903: the poll above can substitute a newer snapshot; it takes the same vetoes as the
            # first read before anything is prepared from it.
            if info.get("state") != "OPEN":
                # Any poll snapshot that is no longer OPEN takes the first read's external-state outcome
                # (GH-1905 final QA: this used to apply to Slow Path flagged PRs only, so an ordinary PR that
                # closed during the poll was prepared anyway).
                _note_external_state(p_num, info, batch, track)
                _note_unmerged(p_num, info, closed_unmerged)
                continue
            gate = (slow_path_gate(p_num, info, " after the mergeability poll")
                    if info.get("state") == "OPEN" else "")
            if gate == "stop":
                continue
            label = None if gate == "waive" else hold_label(info)
            if label:
                hold_skip(p_num, label)
                continue
            mergeable = info.get("mergeable")
            if mergeable not in ("MERGEABLE", "CONFLICTING"):
                log_err(f"PR #{p_num}: mergeable is {mergeable!r} — GitHub has not decided; stopping rather than guessing")
                return 2
            pinned = (getattr(args, "_pins", None) or {}).get(p_num)
            if pinned is not None and info.get("headRefOid") != pinned:
                # GH-1226: a head pushed after the startup verification is never repaired or merged.
                log_err(f"PR #{p_num}: DEFERRED — head {str(info.get('headRefOid'))[:10]} moved off the dry-run pin "
                        f"{pinned[:10]} during the run; re-run the dry run to re-pin")
                failed[p_num] = "deferred: head is not the dry-run pin"
                continue

            # Simulate this landing against the integration head fetched NOW.
            prep = prepare_landing_clone(info, primary_repo, branch, workdir, **sa)
            if prep["error"]:
                if _transient(prep["error"]):
                    log_err(f"PR #{p_num}: DEFERRED — network unavailable after {RETRY_ATTEMPTS} attempts: "
                            f"{prep['error']}")
                    failed[p_num] = f"deferred: network ({prep['error'][:120]})"
                    continue
                log_err(f"PR #{p_num}: {prep['error']} — stopping")
                keep_workdir = True
                return 2
            clone = prep["clone"]

            preview_parent = landing_heads.get(info.get("baseRefName") or "") if dry_run else None
            refusal = closing_keyword_refusal(clone, f"refs/remotes/origin/{branch}", info["headRefOid"], info,
                                              preview_parent, confirmed=getattr(args, "closes", None),
                                              members=[int(p["number"]) for p in ordered_prs],
                                              scan_commits=strategy == "merge")
            if refusal:
                if dry_run:
                    log(f"[DRY RUN] PR #{p_num}: --execute would refuse to land — {refusal}")
                    dry_unlanded[p_num] = refusal
                    continue
                log_err(f"PR #{p_num}: refusing to land — {refusal}")
                return 2

            if prep["merge_rc"] != 0 and (standalone or p_num in receipts):
                # GH-1662: B1 repairs the Forge ledger and changelog; a repository without them has no
                # repair, so the PR is handed off with its conflicting paths and the queue continues.
                # GH-1903: a Slow Path PR is never repaired either. A repair pushes a head the receipt
                # does not cover, so it is handed off before any repair slot is reserved.
                got, conflict_paths, why = ledger_merge.extract_conflict_set(clone)
                if p_num in receipts:
                    log_err(f"PR #{p_num}: HANDOFF — the landing merge conflicts (GitHub said {mergeable}) and a held "
                            "Slow Path PR is never repaired in place; resolve it on the PR branch, then it needs a "
                            "new review, a new receipt and a fresh pin")
                else:
                    log_err(f"PR #{p_num}: HANDOFF — the landing merge conflicts (GitHub said {mergeable}) and standalone "
                            "mode has no automatic repair; resolve it on the PR branch, then re-run the dry run to re-pin")
                log_err(f"  conflict set: {', '.join(sorted(conflict_paths)) if got else '(not extracted: ' + why + ')'}")
                failed[p_num] = "handoff"
                keep_workdir = True
                continue
            if prep["merge_rc"] != 0:
                log(f"PR #{p_num}: landing merge conflicts (GitHub said {mergeable}) — routing to B1")
                # GH-623 --resume: the LIVE state above is authoritative — a PR whose last repair
                # resolved and now merges cleanly never reaches this branch. Only when a repair
                # is actually NEEDED (the landing still conflicts) does the record decide: at the
                # ceiling, skip as previously parked instead of re-running the B1 machinery.
                # reserve() below remains the under-lock authority without --resume.
                if args.resume:
                    record_path = attempt_record.record_path(repair_history_root(primary_repo), origin, p_num)
                    rec = None
                    if record_path.exists():
                        try:
                            rec = attempt_record.load(record_path)
                        except attempt_record.RecordError as exc:
                            log_warn(f"PR #{p_num}: unreadable attempt record ({exc}) — proceeding; "
                                     f"reserve() still gates the ceiling")
                    if rec is not None and attempt_record.repair_count(rec) >= attempt_record.MAX_REPAIRS \
                            and not any(a.get("outcome") == "in_progress" for a in rec["attempts"]):
                        log_err(f"PR #{p_num}: PARKED (resume) — the landing still conflicts and the record "
                                f"already shows {attempt_record.MAX_REPAIRS} repairs")
                        log_err(f"  export {attempt_record.RECORD_ENV}={record_path}  # caller ladder: /unstuck")
                        failed[p_num] = "previously parked (resume)"
                        continue
                # GH-1606: a repair slot is bounded and durable, so do not spend one while the gate that
                # must accept the repaired head cannot run. Defer (exit 3, queue continues) like any other
                # fixable precondition; fix PATH and re-run. Execute only: a dry run reserves nothing.
                if not dry_run:
                    toolchain = gate_toolchain_fault_reason(clone)
                    if toolchain:
                        log_err(f"PR #{p_num}: DEFERRED — the pre-push gate cannot run here, so no repair slot "
                                f"was spent: {toolchain}")
                        failed[p_num] = f"deferred: gate toolchain ({toolchain[:500]})"
                        continue
                # C: one durable attempt record at the pinned coordinator (the --primary path),
                # shared with the caller's repair rungs. B1 is a repair: it needs a slot.
                record = attempt_record.record_path(repair_history_root(primary_repo), origin, p_num)
                fresh = attempt_record.new_record(p_num, origin, base_sha=info.get("headRefOid", ""))
                log(f"PR #{p_num}: attempt record {record}")
                try:
                    if dry_run:
                        idx, why = None, "dry run: no slot reserved"
                        if attempt_record.repair_count(attempt_record.load(record, fresh)) >= attempt_record.MAX_REPAIRS:
                            why = "budget exhausted (dry run would park)"
                    else:
                        idx, why = attempt_record.reserve(record, by="script", head_sha=info["headRefOid"], rung="B1",
                                                          clone_path=str(clone), create=fresh)
                except attempt_record.RecordError as exc:
                    log_err(f"PR #{p_num}: {exc} — stopping")
                    keep_workdir = True
                    return 2
                if idx is None and why.startswith("budget exhausted"):
                    log_err(f"PR #{p_num}: PARKED — {why}")
                    log_err(f"  export {attempt_record.RECORD_ENV}={record}  # then /unstuck; the record already shows {attempt_record.MAX_REPAIRS} repairs")
                    failed[p_num] = "parked: repair budget exhausted"
                    continue
                log(f"PR #{p_num}: {why}")
                b1 = resolve_ledger_conflict(clone, execute=not dry_run)
                for line in b1["log"]:
                    log(f"  B1: {line}")
                if not dry_run:
                    attempt_record.set_conflicts(record, b1.get("conflict_set", []))
                if b1["handoff"]:
                    if idx is not None:
                        attempt_record.finish(record, idx, "handoff", reason=b1["reason"])
                    log_err(f"PR #{p_num}: HANDOFF — {b1['reason']}")
                    log_err(f"  conflict set: {', '.join(b1['conflict_set']) or '(none extracted)'}")
                    outside = sorted(set(b1.get("conflict_set") or []) - ledger_merge.ledger_repair_paths(clone))
                    if outside:  # GH-1656: say plainly that this is not a ledger conflict, before any merge call
                        log_err(f"PR #{p_num}: non-ledger conflict; local merge dirty: {', '.join(outside)} "
                                f"(GitHub said {mergeable}) — not calling `gh pr merge`")
                    log_err(f"  export {attempt_record.RECORD_ENV}={record}  # caller ladder: /debug-mantra → /recon → /ponytail → /start-task → /unstuck")
                    failed[p_num] = "handoff"
                    keep_workdir = True
                    continue
                if dry_run and not b1["resolved"]:
                    # GH-1475 (P2.8): in a dry run every non-handoff result is B1's preview, not a
                    # stop; show it and keep previewing the rest of the batch.
                    log(f"[DRY RUN] PR #{p_num}: B1 would repair this ledger conflict "
                        f"({b1['reason'].removeprefix('[DRY RUN] ')}); "
                        "--execute repairs it, waits for the new head's checks and re-pins")
                    if pr.get("headRefName") and not pr.get("isCrossRepository"):
                        landing_heads[pr["headRefName"]] = info["headRefOid"]  # stacked child previews conditionally
                    continue
                if not b1["resolved"]:
                    if idx is not None:
                        attempt_record.finish(record, idx, "stopped", reason=b1["reason"])
                    log_err(f"PR #{p_num}: B1 stopped — {b1['reason']} (clone kept at {clone})")
                    keep_workdir = True
                    return 2
                if idx is not None:
                    attempt_record.finish(record, idx, "resolved", commit=b1["commit"])
                ok, why = validate_head_in_second_clone(primary_repo, clone, b1["commit"], workdir)
                if not ok:
                    log_err(f"PR #{p_num}: resolved head failed validation — {why}; NOT pushed")
                    keep_workdir = True
                    return 2
                # GH-1475 (P2.1): did the pre-repair head report required checks? If so, "none" on
                # the repaired head means they are not registered yet, never that none are required.
                had_required = required_checks_state(p_num, primary_repo)[1] != NO_REQUIRED
                ok, why = push_resolved_head(info, clone, b1["commit"], primary_repo)
                if not ok and why == DRAFT_REFUSAL:
                    log(f"PR #{p_num}: SKIPPED (draft before repaired-head push; B1 result kept at {clone})")
                    failed[p_num] = "draft"
                    keep_workdir = True
                    continue
                if not ok:
                    log_err(f"PR #{p_num}: {why}")
                    keep_workdir = True
                    return 2
                log(f"PR #{p_num}: {why}; re-fetching and re-gating the new head")
                # GH-851: straight after the push GitHub still reports the old head's CONFLICTING.
                # Wait (bounded, GH-736's budget) until it reports the pushed head, then re-gate.
                info = refresh_pr_with_retry(p_num, primary_repo)
                polls = 0
                while (not info.get("error") and info.get("headRefOid") != b1["commit"]
                       and polls < MERGEABLE_POLL_ATTEMPTS):
                    polls += 1
                    log(f"PR #{p_num}: GitHub still reports head {str(info.get('headRefOid'))[:10]} — waiting "
                        f"{MERGEABLE_POLL_S}s for {b1['commit'][:10]} ({polls}/{MERGEABLE_POLL_ATTEMPTS})")
                    _sleep(MERGEABLE_POLL_S)
                    info = refresh_pr_with_retry(p_num, primary_repo)
                if not info.get("error") and info.get("headRefOid") != b1["commit"]:
                    log_err(f"PR #{p_num}: GitHub still reports head {str(info.get('headRefOid'))[:10]}, "
                            f"not the pushed {b1['commit'][:10]} — stopping")
                    return 2
                info = _await_mergeable(p_num, info, primary_repo)
                if not info.get("error") and info.get("headRefOid") != b1["commit"]:
                    log_err(f"PR #{p_num}: head moved to {str(info.get('headRefOid'))[:10]} after the pushed "
                            f"{b1['commit'][:10]} — stopping")
                    return 2
                if batch is not None:
                    # GH-1140/#1073 (in-run shape): the repair changed this PR's file set — the
                    # captured row must reflect it before sweep inputs are computed.
                    batch_record.refresh_row(batch, p_num, _pr_files_live(p_num, primary_repo))
                if info.get("isDraft"):
                    log(f"PR #{p_num}: SKIPPED (draft after repair)")
                    failed[p_num] = "draft"
                    keep_workdir = True
                    continue
                if info.get("error") or info.get("mergeable") != "MERGEABLE":
                    log_err(f"PR #{p_num}: after resolution the PR reads {info.get('mergeable') or info.get('error')} — stopping")
                    return 2
                prep = prepare_landing_clone(info, primary_repo, branch, workdir, **sa)
                if prep["error"] or prep["merge_rc"] != 0:
                    log_err(f"PR #{p_num}: the resolved head still does not merge cleanly — stopping ({prep['error'] or 'merge rc ' + str(prep['merge_rc'])})")
                    keep_workdir = True
                    return 2
                clone = prep["clone"]
                own_repair = b1["commit"]

            # E.6: the ledger gate on the simulated landing.
            if standalone:
                # GH-1662 (review): the declaration was checked against the primary once, at startup. A queued PR
                # (or an earlier landing) can bring an overlay file into the landing tree itself, and a ledger
                # that exists there must never be skipped silently: refuse, naming the files.
                landed_overlay = standalone_overlay_found(clone)
                if landed_overlay:
                    log_err(f"PR #{p_num}: REFUSING under --standalone — the landing tree contains "
                            f"{', '.join(landed_overlay)}, so a ledger/overlay exists and the pre-merge ledger gate "
                            "cannot be skipped; run without --standalone (default mode) — not merged")
                    keep_workdir = True
                    return 2
                log(f"PR #{p_num}: standalone — pre-merge ledger gate skipped (no ledger in this repository)")
            else:
                gate = pre_merge_ledger_gate(clone, gh_bin=_gh_bin(), integration_branch=branch)
                for d in gate["diagnostics"]:
                    log(f"  gate: {d}")
                if not gate["green"]:
                    log_err(f"PR #{p_num}: pre-merge ledger gate RED — not merged:")
                    for f in gate["failures"]:
                        log_err(f"  - {f}")
                    keep_workdir = True
                    return 2
                log(f"PR #{p_num}: pre-merge ledger gate green on {info['headRefOid'][:10]} + origin/{branch}")

            pinned = (getattr(args, "_pins", None) or {}).get(p_num)
            repinning = (not dry_run and own_repair is not None and pinned is not None
                         and info.get("headRefOid") == own_repair)
            if not dry_run and info.get("headRefOid") != pinned and not repinning:
                # GH-1226: an off-pin head is never merged; GH-1475 (P2.1) only this run's own B1
                # repair may be re-pinned, once its checks pass on that exact commit.
                log_err(f"PR #{p_num}: DEFERRED — head {str(info.get('headRefOid'))[:10]} is not the dry-run pin "
                        f"{str(pinned)[:10]}; re-run the dry run to re-pin once its checks finish")
                failed[p_num] = "deferred: head is not the dry-run pin"
                continue
            # GH-1226: the merge waits for this head's required checks — bounded (from #1231), then
            # pending or unreadable defers (exit 3; re-run once CI settles), failing is not merged;
            # neither stops the queue.
            declared = (policy.get("qualification") or {}).get("wait_for_checks")
            checks, detail = checks_state(p_num, primary_repo, declared, had_required and repinning)
            if dry_run and detail == NO_REQUIRED and not declared and not no_checks_warned:
                no_checks_warned = True  # GH-1475 (F6): once per run
                log_warn("PRE-FLIGHT: no required status checks are reported for this repository's PRs; "
                         "the script will not wait for CI")
            if checks == "pending" and not dry_run:
                wait = _seconds_from_env(CHECKS_WAIT_ENV, 1800.0)
                poll = max(_seconds_from_env(CHECKS_POLL_ENV, 30.0), 1.0)
                waited = 0.0
                while checks == "pending" and waited < wait:
                    log(f"PR #{p_num}: waiting for required check(s) {detail} ({int(waited)}s of {int(wait)}s)")
                    _sleep(poll)
                    waited += poll
                    checks, detail = checks_state(p_num, primary_repo, declared, had_required and repinning)
            if checks != "ok" and dry_run:  # a preview reports it; only --execute defers
                log(f"[DRY RUN] PR #{p_num}: required checks {checks} ({detail}) — --execute would not merge it yet")
                if checks == "failing":  # pending is not final: --execute waits for it and may land the PR
                    dry_unlanded[p_num] = "required checks failing"
                    continue
            elif checks != "ok":
                if checks == "failing":
                    log_err(f"PR #{p_num}: required checks failing ({detail}) — not merged")
                    failed[p_num] = f"required checks failing: {detail}"
                else:
                    log_err(f"PR #{p_num}: DEFERRED — required checks {checks} ({detail})")
                    failed[p_num] = f"deferred: required checks {checks} ({detail[:120]})"
                continue
            else:
                log(f"PR #{p_num}: required checks: {detail}")
            if repinning:
                # GH-1475 (P2.1): checks passed on the repaired head; re-pin only if nothing else moved it.
                now = refresh_pr_with_retry(p_num, primary_repo)
                if now.get("error") or now.get("headRefOid") != own_repair:
                    log_err(f"PR #{p_num}: DEFERRED — head {str(now.get('headRefOid') or now.get('error'))[:10]} "
                            f"moved after this run's B1 repair {own_repair[:10]}; re-run the dry run to re-pin")
                    failed[p_num] = "deferred: head moved after this run's B1 repair"
                    continue
                # The ledger gate ran against the clone's origin/<branch>; a base that moved during
                # the wait was never gated, so that case goes back to a fresh dry run.
                gated = run_git(clone, ["rev-parse", f"origin/{branch}"]).stdout.strip()
                remote = _net_git(clone, ["ls-remote", "origin", f"refs/heads/{branch}"])
                live_base = remote.stdout.split()[0] if remote.returncode == 0 and remote.stdout.split() else ""
                if not gated or live_base != gated:
                    log_err(f"PR #{p_num}: DEFERRED — origin/{branch} moved during the check wait "
                            f"({gated[:10] or '?'} -> {live_base[:10] or 'unreadable'}); re-run the dry run to re-pin")
                    failed[p_num] = f"deferred: {branch} moved after this run's B1 repair"
                    continue
                staged = dict(args._pins)
                staged[p_num] = own_repair
                stored = (_read_selection(primary_repo, branch) or {}).get("forecast")
                if not pin_selection(primary_repo, branch, staged,
                                     [{"number": n, "headRefOid": sha} for n, sha in staged.items()],
                                     forecast=stored if isinstance(stored, dict) else None):
                    log_err(f"PR #{p_num}: DEFERRED — re-pin not published; re-run the dry run to re-pin")
                    failed[p_num] = "deferred: re-pin not published"
                    continue
                args._pins = staged
                if batch is not None:
                    batch_record.set_allowlist(batch, {p_num: own_repair})
                log(f"PR #{p_num}: re-pinned to {own_repair[:10]} after this run's B1 repair "
                    "(checks passed on that commit)")

            if dry_run:
                if p_num in receipts and info.get("mergeable") == "CONFLICTING":
                    # GH-1903: a flagged PR has one landing rung; --execute hands this off (no local rung).
                    log(f"[DRY RUN] PR #{p_num}: held Slow Path PR reads CONFLICTING — --execute would hand it off "
                        "(no repair and no local-merge rung for a receipt-bound head)")
                    dry_unlanded[p_num] = "handoff: Slow Path PR reads CONFLICTING"
                    continue
                elif p_num in receipts:
                    forecast = (f"--execute would land it under the receipt at {receipts[p_num][:10]} and remove "
                                f"'{SLOW_PATH_HOLD}' after the merge")
                    if checks == "ok":
                        log(f"[DRY RUN] PR #{p_num}: held Slow Path PR; {forecast}")
                    elif checks == "pending":
                        log(f"[DRY RUN] PR #{p_num}: held Slow Path PR; once its required checks pass, {forecast}")
                    else:
                        log(f"[DRY RUN] PR #{p_num}: held Slow Path PR; no landing forecast until its required "
                            f"checks are readable and green (now {checks})")
                elif info.get("mergeable") != "CONFLICTING":
                    log(f"[DRY RUN] Would merge PR #{p_num} via `gh pr merge {p_num} --{strategy}`")
                elif checks != "ok":
                    pass  # the checks preview above already said --execute would not merge it yet
                elif strategy == "merge":
                    # GH-1662: that rung pushes from the clone, so standalone without a proven gate hook is refused there
                    rung_gate = gate_unwired_reason(clone) if standalone else ""
                    if rung_gate:
                        log(f"[DRY RUN] PR #{p_num}: GitHub reports CONFLICTING but the local merge is clean — the "
                            f"{LOCAL_MERGE_RUNG} rung pushes from the clone and that push would be refused ({rung_gate}); "
                            "--execute would stop before landing it")
                        # a parent --execute stops on is not a predicted landing: its hard dependents inherit the refusal
                        dry_unlanded[p_num] = f"local-merge push would be refused ({rung_gate})"
                        continue
                    log(f"[DRY RUN] PR #{p_num}: GitHub reports CONFLICTING but the local merge is clean — "
                        f"--execute would land it through the {LOCAL_MERGE_RUNG} rung (GH-1656)")
                else:
                    log(f"[DRY RUN] PR #{p_num}: non-ledger conflict; local merge clean, but strategy {strategy} "
                        "cannot be landed locally — --execute would stop before `gh pr merge` (GH-1656)")
                    dry_unlanded[p_num] = f"strategy {strategy} cannot be landed locally"
                    continue
                if pr.get("headRefName") and not pr.get("isCrossRepository"):
                    landing_heads[pr["headRefName"]] = info["headRefOid"]
                continue
            live = refresh_pr_with_retry(p_num, primary_repo)
            if live.get("error"):
                log_err(f"PR #{p_num}: final eligibility refresh failed — {live['error']}")
                return 2
            veto = _final_eligibility_veto(live)
            if veto != "draft" and live.get("state") == "OPEN":
                gate = slow_path_gate(p_num, live, " at final eligibility")  # GH-1903
                if gate == "stop":
                    continue
                if gate == "waive":
                    veto = None
            if veto:
                # GH-1140/#444: the marker may have arrived after the first eligibility check —
                # the final gate re-checks draft, labels and title.
                log(f"PR #{p_num}: '{veto}' at final eligibility — skipped (#444)")
                # A draft keeps the canonical reason the loop's expected-skip filter (GH-789 F2)
                # recognizes; a label/title hold is an expected skip exactly like the initial
                # check's holds — recorded as a track skip, never a failed run.
                if veto == "draft":
                    failed[p_num] = "draft"
                else:
                    if track is not None:
                        track["skips"][p_num] = f"skipped: hold '{veto}' at final eligibility"
                    failed[p_num] = f"hold: {veto}"  # blocks hard dependents; expected at exit
                continue
            if live.get("headRefOid") != info.get("headRefOid"):
                log_err(f"PR #{p_num}: head changed after validation — not merging")
                return 2
            pinned = (getattr(args, "_pins", None) or {}).get(p_num)
            if pinned is None or live.get("headRefOid") != pinned:
                # GH-1226: only the head the dry run pinned (or this run's re-pinned B1 repair,
                # GH-1475 P2.1) may land; anything else defers to a fresh dry run.
                log_err(f"PR #{p_num}: DEFERRED — head {str(live.get('headRefOid'))[:10]} is not the dry-run pin "
                        f"{str(pinned)[:10]}; re-run the dry run to re-pin once its checks finish")
                failed[p_num] = "deferred: head is not the dry-run pin"
                continue
            if live.get("state") != "OPEN" or (live.get("baseRefName") or "") != branch:
                log_err(f"PR #{p_num}: at final eligibility the PR is {live.get('state')} targeting "
                        f"'{live.get('baseRefName')}', not an open PR into '{branch}' — not merged")
                return 2
            # GH-1656: GitHub refuses `gh pr merge` on a PR it reads CONFLICTING, even when the gated
            # local merge was clean. Never send it there: land it locally (merge strategy) or stop now.
            conflicting = live.get("mergeable") == "CONFLICTING"
            if conflicting and p_num in receipts:
                # GH-1903: under every strategy. The flagged path lands only through `gh pr merge` at the pin.
                log_err(f"PR #{p_num}: HANDOFF — a held Slow Path PR that GitHub reads CONFLICTING is not landed "
                        "through the local-merge rung; resolve it on the PR branch, then it needs a new review, a "
                        "new receipt and a fresh pin")
                failed[p_num] = "handoff"
                keep_workdir = True
                continue
            if conflicting and strategy != "merge":
                log_err(f"PR #{p_num}: non-ledger conflict; local merge clean: no conflicted files; strategy "
                        f"{strategy} cannot be landed locally — not calling `gh pr merge` (GH-1656); land it by "
                        "hand or under policy merge")
                return 2
            open_prs = getattr(args, "_open_prs_for_stacks", ordered_prs)
            refusal = closing_keyword_refusal(clone, f"refs/remotes/origin/{branch}", pinned, live,
                                              confirmed=getattr(args, "closes", None),
                                              members=[int(p["number"]) for p in ordered_prs],
                                              scan_commits=strategy == "merge")
            if refusal:
                log_err(f"PR #{p_num}: refusing to land — {refusal}")
                return 2
            _protect_stacked_dependents(info, open_prs, primary_repo, branch)
            rung = None
            if conflicting:
                outcome, cand, why = land_via_local_merge(live, clone, primary_repo, branch, pinned,
                                                          confirmed=getattr(args, "closes", None),
                                                          members=[int(p["number"]) for p in ordered_prs])
                if outcome != "merged":
                    if batch is not None and cand:
                        batch_record.set_outcome(batch, p_num, rung=LOCAL_MERGE_RUNG, rung_oid=cand)
                    if outcome == "dirty":
                        log_err(f"PR #{p_num}: non-ledger conflict; local merge dirty: {why} — nothing pushed")
                    elif outcome == "refused":
                        log_err(f"PR #{p_num}: {LOCAL_MERGE_RUNG} rung did not land — {why}")
                    elif outcome == "unknown":
                        log_err(f"PR #{p_num}: {LOCAL_MERGE_RUNG} rung publication unknown for {cand} on "
                                f"origin/{branch} (pin {pinned}): {why}; verify origin/{branch} before anything "
                                "else — do not re-land")
                    else:
                        nxt = ("investigate before reconciling" if outcome == "mismatch" else
                               f"once GitHub reads PR #{p_num} MERGED into {branch} at head {pinned[:10]} with merge "
                               f"commit {cand[:10]}, run `" + shlex.join([
                                   sys.executable, str(Path(__file__).resolve()), "--primary", str(primary_repo),
                                   "--integration-branch", branch, "--reconcile-pr", str(p_num), "--execute"]) + "`")
                        log_err(f"PR #{p_num}: {LOCAL_MERGE_RUNG} rung published {cand} to origin/{branch} "
                                f"(pin {pinned}); {why} — {nxt}; do not re-land")
                    keep_workdir = True
                    return 2
                merged_oid, rung = cand, LOCAL_MERGE_RUNG
                log(f"✅ PR #{p_num} is MERGED as {cand[:10]} through the {LOCAL_MERGE_RUNG} rung (GH-1656)")
            else:
                _MATCH_HEAD[p_num] = pinned
                merged_ok, merged_oid = execute_pr_merge(p_num, primary_repo, strategy=args.strategy, dry_run=False)
                _MATCH_HEAD.pop(p_num, None)
                if not merged_ok:
                    return 2
            _MERGED_THIS_RUN.add(p_num)
            _record_merge_outcome(batch, p_num, merged_oid, primary_repo, rung=rung)
            if p_num in receipts:  # GH-1903: only now, on a PR GitHub reads MERGED
                clear_slow_path_hold(p_num, live, primary_repo)
            landed_scratch += [(d, f"pr-{p_num}-") for d in sorted(workdir.glob(f"pr-{p_num}-*"))]
            if own_repair:
                landed_scratch.append((workdir / f"verify-{own_repair[:8]}", "verify-"))
            # Land it locally before anything writes into the primary. In particular, emitting
            # pr_merged before this fast-forward dirties releases.sql and can block the landing
            # (GH-624). GH-623: the fetch is bounded and retried on transient network failures.
            fetched = _retry_call(lambda: _net_git(primary_repo, ["fetch", "origin", branch]),
                                  f"post-merge fetch for PR #{p_num}")
            if fetched.returncode != 0:
                log_err(f"post-merge fetch failed: {fetched.stderr.strip()} — stopping")
                return 2
            ff = run_git(primary_repo, ["merge", "--ff-only", f"origin/{branch}"])
            if ff.returncode != 0:
                log_err(f"fast-forward to origin/{branch} FAILED: {ff.stderr.strip() or 'git refused'}")
                log_err("PR is merged remotely but the primary did not advance — reconcile by hand.")
                return 2
            is_intermediate = bool(pending)
            if standalone:
                log(f"PR #{p_num}: standalone — post-merge reconcile (wave_reconcile, releases check, pdda, Jog) skipped")
            elif not run_post_merge_reconcile(
                    p_num, primary_repo, integration_branch=branch, dry_run=False,
                    pr_head=info.get("headRefOid"), is_intermediate=is_intermediate,
                    merged_head=merged_oid if rung else None):  # GH-1656: the rung's exact landing
                log_err(f"PR #{p_num}: post-merge reconciliation FAILED — stopping before the next PR")
                return 2
            # GH-549/GH-624: report only after the merge, primary fast-forward, and reconcile
            # (including any fast-forward performed by reconciliation) all succeeded. `pr` rather
            # than `info` because the emitter reads the body for `Closes #N`.
            # GH-1785: the landing guard accepted the final eligibility snapshot (`live`), so the event reads
            # that title/body, not the discovery row, which may predate an edit made before landing.
            emit_pr_merged(primary_repo, dict(pr, title=live.get("title", pr.get("title")),
                                              body=live.get("body", pr.get("body"))), dry_run=False)
            if not commit_and_push_phase5_writes(p_num, primary_repo, branch, is_intermediate=is_intermediate):
                log_err(f"PR #{p_num}: post-merge writes were not made durable — stopping before the next PR")
                return 2
            if is_intermediate:
                deferred_sync_pending = True
                deferred_sync_prs.add(p_num)
            else:
                if track is not None:
                    track["reconciled"].update(deferred_sync_prs | {p_num})
                if not standalone:
                    reconciled_prs.update(deferred_sync_prs | {p_num})
                deferred_sync_pending = False
                deferred_sync_prs.clear()

            # GH-1383: If an intermediate canary command is configured and there are more PRs to land, run it!
            if is_intermediate and not dry_run:
                canary_cmd = (policy.get("qualification") or {}).get("canary_command")
                if canary_cmd:
                    log(f"Running intermediate canary for PR #{p_num}: {canary_cmd}")
                    try:
                        c_rc, c_out, c_err = run_isolated_check(
                            primary_repo, canary_cmd, DEFAULT_CANARY_TIMEOUT_S)
                        if c_rc != 0:
                            log_err(f"PR #{p_num}: intermediate canary FAILED (exit {c_rc}) — stopping before the next PR")
                            log_err(f"Canary output: {(c_err.strip() or c_out.strip())[-1000:]}")
                            return 2
                        log(f"✅ PR #{p_num}: intermediate canary passed")
                    except subprocess.TimeoutExpired as exc:
                        log_err(f"PR #{p_num}: intermediate canary TIMED OUT after {DEFAULT_CANARY_TIMEOUT_S}s")
                        output = exc.output or ""
                        error = exc.stderr or ""
                        if isinstance(output, bytes):
                            output = output.decode(errors="replace")
                        if isinstance(error, bytes):
                            error = error.decode(errors="replace")
                        log_err(f"Canary output: {(error.strip() or output.strip())[-1000:]}")
                        return 2
                    except OSError as exc:
                        log_err(f"PR #{p_num}: intermediate canary failed to launch ({exc})")
                        return 2
        # GH-1383: If intermediate landings deferred pdda issue-doc-sync, run one final pass for the batch
        if deferred_sync_pending and not dry_run:
            pdda_sh = primary_repo / "utils" / "pdda" / "pdda.sh"
            if pdda_sh.exists():
                log("Running batch finalization pdda issue-doc-sync...")
                p_res = subprocess.run(["bash", str(pdda_sh), "issue-doc-sync"], cwd=str(primary_repo), capture_output=True, text=True, check=False)
                if p_res.returncode != 0:
                    log_err(f"batch finalization pdda issue-doc-sync FAILED (exit {p_res.returncode}): {(p_res.stdout.strip() or p_res.stderr.strip())[-400:]}")
                    return 2
                log("✅ batch finalization pdda issue-doc-sync clean")
                if not commit_and_push_phase5_writes(
                        0, primary_repo, branch, is_intermediate=False,
                        commit_msg="chore: batch finalization issue-doc-sync"):
                    log_err("batch finalization writes were not made durable — stopping")
                    return 2
                if not standalone:
                    reconciled_prs.update(deferred_sync_prs)
            deferred_sync_pending = False
            if track is not None:
                track["reconciled"].update(deferred_sync_prs)
            deferred_sync_prs.clear()
        # GH-623: deferrals count as non-landed outcomes too — a deferred PR blocks only its
        # HARD dependents; soft dependents were attempted above. Exit 3 keeps the shape
        # "the queue completed but not everything landed"; 2 remains a hard stop.
        # Drafts are expected skips, not a failed run. Keep them in the dependency map
        # through the loop, then report only actual handoffs/deferred/blocked successors.
        drafts = [n for n, reason in failed.items() if reason == "draft"]
        if drafts:
            log("Skipped draft PR(s): " + ", ".join(f"#{n}" for n in drafts))
        held = [n for n, reason in failed.items() if reason.startswith("hold: ")]
        if held:
            log("Skipped held PR(s): " + ", ".join(f"#{n}" for n in held))
        failed = {n: reason for n, reason in failed.items()
                  if reason != "draft" and not reason.startswith("hold: ")}
        if failed:
            deferred = [n for n, w in failed.items() if w.startswith("deferred: network")]
            awaiting = [n for n, w in failed.items() if w.startswith("deferred:") and n not in deferred]
            resumed_parked = [n for n, w in failed.items() if w == "previously parked (resume)"]
            other = len(failed) - len(deferred) - len(awaiting) - len(resumed_parked)
            log_err(f"{len(failed)} PR(s) did not land "
                    f"({len(deferred)} deferred by network, {len(awaiting)} awaiting checks or a re-pin, "
                    f"{len(resumed_parked)} parked on resume, "
                    f"{other} handed off or parked): "
                    + ", ".join(f"#{n} ({w})" for n, w in failed.items()))
            deferred_only = not keep_workdir  # GH-1475 (P2.3): nothing kept a clone on purpose
            return 3
        clean = True
        return 0
    finally:
        if deferred_sync_pending:
            log_err("Deferred issue/doc sync remains unfinished; affected landings are not reconciled. "
                    "Recover with the existing --reconcile-pr path before continuing.")
        if clean and not keep_workdir and not deferred_sync_pending and _remove_own_scratch(workdir, "merge-cleanup-"):
            log(f"Landing clones removed after a clean run ({workdir})")
        else:
            if deferred_only and not keep_workdir and not deferred_sync_pending and landed_scratch:
                # GH-1475 (P2.3): kept only because a later PR deferred; landed PRs' clones are done.
                gone = _release_landed_scratch(landed_scratch, workdir)
                if gone:
                    log(f"Released landed PRs' clones: {', '.join(gone)}")
            log(f"Landing clones retained for inspection under {workdir}")
        if not dry_run:
            prune_retained_scratch(workdir, primary_repo=primary_repo, integration_branch=branch,
                                   reconciled=reconciled_prs)


def prepare_primary_landing(primary_repo: Path, args) -> Dict[str, Any]:
    info = inspect_primary_landing(primary_repo, integration_branch=args.integration_branch)
    can_prune = (args.execute and not (args.scan_only or args.prs_only or args.teardown_only)
                 and info.get("ready_except_stale_rebase") and info.get("stale_rebase_head"))
    if can_prune:
        oid = info["stale_rebase_head"]
        result = run_git(primary_repo, ["update-ref", "-d", "REBASE_HEAD", oid])
        if result.returncode != 0:
            log_err(f"could not prune orphaned REBASE_HEAD {oid}: {result.stderr.strip()}")
            return info
        log_warn(f"pruned orphaned REBASE_HEAD {oid}; rechecking primary readiness")
        return inspect_primary_landing(primary_repo, integration_branch=args.integration_branch)
    return info


def retire_published_checkouts(primary: Path, paths: List[str], number: int,
                              integration_branch: str, execute: bool) -> int:
    """Targeted PR-ready closeout; no scan, landing, primary tree write or reconciliation."""
    primary_origin = run_git(primary, ["remote", "get-url", "origin"])
    if primary_origin.returncode or not primary_origin.stdout.strip():
        log_err("Cannot verify the protected primary's origin; preserving all checkouts")
        return 2
    safe_roots = primary_safe_roots(primary)
    canonical = primary_origin.stdout.strip()
    candidates = []
    refused: List[Path] = []
    # GH-1493: each path is admitted or preserved on its own; one ineligible path no longer
    # stops the others from being inspected and retired.
    preserved = False
    for raw in paths:
        try:
            supplied = Path(raw).expanduser()
            if not supplied.is_absolute() or supplied.is_symlink():
                raise ValueError("checkout must be an absolute, non-symlink path")
            path = supplied.resolve(strict=True)
            if (path == primary or path in primary.parents or primary in path.parents
                    or path == Path.cwd().resolve() or path in Path.cwd().resolve().parents):
                raise ValueError("protected primary/ancestor or executing directory")
            if not (path / ".git").exists():
                raise ValueError("not a Git checkout")
            safe, why = is_safe_deletable_path(path, safe_roots=safe_roots)
            if not safe:
                raise ValueError(why)
            if any(path == other or path in other.parents or other in path.parents for other in candidates):
                raise ValueError("checkout paths must be distinct and non-overlapping")
            origin = run_git(path, ["remote", "get-url", "origin"])
            if origin.returncode or _normalize_remote(origin.stdout) != _normalize_remote(canonical):
                found = origin.stdout.strip() if not origin.returncode else "none"
                raise ValueError(
                    f"checkout origin ({found}) differs from the protected primary ({canonical}); "
                    "a -gate/-verify helper must keep the canonical origin — clone the task clone, "
                    f"then: git -C <helper> remote set-url origin {canonical}")
        except (OSError, RuntimeError, ValueError) as exc:
            print(f"PRESERVED {raw}: {exc}")
            preserved = True
            try:
                refused.append(Path(raw).expanduser().resolve())
            except (OSError, RuntimeError):
                pass
            continue
        candidates.append(path)
    failed = preserved
    for path in candidates:
        # A refused checkout equal to or nested inside an admitted one would be moved with it; keep both.
        inner = next((r for r in refused if r == path or path in r.parents), None)
        if inner is not None:
            print(f"PRESERVED {path}: contains refused checkout {inner}")
            failed = True
            continue
        scanned = inspect_checkout(path, primary_repo_path=primary,
                                   integration_branch=integration_branch, published_pr=number)
        fresh = refresh_for_teardown([scanned], primary, integration_branch=integration_branch,
                                     published_pr=number)
        info = fresh[0] if fresh else scanned
        print(format_scan_table([info]))
        if not fresh or not teardown_checkout(info, dry_run=not execute, safe_roots=safe_roots, primary=primary):
            failed = True
    return 1 if failed else 0


# --- GH-1894: group proposals (read-only) and the opt-in group build --------------------------------------
GROUP_SLUG_RE = re.compile(r"[a-z0-9][a-z0-9._-]{0,60}")
GROUP_IDENTITY = ("merge-cleanup", "merge-cleanup@local")


def group_eligibility_problem(p: Dict[str, Any], integration: str) -> str:
    """'' when an open PR may join a group; else why not. The same rule for proposals and the build."""
    if p.get("isDraft"):
        return "is a draft"
    if p.get("isCrossRepository"):
        return "is from another repository"
    if (p.get("baseRefName") or "") != integration:
        return f"is based on {p.get('baseRefName')!r}, not {integration!r}"
    held = hold_label(p)
    if held:
        return f"carries a hold ({held})"
    if not p.get("headRefOid"):
        return "has no head SHA in discovery"
    return ""


DISCOVERY_LIMIT = 1000  # toposort_prs.fetch_open_prs asks for at most this many open PRs


def _hard_cycle_members(prs: List[Dict[str, Any]]) -> Set[int]:
    """Open PRs that sit on a cycle of hard dependencies (body annotations or stacked bases) alone. Soft file
    edges never make a cycle, so toposort's fallback order is not used as evidence."""
    nums = {int(p["number"]) for p in prs}
    deps = {int(p["number"]): {int(d) for d in p.get("_hard_deps") or []} & nums for p in prs}
    cyc: Set[int] = set()
    for start in nums:
        seen, stack = set(), list(deps[start])
        while stack:
            n = stack.pop()
            if n == start:
                cyc.add(start)
                break
            if n not in seen:
                seen.add(n)
                stack += deps.get(n, ())
    return cyc


def _hard_order(nums: List[int], hard: Dict[int, Set[int]]) -> List[int]:
    """`nums` reordered so every hard dependency inside the set precedes its dependent; otherwise the given
    order is kept (stable). The caller has already removed cycle members."""
    left, out = list(nums), []
    while left:
        n = next((m for m in left if not (hard.get(m, set()) & set(left))), left[0])
        out.append(n)
        left.remove(n)
    return out


def format_group_proposals(prop: Dict[str, Any], integration: str, primary: Path,
                           not_eligible: Dict[int, str]) -> str:
    base = prop.get("base_sha") or ""
    out = [f"Group proposals (GH-1894, advisory; origin/{integration} @ {base[:10] or 'unknown'}). "
           "A proposal grants no authority; nothing was written."]
    q = shlex.quote(str(primary))
    if integration != "development":
        q += f" --integration-branch {shlex.quote(integration)}"
    for i, g in enumerate(prop.get("groups") or [], 1):
        members = g["members"]
        out.append(f"Group {i}: " + ", ".join(f"#{n} @ {g['heads'][n][:10]}" for n in members)
                   + f" — folds clean in this order on {base[:10]}")
        for why in g.get("coupling") or []:
            out.append(f"  coupled: {why}")
        out.append(f"  dry run: merge_cleanup.py --primary {q} --prs {','.join(str(n) for n in members)}")
        out.append(f"  build:   merge_cleanup.py --primary {q} --prs "
                   + ",".join(f"{n}@{g['heads'][n]}" for n in members)
                   + ' --landing-plan group --landing-reason "<why these land together>" --build'
                   + " --closes <every member's closing links, or none> --execute")
        out.append('           (--build needs "group_build": true in .merge-cleanup.json; it re-verifies everything live)')
    if not prop.get("groups"):
        out.append("Groups: none")
    out.append("Direct (no coupling, land on their own): "
               + (", ".join(f"#{n}" for n in prop.get("direct") or []) or "none"))
    for h in prop.get("held") or []:
        out.append(f"Held: #{h['pr']} — {h['reason']}")
    for w in prop.get("waiting") or []:
        out.append(f"Waiting: #{w['pr']} — {w['reason']}")
    for part in prop.get("incomplete_parts") or []:
        out.append("Incomplete: " + ", ".join(f"#{n}" for n in part["members"]) + f" — {part['reason']}")
    if prop.get("incomplete"):
        out.append(f"Incomplete, no groups proposed: {prop['incomplete']}")
    if not_eligible:
        out.append(f"Not eligible ({len(not_eligible)}): "
                   + "; ".join(f"#{n} {why}" for n, why in sorted(not_eligible.items())))
    return "\n".join(out)


def group_proposal(primary_repo: Path, integration: str, all_ordered: List[Dict[str, Any]],
                   standalone: bool = False) -> Tuple[Dict[str, Any], Dict[int, str]]:
    """The group proposal for an ordered full queue: (proposal, why each open PR is not eligible). Shared by
    `--propose-groups` and `--plan` (GH-1904), which each do their own fetch, printing and exit code."""
    by_num = {int(p["number"]): p for p in all_ordered}
    not_eligible = {n: why for n, p in by_num.items() if (why := group_eligibility_problem(p, integration))}
    for n in sorted(_hard_cycle_members(all_ordered)):
        not_eligible.setdefault(n, "is in a hard-dependency cycle")
    eligible = set(by_num) - set(not_eligible)
    deferred = deferred_closure(all_ordered, eligible)
    queue = [p for p in all_ordered if int(p["number"]) not in deferred]
    qnums = [int(p["number"]) for p in queue]
    qhard = {int(p["number"]): {int(d) for d in p.get("_hard_deps") or []} & set(qnums) for p in queue}
    queue = [by_num[n] for n in _hard_order(qnums, qhard)]
    waiting = []
    for p in all_ordered:
        n = int(p["number"])
        if n in eligible and n in deferred:
            pre = sorted(int(d) for d in p.get("_hard_deps") or [] if int(d) in deferred)
            waiting.append({"pr": n, "reason": "hard-depends on " + ", ".join(
                f"#{d} ({'not eligible: ' + not_eligible[d] if d in not_eligible else 'waiting'})" for d in pre)})
    if queue:
        fc = build_landing_forecast(primary_repo, integration, queue, standalone=standalone,
                                    propose_files={int(p["number"]): extract_touched_files(p) for p in queue})
        prop = fc["proposal"]
    else:
        prop = {"base_sha": "", "groups": [], "direct": [], "held": [], "waiting": [], "incomplete": None,
                "incomplete_parts": []}
    prop["waiting"] = waiting + list(prop.get("waiting") or [])
    return prop, not_eligible


def run_propose_groups(primary_repo: Path, integration: str) -> int:
    """`--propose-groups`: read-only. Lists open PRs, keeps dependencies on every open PR visible, then proposes
    groups from the landing forecast's own clone and frozen base. Writes no selection, batch, issue, comment,
    branch or ledger row."""
    try:
        open_prs = fetch_open_prs_with_retry(str(primary_repo))
    except FetchError as exc:
        log_err(f"PR discovery failed after {RETRY_ATTEMPTS} attempts: {exc}")
        return 2
    if len(open_prs) >= DISCOVERY_LIMIT:  # a truncated list could hide a prerequisite
        log_err(f"Incomplete, no groups proposed: discovery returned {len(open_prs)} open PRs (the {DISCOVERY_LIMIT}-PR cap), "
                "so a dependency on an unlisted PR cannot be ruled out")
        return 2
    all_ordered, _, _ = toposort_prs(open_prs, integration)
    prop, not_eligible = group_proposal(primary_repo, integration, all_ordered)
    print(format_group_proposals(prop, integration, primary_repo, not_eligible))
    return 0


PLAN_DETAIL_FIELDS = "headRefOid,author,reviewDecision,reviews,comments,commits"
PLAN_NO_COORDINATOR = ("coordinator repair history unavailable (the pinned primary cannot be resolved): the forecast "
                       "and groups read this checkout's own repair records, if it has any")


def _plan_detail(primary_repo: Path, number: int, head: str) -> Tuple[Optional[Dict[str, Any]], str]:
    """GH-1904: one PR's review data for `--plan`: (detail, '') when the read succeeded AND it describes the
    head the list call reported; else (None, why). An unusable read is never taken as "no review"."""
    res = _retry_call(lambda: _gh(["pr", "view", str(number), "--json", PLAN_DETAIL_FIELDS], primary_repo),
                      f"PR #{number} review data")
    if res.returncode != 0:
        return None, "review data unreadable"
    try:
        detail = json.loads(res.stdout)
    except json.JSONDecodeError:
        return None, "review data unreadable"
    if not isinstance(detail, dict) or not head or detail.get("headRefOid") != head:
        return None, "head moved during the read"
    return detail, ""


def _plan_repair_history(primary_repo: Path) -> str:
    """GH-1904: point the forecast's repair-history reads at the pinned Jog coordinator, best-effort. Returns a
    note when the binding cannot be resolved. Never refuses: the pin guards writes, and a plan writes nothing."""
    global _REPAIR_HISTORY_ROOT
    _REPAIR_HISTORY_ROOT = None
    try:
        policy_paths = ledger_merge.harness_paths_module(primary_repo)
        if not (policy_paths and hasattr(policy_paths, "primary_root")):
            return ""
        pinned = policy_paths.primary_root(str(primary_repo))
    except ValueError as exc:
        if "primary is not pinned" in str(exc):
            return ""
        return PLAN_NO_COORDINATOR
    except (OSError, RuntimeError, subprocess.CalledProcessError):
        return PLAN_NO_COORDINATOR
    if str(primary_repo) != pinned:
        _REPAIR_HISTORY_ROOT = Path(pinned)
    return ""


def build_plan(primary_repo: Path, integration: str, standalone: bool = False) -> Tuple[int, Optional[Dict[str, Any]]]:
    """GH-1904: (exit code, plan). Reads only; every diagnostic it triggers goes through log()/log_err()."""
    notes = [n for n in [_plan_repair_history(primary_repo)] if n]
    try:
        open_prs = fetch_open_prs_with_retry(str(primary_repo))
    except FetchError as exc:
        log_err(f"PR discovery failed after {RETRY_ATTEMPTS} attempts: {exc}")
        return 2, None
    if len(open_prs) >= DISCOVERY_LIMIT:
        log_err(f"Incomplete, no plan and no pins: discovery returned {len(open_prs)} open PRs (the {DISCOVERY_LIMIT}-PR "
                "cap), so the queue may be truncated")
        return 2, None
    all_ordered, _, sort_warnings = toposort_prs(open_prs, integration)
    url = origin_url(primary_repo) or ""
    tip = run_git(primary_repo, ["ls-remote", url, f"refs/heads/{integration}"]) if url else None
    integration_sha = tip.stdout.split()[0] if tip is not None and tip.returncode == 0 and tip.stdout.split() else ""
    notes += [f"sorter: {w}" for w in sort_warnings if "Cycle or unresolved" in w]  # collisions are soft edges, not news
    rows: List[Dict[str, Any]] = []
    for p in all_ordered:
        n, head = int(p["number"]), str(p.get("headRefOid") or "")
        detail, unusable = _plan_detail(primary_repo, n, head)
        rows.append({"pr": n, "title": str(p.get("title") or ""), "url": str(p.get("url") or ""), "head": head,
                     "base": str(p.get("baseRefName") or ""), "draft": bool(p.get("isDraft")),
                     "hard_deps": sorted(int(d) for d in p.get("_hard_deps") or []),
                     "ci": merge_plan.ci_bucket(p.get("statusCheckRollup")),
                     "hold": group_eligibility_problem(p, integration),
                     "facts": merge_plan.review_facts(head, detail, unusable)})
    contained = merge_plan.contained_in(rows, integration)
    for r in rows:
        r["verdict"], r["reasons"] = merge_plan.verdict(r["ci"], r["facts"], r["hold"], contained.get(r["pr"]))
    ready = {r["pr"] for r in rows if r["verdict"] == merge_plan.READY}
    hard = {r["pr"]: set(r["hard_deps"]) for r in rows}
    order, why = merge_plan.choose_pins(
        ready, _hard_cycle_members(all_ordered), hard,
        lambda pins: [int(p["number"]) for p in effective_sequence(open_prs, pins, integration)])
    by_row = {r["pr"]: r for r in rows}
    for r in rows:
        r["pinned"], r["waiting"] = r["pr"] in order, why.get(r["pr"], "")
    if any("XYZ-forge#1905" in w for w in why.values()):
        notes.append("the sorter fell back to numeric order (a hard-dependency cycle is in the queue); a READY PR it "
                     "would run before its own prerequisite is withheld from the pins")
    plan: Dict[str, Any] = {"integration": integration, "integration_sha": integration_sha, "primary": str(primary_repo),
                            "rows": rows, "notes": notes,
                            "sequence": [r["pr"] for r in rows],
                            "pins": [{"pr": n, "sha": by_row[n]["head"]} for n in order],
                            "forecast": None, "proposal": None, "proposal_text": ""}
    by_num = {int(p["number"]): p for p in all_ordered}
    if len(order) >= 3:
        try:
            fc = build_landing_forecast(primary_repo, integration, [by_num[n] for n in order], standalone=standalone)
            plan["forecast"] = format_landing_forecast(fc, integration, inline_pins=True)
        except Exception as exc:  # advisory: a forecast fault never costs the plan
            plan["forecast"] = f"Landing forecast: incomplete ({exc})"
    try:
        prop, not_eligible = group_proposal(primary_repo, integration, all_ordered, standalone=standalone)
        for g in prop.get("groups") or []:
            g["key"] = merge_plan.group_key(g["members"])
        plan["proposal"] = dict(prop, not_eligible=not_eligible)
        plan["proposal_text"] = merge_plan.keyed_proposal_text(
            format_group_proposals(prop, integration, primary_repo, not_eligible), prop)
    except Exception as exc:  # advisory, as above
        plan["proposal_text"] = f"Group proposals: incomplete ({exc})"
    return 0, plan


class PublishError(Exception):
    pass


def _plan_read(args: List[str], primary_repo: Path, what: str) -> Any:
    """A GitHub read for --publish: retried on transient failures; any other failure stops publication."""
    res = _retry_call(lambda: _gh(args, primary_repo), what)
    if res.returncode != 0:
        raise PublishError(f"{what} failed: {(res.stderr or res.stdout or '').strip()[:200]}")
    try:
        return json.loads(res.stdout or "null")
    except json.JSONDecodeError as exc:
        raise PublishError(f"{what} returned unusable output: {exc}")


def _plan_write(args: List[str], primary_repo: Path, what: str, body: Optional[str] = None, hint: str = "") -> str:
    """One GitHub write for --publish. Never retried: a retried create could open a second issue."""
    path = None
    if body is not None:
        fd, path = tempfile.mkstemp(prefix="merge-plan-", suffix=".md")
        with os.fdopen(fd, "w") as fh:
            fh.write(body)
        args = args + ["--body-file", path]
    try:
        res = _gh(args, primary_repo)
    finally:
        if path:
            os.unlink(path)
    if res.returncode != 0:
        raise PublishError(f"{what} failed: {(res.stderr or res.stdout or '').strip()[:200]}" + (f"\n{hint}" if hint else ""))
    return (res.stdout or "").strip()


PLAN_ISSUE_FIELDS = "number,title,body,labels,updatedAt"
PLAN_ISSUE_LIMIT = 1000


def publish_plan(primary_repo: Path, plan: Dict[str, Any], choice: Optional[int]) -> int:
    """GH-1904 Delivery 2: keep one open merge-plan issue current. 0 published or unchanged, 2 refused or a
    failed read/write, 6 more than one candidate and no --plan-issue (the caller asks the operator)."""
    try:
        found: Dict[int, Dict[str, Any]] = {}
        for extra in (["--label", merge_plan.PUB_LABEL], ["--search", '"merge plan" in:title'],
                      ["--search", '"merge sequence" in:title']):
            got = _plan_read(["issue", "list", "--state", "open", "--limit", str(PLAN_ISSUE_LIMIT),
                              "--json", PLAN_ISSUE_FIELDS] + extra, primary_repo, "merge plan issue lookup")
            if not isinstance(got, list) or len(got) >= PLAN_ISSUE_LIMIT:
                raise PublishError(f"merge plan issue lookup returned {len(got) if isinstance(got, list) else 'no list'} "
                                   f"results (the {PLAN_ISSUE_LIMIT} cap): the list may be truncated, nothing written")
            for issue in got:
                if merge_plan.is_candidate(issue):
                    found[int(issue["number"])] = issue
        cands = [found[n] for n in sorted(found)]
        if choice is not None and choice not in found:
            raise PublishError(f"--plan-issue {choice} is not an open merge plan issue (candidates: "
                               + (", ".join(f"#{n}" for n in sorted(found)) or "none") + ")")
        if len(cands) > 1 and choice is None:
            print("merge-plan: decision needed — more than one open merge plan issue; nothing written:", file=sys.stderr)
            for c in cands:
                print(f"  #{c['number']}  {c['title']}  (updated {str(c.get('updatedAt') or '')[:10]})", file=sys.stderr)
            print("merge-plan: re-run with --plan-issue N naming the active one; the others are closed as superseded.",
                  file=sys.stderr)
            return 6
        target = found[choice] if choice is not None else (cands[0] if cands else None)
        others = [c for c in cands if target is not None and c["number"] != target["number"]]
        url = origin_url(primary_repo) or ""
        repo = url.rstrip("/").removesuffix(".git").replace(":", "/").rsplit("/", 1)[-1] or "repo"
        today = time.strftime("%Y-%m-%d")
        title = f"Merge plan {today} - {repo}"
        cur = merge_plan.snapshot(plan)
        open_now = {int(r["pr"]) for r in plan["rows"]}

        def gone_states(nums):
            out = {}
            for n in sorted(nums - open_now):
                try:
                    out[n] = str((_plan_read(["pr", "view", str(n), "--json", "state"], primary_repo,
                                             f"PR #{n} state") or {}).get("state") or "unknown")
                except PublishError:
                    out[n] = "unknown"
            return out

        if target is None:
            block = merge_plan.plan_block(plan, today, "First published plan", [])
            _plan_write(["label", "create", merge_plan.PUB_LABEL, "--force", "--description",
                         "standing merge plan (merge_cleanup.py --plan --publish)"], primary_repo, "label create")
            made = _plan_write(["issue", "create", "--title", title, "--label", merge_plan.PUB_LABEL], primary_repo,
                               "issue create", body=block + merge_plan.CALLER_SECTIONS,
                               hint="Check the repository's open issues before re-running: the issue may exist.")
            print(f"merge-plan: created {made.splitlines()[-1] if made else 'an issue'}", file=sys.stderr)
            return 0
        n = int(target["number"])
        body = str(target.get("body") or "")
        layout = merge_plan.marker_layout(body)
        if layout == "bad":
            raise PublishError(f"issue #{n} has a damaged merge-plan block (one marker, end before start, or two "
                               "pairs); fix or remove the markers by hand. Nothing written")
        if layout == "ok":
            old = merge_plan.block_of(body)
            prev = merge_plan.parse_snapshot(old)
            lines = (merge_plan.delta(prev, None, cur, gone_states({int(k) for k in prev["rows"]})) if prev
                     else ["snapshot missing or malformed: rebuilt"])
            new = merge_plan.plan_block(plan, today, f"Changes since {merge_plan.updated_date(old)}", lines)
            changed = prev is None or not cur["integration_sha"] or merge_plan.comparable(old) != merge_plan.comparable(new)
            if not changed:
                print(f"merge-plan: issue #{n} unchanged since {merge_plan.updated_date(old)}, not edited", file=sys.stderr)
            else:
                if not lines:
                    lines = ["plan facts changed (pins, reasons or the checklist was edited by hand)"]
                    new = merge_plan.plan_block(plan, today, f"Changes since {merge_plan.updated_date(old)}", lines)
                _plan_write(["issue", "edit", str(n), "--title", title], primary_repo, f"issue #{n} edit",
                            body=merge_plan.splice(body, new))
                text = f"Merge plan updated {today}:\n\n" + "\n".join(f"- {x}" for x in lines)
                _plan_write(["issue", "comment", str(n)], primary_repo, f"issue #{n} comment", body=text,
                            hint="The body was updated but this comment was not posted. Check the issue's comments; "
                                 "post this text only if it is missing:\n" + text)
                print(f"merge-plan: updated issue #{n}", file=sys.stderr)
        else:
            hand = merge_plan.checklist(body)
            lines = merge_plan.delta(None, hand, cur, gone_states(set(hand)))
            new = merge_plan.plan_block(plan, today, "First published plan", lines)
            _plan_write(["label", "create", merge_plan.PUB_LABEL, "--force", "--description",
                         "standing merge plan (merge_cleanup.py --plan --publish)"], primary_repo, "label create")
            _plan_write(["issue", "comment", str(n)], primary_repo, f"issue #{n} archive comment",
                        body="Previous plan body, replaced by `merge_cleanup.py --plan --publish` (GH-1904):\n\n" + body)
            _plan_write(["issue", "edit", str(n), "--title", title, "--add-label", merge_plan.PUB_LABEL], primary_repo,
                        f"issue #{n} edit", body=new + merge_plan.CALLER_SECTIONS,
                        hint="The old body was posted as a comment but the body was not replaced.")
            text = (f"Adopted as the standing merge plan {today}:\n\n" + "\n".join(f"- {x}" for x in lines)
                    if lines else f"Adopted as the standing merge plan {today}; the hand-written checklist matched the open queue.")
            _plan_write(["issue", "comment", str(n)], primary_repo, f"issue #{n} comment", body=text,
                        hint="Check the issue's comments; post this text only if it is missing:\n" + text)
            print(f"merge-plan: adopted issue #{n}", file=sys.stderr)
        for o in others:
            _plan_write(["issue", "close", str(o["number"]), "--comment",
                         f"Superseded by #{n} (one open merge plan per repository)."], primary_repo,
                        f"issue #{o['number']} close")
            print(f"merge-plan: closed #{o['number']} as superseded by #{n}", file=sys.stderr)
        return 0
    except PublishError as exc:
        log_err(f"merge-plan: {exc}")
        return 2


def run_plan(primary_repo: Path, integration: str, fmt: str, standalone: bool = False, publish: bool = False,
             choice: Optional[int] = None) -> int:
    """`--plan` (GH-1904): prints one Markdown document or one JSON value on stdout; every diagnostic goes to
    stderr. Without --publish it writes nothing; with it, it keeps one open merge-plan issue current."""
    out = sys.stdout
    sys.stdout = sys.stderr  # log() prints to stdout; keep stdout to the one document
    try:
        code, plan = build_plan(primary_repo, integration, standalone)
    finally:
        sys.stdout = out
    if plan is None:
        return code
    out.write(merge_plan.render_json(plan) if fmt == "json" else merge_plan.render_markdown(plan))
    out.flush()
    if not publish:
        return code
    sys.stdout = sys.stderr
    try:
        return publish_plan(primary_repo, plan, choice)
    finally:
        sys.stdout = out


def _group_members_problems(open_prs: List[Dict[str, Any]], pins: Dict[int, str], integration: str
                            ) -> Tuple[List[int], Dict[int, Set[int]], List[str]]:
    """The build's dependency closure on the exact selection: (sequence, hard deps among members, problems)."""
    by_num = {int(p.get("number", 0)): p for p in open_prs}
    problems = []
    for n, sha in sorted(pins.items()):
        p = by_num.get(n)
        if p is None:
            problems.append(f"#{n} is not an open PR")
            continue
        why = group_eligibility_problem(p, integration)
        if why:
            problems.append(f"#{n} {why}")
        elif p["headRefOid"].lower() != sha.lower():
            problems.append(f"#{n} head moved {sha[:10]} -> {p['headRefOid'][:10]}")
    if len(open_prs) >= DISCOVERY_LIMIT:
        problems.append(f"discovery returned {len(open_prs)} open PRs (the {DISCOVERY_LIMIT}-PR cap), so a prerequisite "
                        "outside the list cannot be ruled out")
    all_ordered, _, _ = toposort_prs(open_prs, integration)
    cycles = _hard_cycle_members(all_ordered)
    problems += [f"#{n} is in a hard-dependency cycle" for n in sorted(cycles & set(pins))]
    deferred = deferred_closure(all_ordered, set(pins))
    hard: Dict[int, Set[int]] = {}
    for p in all_ordered:
        n = int(p["number"])
        if n not in pins:
            continue
        hard[n] = {int(d) for d in p.get("_hard_deps") or []} & set(pins)
        if n in deferred:
            pre = sorted(int(d) for d in p.get("_hard_deps") or [] if int(d) in deferred)
            problems.append(f"#{n} hard-depends on " + ", ".join(
                f"#{d}" + ("" if d in pins else " (open, not in --prs)") for d in pre)
                + " — add the prerequisite to the group or land it first")
    seq = [int(p["number"]) for p in all_ordered if int(p["number"]) in pins and int(p["number"]) not in deferred]
    if not cycles & set(pins):
        seq = _hard_order(seq, hard)
    return seq, hard, problems


def group_pr_body(order: List[int], pins: Dict[int, str], base: str, integration: str, slug: str,
                  reason: str, strategy: str, closes: Set[str]) -> str:
    """Members by number and pinned head only: a member title is never copied, so it cannot become a directive."""
    lines = [f"Group landing built by merge-cleanup `--build` (GH-1894) on `group/{slug}`.", "",
             "Members, in fold order (each pinned head merged with `git merge --no-ff`):"]
    lines += [f"- #{n} at `{pins[n]}`" for n in order]
    lines += ["", f"Frozen base: `origin/{integration}` at `{base}`. If `{integration}` has moved since, GitHub's "
              "mergeability on this PR decides; land it like any PR (its checks run).", "",
              f"Landing reason: {reason}", ""]
    if strategy == "merge":
        lines.append("Landing method (project policy): merge commit. When this PR lands, each member PR reads "
                     "merged, because its head becomes reachable from the base.")
    else:
        lines.append(f"Landing method (project policy): {strategy}. Member PRs stay open when this lands; "
                     "close each one by hand with a link to this PR.")
    if closes:
        lines += [""] + [f"Closes {ref}" for ref in sorted(closes)]
    return "\n".join(lines) + "\n"


def _ls_remote(clone: Path, ref: str) -> Tuple[bool, str]:
    """(readable, sha or '') for one exact ref on origin."""
    r = _net_git(clone, ["ls-remote", "--exit-code", "origin", ref])
    if r.returncode == 2:
        return True, ""
    if r.returncode != 0:
        return False, ""
    for line in r.stdout.splitlines():
        sha, _, name = line.partition("\t")
        if name.strip() == ref:
            return True, sha.strip()
    return False, ""


def run_group_build(primary_repo: Path, args, policy: Dict[str, Any]) -> int:
    """`--build`: fold an approved, pinned group onto a frozen base in a disposable clone, publish exactly that
    candidate as `group/<slug>` through the clone's pre-push gate, and open one aggregate PR. Never merges.
    Exit 0 delivered; 2 confirmed not published; 3 needs attention (published but no verified PR, publication
    unknown, unexpected remote state, or bookkeeping incomplete)."""
    integration = args.integration_branch
    if policy.get("group_build") is not True:
        log_err(f'REFUSING --build: the project has not opted in. Set "group_build": true in '
                f"{primary_repo / '.merge-cleanup.json'} (absent or false refuses). Nothing was cloned, pushed or opened.")
        return 2
    reason = args.landing_reason.strip()
    if _CLOSER_RE.search(reason):
        log_err("REFUSING --build: --landing-reason contains a closing keyword; closures come only from --closes")
        return 2
    nums = sorted(args.prs)
    slug = args.group_name or f"{re.sub(r'[^a-z0-9._-]', '-', integration.lower())}-{time.strftime('%Y%m%d', time.gmtime())}-pr{nums[0]}-pr{nums[-1]}"
    if not GROUP_SLUG_RE.fullmatch(slug):
        log_err(f"REFUSING --build: group name {slug!r} must match [a-z0-9][a-z0-9._-]{{0,60}}")
        return 2
    branch, ref = f"group/{slug}", f"refs/heads/group/{slug}"
    warn_gh_version_if_needed()

    def early_refusal(msg: str) -> int:
        # A branch already published under this name (a recovery) is never reported as "not published".
        readable, present = _ls_remote(primary_repo, ref)
        if readable and not present:
            log_err(f"REFUSING --build before any clone: {msg}")
            return 2
        log_err(f"--build needs attention: {ref} is {'at ' + present if present else 'unreadable on origin'}; "
                f"no PR can be opened: {msg}")
        return 3
    try:
        open_prs = fetch_open_prs_with_retry(str(primary_repo))
    except FetchError as exc:
        return early_refusal(f"PR discovery failed: {exc}")
    pins = verify_selection(primary_repo, integration, args.prs, open_prs)
    if pins is None:
        return early_refusal("the --prs selection no longer matches its pins (see above)")
    seq, _hard, problems = _group_members_problems(open_prs, pins, integration)
    if problems or len(seq) < 2:
        return early_refusal("; ".join(problems) or "a group needs 2+ members")
    by_num = {int(p["number"]): p for p in open_prs}
    url = origin_url(primary_repo)
    if not url:
        log_err("REFUSING --build: the primary has no origin remote")
        return 2
    rec_cmd = ["merge_cleanup.py", "--primary", str(primary_repo), "--integration-branch", integration,
               "--prs", ",".join(f"{n}@{pins[n]}" for n in seq), "--landing-plan", "group",
               "--landing-reason", reason, "--build", "--closes", args.closes, "--group-name", slug,
               *(["--strategy", args.strategy] if args.strategy else []), "--execute"]
    recovery_line = "Recovery command: " + " ".join(shlex.quote(c) for c in rec_cmd)
    receipt_path = attempt_record.record_path(primary_repo, url, 0).parent / f"group-{slug}.json"
    workdir = Path(tempfile.mkdtemp(prefix="merge-cleanup-group-"))
    clone = workdir / "repo"
    state = {"recovery": None, "remote": "not checked"}

    def stop(msg: str, code: Optional[int] = None) -> int:
        code = code if code is not None else (3 if state["recovery"] else 2)
        log_err(f"--build {'needs attention' if code == 3 else 'refused, nothing published'}: {msg}")
        log(f"Observed remote state: {ref} {state['remote']}")
        log(f"Retained clone: {clone}")
        if code == 3:
            log(recovery_line)
        return code

    def git(*a, env=None):
        return subprocess.run(["git", *a], cwd=str(clone), capture_output=True, text=True, env=env)

    r = _retry_call(lambda: _net_git(workdir, ["clone", "--quiet", url, str(clone)]), "group clone")
    if r.returncode != 0:
        return stop(f"git clone failed: {r.stderr.strip()[:300]}")
    for k, v in (("user.name", GROUP_IDENTITY[0]), ("user.email", GROUP_IDENTITY[1]), ("commit.gpgsign", "false")):
        run_git(clone, ["config", k, v])
    # Strict gate (R1 F2): no vendored-host exemption for the build; a clone without an installer refuses.
    if not (clone / "githooks" / "install.sh").is_file():
        return stop("the clone has no githooks/install.sh, so its pre-push gate cannot be proven; --build needs it")
    unwired = gate_unwired_reason(clone, install=True)
    if unwired:
        return stop(f"gate wiring failed: {unwired}")
    f = _retry_call(lambda: _net_git(clone, ["fetch", "--quiet", "origin", integration]), "group base fetch")
    if f.returncode != 0:
        return stop(f"could not fetch origin/{integration}: {f.stderr.strip()[:200]}")
    for n in seq:
        f = _retry_call(lambda n=n: _net_git(clone, ["fetch", "--quiet", "origin", f"+pull/{n}/head:refs/group-pins/{n}"]),
                        f"PR #{n} group fetch")
        got = git("rev-parse", f"refs/group-pins/{n}").stdout.strip() if f.returncode == 0 else ""
        if got.lower() != pins[n].lower():
            return stop(f"PR #{n}: fetched head {got[:10] or '(fetch failed)'} is not the pin {pins[n][:10]}")
    readable, remote_sha = _ls_remote(clone, ref)
    if not readable:
        return stop(f"cannot read {ref} on origin before publishing; its publication state is unknown", 3)
    state["remote"] = f"at {remote_sha}" if remote_sha else "absent"
    if remote_sha:
        try:
            receipt = json.loads(receipt_path.read_text())
        except FileNotFoundError:
            receipt = None
        except (OSError, ValueError) as exc:
            return stop(f"publication receipt {receipt_path} is unreadable ({exc})", 3)
        if not isinstance(receipt, dict):
            return stop(f"branch exists without this tool's publication receipt ({ref} at {remote_sha}); "
                        "a branch this tool did not qualify is never turned into a PR", 3)
        if receipt.get("candidate") != remote_sha:
            return stop(f"branch exists with different content ({ref} at {remote_sha}; receipt names "
                        f"{str(receipt.get('candidate'))[:12]})", 3)
        if receipt.get("pins") != {str(n): pins[n] for n in pins}:
            return stop(f"--prs differs from the receipt's pins for {ref}: {receipt.get('pins')}", 3)
        try:
            base, order = receipt["base"], [int(n) for n in receipt["order"]]
            valid = (receipt.get("ref") == ref and receipt.get("integration") == integration
                     and isinstance(base, str) and bool(base) and sorted(order) == sorted(pins))
        except (KeyError, TypeError, ValueError):
            valid = False
        if not valid:
            return stop(f"publication receipt {receipt_path} does not match this ref, integration branch and member set", 3)
        state["recovery"] = receipt
        log(f"--build recovery: {ref} at {remote_sha} matches this tool's receipt; rebuilding from its base "
            f"{base[:10]} and order {', '.join(f'#{n}' for n in order)}")
    else:
        base = git("rev-parse", f"origin/{integration}").stdout.strip()
        order = seq
        if not base:
            return stop(f"could not freeze origin/{integration}")
    # Closers in the clone (R1 F3), and the aggregate body composed and scanned before any push (R3 F8).
    for n in order:
        refusal = closing_keyword_refusal(clone, base, pins[n], by_num[n], confirmed=args.closes, members=order)
        if refusal:
            return stop(f"PR #{n}: {refusal}")
    try:
        slug_id, refs = landing_closing_refs(clone, order)
    except ValueError as exc:
        return stop(str(exc))
    closes = set().union(*refs.values())
    refusal = closure_confirmation_refusal(slug_id, closes, args.closes)
    if refusal:
        return stop(refusal)
    title = "Group landing: " + ", ".join(f"#{n}" for n in order)
    body = group_pr_body(order, pins, base, integration, slug, reason, policy["strategy"], closes)
    directives = {f"{(m['qualified'] or m['url_repo'] or slug_id).lower()}#{int(m['number'])}"
                  for m in _CLOSER_RE.finditer(title + "\n" + body)}
    if directives != closes:
        return stop(f"aggregate PR body closing directives {sorted(directives)} differ from the confirmed set {sorted(closes)}")
    # The fold: fixed identity and date, so the same base, slug and ordered pins always give the same SHA.
    date = git("show", "-s", "--format=%ct", base).stdout.strip()
    if not date:
        return stop(f"cannot read the frozen base {base[:10]}")
    fold_env = dict(os.environ, GIT_AUTHOR_NAME=GROUP_IDENTITY[0], GIT_AUTHOR_EMAIL=GROUP_IDENTITY[1],
                    GIT_COMMITTER_NAME=GROUP_IDENTITY[0], GIT_COMMITTER_EMAIL=GROUP_IDENTITY[1],
                    GIT_AUTHOR_DATE=f"@{date} +0000", GIT_COMMITTER_DATE=f"@{date} +0000")
    if git("checkout", "--quiet", "-B", branch, base).returncode:
        return stop(f"could not check out {branch} at {base[:10]}")
    for n in order:
        m = git("merge", "--no-ff", "--no-edit", "-m", f"Merge PR #{n} into {branch}", pins[n], env=fold_env)
        if m.returncode:
            files = sorted(set(git("diff", "--name-only", "--diff-filter=U").stdout.split()))
            git("merge", "--abort")
            return stop(f"PR #{n} conflicts in the fold on {', '.join(files) or (m.stderr or m.stdout).strip()[-200:]}")
    cand = git("rev-parse", "HEAD").stdout.strip()
    if state["recovery"] and cand != state["recovery"]["candidate"]:
        return stop(f"the rebuild gives {cand[:12]}, not the published {state['recovery']['candidate'][:12]}")
    if run_check_closers(clone, f"{base}..{cand}", pins, args.closes) != 0:
        return stop(f"closing-keyword check of {base[:10]}..{cand[:10]} refused")
    # Live veto immediately before publication (R1 F3, R2 F1, R4 F4).
    try:
        live_prs = fetch_open_prs_with_retry(str(primary_repo))
    except FetchError as exc:
        return stop(f"live re-read of open PRs failed: {exc}")
    live_seq, live_hard, problems = _group_members_problems(live_prs, pins, integration)
    if not state["recovery"] and not problems and live_seq != order:
        problems.append(f"live sequence {live_seq} differs from the folded {order}")
    if state["recovery"]:
        for n in order:
            for d in sorted(live_hard.get(n) or ()):
                if order.index(d) > order.index(n):
                    problems.append(f"#{n} now hard-depends on #{d}, which the recorded fold order puts after it")
    if problems:
        return stop("live veto: " + "; ".join(problems))
    ctx: Optional[Dict[str, Any]] = None
    bookkeeping = ""
    if state["recovery"]:
        log(f"--build recovery: {ref} already at {cand}; skipping the push")
    else:
        unwired = gate_unwired_reason(clone)
        if unwired:
            return stop(f"push refused before pushing: {unwired}")
        gr = clone / "utils" / "py" / "gate_receipt.py"
        push_env = {k: v for k, v in os.environ.items() if k != "XYZ_SKIP_PREPUSH"}  # the hook is the gate
        if gr.is_file():
            st = subprocess.run([sys.executable, str(gr), "attempt-start", "--repo", str(clone),
                                 "--accounting-root", str(primary_repo), "--task", f"GH-group-{slug}"],
                                cwd=str(clone), capture_output=True, text=True, env=push_env)
            try:
                ctx = json.loads(st.stdout) if st.returncode == 0 else None
            except ValueError:
                ctx = None
            if not (isinstance(ctx, dict) and ctx.get("kind") == "manual" and ctx.get("id") and ctx.get("record")):
                return stop(f"attempt-start did not book a manual reservation (exit {st.returncode}): "
                            f"{(st.stderr or st.stdout).strip()[-300:]}")
            push_env["XYZ_ATTEMPT_CONTEXT"] = json.dumps(ctx)
        push = _net_git(clone, ["push", "--porcelain", f"--force-with-lease={ref}:", "origin", f"HEAD:{ref}"],
                        timeout=PUSH_GATE_TIMEOUT_S, env=push_env)
        # Only a ref this push created counts: an "up to date" success means another writer put it there.
        created = any(re.match(r"^\*\t[^\t]*:" + re.escape(ref) + r"\t", ln) for ln in (push.stdout or "").splitlines())
        readable, now = _ls_remote(clone, ref)
        if not readable:
            outcome, state["remote"] = "unknown", "unreadable"
        elif not now:
            outcome, state["remote"] = "absent", "absent"
        elif now == cand:
            outcome, state["remote"] = ("published" if push.returncode == 0 and created else "matching"), f"at {now}"
        else:
            outcome, state["remote"] = "other", f"at {now}"
        if ctx:
            fin = subprocess.run([sys.executable, str(gr), "attempt-finish", "--repo", str(clone), "--outcome",
                                  "completed" if outcome == "published" else "failed"],
                                 cwd=str(clone), capture_output=True, text=True, env=push_env)
            if fin.returncode != 0:
                bookkeeping = (f"attempt-finish failed for reservation {ctx.get('id')} (exit {fin.returncode}: "
                               f"{(fin.stderr or fin.stdout).strip()[-200:]}); finish it with XYZ_ATTEMPT_CONTEXT="
                               f"{shlex.quote(json.dumps(ctx))} python3 {shlex.quote(str(gr))} attempt-finish --repo {shlex.quote(str(clone))} --outcome "
                               f"{'completed' if outcome == 'published' else 'failed'}")
                log_err(bookkeeping)
        tail = ((push.stdout or "") + "\n" + (push.stderr or "")).strip()[-1500:]
        if outcome == "absent":
            return stop(f"push refused (exit {push.returncode}); {ref} is absent on origin: {tail}", 2)
        if outcome == "matching":
            return stop(f"matching ref without a successful gated push that created it (push exit {push.returncode}, "
                        f"created={created}); no receipt, no PR: {tail}", 3)
        if outcome == "unknown":
            return stop(f"publication unknown: push exit {push.returncode} and {ref} cannot be read back", 3)
        if outcome == "other":
            return stop(f"unexpected remote state: {ref} is not the candidate {cand}", 3)
        receipt = {"ref": ref, "candidate": cand, "base": base, "integration": integration, "order": order,
                   "pins": {str(n): pins[n] for n in pins}, "attempt_id": (ctx or {}).get("id"),
                   "readback": now, "written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        try:
            receipt_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = receipt_path.with_name(receipt_path.name + ".tmp")
            tmp.write_text(json.dumps(receipt, indent=1) + "\n")
            os.replace(tmp, receipt_path)
        except OSError as exc:
            return stop(f"published {ref} at {cand}, but the receipt {receipt_path} could not be written ({exc}); "
                        f"write it with this content, then re-run the recovery command: {json.dumps(receipt)}", 3)
        for line in [ln for ln in ((push.stdout or "") + "\n" + (push.stderr or "")).splitlines()
                     if ln.startswith("pre-push:")][-3:]:
            log(f"  {line}")
        log(f"--build published {ref} at {cand} through the pre-push gate; receipt {receipt_path}")

    def find_pr() -> Tuple[bool, List[Dict[str, Any]]]:
        res = _gh(["pr", "list", "--head", branch, "--base", integration, "--state", "open", "--json",
                   "number,url,title,body,headRefOid,headRefName,baseRefName,isCrossRepository"], primary_repo)
        try:
            rows = json.loads(res.stdout) if res.returncode == 0 else None
        except ValueError:
            rows = None
        if not isinstance(rows, list):
            return False, []
        return True, [p for p in rows if isinstance(p, dict) and not p.get("isCrossRepository")
                      and p.get("headRefName") == branch and p.get("baseRefName") == integration]

    state["recovery"] = state["recovery"] or {"candidate": cand}  # from here every failure is exit 3
    ok, found = find_pr()
    if not ok:
        return stop("cannot read open PRs for the group branch", 3)
    if found and not any(p.get("headRefOid") == cand for p in found):
        return stop(f"an open PR for {branch} is at another head: {found[0].get('url')}", 3)
    if not found:
        body_file = workdir / "aggregate-pr-body.md"
        try:
            body_file.write_text(body)
        except OSError as exc:
            return stop(f"could not write the aggregate PR body ({exc})", 3)
        made = _gh(["pr", "create", "--base", integration, "--head", branch, "--title", title,
                    "--body-file", str(body_file)], primary_repo)
        ok, found = find_pr()
        if not ok or not any(p.get("headRefOid") == cand for p in found):
            return stop(f"the aggregate PR is not verified (pr create exit {made.returncode}: "
                        f"{(made.stderr or made.stdout).strip()[-200:]})", 3)
    pr = next(p for p in found if p.get("headRefOid") == cand)
    actual = {f"{(m['qualified'] or m['url_repo'] or slug_id).lower()}#{int(m['number'])}"
              for m in _CLOSER_RE.finditer(f"{pr.get('title') or ''}\n{pr.get('body') or ''}")}
    if actual != closes:
        return stop(f"the aggregate PR {pr.get('url') or '#' + str(pr.get('number'))} carries closing directives "
                    f"{sorted(actual) or 'none'}, not the confirmed set {sorted(closes) or 'none'}; fix its title/body", 3)
    log(f"--build delivered: branch {branch} at {cand}; frozen base origin/{integration} @ {base}; "
        f"aggregate PR {pr.get('url') or '#' + str(pr.get('number'))}")
    if bookkeeping:
        return stop("delivered, but bookkeeping is incomplete: " + bookkeeping, 3)
    shutil.rmtree(workdir, ignore_errors=True)
    return 0


LOCAL_LANDING_RUNG = "local-landing"
# GH-1383: a local landing is Forge-only: the canonical repository, and the files its full suite and exact-commit receipt need.
LOCAL_LANDING_SLUG = "hiqs-labs/xyz-forge"
LOCAL_GATE_FILES = ("validate.sh", "githooks/install.sh", "utils/py/gate_receipt.py")
# Removed from the process environment for the whole run, so the suite, both pushes and the writer run with
# the pre-push hook enforcing and its administrative-branch admission applying (restored on return).
_LOCAL_ENV_DROP = ("XYZ_SKIP_PREPUSH", "XYZ_ATTEMPT_CONTEXT", "MERGE_CLEANUP_RECORD")


def _origin_slug(primary_repo: Path) -> str:
    """'owner/repo' of the primary's github.com origin, lowercased; '' when unresolved."""
    hp = ledger_merge.harness_paths_module(primary_repo)
    fn = getattr(hp, "github_slug_from_origin", None) if hp is not None else None
    return ((fn(str(primary_repo)) if fn else None) or "").lower()


def _local_receipt_path(primary_repo: Path, integration: str) -> Path:
    """GH-1383: one landing receipt per integration branch, beside the attempt records (untracked .tick/)."""
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", integration)
    return attempt_record.record_path(primary_repo, origin_url(primary_repo) or "", 0).parent / f"local-{safe}.json"


def _write_local_receipt(path: Path, receipt: Dict[str, Any]) -> str:
    """'' when written atomically, else the error."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_text(json.dumps(receipt, indent=1) + "\n")
        os.replace(tmp, path)
    except OSError as exc:
        return str(exc)
    return ""


def run_local_full_gate(clone: Path, cand: str) -> str:
    """GH-1383 decision 2: '' when the full suite passed on `cand` and left the exact-commit `scope full`
    receipt that githooks/pre-push reuses, so the hook does not run the suite a second time; otherwise why
    not. The hook stays the enforcing gate."""
    env = dict(os.environ, RELAY_SELF_SUFFICIENCY_SKIP=os.environ.get("RELAY_SELF_SUFFICIENCY_SKIP", "1"))
    log(f"Running the full suite once on the candidate {cand[:10]} (./validate.sh --parallel 4)...")
    try:
        r = subprocess.run(["bash", "validate.sh", "--parallel", "4"], cwd=str(clone), env=env,
                           timeout=PUSH_GATE_TIMEOUT_S, check=False)
    except subprocess.TimeoutExpired:
        return f"validate.sh did not finish within {PUSH_GATE_TIMEOUT_S}s"
    except OSError as exc:
        return f"validate.sh could not start: {exc}"
    if r.returncode:
        return f"the full suite failed on {cand[:10]} (validate.sh exit {r.returncode}; the failing suites are named above)"
    head = run_git(clone, ["rev-parse", "HEAD"]).stdout.strip()
    if head != cand:
        return f"HEAD moved during the suite ({head[:10]}, expected {cand[:10]})"
    st = run_git(clone, ["status", "--porcelain"])
    if st.returncode:
        return f"git status failed after the suite (exit {st.returncode}): {(st.stderr or '').strip()[:200]}"
    if st.stdout.strip():
        return f"the suite left the tree dirty: {st.stdout.strip()[:300]}"
    chk = subprocess.run([sys.executable, str(clone / "utils" / "py" / "gate_receipt.py"), "check", "--repo", str(clone),
                          "--sha", cand, "--require-full-gate"], cwd=str(clone), capture_output=True, text=True, env=env)
    if chk.returncode:
        return (f"validate.sh passed but left no full-gate receipt for {cand[:10]} (a skipped suite or an environment "
                f"fault): {(chk.stderr or chk.stdout).strip()[-300:]}")
    return ""


def _local_batch_mismatch(batch: Dict[str, Any], receipt: Dict[str, Any]) -> str:
    """'' when the batch record holds this landing: its issue, every receipt member merged at its recorded merge
    commit and nothing else, reconciled, with sweep inputs; else what is missing (plan QA final r1)."""
    merges = {str(n): str(s) for n, s in (receipt.get("merges") or {}).items()}
    outcomes = batch.get("outcomes") or {}
    landed = sorted(int(n) for n in batch_record.landed(batch))
    if landed != sorted(int(n) for n in merges):
        return f"it records landed PRs {landed}, not {sorted(int(n) for n in merges)}"
    wrong = [f"#{n}" for n, oid in merges.items()
             if (outcomes.get(n) or {}).get("merge_oid") != oid or (outcomes.get(n) or {}).get("reconcile") != "ok"]
    if wrong:
        return f"{', '.join(wrong)} lack the recorded merge commit or reconcile outcome"
    if not batch.get("issue"):
        return "it names no batch issue"
    if not (batch.get("sweep_inputs") or {}).get("computed_at"):  # a repo without a sweep has an empty command
        return "it has no sweep inputs"
    v = batch.get("verdict")
    if v is not None:  # qa_pending reads `covers` alone; a covering verdict must also be one record_verdict writes
        value, body = (v.get("value"), v.get("body") or "") if isinstance(v, dict) else (None, "")
        covers = v.get("covers") if isinstance(v, dict) else None
        if (value not in batch_record.VERDICTS or not isinstance(body, str) or not v.get("at")
                or not isinstance(covers, list) or any(type(c) is not int for c in covers)  # True is not PR 1
                or (value in ("clean", "deferred") and not body.strip())
                or (value == "findings" and "- [ ]" not in body)):
            return "its verdict is not a recorded `verdict: clean|findings|deferred` with its evidence"
    return ""


def _local_qa_exit(batch: Dict[str, Any], base: str, reconciled: str) -> int:
    """Exit 4 with the record/sweep/review lines while QA is pending; 0 when a verdict covers the batch.
    Callers check _local_batch_mismatch first."""
    where = batch.get("issue_url") or batch["path"]
    if not batch_record.qa_pending(batch):
        log(f"--landing-plan local complete (batch: {where})")
        return 0
    log(f"STATUS: landed, QA pending — record a verdict with --record-sweep <file> --batch "
        f"{Path(batch['path']).stem} (batch: {where})")
    log(f"  sweep: {(batch.get('sweep_inputs') or {}).get('command') or batch_record.NO_SWEEP_COMMAND}")
    log(f"  review: the separate post-merge regression review (SKILL.md drive loop step 7) over "
        f"{base[:10]}..{reconciled[:10]}")
    return 4


def _local_plan_conflicts(args) -> List[str]:
    """The options a local landing cannot take (GH-1383), explicit or from the project's default."""
    return [name for name, on in (
        ("--build", args.build), ("--resume", args.resume), ("--batch", args.batch),
        ("--reconcile-pr", args.reconcile_pr), ("--record-sweep", args.record_sweep), ("--scan-only", args.scan_only),
        ("--prs-only", args.prs_only), ("--teardown-only", args.teardown_only),
        ("--retire-published-pr", args.retire_published_pr is not None), ("--checkout", args.checkout),
        ("--check-closers", args.check_closers is not None), ("--show-merge-policy", args.show_merge_policy),
        ("--standalone", args.standalone), ("--allow-unready-primary", args.allow_unready_primary),
        ("--marker", args.marker), ("--group-name", args.group_name),
        ("--slow-path-receipt", args.slow_path_receipt)) if on]


def run_local_landing(primary_repo: Path, args, policy: Dict[str, Any]) -> int:
    """GH-1383 `--landing-plan local` (Forge only; the #1756 execution model). See _run_local_landing."""
    saved = {k: os.environ.pop(k) for k in _LOCAL_ENV_DROP if k in os.environ}
    locks: List[attempt_record.RecordLock] = []
    try:
        return _run_local_landing(primary_repo, args, policy, locks)
    finally:
        for lock in locks:
            lock.__exit__(None, None, None)
        os.environ.update(saved)


def _run_local_landing(primary_repo: Path, args, policy: Dict[str, Any], locks: list) -> int:
    """Fold 2+ approved pinned PRs as ordered `--no-ff` merges on a frozen base in one fresh clone, resolve
    ledger-only conflicts with B1, run the full suite once on the candidate, push it once (leased on the
    base, through the pre-push gate), confirm every PR MERGED, then reconcile all members once and push once
    more. Re-running the same command resumes from the landing receipt without merging again.
    Exit 0 done (no sweep owed); 4 landed and reconciled, QA pending; 2 refused, nothing pushed;
    3 needs attention after or around the push (re-run the same command to resume)."""
    integration = args.integration_branch
    reason = (args.landing_reason or "").strip()
    pre = []
    if not args.execute or len(args.prs) < 2 or args.closes is None or not reason or _CLOSER_RE.search(reason):
        pre.append("it needs --execute, --prs with 2+ entries, --closes and a non-empty --landing-reason without a "
                   "closing keyword")
    if not policy.get("preserve_commit_history") or policy["strategy"] != "merge":
        pre.append("a local landing makes merge commits, so the project's own policy must be "
                   "preserve_commit_history (strategy merge); --strategy merge does not override a squash project")
    if integration != "development":
        pre.append(f"the integration branch is {integration!r}; a local landing pushes development only "
                   "(main moves by promotion)")
    if os.environ.get("MERGE_CLEANUP_USE_HOSTED") == "1":
        pre.append("MERGE_CLEANUP_USE_HOSTED=1; a local landing reconciles in its own clone, never hosted (#1756)")
    slug = _origin_slug(primary_repo)
    if slug != LOCAL_LANDING_SLUG:
        pre.append(f"Forge only: the primary's origin is {slug or 'not a github.com repository'}, not HiQS-Labs/XYZ-forge")
    missing = [f for f in LOCAL_GATE_FILES if not (primary_repo / f).is_file()]
    if missing:
        pre.append(f"Forge only: the primary has no {', '.join(missing)}, so the full suite and its exact-commit "
                   "receipt cannot run")
    url = origin_url(primary_repo)
    if not url:
        pre.append("the primary has no origin remote")
    if pre:
        log_err("REFUSING --landing-plan local: " + "; ".join(pre) + ". Nothing was cloned or pushed; "
                "land with --landing-plan direct instead.")
        return 2
    receipt_path = _local_receipt_path(primary_repo, integration)
    # One owner from the first receipt read to the last write: a second run would overwrite or unlink it.
    lock = attempt_record.RecordLock(receipt_path, timeout_s=0)
    try:
        lock.__enter__()
    except (attempt_record.RecordError, OSError) as exc:
        log_err(f"REFUSING --landing-plan local: another local landing of {integration} is running, or its lock "
                f"cannot be taken ({exc}). Nothing was cloned or pushed; re-run when it has finished.")
        return 2
    locks.append(lock)
    try:
        receipt = json.loads(receipt_path.read_text())
    except FileNotFoundError:
        receipt = None
    except (OSError, ValueError) as exc:
        log_err(f"REFUSING --landing-plan local: the landing receipt {receipt_path} is unreadable ({exc}); inspect it")
        return 2
    if receipt is not None and (not isinstance(receipt, dict) or not isinstance(receipt.get("pins"), dict)
                                or not isinstance(receipt.get("merges"), dict) or not receipt.get("candidate")):
        log_err(f"REFUSING --landing-plan local: the landing receipt {receipt_path} is malformed; inspect it")
        return 2
    if receipt is not None:
        rpins = {int(n): str(s) for n, s in receipt["pins"].items()}
        same = set(rpins) == set(args.prs)
        if same and any(sha and not rpins[n].lower().startswith(sha.lower()) for n, sha in args.prs.items()):
            log_err(f"REFUSING --landing-plan local: an inline pin differs from the landing receipt {receipt_path}; "
                    f"re-run its command: {receipt.get('command')}")
            return 2
        if receipt.get("state") == "reconciled":
            if not same:
                receipt = None  # a finished landing; a new set replaces its receipt
            else:
                try:
                    batch = json.loads(Path(receipt.get("batch") or "").read_text())
                    batch["path"] = receipt["batch"]
                except (OSError, ValueError, TypeError) as exc:
                    log_err(f"--landing-plan local: already landed, but its batch record {receipt.get('batch')} is "
                            f"unreadable ({exc}); inspect it")
                    return 3
                bad = _local_batch_mismatch(batch, receipt) if isinstance(batch, dict) else "it is not a record"
                if bad:
                    log_err(f"--landing-plan local: already landed, but the batch record {receipt.get('batch')} does "
                            f"not match the landing receipt {receipt_path}: {bad}; inspect it")
                    return 3
                log(f"--landing-plan local: {', '.join('#%d' % n for n in sorted(rpins))} already landed and "
                    "reconciled; nothing cloned or pushed")
                return _local_qa_exit(batch, str(receipt.get("base") or ""), str(receipt.get("reconcile") or ""))
        elif not same:
            log_err(f"REFUSING --landing-plan local: an unfinished local landing of "
                    f"{', '.join('#%d' % n for n in sorted(rpins))} is recorded in {receipt_path} (state "
                    f"{receipt.get('state')}); finish it first by re-running: {receipt.get('command')}")
            return 2
    workdir = Path(tempfile.mkdtemp(prefix="merge-cleanup-local-"))
    clone = workdir / "repo"
    state: Dict[str, Any] = {"cloned": False}

    def stop(msg: str, code: int = 2) -> int:
        log_err(f"--landing-plan local {'needs attention' if code == 3 else 'refused, nothing pushed'}: {msg}")
        if state["cloned"]:
            log(f"Retained clone: {clone}")
        else:
            shutil.rmtree(workdir, ignore_errors=True)
        if code == 3:
            log(f"Recovery: re-run the same command, which resumes without merging again: {state.get('command') or ''}")
        return code

    def git(*a):
        return subprocess.run(["git", *a], cwd=str(clone), capture_output=True, text=True)

    def ensure_clone() -> str:
        r = _retry_call(lambda: _net_git(workdir, ["clone", "--quiet", "-b", integration, url, str(clone)]), "local landing clone")
        if r.returncode:
            return f"git clone failed: {r.stderr.strip()[:300]}"
        state["cloned"] = True
        for k, v in (("user.name", GROUP_IDENTITY[0]), ("user.email", GROUP_IDENTITY[1]), ("commit.gpgsign", "false")):
            run_git(clone, ["config", k, v])
        gone = [f for f in LOCAL_GATE_FILES if not (clone / f).is_file()]
        if gone:
            return f"Forge only: the clone of origin has no {', '.join(gone)}; land with --landing-plan direct"
        unwired = gate_unwired_reason(clone, install=True)
        if unwired:
            return f"gate wiring failed: {unwired}"
        f = _retry_call(lambda: _net_git(clone, ["fetch", "--quiet", "origin", integration]), "local base fetch")
        if f.returncode:
            return f"could not fetch origin/{integration}: {f.stderr.strip()[:200]}"
        return checkout_tip()

    def jog_hits(order: List[int], by_num: Dict[int, Dict[str, Any]]) -> str:
        """'' when no member maps to an open Jog row in the clone's ledger; else the refusal."""
        try:
            queue = jog_open_issues(clone)
        except (OSError, subprocess.TimeoutExpired, ValueError, TypeError, KeyError) as exc:
            return f"cannot read the Jog rows ({str(exc)[:200]})"
        hits = {n: sorted(jog_issues_for(by_num[n]) & queue) for n in order}
        hits = {n: rows for n, rows in hits.items() if rows}
        if not hits:
            return ""
        return ("Jog rows are written only from the pinned primary (GH-1108): " + ", ".join(
            f"#{n} (GH-{', GH-'.join(map(str, rows))})" for n, rows in sorted(hits.items()))
            + " map to open Jog rows; land them with --landing-plan direct")

    def member_vetoes(order: List[int]) -> List[str]:
        """Per-member approval and check vetoes, read live; used at selection and again just before the push."""
        out = []
        declared = (policy.get("qualification") or {}).get("wait_for_checks")
        for n in order:
            live = refresh_pr_with_retry(n, primary_repo)
            if live.get("error"):
                out.append(f"#{n}: {live['error']}")
            elif changes_requested(live):
                out.append(f"#{n} has a standing CHANGES_REQUESTED review")
            elif live.get("reviewDecision") == "REVIEW_REQUIRED":
                # This plan pushes the ref itself, so no `gh pr merge` enforces the outstanding review.
                out.append(f"#{n} still requires review (REVIEW_REQUIRED)")
            checks, detail = checks_state(n, primary_repo, declared)
            if checks != "ok":
                out.append(f"#{n} checks {checks}: {detail}")
        return out

    def intent_stop(detail: str) -> int:
        title = receipt.get("issue_title") or f"Merge batch <date> — <slug> — {', '.join('#%d' % n for n in order)}"
        return stop(f"{detail}. The batch record {batch['path']} names no issue. Find the `{batch_record.LABEL}` "
                    f"issue titled `{title}`; record its number and URL as "
                    f"`issue`/`issue_url` in that file, or, if none exists, set `issue_intent` to false in "
                    f"{receipt_path}; then re-run", 3)

    def checkout_tip() -> str:
        """Put local `integration` at origin's tip, so every branch-dependent read sees the integration branch."""
        r = git("checkout", "--quiet", "-B", integration, f"origin/{integration}")
        return "" if r.returncode == 0 else f"could not put local {integration} at origin/{integration}: {r.stderr.strip()[:200]}"

    if receipt is not None:
        state["command"] = receipt.get("command")
        why = ensure_clone()
        if why:
            return stop(why, 3)
        cand = str(receipt["candidate"])
        if git("merge-base", "--is-ancestor", cand, f"origin/{integration}").returncode == 0:
            log(f"--landing-plan local: resuming the landing of {cand[:10]} (already on origin/{integration}); "
                "no merge is repeated")
        elif receipt.get("state") == "pushing":
            log(f"--landing-plan local: the recorded push of {cand[:10]} never reached origin/{integration}; "
                "starting again")
            receipt_path.unlink(missing_ok=True)
            receipt = None
            shutil.rmtree(clone, ignore_errors=True)
            state["cloned"] = False
        else:
            return stop(f"the receipt {receipt_path} records {cand[:10]} as pushed, but origin/{integration} does not "
                        "contain it; investigate before anything else", 3)
    if receipt is None:
        try:
            open_prs = fetch_open_prs_with_retry(str(primary_repo))
        except FetchError as exc:
            return stop(f"PR discovery failed: {exc}")
        pins = verify_selection(primary_repo, integration, args.prs, open_prs)
        if pins is None:
            return stop("the --prs selection no longer matches its pins (see above)")
        order, _hard, problems = _group_members_problems(open_prs, pins, integration)
        by_num = {int(p["number"]): p for p in open_prs}
        problems += member_vetoes(order)
        if problems or len(order) < 2:
            return stop("; ".join(problems) or "a local landing needs 2+ eligible members")
        state["command"] = shlex.join([
            "merge_cleanup.py", "--primary", str(primary_repo), "--integration-branch", integration,
            "--prs", ",".join(f"{n}@{pins[n]}" for n in order), "--landing-plan", "local", "--landing-reason", reason,
            "--closes", args.closes, "--execute"])
        if not state["cloned"]:
            why = ensure_clone()
            if why:
                return stop(why)
        base = git("rev-parse", f"origin/{integration}").stdout.strip()
        if not base:
            return stop(f"could not freeze origin/{integration}")
        why = jog_hits(order, by_num)
        if why:
            return stop(why)
        for n in order:
            f = _retry_call(lambda n=n: _net_git(clone, ["fetch", "--quiet", "origin", f"+pull/{n}/head:refs/local-pins/{n}"]),
                            f"PR #{n} fetch")
            if f.returncode and by_num[n].get("headRefName"):  # a remote without pull/N/head (a bare fixture)
                f = _retry_call(lambda n=n: _net_git(clone, ["fetch", "--quiet", "origin",
                                                             f"+refs/heads/{by_num[n]['headRefName']}:refs/local-pins/{n}"]),
                                f"PR #{n} fetch (branch fallback)")
            got = git("rev-parse", f"refs/local-pins/{n}").stdout.strip() if f.returncode == 0 else ""
            if got.lower() != pins[n].lower():
                return stop(f"PR #{n}: fetched head {got[:10] or '(fetch failed)'} is not the pin {pins[n][:10]}")
            if git("merge-base", "--is-ancestor", pins[n], base).returncode == 0:
                return stop(f"PR #{n}: its head {pins[n][:10]} is already in {integration}")
            refusal = closing_keyword_refusal(clone, base, pins[n], by_num[n], confirmed=args.closes, members=order)
            if refusal:
                return stop(f"PR #{n}: {refusal}")
        if git("checkout", "--quiet", "-B", integration, base).returncode:
            return stop(f"could not put local {integration} at the base {base[:10]}")
        canary = (policy.get("qualification") or {}).get("canary_command")
        releases_app = tool_path(clone, "releases_app.py")
        ledger_only = ledger_merge.ledger_repair_paths(clone) - {"CHANGELOG.md"}
        merges: Dict[int, str] = {}
        for i, n in enumerate(order):
            m = git("merge", "--no-ff", "--no-commit", "-m",
                    f"Merge pull request #{n} from {by_num[n].get('headRefName') or pins[n][:10]}", "-m",
                    f"Landed by merge-cleanup --landing-plan local (GH-1383) at pinned head {pins[n]}.", pins[n])
            if git("rev-parse", "-q", "--verify", "MERGE_HEAD").returncode:
                return stop(f"PR #{n}: `git merge` started no merge (exit {m.returncode}): "
                            f"{(m.stderr or m.stdout).strip()[-300:]}")
            if m.returncode == 0:
                sem = ledger_merge.ledger_semantic_check(clone, integration)
                if not sem["ok"] or (sem["changed_both"] and not sem["classification"]["disjoint"]):
                    git("merge", "--abort")
                    why = sem.get("error") or "; ".join(sem["classification"]["reasons"])
                    return stop(f"PR #{n}: the ledger merged textually but is a semantic conflict: {why}")
                c = git("commit", "--no-edit", "-q")
                if c.returncode:
                    git("merge", "--abort")
                    return stop(f"PR #{n}: the merge commit failed: {(c.stderr or c.stdout).strip()[-300:]}")
            else:
                unmerged = sorted(p for p in git("diff", "--name-only", "--diff-filter=U").stdout.splitlines() if p)
                outside = [p for p in unmerged if p not in ledger_only]
                if outside or not unmerged:
                    git("merge", "--abort")
                    return stop(f"PR #{n} conflicts outside the ledger on {', '.join(outside) or '(none listed)'}; "
                                "the local plan resolves ledger conflicts only")
                b1 = resolve_ledger_conflict(clone, execute=True)
                for line in b1["log"]:
                    log(f"  B1: {line}")
                if not b1["resolved"]:
                    files = ", ".join(b1.get("conflict_set") or unmerged)
                    git("merge", "--abort")
                    return stop(f"PR #{n} conflicts on {files}: {b1['reason']}")
            if git("rev-parse", "HEAD^2").stdout.strip() != pins[n]:
                return stop(f"PR #{n}: the merge commit's second parent is not the pin {pins[n][:10]}")
            merges[n] = git("rev-parse", "HEAD").stdout.strip()
            chk = subprocess.run([sys.executable, str(releases_app), "--root", str(clone), "check"],
                                 cwd=str(clone), capture_output=True, text=True, check=False)
            if chk.returncode:
                return stop(f"PR #{n}: releases check red after its merge: {(chk.stderr or chk.stdout).strip()[-300:]}")
            log(f"PR #{n}: merged locally as {merges[n][:10]}")
            if canary and i < len(order) - 1:
                try:
                    c_rc, c_out, c_err = run_command_in_session(canary, cwd=clone, timeout=DEFAULT_CANARY_TIMEOUT_S)
                except (subprocess.TimeoutExpired, OSError) as exc:
                    return stop(f"PR #{n}: the canary did not complete ({exc})")
                if c_rc:
                    return stop(f"PR #{n}: the canary failed (exit {c_rc}): {(c_err.strip() or c_out.strip())[-500:]}")
        why = jog_hits(order, by_num)  # the folded ledger may map a member to a Jog row it added itself
        if why:
            return stop(why)
        cand = git("rev-parse", "HEAD").stdout.strip()
        if run_check_closers(clone, f"{base}..{cand}", pins, args.closes) != 0:
            return stop(f"closing-keyword check of {base[:10]}..{cand[:10]} refused")
        why = run_local_full_gate(clone, cand)
        if why:
            return stop(why)
        # Re-read the base and every member immediately before the push (spec step 7).
        readable, tip = _ls_remote(clone, f"refs/heads/{integration}")
        if not readable or tip != base:
            return stop(f"origin/{integration} is {tip[:10] if readable else 'unreadable'}, not the frozen base "
                        f"{base[:10]}; re-run to start again")
        try:
            live_prs = fetch_open_prs_with_retry(str(primary_repo))
        except FetchError as exc:
            return stop(f"live re-read of open PRs failed: {exc}")
        live_seq, _live_hard, problems = _group_members_problems(live_prs, pins, integration)
        if not problems and live_seq != order:
            problems.append(f"live sequence {live_seq} differs from the folded {order}")
        if not problems:  # approval, checks and closure consent may change while the suite runs
            problems += member_vetoes(order)
            live_by_num = {int(p["number"]): p for p in live_prs}
            for n in order:
                refusal = closing_keyword_refusal(clone, base, pins[n], live_by_num[n], confirmed=args.closes,
                                                  members=order)
                if refusal:
                    problems.append(f"#{n}: {refusal}")
        if problems:
            return stop("live veto: " + "; ".join(problems) + "; re-run to start again")
        receipt = {"integration": integration, "base": base, "candidate": cand, "order": order, "reason": reason,
                   "pins": {str(n): pins[n] for n in order}, "merges": {str(n): merges[n] for n in order},
                   "state": "pushing", "batch": None, "issue_intent": False, "reconcile": None,
                   "command": state["command"], "written_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        err = _write_local_receipt(receipt_path, receipt)
        if err:
            return stop(f"could not write the landing receipt {receipt_path} ({err})")
        unwired = gate_unwired_reason(clone)
        if unwired:
            receipt_path.unlink(missing_ok=True)
            return stop(f"push refused before pushing: {unwired}")
        push = _net_git(clone, ["push", f"--force-with-lease=refs/heads/{integration}:{base}", "origin",
                                f"refs/heads/{integration}:refs/heads/{integration}"], timeout=PUSH_GATE_TIMEOUT_S)
        if push.returncode:
            # Rejected, or the acknowledgement was lost. Read the destination before deciding; never push blindly.
            fetched = _net_git(clone, ["fetch", "--quiet", "origin", integration])
            tip = git("rev-parse", f"origin/{integration}").stdout.strip() if fetched.returncode == 0 else ""
            contains = git("merge-base", "--is-ancestor", cand, tip).returncode if tip else None
            tail = ((push.stderr or "") + (push.stdout or "")).strip()[-600:]
            if contains == 1:
                receipt_path.unlink(missing_ok=True)
                return stop(f"push refused (origin/{integration} is {tip[:10]}): {tail}")
            if contains != 0:
                return stop(f"push exited {push.returncode} and origin/{integration} cannot be read back; read it "
                            f"before doing anything else: {tail}", 3)
            log_warn(f"push exited {push.returncode} but origin/{integration} contains {cand[:10]}: published")
        receipt["state"] = "pushed"
        err = _write_local_receipt(receipt_path, receipt)
        if err:
            log_warn(f"could not update the landing receipt {receipt_path} ({err}); a re-run still resumes from it")
        for line in [ln for ln in ((push.stdout or "") + "\n" + (push.stderr or "")).splitlines()
                     if ln.startswith("pre-push:")][-3:]:
            log(f"  {line}")
        log(f"--landing-plan local published {base[:10]}..{cand[:10]} to origin/{integration} "
            f"({len(order)} merge commits, one push)")

    # Steps 8-10, shared by a fresh run and a resume.
    order = [int(n) for n in receipt["order"]]
    pins = {int(n): str(s) for n, s in receipt["pins"].items()}
    merges = {int(n): str(s) for n, s in receipt["merges"].items()}
    base = str(receipt["base"])
    pending = list(order)
    for attempt in range(MERGEABLE_POLL_ATTEMPTS + 1):
        for n in list(pending):
            live = refresh_pr_with_retry(n, primary_repo)
            if live.get("state") != "MERGED":
                continue
            oid = (live.get("mergeCommit") or {}).get("oid")
            if live.get("headRefOid") != pins[n] or live.get("baseRefName") != integration or oid != merges[n]:
                return stop(f"#{n} reads MERGED at head {str(live.get('headRefOid'))[:10]}, base "
                            f"{live.get('baseRefName')}, merge commit {str(oid)[:10]}; expected {pins[n][:10]}, "
                            f"{integration}, {merges[n][:10]}; investigate", 3)
            pending.remove(n)
        if not pending:
            break
        if attempt < MERGEABLE_POLL_ATTEMPTS:
            _sleep(MERGEABLE_POLL_S)
    if pending:
        return stop(f"GitHub has not confirmed {', '.join('#%d' % n for n in pending)} MERGED at its pin; the merges "
                    f"are on origin/{integration}", 3)
    log(f"GitHub confirms {', '.join('#%d' % n for n in order)} MERGED at their pins")
    # Step 9: one batch record, its path in the receipt before its issue is opened, so a resume reuses both.
    batch = None
    if receipt.get("batch"):
        try:
            batch = json.loads(Path(receipt["batch"]).read_text())
            batch["path"] = receipt["batch"]
        except (OSError, ValueError) as exc:
            return stop(f"the batch record {receipt['batch']} is unreadable ({exc}); inspect it", 3)
    if batch is None:
        infos = []
        for n in order:
            live = refresh_pr_with_retry(n, primary_repo)
            infos.append({"number": n, "title": live.get("title") or "", "files": _pr_files_live(n, primary_repo)})
        batch = batch_record.new(primary_repo, url, integration, infos)
        batch_record.set_landing_plan(batch, "local", reason or str(receipt.get("reason") or ""), order)
        batch_record.set_allowlist(batch, pins)
        receipt["batch"] = batch["path"]
        err = _write_local_receipt(receipt_path, receipt)
        if err:
            return stop(f"could not record the batch in the landing receipt ({err})", 3)
    if not batch.get("issue"):
        if receipt.get("issue_intent"):
            # The issue may exist with the record not saving it; never guess by title (plan QA r4).
            return intent_stop("the batch issue was being opened when the last run stopped")
        receipt["issue_intent"] = True
        receipt["issue_title"] = batch_record.issue_title(batch, attempt_record.repo_slug(url))
        err = _write_local_receipt(receipt_path, receipt)
        if err:
            return stop(f"could not record the issue intent in the landing receipt ({err})", 3)
        batch_record.create(batch, _gh, primary_repo, attempt_record.repo_slug(url), title=receipt["issue_title"])
        if not batch.get("issue"):
            return intent_stop(f"the batch issue was not opened ({batch.get('issue_error') or 'no issue recorded'})")
    for n in order:
        batch_record.set_outcome(batch, n, status="merged", merge_oid=merges[n], rung=LOCAL_LANDING_RUNG,
                                 rung_oid=receipt["candidate"])
    # Reconcile every member once, on origin's tip, as one commit and one push. The reconcile commit's SHA is
    # recorded before it is pushed, so a lost acknowledgement never replays the writer (it is not idempotent).
    f = _net_git(clone, ["fetch", "--quiet", "origin", integration])
    if f.returncode:
        return stop(f"could not fetch origin/{integration} for reconciliation: {f.stderr.strip()[:200]}", 3)
    why = checkout_tip()  # the sweep and its policy read the integration branch on every path
    if why:
        return stop(why, 3)
    recorded = str(receipt.get("reconcile") or "")
    if recorded and git("merge-base", "--is-ancestor", recorded, f"origin/{integration}").returncode == 0:
        log(f"--landing-plan local: the reconcile commit {recorded[:10]} is already on origin/{integration}; "
            "the writer is not run again")
        reconciled = recorded
    else:
        # Local mode runs the clone's own writer and sync, never a fallback copy from the primary.
        absent = [rel for rel in ("utils/py/wave_reconcile.py", "utils/pdda/pdda.sh") if not (clone / rel).is_file()]
        if absent:
            return stop(f"the landing clone has no {', '.join(absent)}; nothing was reconciled", 3)
        if not run_local_wave_reconcile(order, clone, integration):
            return stop(f"reconcile of {', '.join('#%d' % n for n in order)} failed (see above)", 3)
        chk = subprocess.run([sys.executable, str(tool_path(clone, "releases_app.py")), "--root", str(clone), "check"],
                             cwd=str(clone), capture_output=True, text=True, check=False)
        if chk.returncode:
            return stop(f"releases check red after reconcile: {(chk.stderr or chk.stdout).strip()[-300:]}", 3)
        p = subprocess.run(["bash", str(clone / "utils" / "pdda" / "pdda.sh"), "issue-doc-sync"], cwd=str(clone),
                           capture_output=True, text=True)
        if p.returncode:
            return stop(f"pdda issue-doc-sync failed: {(p.stdout or p.stderr).strip()[-300:]}", 3)
        msg = "chore: reconcile after PRs " + ", ".join(f"#{n}" for n in order)
        st = git("status", "--porcelain", "--untracked-files=all")
        if st.returncode:
            return stop(f"git status failed after the writer (exit {st.returncode}); nothing pushed", 3)
        if st.stdout.strip() and (git("add", "-A").returncode or git("commit", "-q", "-m", msg).returncode):
            return stop("could not commit the reconcile writes", 3)
        after = git("status", "--porcelain", "--untracked-files=all")
        reconciled = git("rev-parse", "HEAD").stdout.strip()
        if after.returncode or after.stdout.strip() or not reconciled:
            return stop("the reconcile commit did not leave a clean tree at a readable HEAD; nothing pushed", 3)
        receipt["state"], receipt["reconcile"] = "reconciling", reconciled
        err = _write_local_receipt(receipt_path, receipt)
        if err:
            return stop(f"could not record the reconcile commit in the landing receipt ({err}); nothing pushed", 3)
        # A clean tree: the existing helper pushes HEAD through the hook and proves publication.
        if not commit_and_push_phase5_writes(0, clone, integration, commit_msg=msg):
            return stop("the reconcile commit was not published (see above)", 3)
    for n in order:
        batch_record.set_outcome(batch, n, reconcile="ok")
    # Step 10: sweep inputs from the landing clone, which holds the landed range (the primary is not advanced).
    try:
        qualification = resolve_merge_policy(clone)["qualification"]
    except ValueError as exc:
        log_warn(f"merge-batch sweep: {exc}; no sweep command recorded")
        qualification = None
    batch_record.finalize_sweep_inputs(batch, clone, url, qualification)
    batch["issue_error"] = ""  # update() keeps an earlier error when the issue already shows this block
    batch_record.update(batch, _gh, primary_repo)
    if batch.get("issue_error"):
        return stop(f"the batch issue was not updated ({batch['issue_error']}); re-run to retry", 3)
    bad = _local_batch_mismatch(batch, receipt)
    if bad:
        return stop(f"the batch record {batch['path']} does not hold this landing: {bad}", 3)
    # The terminal state is written last, so every earlier stop resumes through the steps above.
    receipt["state"], receipt["reconcile"] = "reconciled", reconciled
    err = _write_local_receipt(receipt_path, receipt)
    if err:
        return stop(f"could not record the finished landing in {receipt_path} ({err}); re-run to retry", 3)
    if str(clone) in ((batch.get("sweep_inputs") or {}).get("command") or ""):
        log(f"Landing clone kept for the sweep command: {clone}")
    else:
        shutil.rmtree(workdir, ignore_errors=True)
    return _local_qa_exit(batch, base, reconciled)


def main():
    # GH-1475 (F12): a redirected log shows progress live instead of after a buffer fills.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(line_buffering=True)
    # GH-852: every child git (including the pre-push hook's and releases_app's) aborts an HTTP
    # transfer stalled below 1000 B/s for 120 s instead of waiting on a dead socket after a
    # wake. An operator's own values win.
    os.environ.setdefault("GIT_HTTP_LOW_SPEED_LIMIT", "1000")
    os.environ.setdefault("GIT_HTTP_LOW_SPEED_TIME", "120")
    parser = argparse.ArgumentParser(
        description="/merge-cleanup — Consolidate checkouts, sequence PRs, reconcile docs, and tear down safely."
    )
    # C: the primary is the coordinator of the attempt record and the target of every landing.
    # It is never inferred from the CWD — a disposable clone running this script would otherwise
    # mint its own record root and its own landing target.
    parser.add_argument("--primary", required=True, help="Path to the primary working repo (required; never inferred from the CWD)")
    parser.add_argument("--root", action="append", help="Root directory to search for checkouts")
    parser.add_argument("--prefix", default="", help="Filter checkouts by repo name substring")
    parser.add_argument("--exclude", action="append", default=[], help="Pattern or branch to exclude from checkout scan and teardown (never a PR filter; use --prs)")
    parser.add_argument("--prs", action="append", type=parse_pr_list, default=[], metavar="N[@SHA][,...]",
                        help="Allowlist of PRs to land (required for a merging --execute). The dry run pins their heads and "
                             "prints the same pins as N@sha; --execute lands only these, at those heads (GH-1226)")
    parser.add_argument("--slow-path-receipt", action="append", type=parse_slow_path_receipt, default=[], metavar="N@SHA",
                        help="GH-1903, opt-in and repeatable: land held Slow Path PR N past its sole 'hold: slow-path' label. "
                             "SHA is the full 40-hex head, equal to N's --prs pin; a PR comment must be a 'SHA-Bound Slow "
                             "Path Receipt' declaring `Head SHA: <SHA>`. The merge runs with the hold on and the label is "
                             "removed only after GitHub reads MERGED; a conflict hands off (no repair, no local rung)")
    parser.add_argument("--strategy", choices=["squash", "merge", "rebase"], default=None, help="PR merge strategy (default: project policy, otherwise squash)")
    parser.add_argument("--closes", metavar="N,M|none", default=None,
                        help="Required exact confirmation of ALL selected PR closing links; accepts numbers or owner/repo#N")
    parser.add_argument("--check-closers", metavar="BASE..CANDIDATE", default=None,
                        help="Read-only group-path check (GH-1785): with --prs N@<full-sha>,... report the closing keywords in the commit "
                             "messages of the frozen integration OID..final aggregate candidate OID against member closing links and --closes; "
                             "nonzero on an unintended closer or an unresolved input; writes nothing")
    parser.add_argument("--show-merge-policy", action="store_true", help="Print the effective project merge policy as JSON and exit without scanning or contacting GitHub")
    parser.add_argument("--scan-only", action="store_true", help="Only audit and list checkouts")
    parser.add_argument("--prs-only", action="store_true", help="Only list and sequence open PRs")
    parser.add_argument("--teardown-only", action="store_true", help="Only perform checkout teardown (skip PR merges)")
    parser.add_argument("--retire-published-pr", type=int, default=None, help="Retire only explicit checkouts recoverable from this fully published PR; never merge")
    parser.add_argument("--checkout", action="append", default=[], help="Exact absolute task-owned checkout path for --retire-published-pr (repeatable)")
    parser.add_argument("--reconcile-pr", type=int, default=0, help="Run post-merge reconcile on a specific PR number")
    parser.add_argument("--integration-branch", default="development", help="Branch PRs land on and the primary must be able to fast-forward (default: development)")
    parser.add_argument("--marker", action="store_true", help="Post status marker comments to linked canonical GitHub issues for active/incomplete checkouts")
    parser.add_argument("--allow-unready-primary", action="store_true", help="Explicitly defer primary-checkout cleanup and proceed even though the primary cannot receive the landing")
    parser.add_argument("--execute", action="store_true", help="Execute mutations (default is safe dry-run)")
    parser.add_argument("--resume", action="store_true", help="Continue a previous run: consult each PR's attempt record and skip one that is already parked (the live refresh stays authoritative — a PR whose repair resolved and now merges cleanly still lands)")
    parser.add_argument("--batch", metavar="ID", default="", help="Names one merge batch by its record name, e.g. batch-20261017T000000Z-41. With --record-sweep (required there): the QA-pending batch to record the verdict on (GH-1780). With --resume: adopt exactly this unfinished merge batch. Without it, --resume adopts only a batch that plans one of this run's queued PRs and refuses otherwise (GH-1757)")
    parser.add_argument("--backup-first", action="store_true", help="Back up and verify candidate clone folders before tearing them down")
    parser.add_argument("--backup-root", help="Directory where standardized clone backups are stored (defaults to <top_level_folder>/_backups)")
    parser.add_argument("--record-sweep", metavar="FILE", help="Record the post-merge regression-sweep verdict (first line `verdict: clean|findings|deferred`) on the QA-pending batch named by the required --batch ID, update its issue, and exit; nothing is scanned, merged or torn down. Without --batch it records nothing, lists the QA-pending batch ids and exits 2 (GH-1064, GH-1780)")
    parser.add_argument("--defer-to-promotion", action="store_true", help="With --record-sweep FILE --batch ID: FILE holds only the focused checks that ran, and the terminal `verdict: deferred` is composed from the batch's own sweep inputs around it (GH-1325). Refuses (exit 2, nothing stored) unless the batch's policy is `full_suite: promotion` with the full gate deferred, and FILE is non-empty and is not itself a verdict. Terminal closeout only: a batch still awaiting a covering hosted `clean` stays pending")
    parser.add_argument("--no-auto-sweep", action="store_true", help="Do not automatically run the post-merge QA sweep at batch conclusion; halt with exit 4 (QA pending) instead (GH-1383)")
    parser.add_argument("--landing-plan", choices=["direct", "group", "local"], default=None, help="Landing plan decision for queues of 3+ PRs: 'direct' sequential landing or 'group' candidate (GH-1066); 'local' (Forge only, GH-1383) lands 2+ pinned PRs as ordered merge commits in one fresh clone: one full suite, one push, one reconcile")
    parser.add_argument("--landing-reason", default="", help="Non-empty justification for the chosen --landing-plan (GH-1066)")
    parser.add_argument("--standalone", action="store_true",
                        help="Declare a repository WITHOUT the XYZ overlay (GH-1662): skip the ledger gate, post-merge "
                             "reconcile and B1 (a conflict hands off), scan only the primary's own-origin siblings; never "
                             "inferred from a missing file, refused if overlay files exist; pushes stay gated. See STANDALONE.md")
    parser.add_argument("--propose-groups", action="store_true",
                        help="Read-only (GH-1894): propose landing groups from the open PR queue (shared files outside the "
                             "ledger, dependencies, the landing forecast's fold) with the exact next commands; writes nothing")
    parser.add_argument("--plan", action="store_true",
                        help="Read-only (GH-1904): print every open PR with readiness facts and a mechanical verdict "
                             "(READY, NEEDS RULING, NOT READY, HOLD), the sequence, the pinned --prs line for READY PRs "
                             "and the group proposal with stable keys; writes nothing. See the merge-prepare skill")
    parser.add_argument("--publish", action="store_true",
                        help="With --plan (GH-1904): keep one open merge-plan issue current (create, adopt a hand-written "
                             "one, or update it and comment what changed); exit 6 lists the candidates when several are open")
    parser.add_argument("--plan-issue", type=int, default=None, metavar="N",
                        help="With --publish: the active merge plan issue when several are open; the others are closed "
                             "as superseded")
    parser.add_argument("--plan-format", choices=["md", "json"], default="md",
                        help="With --plan: Markdown (default) or one JSON value on stdout; diagnostics go to stderr")
    parser.add_argument("--build", action="store_true",
                        help="GH-1894, opt-in (\"group_build\": true in .merge-cleanup.json): fold an approved pinned group "
                             "(--prs N@sha,... --landing-plan group --landing-reason --closes --execute) into one gated "
                             "group/<slug> branch and open one aggregate PR; never merges")
    parser.add_argument("--group-name", metavar="SLUG", default=None,
                        help="With --build: the group/<SLUG> branch name ([a-z0-9][a-z0-9._-]{0,60}; default "
                             "<integration>-<yyyymmdd>-pr<first>-pr<last>)")

    args = parser.parse_args()
    # GH-1915: the post-merge wave_reconcile chain needs Python >= 3.10 (README floor). Refuse before any
    # fetch, GitHub call or merge, so a run never lands a PR it cannot reconcile. --standalone skips that chain.
    if sys.version_info < (3, 10) and not args.standalone:
        log_err(f"merge-cleanup needs Python >= 3.10 (the post-merge reconcile fails on older versions, after the "
                f"merge); this run is {sys.executable} {sys.version_info[0]}.{sys.version_info[1]}.{sys.version_info[2]}. "
                f"Put a Python >= 3.10 python3 first on PATH (for example "
                f"PATH=\"$HOME/.cache/xyz-forge-test-venv/bin:$PATH\") and re-run. Only --standalone runs on 3.9.")
        return 2
    if args.propose_groups and (args.execute or args.prs or args.landing_plan or args.build or args.resume or args.batch
                                or args.reconcile_pr or args.record_sweep or args.scan_only or args.prs_only
                                or args.teardown_only or args.retire_published_pr is not None
                                or args.check_closers is not None or args.marker or args.show_merge_policy or args.group_name):
        parser.error("--propose-groups is read-only; pass it with --primary (and optionally --integration-branch) only")
    if args.plan and (args.execute or args.prs or args.landing_plan or args.build or args.resume or args.batch
                      or args.reconcile_pr or args.record_sweep or args.scan_only or args.prs_only
                      or args.teardown_only or args.retire_published_pr is not None or args.checkout
                      or args.check_closers is not None or args.marker or args.show_merge_policy or args.group_name
                      or args.propose_groups):
        parser.error("--plan is read-only; pass it with --primary (and optionally --integration-branch, "
                     "--plan-format, --standalone) only")
    if args.publish and not args.plan:
        parser.error("--publish is only used with --plan")
    if args.defer_to_promotion and not args.record_sweep:
        parser.error("--defer-to-promotion is only used with --record-sweep FILE --batch ID (GH-1325)")
    if args.plan_issue is not None and not args.publish:
        parser.error("--plan-issue is only used with --plan --publish")
    if args.plan_format != "md" and not args.plan:
        parser.error("--plan-format is only used with --plan")
    if args.group_name and not args.build:
        parser.error("--group-name is only used with --build")
    if args.build:
        if (args.resume or args.batch or args.reconcile_pr or args.record_sweep or args.scan_only or args.prs_only
                or args.teardown_only or args.retire_published_pr is not None or args.checkout
                or args.check_closers is not None or args.show_merge_policy or args.standalone or args.allow_unready_primary or args.marker):
            parser.error("--build is its own mode; it cannot be combined with --resume, --batch, --reconcile-pr, "
                         "--record-sweep, --scan-only, --prs-only, --teardown-only, --retire-published-pr, "
                         "--check-closers, --show-merge-policy, --standalone, --allow-unready-primary or --marker")
        if (args.landing_plan != "group" or not args.landing_reason.strip() or not args.execute or args.closes is None
                or sum(len(g) for g in args.prs) < 2):
            parser.error("--build needs --landing-plan group, a non-empty --landing-reason, --execute, --closes and "
                         "--prs with 2+ entries")
    if args.landing_plan == "local" and _local_plan_conflicts(args):
        parser.error("--landing-plan local is its own mode (GH-1383); it cannot be combined with "
                     + ", ".join(_local_plan_conflicts(args)) + "; re-running the same command resumes it")

    global _REPAIR_HISTORY_ROOT
    off_pin, _REPAIR_HISTORY_ROOT = False, None
    if args.check_closers is not None:
        # GH-1785: read-only, so it runs before any pin check or writer dispatch and may point at the disposable
        # group clone that holds the candidate OID; an empty or combined invocation is refused here, never ignored.
        if (args.execute or args.resume or args.landing_plan or args.reconcile_pr or args.teardown_only or args.scan_only
                or args.prs_only or args.record_sweep or args.retire_published_pr is not None or args.checkout
                or args.batch or args.marker or args.backup_first or args.standalone or args.show_merge_policy
                or args.strategy or args.prefix or args.exclude):
            parser.error("--check-closers is read-only; pass it with --primary, --prs and --closes")
        return run_check_closers(Path(args.primary).expanduser().resolve(), args.check_closers,
                                 {n: sha for group in args.prs for n, sha in group}, args.closes)
    try:
        primary_repo = Path(args.primary).expanduser().resolve()
        ledger_merge.TOOL_FALLBACK_ROOT = primary_repo
        if args.plan:  # GH-1904: read-only, so it runs before the Jog primary guard and the merge-policy parse
            return run_plan(primary_repo, args.integration_branch, args.plan_format, args.standalone, args.publish,
                            args.plan_issue)
        policy_paths = ledger_merge.harness_paths_module(primary_repo)
        if policy_paths and hasattr(policy_paths, "primary_root"):
            try:
                pinned = policy_paths.primary_root(str(primary_repo))
            except (OSError, subprocess.CalledProcessError):
                # No origin identity to bind here; normal Phase 0 owns repository readiness.
                # Jog itself still refuses before any write without an explicit binding.
                pass
            except ValueError as exc:
                if "primary is not pinned" not in str(exc):
                    raise
            else:
                if str(primary_repo) != pinned:
                    # GH-1797: the pin guards writes (GH-1108). A run that can write (--execute, or
                    # --record-sweep, which updates the batch record and its issue) still refuses, and so
                    # does --marker in every mode; a plan-only dry run from a fresh clone warns and
                    # continues, persisting no selection.
                    if args.execute or args.record_sweep or args.marker:
                        raise ValueError(f"--primary differs from the pinned Jog primary: {pinned}")
                    log_warn(f"--primary differs from the pinned Jog primary: {pinned}; "
                             "a real run (--execute) would refuse here")
                    off_pin, _REPAIR_HISTORY_ROOT = True, Path(pinned)
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as exc:
        log_err(f"cannot resolve the primary path {args.primary!r}: {exc}")
        return 2
    if args.retire_published_pr is not None or args.checkout:
        if (not args.retire_published_pr or args.retire_published_pr <= 0 or not args.checkout
                or not Path(args.primary).expanduser().is_absolute()
                or args.root or args.prefix or args.exclude or args.prs or args.strategy or args.show_merge_policy
                or args.scan_only or args.prs_only or args.teardown_only or args.reconcile_pr
                or args.marker or args.allow_unready_primary or args.resume or args.backup_first or args.backup_root or args.record_sweep
                or args.no_auto_sweep or args.standalone or args.batch):
            parser.error("published retirement requires a positive PR, absolute --primary and --checkout path(s), without other workflow modes/overrides")
        return retire_published_checkouts(primary_repo, args.checkout, args.retire_published_pr,
                                         args.integration_branch, args.execute)
    if args.batch and (not (args.resume or args.record_sweep) or (args.resume and args.record_sweep)
                       or args.reconcile_pr or args.landing_plan == "group" or args.show_merge_policy
                       or args.scan_only or args.prs_only or args.teardown_only):
        # GH-1757/GH-1780: only --resume (adopt) and --record-sweep (record) act on an id; elsewhere it would be silently ignored.
        parser.error("--batch names the batch --resume adopts or --record-sweep records on; pass it with one of "
                     "them, not both, and not with --reconcile-pr, --landing-plan group, --show-merge-policy, --scan-only, --prs-only or --teardown-only")
    if args.record_sweep:
        return record_sweep(primary_repo, args.integration_branch, Path(args.record_sweep), args.batch,
                            args.defer_to_promotion)
    if args.standalone and args.reconcile_pr:
        parser.error("--standalone has no post-merge reconcile; --reconcile-pr is a Forge-overlay step")
    args.prs = {n: sha for group in args.prs for n, sha in group}
    args._pins = None
    args._slow_path = {}
    for num, sha in args.slow_path_receipt:
        if num not in args.prs:
            parser.error(f"--slow-path-receipt {num}@...: PR #{num} is not in --prs")
        if (args.prs[num] or "").lower() != sha:
            parser.error(f"--slow-path-receipt {num}@{sha[:10]}...: --prs must pin #{num} to that same full head SHA "
                         f"(--prs {num}@{sha})")
        args._slow_path[num] = sha
    if args._slow_path and (args.build or args.propose_groups):
        parser.error("--slow-path-receipt applies to a direct landing; a held PR never joins a group")
    _MERGED_THIS_RUN.clear()
    merging = args.execute and not (args.teardown_only or args.scan_only or args.prs_only) and args.reconcile_pr == 0
    if merging and not args.prs:
        # GH-1226: the PRs a run may land are bounded when it starts, never discovered at merge time.
        log_err("REFUSING to execute: a merging run needs --prs N[,N...] (the PRs you vetted in the dry run). "
                "--teardown-only, --scan-only, --prs-only and --reconcile-pr run without it.")
        return 2
    try:
        policy = resolve_merge_policy(primary_repo, args.strategy)
    except ValueError as exc:
        log_err(str(exc))
        return 2
    if args.show_merge_policy:
        print(json.dumps(policy))
        return 0
    if args.propose_groups:  # GH-1894: read-only, returns from here
        return run_propose_groups(primary_repo, args.integration_branch)
    if args.build:  # GH-1894: its own exclusive path; never falls through to ordinary merges
        return run_group_build(primary_repo, args, policy)
    if (args.landing_plan is None and policy.get("default_landing_plan") == "local" and merging
            and len(args.prs) >= 2 and not (args.resume or args.batch or args._slow_path)):
        clash = _local_plan_conflicts(args)  # the same exclusions as an explicit --landing-plan local
        if clash:
            log_err(f"REFUSING: the project's default_landing_plan is local, which cannot be combined with "
                    f"{', '.join(clash)}; pass --landing-plan direct to land these PRs directly. Nothing was cloned or pushed.")
            return 2
        log("Landing plan: local (the project's default_landing_plan; pass --landing-plan direct to override)")
        args.landing_plan = "local"
    if args.landing_plan == "local":  # GH-1383: its own exclusive path, like --build
        return run_local_landing(primary_repo, args, policy)
    log(f"Merge policy: preserve_commit_history={policy['preserve_commit_history']}; "
        f"strategy={policy['strategy']}; source={policy['source']}")
    if args.root:
        search_roots, sibling = [Path(r).expanduser().resolve() for r in args.root], None
        roots_line = "Scanned roots: " + ", ".join(str(r) for r in search_roots)
    elif args.standalone:
        search_roots, sibling, roots_line = standalone_scan_roots(primary_repo)
    else:
        search_roots, sibling, roots_line = default_scan_roots(primary_repo)
    dry_run = not args.execute

    log(f"Operating on primary repo: {primary_repo}")
    if dry_run:
        log("Running in SAFE DRY-RUN mode. Pass --execute to apply changes.")

    # GH-1662: prerequisites are named before anything is cloned, and before the early checkpoint below
    # (which can create a batch). The declaration is explicit and guarded; a missing file never implies it.
    lands = bool(args.prs) and not (args.scan_only or args.teardown_only or args.prs_only) and args.reconcile_pr == 0
    if args.standalone:
        found = standalone_overlay_found(primary_repo)
        if found:
            log_err("REFUSING --standalone: it declares a repository without the XYZ overlay, but the primary has "
                    + ", ".join(found) + ". Skipping the ledger gate and reconcile there would land PRs the ledger never "
                    "saw; run without --standalone (default mode).")
            return 2
        lines, hard = standalone_prerequisites(primary_repo)
        print("STANDALONE PREREQUISITES (--standalone: no XYZ overlay assumed)\n" + "\n".join(lines) + "\n")
        if hard and args.execute:
            log_err("REFUSING to execute: unmet standalone prerequisite(s): " + ", ".join(hard))
            return 2
        if lands or args.execute:
            why = ensure_tick_ignored(primary_repo, dry_run=dry_run)
            if why:
                log_err(f"REFUSING --standalone: {why}")
                return 2
    elif lands:
        for warning in default_mode_preflight(primary_repo):
            log_warn(f"PRE-FLIGHT: {warning}")

    # Upfront landing plan checkpoint for queues of 3+ PRs (GH-1066 / GH-1158 / Plan QA R1).
    # Refuse execution before ANY mutation (before prepare_primary_landing prunes REBASE_HEAD,
    # before scan_directories fetches refs/FETCH_HEAD, and before --marker comments or batch issue writes).
    checkpoint_eligible_prs: Optional[Set[int]] = None
    if merging:
        warn_gh_version_if_needed()
        try:
            early_prs = fetch_open_prs_with_retry(str(primary_repo))
        except FetchError as exc:
            log_err(f"PR discovery failed after {RETRY_ATTEMPTS} attempts: {exc} — refusing to continue; "
                    f"the queue cannot be verified empty")
            return 2
        args._pins = verify_selection(primary_repo, args.integration_branch, args.prs, early_prs)
        if args._pins is None:
            return 2
        active_early = [p for p in early_prs if int(p.get("number", 0)) in args._pins]
        early_ordered: List[Dict[str, Any]] = []
        if active_early:
            early_ordered, _, _ = toposort_prs(active_early, args.integration_branch)

        checkpoint_eligible_prs = {int(p["number"]) for p in early_ordered}

        if len(early_ordered) >= 3:
            origin = origin_url(primary_repo) or ""
            current_pr_nums = sorted(p["number"] for p in early_ordered)
            if args.resume and not args.landing_plan:
                existing_batch = batch_record.find_unfinished(primary_repo, origin, args.integration_branch, current_pr_nums)
                if existing_batch and isinstance(existing_batch.get("landing_plan"), dict):
                    lp = existing_batch["landing_plan"]
                    if sorted(lp.get("prs") or []) == current_pr_nums:
                        args.landing_plan = lp.get("decision")
                        args.landing_reason = lp.get("reason") or ""
                        log(f"Resumed merge batch has recorded landing plan: {args.landing_plan} ({args.landing_reason})")
            if args.batch and args.landing_plan == "group":  # GH-1757: a group plan never adopts by id
                log_err("REFUSING to execute: --batch cannot be combined with a group landing plan "
                        "(restored from the resumed batch); a group plan always opens its own batch.")
                return 2

            pr_list_str = ", ".join("#%s" % p["number"] for p in early_ordered)
            valid_plan = bool(args.landing_plan in ("direct", "group") and args.landing_reason and args.landing_reason.strip())
            if not valid_plan:
                print("\n" + "=" * 80)
                print("REFUSAL: LANDING PLAN DECISION REQUIRED (GH-1066)")
                print("=" * 80 + "\n")
                log_err(f"REFUSING to execute: {len(early_ordered)} PRs ready to merge ({pr_list_str}).")
                log_err("GH-1066 merge-group policy requires an explicit landing decision for queues of 3+ PRs.\n")
                print("Trade-offs to evaluate:")
                print("  • direct: Sequential landing on development. Best when PRs are small, independent,")
                print("            and have zero or low conflict risk. Each PR exercises the gate independently.")
                print("  • group:  Combine candidates into a single integration branch (staging/<topic> or group/<topic>),")
                print("            run preflight gates once on the combined tip, and land as a single merge.")
                print("            Best when PRs are cross-dependent, touch shared subsystems, or to minimize gate churn.\n")
                print("Guidance: See skills/2-daily/merge-cleanup/SKILL.md (GH-1066 section).\n")
                stored = (_read_selection(primary_repo, args.integration_branch) or {}).get("forecast")
                if isinstance(stored, dict):  # GH-1452: advice from the dry run; the decision stays yours
                    print(f"The dry run's landing forecast recommends: {stored.get('recommendation') or 'none'}"
                          f"{' in passes' if stored.get('passes') else ''} — {stored.get('reason', '')}")
                    for i, members in enumerate(stored.get("passes") or [], 1):  # GH-1470
                        print(f"  pass {i}: --prs {','.join(str(n) for n in members)}")
                    print()
                print("To proceed, re-run with:")
                print('  --landing-plan direct|group --landing-reason "<justification>"\n')
                return EXIT_LANDING_PLAN_REQUIRED

            args._forecast_cmp = forecast_comparison(
                primary_repo, args.integration_branch, args.landing_plan, args._pins,
                [int(p["number"]) for p in effective_sequence(early_prs, set(args._pins), args.integration_branch)])
            if args._forecast_cmp:
                log(f"Landing forecast (GH-1452): your decision '{args.landing_plan}' is "
                    f"{args._forecast_cmp['state']} against the dry run's recommendation "
                    f"({args._forecast_cmp['recommendation'] or 'none'})")
                if args._forecast_cmp["stale"]:
                    log_warn("landing forecast stale: " + "; ".join(args._forecast_cmp["stale_reasons"]))

            if args.landing_plan == "group":
                # GH-1785: check what the aggregate adds (each pinned member's commits over the integration tip)
                # before recording the group decision; a refusal records and publishes nothing.
                fetched = run_git(primary_repo, ["fetch", "--no-write-fetch-head", "-q", "origin"])
                for p in early_ordered:
                    refusal = (f"could not fetch origin: {fetched.stderr.strip()}" if fetched.returncode else
                               closing_keyword_refusal(primary_repo, f"refs/remotes/origin/{args.integration_branch}",
                                                       args._pins[int(p["number"])], p, confirmed=args.closes,
                                                       members=[int(m["number"]) for m in early_ordered]))
                    if refusal:
                        log_err(f"REFUSING the group plan: PR #{p['number']}: {refusal}; nothing was recorded")
                        return 2
                print("\n" + "=" * 80)
                print("GH-1066 GROUP LANDING CHECKLIST")
                print("=" * 80 + "\n")
                log(f"Landing decision recorded: GROUP ({args.landing_reason.strip()})")
                log(f"Target PRs ({len(early_ordered)}): {pr_list_str}")
                batch = batch_record.new(primary_repo, origin, args.integration_branch, early_ordered)
                batch_record.set_landing_plan(batch, "group", args.landing_reason.strip(), current_pr_nums,
                                              forecast=getattr(args, "_forecast_cmp", None))
                batch_record.set_allowlist(batch, args._pins)
                batch_record.create(batch, _gh, primary_repo, attempt_record.repo_slug(origin))
                if batch.get("issue_error"):
                    log_warn(f"merge-batch issue not created: {batch['issue_error']} — landing decision recorded locally at {batch['path']}")
                else:
                    log(f"Merge batch issue: {batch.get('issue_url') or batch['path']}")
                print("\nNext steps for GH-1066 group landing:")
                print(f"  1. Candidate Freeze: Create branch off origin/{args.integration_branch} (e.g. staging/<topic> or group/<topic>).")
                print("  2. Sequential Fold: Cherry-pick or merge candidate PRs into the group branch, preserving commit history.")
                print("  3. Adversarial Verification: Run gate suite and inspect diffs on the combined tip.")
                print("     Run: merge_cleanup.py --primary <checkout holding the candidate> --check-closers <frozen-integration-oid>..<final-candidate-oid> --prs N@<sha>,... --closes <confirmed-set|none>")
                print("     The member commits were checked above; this re-check covers commits the fold adds. It exits nonzero on a")
                print("     closure no member PR links; link it in a member PR description or reword the commit before either publication option.")
                print(f"  4. Single Landing: Open a single integration PR against {args.integration_branch} or merge directly.")
                print("  5. Closeout: Merge the integration PR and retire individual task worktrees with merge-cleanup.\n")
                log("Merge cleanup exiting cleanly (Exit 0) without remote merges or checkout teardown.")
                return 0

    # Phase 0: the primary on-disk checkout, before ANY other mode dispatches. It receives every
    # merge and runs every reconciliation, so its readiness is a precondition of the run, not a
    # detail discovered at merge time. This must stay above --reconcile-pr: that mode launches
    # governance writers straight into this tree, and used to do so with no verdict computed at
    # all (R1-F2).
    primary_landing = prepare_primary_landing(primary_repo, args)
    print("\n" + "=" * 80)
    print("PHASE 0: PRIMARY ON-DISK CHECKOUT")
    print("=" * 80 + "\n")
    print(format_primary_landing(primary_landing) + "\n")

    primary_checkout = None

    def finish_preview(code: int) -> int:
        if dry_run:
            findings = format_primary_findings(primary_landing)
            if findings:
                verdict = "READY" if primary_landing["landing_ready"] else "NOT READY; --execute would refuse without an override"
                print(f"Primary landing summary: {verdict}")
                print("\n".join(findings))
                if primary_checkout:
                    print(f"  refs to preserve (separate audit): {format_ref_count(primary_checkout)}")
        return code

    def _primary_blocks(action: str) -> bool:
        """True when `action` must be refused because the primary cannot receive it."""
        if primary_landing["landing_ready"] or args.allow_unready_primary or dry_run:
            return False
        log_err(f"REFUSING to {action}: the primary checkout cannot receive the landing.")
        for b in primary_landing["blockers"]:
            log_err(f"  - {b}")
        log_err("Fix the primary first, or pass --allow-unready-primary to proceed anyway.")
        return True

    # Reconcile specific PR directly if requested
    if args.reconcile_pr > 0:
        if _primary_blocks("reconcile"):
            return finish_preview(2)
        # GH-852: look up the hosted run by this PR's own head and merge commit, not the
        # primary's HEAD; a PR GitHub does not report as merged has nothing to reconcile.
        info = refresh_pr_with_retry(args.reconcile_pr, primary_repo)
        if info.get("error"):
            log_err(f"PR #{args.reconcile_pr}: cannot read its state — {info['error']}")
            return finish_preview(2)
        merge_oid = (info.get("mergeCommit") or {}).get("oid")
        if info.get("state") != "MERGED" or not merge_oid:
            log_err(f"PR #{args.reconcile_pr} is {info.get('state')}, not merged — nothing to reconcile")
            return finish_preview(2)
        if not run_post_merge_reconcile(
            args.reconcile_pr, primary_repo,
            integration_branch=args.integration_branch, dry_run=dry_run,
            pr_head=info.get("headRefOid"), merged_head=merge_oid,
        ):
            return finish_preview(2)
        if not dry_run and not commit_and_push_phase5_writes(
                args.reconcile_pr, primary_repo, args.integration_branch):
            return finish_preview(2)
        if not dry_run:
            if getattr(args, "standalone", False) is not True:  # GH-1726: reconciled just now, by this process
                prune_retained_scratch(primary_repo=primary_repo, integration_branch=args.integration_branch,
                                       reconciled={args.reconcile_pr})
            # GH-1475 (F8): a recovered PR counts as landed and reconciled in its unfinished batch.
            batch = batch_record.find_unfinished(primary_repo, origin_url(primary_repo) or "",
                                                 args.integration_branch, [args.reconcile_pr])
            if batch is not None:
                # Repair commits can change the PR's file set; refresh it so sweep inputs see them.
                batch_record.refresh_row(batch, args.reconcile_pr,
                                         _pr_files_live(args.reconcile_pr, primary_repo))
                batch_record.set_outcome(batch, args.reconcile_pr, status="merged",
                                         merge_oid=merge_oid, reconcile="ok")
                _sync_batch(batch, primary_repo)
                log(f"PR #{args.reconcile_pr}: recorded reconcile ok in batch {batch.get('issue_url') or batch['path']}")
                if batch_record.qa_pending(batch):
                    # A wrapper must not read 0 as Done while the batch still lacks a sweep verdict.
                    log("STATUS: landed, QA pending — record a verdict with --record-sweep <file> "
                        f"--batch {Path(batch['path']).stem} (batch: {batch.get('issue_url') or batch['path']})")
                    return 4
        return finish_preview(0)

    # Phase 1..3: Scan & Audit checkouts
    checkouts = scan_directories(search_roots, prefix_filter=args.prefix, primary_repo=primary_repo, excludes=args.exclude, integration_branch=args.integration_branch, sibling_root=sibling)
    print("\n" + "=" * 80)
    print(f"PHASE 1-3: CHECKOUT AUDIT & SAFETY STATUS ({len(checkouts)} found)")
    print("=" * 80 + "\n")
    print(roots_line + "\n")
    primary_checkout = next((c for c in checkouts if c["path"] == primary_landing["path"]), None)
    print(format_scan_table(checkouts, primary_landing) + "\n")

    summary = format_completion_and_followup_summary(checkouts)
    if summary:
        print(summary)

    if args.marker:
        print("=" * 80)
        print("CANONICAL GITHUB ISSUE STATUS MARKERS")
        print("=" * 80 + "\n")
        marked = 0
        for c in checkouts:
            issue_num = c.get("canonical_issue")
            if issue_num and c.get("disposition") != "PRIMARY_CHECKOUT":
                body = format_issue_marker_body(c)
                if post_issue_marker(primary_repo, issue_num, body, dry_run=dry_run):
                    marked += 1
        if marked == 0:
            log("No linked canonical issues found for candidate checkouts.")
        print()

    if args.scan_only:
        return finish_preview(0)

    # Phase 4: Open PR Sequencing
    # GH-623: discovery is retried on transient failures, and a FAILED discovery is never read
    # as an empty queue — an empty list and an error are different facts. Exhaustion exits 2
    # BEFORE Phase 6: rolling into teardown on a false "no PRs" would report success while the
    # queue was silently skipped.
    warn_gh_version_if_needed()
    try:
        prs = fetch_open_prs_with_retry(str(primary_repo))
    except FetchError as exc:
        log_err(f"PR discovery failed after {RETRY_ATTEMPTS} attempts: {exc} — refusing to continue; "
                f"the queue cannot be verified empty")
        return finish_preview(2)
    # Stacked-dependent retargeting keeps seeing every open PR, listed or not: it protects an
    # unlisted PR whose base branch a listed landing deletes (GH-1226 keeps this deliberately).
    args._open_prs_for_stacks = list(prs)
    ordered_prs: List[Dict[str, Any]] = []
    listed_deferred: Set[int] = set()  # GH-1226: listed PRs that will not reach Phase 5 this run
    if checkpoint_eligible_prs is not None:
        # GH-1226: a pinned PR that closed or merged between the startup verification and this second
        # discovery never reaches Phase 5; that is not a landing, so the run must not report success.
        for n in sorted(checkpoint_eligible_prs - {int(p.get("number", 0)) for p in prs}):
            log_err(f"PR #{n}: pinned but no longer open at Phase 4 discovery; not landed by this run")
            listed_deferred.add(n)
    if dry_run and args.prs and not (args.scan_only or args.teardown_only) and args.reconcile_pr == 0:
        # GH-1452: with 3+ listed PRs, compute the landing forecast now and publish it in the one pin
        # snapshot. The queue is the one Phase 4 will land: every open PR sorted, then deferrals applied.
        forecast = None
        listed_found, listed_problems = _listed_open(list(args.prs), prs)
        if not listed_problems:
            listed_order = effective_sequence(prs, set(listed_found), args.integration_branch)
            if len(listed_order) >= 3:
                warn_git_version_if_needed()
                forecast = build_landing_forecast(primary_repo, args.integration_branch, listed_order,
                                                  **({"standalone": True} if args.standalone else {}))
        args._forecast = forecast
        if not pin_selection(primary_repo, args.integration_branch, args.prs, prs, forecast=forecast,
                             persist=not off_pin):
            return finish_preview(2)
        jog_warning = jog_primary_precondition(primary_repo, [p for p in prs if int(p.get("number", 0)) in args.prs])
        if jog_warning:
            log_warn(jog_warning)
        for warning in preflight_warnings(primary_repo):
            log_warn(f"PRE-FLIGHT: {warning}")
    if prs and not args.prs:
        log("Preview of every open PR: a merging --execute lands only the PRs named with --prs (GH-1226).")
    # GH-1226: sequence every open PR (dependency edges need them all), then keep only the allowlist.
    # Under --execute that is the pinned set (checkpoint_eligible_prs); a dry run uses --prs as given.
    eligible = checkpoint_eligible_prs if checkpoint_eligible_prs is not None else (set(args.prs) or None)
    if prs:
        all_ordered, _, warnings = toposort_prs(prs, args.integration_branch)
        if eligible is not None:
            # Transitive propagation: any retained PR depending on a deferred PR must also be deferred
            deferred_set = deferred_closure(all_ordered, eligible)

            for p in all_ordered:
                p_num = int(p["number"])
                if p_num in deferred_set:
                    if args.prs and p_num not in args.prs:
                        log(f"PR #{p_num}: not in --prs; not sequenced")
                    elif p_num not in eligible:
                        log(f"PR #{p_num}: opened after landing checkpoint; deferred to next run")
                    else:
                        hard_deps = [d for d in (p.get("_hard_deps") or []) if d in deferred_set]
                        deps_str = ", ".join(f"#{d}" for d in hard_deps)
                        log(f"PR #{p_num}: depends on deferred prerequisite ({deps_str}); deferred to next run")
                        if p_num in args.prs:
                            listed_deferred.add(p_num)

            ordered_prs = hard_ordered([p for p in all_ordered if int(p["number"]) not in deferred_set])
        else:
            ordered_prs = hard_ordered(all_ordered)

        if merging and getattr(args, "_forecast_cmp", None) is not None and args.landing_plan in ("direct", "group"):
            # GH-1452: the comparison made at the early checkpoint is refreshed against the queue that
            # will actually land, so a sequence that changed on discovery shows as stale before any merge.
            args._forecast_cmp = forecast_comparison(primary_repo, args.integration_branch, args.landing_plan,
                                                     args._pins, [int(p["number"]) for p in ordered_prs])

        print("=" * 80)
        print(f"PHASE 4: TOPOLOGICAL PR SEQUENCE ({len(ordered_prs)} open PRs)")
        print("=" * 80 + "\n")
        print(format_pr_table(ordered_prs) + "\n")
        if not primary_landing["landing_ready"]:
            log_warn(
                "This sequence is NOT executable as things stand: the primary checkout cannot "
                "receive the landing (see PHASE 0). --execute would refuse."
            )
        if warnings:
            print("Ordering Notes:")
            for w in warnings:
                print(f"  - {w}")
            print()
        if len(ordered_prs) >= 3:
            print("=" * 80)
            print("LANDING PLAN DECISION (GH-1066)")
            print("=" * 80 + "\n")
            dry_forecast = getattr(args, "_forecast", None)
            if dry_forecast:  # GH-1452: planning-time evidence; the decision and its reason stay the operator's
                print(format_landing_forecast(dry_forecast, args.integration_branch, inline_pins=off_pin) + "\n")
                if dry_forecast.get("passes"):  # GH-1470: `direct` run once per pass, each with its own --prs
                    print("Forecast advice, not a decision. To act on it, run --execute once per pass with that pass's\n"
                          "--prs list. A pass of 3 or more PRs needs your own reason:\n"
                          "  --landing-plan direct --landing-reason \"<your reason>\"\n")
                elif dry_forecast.get("recommendation"):
                    print(f"Forecast advice, not a decision. To act on it at --execute, state your own reason:\n"
                          f"  --landing-plan {dry_forecast['recommendation']} --landing-reason \"<your reason>\"\n")
            if args.landing_plan:
                print(f"Plan: {args.landing_plan.upper()}")
                print(f"Reason: {args.landing_reason.strip() or '—'}")
            else:
                print(f"Queue holds {len(ordered_prs)} PRs. GH-1066 requires an explicit decision under --execute:")
                print("  --landing-plan direct|group --landing-reason \"<justification>\"")
                print("  • direct: Sequential landing on development (best for small/independent PRs).")
                print("  • group:  Combine candidates into a single integration branch to minimize gate churn.")
                print("See skills/2-daily/merge-cleanup/SKILL.md for guidance.")
            print()
    else:
        log("No open PRs found for this repository.")

    if args.prs_only:
        return finish_preview(0)

    # Phase 5: Execute Merges & Post-Merge Reconciliation (if not teardown-only)
    # Gate on Phase 0. Merging is remote and effectively irreversible; landing into a tree that
    # cannot fast-forward leaves the repo half-landed with reconciliation unrun. Refuse first.
    if not args.teardown_only and ordered_prs and args.execute:
        # The Phase 0 verdict above was computed against whatever origin/* this clone had cached.
        # Re-establish it against the live remote before the first irreversible merge (R1-F1).
        log("Refreshing remote refs before the first merge, then re-checking the primary...")
        # GH-623: transient failures are retried (bounded) first. Exhaustion keeps today's
        # refusal — merging on a stale Phase 0 verdict is the pinned hazard (R2-1) — and the
        # existing --allow-unready-primary override still applies unchanged.
        fetched = _retry_call(lambda: _net_git(primary_repo, ["fetch", "origin", args.integration_branch]),
                              "pre-merge refresh")
        if fetched.returncode != 0 and not args.allow_unready_primary:
            # Re-checking against the SAME cached origin/* the fetch failed to refresh would
            # certify stale evidence as current. Refuse instead (R2-1).
            log_err(
                f"REFUSING to merge: could not refresh origin/{args.integration_branch} — "
                f"{fetched.stderr.strip() or 'git fetch failed'}"
            )
            log_err("Phase 0's verdict is based on cached refs that may no longer match the remote.")
            log_err("Fix the remote access, or pass --allow-unready-primary to proceed on stale evidence.")
            return 2
        primary_landing = prepare_primary_landing(primary_repo, args)
        print(format_primary_landing(primary_landing) + "\n")
        # R2-2: the branch Phase 0 checked must be the branch these PRs actually land on. A PR
        # based elsewhere would merge into a tree whose readiness was never established.
        sequenced_heads = {pr.get("headRefName") for pr in ordered_prs if pr.get("headRefName")}
        mismatched = [pr for pr in ordered_prs
                      if (pr.get("baseRefName") or "") != args.integration_branch
                      and (pr.get("baseRefName") or "") not in sequenced_heads]
        if mismatched:
            log_err(f"REFUSING to merge: {len(mismatched)} PR(s) do not target '{args.integration_branch}':")
            for pr in mismatched:
                log_err(f"  - #{pr['number']} targets '{pr.get('baseRefName') or 'unknown'}'")
            log_err("Phase 0 only vouches for the selected integration branch.")
            log_err("Re-run with --integration-branch <their base>, or exclude them.")
            return 2

    # GH-595: executing cleanup is one operation, even when there are no PRs or the caller chose
    # teardown-only. The operator — not the skill — owns any decision to leave the primary
    # unready. Refuse before the first Phase 5/6 mutation unless that deferral is explicit.
    if _primary_blocks("execute cleanup"):
        return 2

    if not args.teardown_only and ordered_prs and args.execute and len(ordered_prs) >= 3:
        valid_plan = bool(args.landing_plan in ("direct", "group") and args.landing_reason and args.landing_reason.strip())
        if not valid_plan:
            log_err(f"REFUSING to execute: queue holds {len(ordered_prs)} PRs without a valid landing plan.")
            return EXIT_LANDING_PLAN_REQUIRED

    try:
        batch = select_batch(primary_repo, args, ordered_prs)
    except BatchRefused as exc:
        log_err(str(exc))
        return 2
    own_batch = batch
    if not args.teardown_only and ordered_prs:
        print("=" * 80)
        print("PHASE 5: EXECUTING PR MERGES & RECONCILIATION")
        print("=" * 80 + "\n")
        rc = land_prs(ordered_prs, primary_repo, args, dry_run, batch=batch)
        stray = sorted(_MERGED_THIS_RUN - set(args.prs))
        if stray:
            log_err("ASSERTION FAILED: merged PR(s) outside --prs: " + ", ".join(f"#{n}" for n in stray))
            return 2
        if _MERGED_THIS_RUN:
            log("Merged set ⊆ --prs: " + ", ".join(f"#{n}" for n in sorted(_MERGED_THIS_RUN))
                + " within " + ", ".join(f"#{n}" for n in sorted(args.prs)))
        if rc != 0:
            log_err("Phase 5 stopped; teardown and symlink pruning are NOT run after a failed landing.")
            return finish_preview(rc)
    if args.execute and not args.teardown_only and listed_deferred:
        # GH-1226: a listed PR that never reached Phase 5 did not land; that is exit 3, not success.
        log_err("Listed PR(s) not landed by this run (closed since the pin check, or held by an unlisted "
                "hard dependency): " + ", ".join(f"#{n}" for n in sorted(listed_deferred)))
        return 3

    # Phase 6: Safe Teardown
    print("=" * 80)
    print("PHASE 6: SAFE TEARDOWN & RECOVERY PRUNING")
    print("=" * 80 + "\n")
    # A.5: the scan above is display. Every non-exempt checkout is inspected AGAIN, after a
    # fresh fetch, and only that verdict is acted on.
    log("Re-inspecting every non-exempt checkout before teardown...")
    fresh = refresh_for_teardown(checkouts, primary_repo, excludes=args.exclude, integration_branch=args.integration_branch)
    removable = [c for c in fresh if c["disposition"] in ("SAFE_REMOVE_WORKTREE", "SAFE_REMOVE_CLONE")]
    phase6_failures = 0
    if not removable:
        log("No candidate checkouts qualify for safe removal (all are preserved or active).")
    else:
        if args.backup_first:
            from backup_clones import build_backup_layout
            backup_root = Path(args.backup_root).resolve() if args.backup_root else primary_repo.parent / "_backups"
            log(f"Backing up {len(removable)} candidate checkout(s) to {backup_root} before teardown...")
            backup_candidates = [Path(c["path"]).resolve() for c in removable]
            backup_res = build_backup_layout(
                clones=backup_candidates,
                backup_root=backup_root,
                repo_name=primary_repo.name,
                dry_run=dry_run,
            )
            if not dry_run and not backup_res["all_verified"]:
                unverified_names = [c["clone"] for c in backup_res["clones"] if not c["verified"]]
                log_err(f"Clone backup verification failed for {len(unverified_names)} checkout(s): {', '.join(unverified_names)}; preserving from teardown.")
                phase6_failures += 1
            verified_paths = {c["path"] for c in backup_res["clones"] if c["verified"]}
            removable = [c for c in removable if str(Path(c["path"]).resolve()) in verified_paths or c["path"] in verified_paths]
            log(f"Backup complete: {len(removable)} checkout(s) verified safe for teardown. Run dir: {backup_res['run_dir']}")

        for c in removable:
            ok = teardown_checkout(c, dry_run=dry_run, safe_roots=primary_safe_roots(primary_repo), primary=primary_repo)
            if not ok:
                phase6_failures += 1

    # Prune dangling symlinks
    prune_dangling_skill_symlinks(dry_run=dry_run)
    print("\n" + "=" * 80)
    if phase6_failures > 0 and not dry_run:
        log_err(f"Phase 6 completed with {phase6_failures} teardown or backup failure(s).")
        return 2

    if args.execute and (batch is None or not batch_record.qa_pending(batch)):
        # GH-1140/#1084: QA debt is owed by the newest pending batch for this repo + integration
        # even when this run did not adopt it — a plain rerun without --resume, a one-PR queue,
        # a teardown-only execute, or a newer batch with no landings of its own. Surfacing the
        # status never adopts the batch; continuing it still requires --resume.
        pending = batch_record.find_unfinished(primary_repo, origin_url(primary_repo) or "",
                                               args.integration_branch, [], need_qa=True)
        if pending is not None:
            batch = pending
    if batch is not None and batch_record.qa_pending(batch):
        # GH-1064: landed, but no recorded sweep verdict covers these landings yet.
        where = batch.get("issue_url") or batch["path"]
        inputs = batch.get("sweep_inputs") or {}
        cmd = inputs.get("command") or ""
        deferred = inputs.get("deferred", False)
        # GH-1383: On by default when executing with an executable local sweep command.
        # Can be opted out via --no-auto-sweep or deferred when full suite is deferred to promotion dispatch.
        # GH-1757: only for THIS run's batch — a surfaced batch is reported, never swept or recorded.
        mine = own_batch is not None and batch.get("path") == own_batch.get("path")
        if args.execute and not mine:
            log_warn(f"QA-pending batch {where} is not this run's batch; auto-sweep skipped (GH-1757)")
        if (mine and args.execute and not getattr(args, "no_auto_sweep", False)
                and cmd and not deferred and not cmd.startswith("gh workflow run")):
            rc = run_auto_sweep(primary_repo, batch, cmd)
            if rc == 0:
                log("Merge cleanup run complete with clean post-merge QA sweep.")
                return 0
            else:
                log_err(f"STATUS: landed, QA sweep reported findings (batch: {where})")
                return 4

        if mine:
            log(f"STATUS: landed, QA pending — record a verdict with --record-sweep <file> "
                f"--batch {Path(batch['path']).stem} (batch: {where})")
        else:  # GH-1780: surfaced QA debt is not this run's batch; its id is not this run's verdict target
            log(f"STATUS: landed, QA pending in a batch this run did not adopt (batch: {where}, "
                f"id {Path(batch['path']).stem}); a verdict written for it must cover ITS landings: "
                f"--record-sweep <file> --batch {Path(batch['path']).stem}")
        log(f"  sweep: {cmd or batch_record.NO_SWEEP_COMMAND}")
        return 4
    log("Merge cleanup run complete.")
    return finish_preview(0)


class BatchRefused(Exception):
    """GH-1757: --resume would adopt a merge batch this run neither queued nor was given."""


def select_batch(primary_repo: Path, args, ordered_prs: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """GH-1064: continue the unfinished batch on --resume, else open a new one when an executing
    queue holds 2+ PRs. Runs before the first merge. GH-1757: --resume adopts only the batch named
    by --batch, or one that plans a PR in this run's effective queue; any other unfinished batch
    (an empty queue included) raises BatchRefused instead of being extended and written."""
    if not args.execute or args.teardown_only:
        return None
    origin = origin_url(primary_repo) or ""
    if args.resume:
        nums = [pr["number"] for pr in ordered_prs]
        if args.batch:
            batch = next((r for r in batch_record.unfinished_batches(primary_repo, origin, args.integration_branch)
                          if batch_record.is_batch(r, args.batch)), None)
            if batch is None:
                raise BatchRefused(f"REFUSING to resume: no unfinished merge batch '{args.batch}' for this "
                                   f"repository and {args.integration_branch} (GH-1757).")
        else:
            batch = batch_record.find_unfinished(primary_repo, origin, args.integration_branch, nums) if nums else None
            other = None if batch else batch_record.find_unfinished(primary_repo, origin, args.integration_branch, [])
            if other is not None:
                where = other.get("issue_url") or other["path"]
                raise BatchRefused(
                    f"REFUSING to resume: unfinished merge batch {where} plans none of this run's queued PRs "
                    f"({', '.join(f'#{n}' for n in nums) or 'queue is empty'}), so it is not this run's batch "
                    f"(GH-1757). Pass --batch {Path(other['path']).stem} to continue it, or drop --resume.")
        if batch is not None:
            batch_record.extend(batch, ordered_prs)
            if args.landing_plan:
                batch_record.set_landing_plan(batch, args.landing_plan, args.landing_reason,
                                              [pr["number"] for pr in ordered_prs],
                                              forecast=getattr(args, "_forecast_cmp", None))
            if args._pins:
                batch_record.set_allowlist(batch, args._pins)
            log(f"Resuming merge batch {batch.get('issue_url') or batch['path']}")
            return batch
    if len(ordered_prs) < 2:
        return None
    batch = batch_record.new(primary_repo, origin, args.integration_branch, ordered_prs)
    if args.landing_plan:
        batch_record.set_landing_plan(batch, args.landing_plan, args.landing_reason,
                                      [pr["number"] for pr in ordered_prs],
                                      forecast=getattr(args, "_forecast_cmp", None))
    if args._pins:
        batch_record.set_allowlist(batch, args._pins)
    batch_record.create(batch, _gh, primary_repo, attempt_record.repo_slug(origin))
    if batch.get("issue_error"):
        log_warn(f"merge-batch issue not created: {batch['issue_error']} — landing continues; "
                 f"the record is at {batch['path']}")
    else:
        log(f"Merge batch issue: {batch['issue_url']}")
    return batch


DEFAULT_SWEEP_TIMEOUT_S = 900  # 15 minutes max for post-merge automated QA sweep


def run_auto_sweep(primary_repo: Path, batch: Dict[str, Any], command: str,
                   timeout: int = DEFAULT_SWEEP_TIMEOUT_S) -> int:
    """GH-1383: execute the batch regression sweep command in a throwaway clone and record the verdict."""
    log("Auto-executing post-merge QA regression sweep...")
    log(f"  Command: {command}")
    # batch_record prints its own guarded clone prefix. Reuse isolation once, without
    # weakening that guard or injecting cleanup; arbitrary policy commands get it too.
    prefix = (f'T=$(mktemp -d) && git clone --no-local {shlex.quote(str(primary_repo))} '
              '"$T" && cd "$T" && ')
    check_cmd = command[len(prefix):] if command.startswith(prefix) else command
    try:
        rc, stdout, stderr = run_isolated_check(primary_repo, check_cmd, timeout)

    except subprocess.TimeoutExpired as exc:
        log_err(f"❌ Auto-executed post-merge QA sweep TIMED OUT after {timeout}s")
        output = exc.output or exc.stdout or ""
        stdout_tail = output[-1500:] if isinstance(output, str) else ""
        stderr_tail = (exc.stderr or "")[-1500:] if isinstance(exc.stderr, str) else ""
        err_tail = stderr_tail or stdout_tail or f"Command timed out after {timeout}s"
        verdict = f"verdict: findings\n- [ ] Post-merge regression sweep timed out after {timeout}s:\n\nCommand: `{command}`\n\n```\n{err_tail}\n```"
        ok, msg = batch_record.record_verdict(batch, verdict)
        if not ok:
            log_err(f"Could not record timeout verdict: {msg}")
        batch_record.update(batch, _gh, primary_repo)
        return 4
    except OSError as exc:
        log_err(f"❌ Auto-executed post-merge QA sweep failed to launch: {exc}")
        verdict = f"verdict: findings\n- [ ] Post-merge regression sweep failed to execute ({exc}):\n\nCommand: `{command}`"
        ok, msg = batch_record.record_verdict(batch, verdict)
        if not ok:
            log_err(f"Could not record launch failure verdict: {msg}")
        batch_record.update(batch, _gh, primary_repo)
        return 4

    if rc == 0:
        log("✅ Auto-executed post-merge QA sweep passed.")
        stdout_tail = (stdout.strip() or stderr.strip())[-1500:]
        verdict = f"verdict: clean\nAuto-executed post-merge sweep passed.\nCommand: `{command}`\n\n```\n{stdout_tail}\n```"
        ok, msg = batch_record.record_verdict(batch, verdict)
        if not ok:
            log_err(f"Could not record clean verdict: {msg}")
            return 4
        batch_record.update(batch, _gh, primary_repo)
        return 0
    else:
        log_err(f"❌ Auto-executed post-merge QA sweep FAILED (exit {rc})")
        err_tail = (stderr.strip() or stdout.strip())[-2000:]
        verdict = f"verdict: findings\n- [ ] Post-merge regression sweep failed with exit code {rc}:\n\nCommand: `{command}`\n\n```\n{err_tail}\n```"
        ok, msg = batch_record.record_verdict(batch, verdict)
        if not ok:
            log_err(f"Could not record findings verdict: {msg}")
        batch_record.update(batch, _gh, primary_repo)
        return 4


def record_sweep(primary_repo: Path, integration: str, verdict_file: Path, batch_id: str = "",
                 defer: bool = False) -> int:
    """GH-1064 --record-sweep: store the caller's sweep verdict on the QA-pending batch named by
    --batch. GH-1780: never the newest one by default; that may belong to another run.
    GH-1325 `defer`: the file holds only the caller's focused checks; the terminal `deferred` verdict is
    composed from the batch's sweep inputs after the same named-batch and QA-pending refusals."""
    origin = origin_url(primary_repo) or ""
    pending = [r for r in batch_record.unfinished_batches(primary_repo, origin, integration) if batch_record.qa_pending(r)]
    listing = "".join(f"\n  {Path(r['path']).stem}  {r.get('issue_url') or '(no issue)'}  "
                      f"landed {', '.join('#%d' % n for n in batch_record.landed(r))}" for r in pending)
    if not batch_id:
        log_err("REFUSING to record: --record-sweep needs --batch <id> naming the batch this verdict covers (GH-1780). "
                + (f"QA-pending batches for {integration}:{listing}" if pending
                   else f"No merge batch has QA pending for {primary_repo} on '{integration}'."))
        return 2
    named = next((r for r in batch_record.all_batches(primary_repo, origin, integration)
                  if batch_record.is_batch(r, batch_id)), None)
    if named is None:
        log_err(f"REFUSING to record: no merge batch '{batch_id}' for {primary_repo} on '{integration}' (GH-1780)."
                + (f" QA-pending batches:{listing}" if pending else ""))
        return 2
    if not batch_record.qa_pending(named):
        log_err(f"REFUSING to record: merge batch '{batch_id}' is not QA pending (nothing landed in it lacks a "
                f"recorded verdict) (GH-1780)." + (f" QA-pending batches:{listing}" if pending else ""))
        return 2
    batch = named
    try:
        text = verdict_file.read_text()
    except OSError as exc:
        log_err(f"cannot read {verdict_file}: {exc}")
        return 2
    if defer:
        ok, text = batch_record.deferred_verdict_text(batch, text)
        if not ok:
            log_err(f"verdict not recorded: {text}")
            return 2
    ok, msg = batch_record.record_verdict(batch, text)
    if not ok:
        log_err(f"verdict not recorded: {msg}")
        return 2
    batch_record.update(batch, _gh, primary_repo)
    log(msg + (f" ({batch['issue_url']})" if batch.get("issue_url") else ""))
    if batch.get("issue_error"):
        log_warn(f"merge-batch issue: {batch['issue_error']}")
    # GH-1475 (F8): name the right recovery per remaining PR; a merged PR is reconciled, not re-run.
    unreconciled, open_rows = [], 0
    for row in batch["planned"]:
        o = batch["outcomes"].get(str(row["pr"]), {})
        if batch_record.row_done(o):
            continue
        if o.get("status") == "merged":
            unreconciled.append(row["pr"])
        else:
            open_rows += 1
    for n in unreconciled:
        log(f"PR #{n} landed but is not reconciled: recover with --reconcile-pr {n} --execute.")
    if open_rows:
        log("Planned PRs remain: continue with --resume --execute.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
