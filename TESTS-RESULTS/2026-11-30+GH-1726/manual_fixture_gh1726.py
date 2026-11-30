#!/usr/bin/env python3
"""GH-1726 manual evidence (GH-831: not a test, not registered in validate.sh).

Drives the REAL merge_cleanup.py functions against throwaway git fixtures and prints one
`CONTROL <id> PASS|FAIL <detail>` line per control. Run it against the base scripts (expect the
fix controls to FAIL = red) and against the candidate scripts (expect all PASS = green):

    python3 manual_fixture_gh1726.py --scripts <dir with merge_cleanup.py + scan_clones.py>

Only the process scan (`pgrep`) and the PR lookup are stubbed: `pgrep` because this script may run
beside a real merge-cleanup, and `gh` with a fake binary that serves a canned `pr view` JSON.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--scripts", required=True)
SCRIPTS = Path(ap.parse_args().scripts).resolve()
ROOT = Path(tempfile.mkdtemp(prefix="gh1726-fixture-", dir=os.environ.get("FIXTURE_TMP") or None)).resolve()
for k, v in (("GIT_AUTHOR_NAME", "fx"), ("GIT_AUTHOR_EMAIL", "fx@local"),
             ("GIT_COMMITTER_NAME", "fx"), ("GIT_COMMITTER_EMAIL", "fx@local")):
    os.environ[k] = v
FAKE_GH = ROOT / "fake-gh"
FAKE_GH.write_text('#!/bin/sh\nf="$FAKE_GH_DIR/pr-$3.json"\n'
                   '[ "$1" = pr ] && [ "$2" = view ] && [ -f "$f" ] && { cat "$f"; exit 0; }\n'
                   'echo "no fixture" >&2; exit 1\n')
FAKE_GH.chmod(0o755)
sys.path.insert(0, str(SCRIPTS))
import merge_cleanup as mc  # noqa: E402
import scan_clones  # noqa: E402

os.environ[scan_clones.GH_BIN_ENV] = str(FAKE_GH)
mc._other_merge_cleanup_running = lambda: False
mc.gate_unwired_reason = lambda clone, install=False: ""
CANON = "https://github.com/acme/widget.git"
RESULTS = []


def git(cwd, *a, check=True):
    r = subprocess.run(["git", *a], cwd=str(cwd), capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"git {a} in {cwd}: {r.stderr}")
    return r.stdout.strip()


def commit(repo, name):
    (Path(repo) / name).write_text(name)
    git(repo, "add", name)
    git(repo, "commit", "-q", "-m", name)
    return git(repo, "rev-parse", "HEAD")


def control(cid, ok, detail=""):
    RESULTS.append(ok)
    print(f"CONTROL {cid} {'PASS' if ok else 'FAIL'} {detail}")


def attempt(cid, fn):
    """A control that touches a function the base lacks reports FAIL (feature absent), not a crash."""
    try:
        ok, detail = fn()
    except (AttributeError, TypeError) as exc:
        ok, detail = False, f"feature absent on these scripts: {exc}"
    control(cid, ok, detail)


def arena(name):
    """A private temp root, so prune_retained_scratch only ever lists this control's holders."""
    d = ROOT / name
    d.mkdir()
    tempfile.tempdir = str(d)
    return d


def make_origin(base):
    """Bare origin with development (c0) and a PR branch `feat` (h1); returns (bare, c0, h1)."""
    seed = base / "seed"
    git(base, "init", "-q", "-b", "development", str(seed))
    c0 = commit(seed, "c0")
    git(seed, "checkout", "-q", "-b", "feat")
    h1 = commit(seed, "h1")
    git(seed, "checkout", "-q", "development")
    bare = base / "origin.git"
    git(base, "clone", "-q", "--bare", str(seed), str(bare))
    return bare, c0, h1


def landing(holder, bare, n, head, tag="abcdefgh"):
    """holder/pr-N-<sha8>-<tag>/repo: a full clone detached at the PR head, like prepare_landing_clone."""
    d = holder / f"pr-{n}-{head[:8]}-{tag}"
    d.mkdir()
    repo = d / "repo"
    git(holder, "clone", "-q", str(bare), str(repo))
    git(repo, "checkout", "-q", "--detach", head)
    return repo


def holder_dir(arena_dir):
    return Path(tempfile.mkdtemp(prefix="merge-cleanup-", dir=str(arena_dir))).resolve()


def backdate(path, hours=2):
    t = time.time() - hours * 3600
    os.utime(path, (t, t))


def prune(arena_dir, keep="0", **kw):
    os.environ[mc.KEEP_SCRATCH_ENV] = keep
    tempfile.tempdir = str(arena_dir)
    mc.prune_retained_scratch(**kw)


# ---------------------------------------------------------------- merged fast path ---------------

def fast_fixture(name, *, state="MERGED", base="development", url=None, head_override=None,
                 child_origin=CANON, ancestor=True, pr=7, with_json=True, unpushed=False,
                 untracked=False, with_verify=False):
    a = arena(name)
    bare, c0, h1 = make_origin(a)
    primary = a / "primary"
    git(a, "clone", "-q", str(bare), str(primary))
    git(primary, "remote", "set-url", "origin", CANON)
    m = commit(primary, "squash-merge")
    git(primary, "update-ref", "refs/remotes/origin/development", m if ancestor else c0)
    holder = holder_dir(a)
    child = landing(holder, bare, pr, h1)
    git(child, "remote", "set-url", "origin", child_origin)
    if unpushed:
        commit(child, "repair")
    if untracked:
        (child / "scratch.txt").write_text("x")
    if with_verify:
        v = holder / f"verify-{h1[:8]}"
        git(holder, "clone", "-q", str(bare), str(v))
    gh_dir = a / "gh"
    gh_dir.mkdir()
    os.environ["FAKE_GH_DIR"] = str(gh_dir)
    if with_json:
        (gh_dir / f"pr-{pr}.json").write_text(json.dumps({
            "number": pr, "state": state, "isDraft": False, "title": "t", "body": "", "mergeable": "UNKNOWN",
            "headRefOid": head_override or h1, "headRefName": "feat", "baseRefName": base, "labels": [],
            "mergeCommit": {"oid": m}, "url": url or f"https://github.com/acme/widget/pull/{pr}"}))
    return a, primary, holder, child


def fast(name, expect_removed, reconciled=None, hold=None, **kw):
    def run():
        a, primary, holder, child = fast_fixture(name, **kw)
        proc = subprocess.Popen(["sleep", "60"], cwd=str(holder)) if hold else None
        try:
            prune(a, keep="3", primary_repo=primary, integration_branch="development",
                  reconciled={7} if reconciled is None else reconciled)
        finally:
            if proc:
                proc.kill()
                proc.wait()
        gone = not child.exists()
        return gone == expect_removed, f"child {'removed' if gone else 'kept'}, holder {'present' if holder.exists() else 'gone'}"
    attempt(f"fast/{name}", run)


fast("merged-reconciled-removed", True)
fast("ssh-origin-matches-https-primary", True, child_origin="git@github.com:acme/widget.git")
fast("not-reconciled-in-this-process", False, reconciled=set())
fast("same-N-other-repo", False, child_origin="https://github.com/acme/other.git")
fast("mirror-github.com-preserved", False, child_origin="https://mirror-github.com/acme/widget.git")
fast("gh-lookup-failure", False, with_json=False)
fast("pr-still-open", False, state="OPEN")
fast("wrong-base-branch", False, base="main")
fast("wrong-pr-url", False, url="https://github.com/acme/other/pull/7")
fast("head-mismatch", False, head_override="f" * 40)
fast("merge-commit-not-in-primary-origin-branch", False, ancestor=False)
fast("unpushed-repair-on-child", False, unpushed=True)
fast("untracked-file-in-child", False, untracked=True)
fast("occupied-holder-replay", False, hold=True)


def verify_sibling_survives():
    a, primary, holder, child = fast_fixture("verify-sibling-untouched", with_verify=True)
    prune(a, keep="3", primary_repo=primary, integration_branch="development", reconciled={7})
    v = holder / f"verify-{child.parent.name.split('-')[2]}"
    return (not child.exists()) and v.exists() and holder.exists(), \
        f"child gone={not child.exists()} verify kept={v.exists()} holder kept={holder.exists()}"


attempt("fast/verify-sibling-untouched", verify_sibling_survives)


def emptied_holder_removed():
    a, primary, holder, child = fast_fixture("emptied-holder")
    prune(a, keep="3", primary_repo=primary, integration_branch="development", reconciled={7})
    return not holder.exists(), f"holder {'present' if holder.exists() else 'removed'}"


attempt("fast/emptied-holder-removed", emptied_holder_removed)


def slug_helper():
    f = scan_clones.canonical_github_slug
    got = [f("https://github.com/acme/widget.git"), f("git@github.com:acme/widget.git"),
           f("https://mirror-github.com/acme/widget.git"), f("")]
    return got == ["acme/widget", "acme/widget", None, None], f"{got}"


attempt("slug/canonical_github_slug", slug_helper)


def witness_fixture(name):
    """Holder with a landing clone that pushed repair R (PR 9 merged at R) and a verify clone of R made before
    the push, so only the landing clone proves R is published (the recovery-path shape from final QA round 1)."""
    a = arena(name)
    bare, c0, h1 = make_origin(a)
    primary = a / "primary"
    git(a, "clone", "-q", str(bare), str(primary))
    git(primary, "remote", "set-url", "origin", CANON)
    m = commit(primary, "squash-merge")
    git(primary, "update-ref", "refs/remotes/origin/development", m)
    holder = holder_dir(a)
    L, v, R = published_pair(a, holder, bare, h1, push=True)
    git(L, "remote", "set-url", "origin", CANON)
    gh_dir = a / "gh"
    gh_dir.mkdir()
    os.environ["FAKE_GH_DIR"] = str(gh_dir)
    (gh_dir / "pr-9.json").write_text(json.dumps({
        "number": 9, "state": "MERGED", "isDraft": False, "title": "t", "body": "", "mergeable": "UNKNOWN",
        "headRefOid": R, "headRefName": "feat", "baseRefName": "development", "labels": [],
        "mergeCommit": {"oid": m}, "url": "https://github.com/acme/widget/pull/9"}))
    return a, primary, holder, L, v


def witness_preserved():
    a, primary, holder, L, v = witness_fixture("witness-recovery")
    prune(a, keep="3", primary_repo=primary, integration_branch="development", reconciled={9})
    both = L.exists() and v.exists()
    backdate(holder)
    prune(a, keep="0", primary_repo=primary, integration_branch="development", reconciled={9})
    return both and not holder.exists(), \
        f"after recovery pass both kept={both}; after the floor expires holder {'removed' if not holder.exists() else 'STRANDED'}"


def witness_stranded_red():
    """RED control: switch the new holder guard off; the fast path then removes the witness and strands verify."""
    a, primary, holder, L, v = witness_fixture("witness-red")
    # guard off: hide verify-* dirs from the holder glob, so the new check never sees the dependent clone
    orig_glob = Path.glob
    Path.glob = lambda self, pat: iter([]) if str(pat) == "verify-*" else orig_glob(self, pat)
    try:
        prune(a, keep="3", primary_repo=primary, integration_branch="development", reconciled={9})
    finally:
        Path.glob = orig_glob
    backdate(holder)
    prune(a, keep="0")
    return (not L.exists()) and v.exists(), \
        f"guard off: landing {'removed' if not L.exists() else 'kept'}, verify {'STRANDED' if v.exists() else 'removed'}"


def mirror_legacy_red():
    """RED control: swap the strict slug helper for the legacy matcher; the mirror child must then go."""
    real = scan_clones.canonical_github_slug
    scan_clones.canonical_github_slug = lambda u: scan_clones._normalize_remote(u) if u.strip() else None
    try:
        a, primary, holder, child = fast_fixture("mirror-legacy", child_origin="https://mirror-github.com/acme/widget.git")
        prune(a, keep="3", primary_repo=primary, integration_branch="development", reconciled={7})
    finally:
        scan_clones.canonical_github_slug = real
    return not child.exists(), f"child {'removed (legacy matcher is rejected by the strict control)' if not child.exists() else 'kept'}"


attempt("fast/mirror-with-legacy-matcher-RED", mirror_legacy_red)


# ---------------------------------------------------------------- wiring: --reconcile-pr ----------

def reconcile_pr_run(name, execute=True, reconcile_ok=True):
    import unittest.mock as mock
    a, primary, holder, child = fast_fixture(name)
    verdict = {"path": str(primary), "integration_branch": "development", "current_branch": "development",
               "is_clean": True, "dirty_count": 0, "on_integration_branch": True, "unpushed_on_integration": 0,
               "can_ff": True, "operation_in_progress": "", "operation_evidence_ok": True,
               "evidence_complete": True, "landing_ready": True, "blockers": []}
    os.environ[mc.KEEP_SCRATCH_ENV] = "3"
    argv = ["merge_cleanup.py", "--primary", str(primary), "--reconcile-pr", "7"] + (["--execute"] if execute else [])
    with mock.patch.object(sys, "argv", argv), \
         mock.patch.object(mc, "inspect_primary_landing", return_value=verdict), \
         mock.patch.object(mc, "run_post_merge_reconcile", return_value=reconcile_ok), \
         mock.patch.object(mc, "commit_and_push_phase5_writes", return_value=True), \
         mock.patch.object(mc, "refresh_pr_with_retry", return_value={
             "number": 7, "state": "MERGED", "headRefOid": json.loads((a / "gh" / "pr-7.json").read_text())["headRefOid"],
             "mergeCommit": json.loads((a / "gh" / "pr-7.json").read_text())["mergeCommit"]}), \
         mock.patch.object(mc, "scan_directories", return_value=[]), \
         mock.patch.object(mc, "fetch_open_prs", return_value=[]):
        rc = mc.main()
    return rc, child


def wiring():
    rc, child = reconcile_pr_run("wire-reconcile-main")
    return rc == 0 and not child.exists(), f"rc={rc}; child {'removed' if not child.exists() else 'kept'}"


def wiring_dry():
    rc, child = reconcile_pr_run("wire-reconcile-dry", execute=False)
    return rc == 0 and child.exists(), f"rc={rc}; child {'kept' if child.exists() else 'REMOVED'}"


def wiring_failed():
    rc, child = reconcile_pr_run("wire-reconcile-failed", reconcile_ok=False)
    return rc == 2 and child.exists(), f"rc={rc}; child {'kept' if child.exists() else 'REMOVED'}"


attempt("wiring/reconcile-pr-execute-prunes-merged-child", wiring)
attempt("wiring/reconcile-pr-dry-run-prunes-nothing", wiring_dry)
attempt("wiring/failed-reconcile-prunes-nothing", wiring_failed)


# ---------------------------------------------------------------- #1578 keep ---------------------

def published_pair(a, holder, bare, h1, push=True, branch_extra=False):
    """A landing clone that makes a repair R and (optionally) pushes it, plus a verify clone of R."""
    L = landing(holder, bare, 9, h1)
    v = holder / "verify-pending"
    git(holder, "clone", "-q", str(bare), str(v))  # cloned BEFORE the push, as validate_head_in_second_clone does
    R = commit(L, "repair")
    git(v, "fetch", "-q", str(L), R)
    git(v, "checkout", "-q", "--detach", R)
    final = holder / f"verify-{R[:8]}"
    v.rename(final)
    if push:
        git(L, "push", "-q", "origin", f"{R}:refs/heads/feat")
    if branch_extra:
        git(final, "checkout", "-q", "-b", "never-pushed")
        commit(final, "private")
        git(final, "checkout", "-q", "--detach", R)
    return L, final, R


def keep_matrix():
    # unpushed repair on a landing clone, inside keep=3 (direct deleter) and outside it (pruner)
    a = arena("k-unpushed-landing")
    bare, c0, h1 = make_origin(a)
    holder = holder_dir(a)
    L = landing(holder, bare, 9, h1)
    commit(L, "repair")
    direct = mc._remove_own_scratch(L.parent, "pr-9-", root=holder)
    backdate(holder)
    prune(a, keep="0")
    control("keep/unpushed-landing-repair-kept", (not direct) and L.exists(),
            f"direct deleter removed={direct}; repair clone {'kept' if L.exists() else 'DELETED'}")

    # a fully published idle holder is still pruned
    a = arena("k-published")
    bare, c0, h1 = make_origin(a)
    holder = holder_dir(a)
    landing(holder, bare, 9, h1)
    backdate(holder)
    prune(a, keep="0")
    control("keep/fully-published-holder-still-pruned", not holder.exists(),
            f"holder {'present' if holder.exists() else 'removed'}")

    # a verify clone whose repair was never pushed, as the holder's only clone
    a = arena("k-verify-sole")
    bare, c0, h1 = make_origin(a)
    holder = holder_dir(a)
    L, v, R = published_pair(a, holder, bare, h1, push=False)
    shutil.rmtree(L.parent)
    direct = mc._remove_own_scratch(v, "verify-", root=holder)
    backdate(holder)
    prune(a, keep="0")
    control("keep/unpushed-verify-sole-holder-kept", (not direct) and v.exists(),
            f"direct deleter removed={direct}; verify {'kept' if v.exists() else 'DELETED'}")

    # a published verify HEAD plus an independent never-pushed branch
    a = arena("k-verify-branch")
    bare, c0, h1 = make_origin(a)
    holder = holder_dir(a)
    L, v, R = published_pair(a, holder, bare, h1, push=True, branch_extra=True)
    direct = mc._remove_own_scratch(v, "verify-", root=holder)
    backdate(holder)
    prune(a, keep="0")
    control("keep/published-verify-plus-private-branch-kept", (not direct) and v.exists(),
            f"direct deleter removed={direct}; verify {'kept' if v.exists() else 'DELETED'}")

    # the same R after a successful push is eligible, in both landing and verify clones
    a = arena("k-verify-pushed")
    bare, c0, h1 = make_origin(a)
    holder = holder_dir(a)
    L, v, R = published_pair(a, holder, bare, h1, push=True)
    gone_v = mc._remove_own_scratch(v, "verify-", root=holder)
    gone_l = mc._remove_own_scratch(L.parent, "pr-9-", root=holder)
    control("keep/pushed-repair-eligible-landing-and-verify", gone_v and gone_l,
            f"verify removed={gone_v}; landing removed={gone_l}")

    # git cannot answer -> keep
    a = arena("k-git-error")
    bare, c0, h1 = make_origin(a)
    holder = holder_dir(a)
    L = landing(holder, bare, 9, h1)
    (L / ".git" / "refs" / "heads" / "broken").write_text("not-a-sha\n")
    gone = mc._remove_own_scratch(L.parent, "pr-9-", root=holder)
    control("keep/git-error-keeps", (not gone) and L.exists(), f"removed={gone}")

    # merge-check-* clones keep today's policy: an unpublished commit there does not block pruning
    a = arena("k-merge-check")
    bare, c0, h1 = make_origin(a)
    holder = Path(tempfile.mkdtemp(prefix="merge-check-", dir=str(a))).resolve()
    git(holder, "clone", "-q", str(bare), str(holder / "repo"))
    commit(holder / "repo", "local-only")
    backdate(holder)
    prune(a, keep="0")
    control("keep/merge-check-policy-unchanged", not holder.exists(),
            f"holder {'present' if holder.exists() else 'pruned (unchanged)'}")


keep_matrix()
attempt("fast/verify-witness-preserved-then-ordinary-prune", witness_preserved)
attempt("fast/guard-off-strands-verify-RED", witness_stranded_red)


def release_order():
    out = {}
    for label, shim in (("verify-first", False), ("old-order", True)):
        a = arena(f"x3-{label}")
        bare, c0, h1 = make_origin(a)
        holder = holder_dir(a)
        L, v, R = published_pair(a, holder, bare, h1, push=True)
        landed = [(L.parent, "pr-9-"), (v, "verify-")]  # queue order as _land_prs_loop builds it
        if shim:
            mc.sorted = lambda it, key=None: list(it)  # old behaviour: queue order, pr-* first
        try:
            mc._release_landed_scratch(landed, holder)
        finally:
            if shim:
                del mc.sorted
        out[label] = (L.parent.exists(), v.exists())
    return out


try:
    o = release_order()
    control("exit3/verify-first-releases-both", o["verify-first"] == (False, False), f"(landing kept, verify kept)={o['verify-first']}")
    control("exit3/old-order-strands-verify-RED", o["old-order"] == (False, True),
            f"(landing kept, verify kept)={o['old-order']} (candidate with the old order restored must strand verify)")
except AttributeError as exc:
    control("exit3/verify-first-releases-both", False, f"feature absent on these scripts: {exc}")
    control("exit3/old-order-strands-verify-RED", False, f"feature absent on these scripts: {exc}")


# ---------------------------------------------------------------- fork-PR head is published ------

def fork_head():
    a = arena("fork-head")
    bare, c0, h1 = make_origin(a)
    seed = a / "seed"
    git(seed, "checkout", "-q", "--detach", "development")
    fork_head_oid = commit(seed, "fork-only")  # reachable from no branch of origin
    git(seed, "push", "-q", str(bare), f"{fork_head_oid}:refs/pull/5/head")
    primary = a / "primary"
    git(a, "clone", "-q", str(bare), str(primary))
    holder = holder_dir(a)
    res = mc.prepare_landing_clone({"number": 5, "headRefOid": fork_head_oid, "headRefName": "gone"},
                                   primary, "development", holder, standalone=True)
    clone = res["clone"]
    left = git(clone, "rev-list", "--max-count=1", "HEAD", "--not", "--remotes")
    return left == "", f"merge_rc={res.get('merge_rc')} error={res.get('error')!r} unpublished-HEAD-probe={left[:10]!r}"


attempt("clone/fork-pr-head-is-a-tracking-ref", fork_head)

# ---------------------------------------------------------------- wiring: the real landing loop -----

def loop_wiring():
    """Drive the real `_land_prs_loop` through gh436's own Phase 5 harness (its mocks, its landing) and read
    what its `finally` hands prune_retained_scratch: the PR it merged AND reconciled, with the primary."""
    import importlib.util
    import unittest.mock as mock
    spec = importlib.util.spec_from_file_location("gh436_harness", Path(__file__).resolve().parents[2] / "test" / "gh436-merge-cleanup.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    case = mod.TestMergeCleanupOrchestration("test_orchestration_tests_never_prune_the_real_home")
    case.setUp()
    try:
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        with mock.patch.object(mc, "prune_retained_scratch") as pruner:
            rc, _, merged, _, _ = case._drive_phase5(["--primary", str(case.primary), "--execute"], prs=prs)
        kw = pruner.call_args.kwargs if pruner.call_args else {}
        ok = rc == 0 and kw.get("reconciled") == {7} and kw.get("integration_branch") == "development" \
            and kw.get("primary_repo") is not None
        return ok, f"rc={rc}; prune args reconciled={kw.get('reconciled')} branch={kw.get('integration_branch')}"
    finally:
        case.tearDown()


attempt("wiring/landing-loop-passes-reconciled-prs", loop_wiring)

print(f"SUMMARY {sum(RESULTS)}/{len(RESULTS)} controls PASS")
shutil.rmtree(ROOT, ignore_errors=True)
sys.exit(0 if all(RESULTS) else 1)
