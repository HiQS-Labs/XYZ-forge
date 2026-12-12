#!/usr/bin/env python3
"""test/gh436-merge-cleanup.py — Unit tests for /merge-cleanup skill.

Tests:
1. Deletable path containment & NEVER_DELETE boundary guards.
2. PR dependency parsing and topological sorting.
3. Git checkout inspection & disposition classification.
"""

import contextlib
import io
import json
import os
import sys
import tempfile
import subprocess
import shutil
import unittest
import unittest.mock as mock
import atexit
from pathlib import Path

# GH-1625: run the whole suite (and the gh534 phase modules it imports) in its own temp dir, so fixture
# landings never leave merge-cleanup-*/merge-check-* folders in the real temp dir and production
# prune_retained_scratch never lists it. Must run before merge_cleanup and the phase modules import.
_INHERITED_TMP = Path(tempfile.gettempdir()).resolve()
_SUITE_TMP = Path(tempfile.mkdtemp(prefix="gh436-suite-tmp-", dir=_INHERITED_TMP)).resolve()
os.environ["TMPDIR"] = str(_SUITE_TMP)
tempfile.tempdir = None


def _remove_suite_tmp(path=_SUITE_TMP, parent=_INHERITED_TMP):
    if path.parent == parent and path.name.startswith("gh436-suite-tmp-") and path.is_dir():
        shutil.rmtree(path, ignore_errors=True)


atexit.register(_remove_suite_tmp)

# Add skill scripts to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skills" / "2-daily" / "merge-cleanup" / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from scan_clones import (
    _within,
    scan_directories,
    inspect_primary_landing,
    is_safe_deletable_path,
    inspect_checkout,
    inspect_driver_lock,
    inspect_file_activity,
    inspect_completion_confidence,
    resolve_canonical_issue,
    format_issue_marker_body
)
import merge_cleanup
# GH-1576: merge-cleanup refuses to push from a clone whose `githooks/install.sh --check` fails. This
# suite's fixtures are bare repos with no hook and mock the pushes, so the wiring probe is stubbed
# for the whole module; the refusal itself is witnessed by TESTS-RESULTS/2026-11-21+GH-1576/.
merge_cleanup.gate_unwired_reason = lambda clone, install=False: ""
import scan_clones
from merge_cleanup import prune_dangling_skill_symlinks
from toposort_prs import (
    parse_pr_dependencies,
    toposort_prs
)


class TestMergeCleanupSafety(unittest.TestCase):
    def test_within_logic(self):
        parent = Path("/a/b")
        child = Path("/a/b/c")
        self.assertTrue(_within(child, parent))
        self.assertFalse(_within(parent, parent))  # child == parent rejected
        self.assertFalse(_within(Path("/a/b_other"), parent))
        self.assertFalse(_within(Path("/a"), parent))

    def test_safe_deletable_path_boundaries(self):
        base = Path(tempfile.mkdtemp(prefix="gh436-bounds-")).resolve()  # GH-1625: not a fixed /tmp path
        self.addCleanup(shutil.rmtree, base, True)
        safe_root = base / "test_safe_root"
        safe_root.mkdir(parents=True, exist_ok=True)
        never_delete = {safe_root, Path.home(), Path("/")}

        child = safe_root / "repo_clone"
        child.mkdir(parents=True, exist_ok=True)

        # Child inside safe root
        ok, msg = is_safe_deletable_path(child, safe_roots=[safe_root], never_delete=never_delete)
        self.assertTrue(ok)

        # Safe root itself is rejected
        ok, msg = is_safe_deletable_path(safe_root, safe_roots=[safe_root], never_delete=never_delete)
        self.assertFalse(ok)
        self.assertIn("NEVER_DELETE", msg)

        # Protected system root
        ok, msg = is_safe_deletable_path(Path("/"), safe_roots=[safe_root], never_delete=never_delete)
        self.assertFalse(ok)

        # Path outside safe roots
        outside = base / "outside_repo"
        outside.mkdir(parents=True, exist_ok=True)
        ok, msg = is_safe_deletable_path(outside, safe_roots=[safe_root], never_delete=never_delete)
        self.assertFalse(ok)
        self.assertIn("SAFE_ROOTS", msg)


class TestTopologicalSort(unittest.TestCase):
    def test_parse_dependencies(self):
        body1 = "This fix depends on #123 and is blocked by https://github.com/HiQS-Labs/XYZ-forge/pull/456."
        deps = parse_pr_dependencies(body1, "feat: implement X")
        self.assertEqual(deps, {123, 456})

        body2 = "No dependencies here."
        deps2 = parse_pr_dependencies(body2, "fix: bug Y")
        self.assertEqual(deps2, set())

    def test_toposort_linear_chain(self):
        prs = [
            {"number": 3, "title": "PR 3", "body": "Depends on #2", "createdAt": "2026-09-01T03:00:00Z"},
            {"number": 1, "title": "PR 1", "body": "Initial base", "createdAt": "2026-09-01T01:00:00Z"},
            {"number": 2, "title": "PR 2", "body": "Depends on #1", "createdAt": "2026-09-01T02:00:00Z"},
        ]
        ordered, _, _ = toposort_prs(prs)
        ordered_nums = [p["number"] for p in ordered]
        self.assertEqual(ordered_nums, [1, 2, 3])

    def test_toposort_file_collision_ordering(self):
        prs = [
            {"number": 20, "title": "PR 20", "body": "", "createdAt": "2026-09-01T02:00:00Z", "files": [{"path": "shared.py"}]},
            {"number": 10, "title": "PR 10", "body": "", "createdAt": "2026-09-01T01:00:00Z", "files": [{"path": "shared.py"}]},
        ]
        ordered, _, warnings = toposort_prs(prs)
        ordered_nums = [p["number"] for p in ordered]
        # PR 10 is older, so it should merge before PR 20
        self.assertEqual(ordered_nums, [10, 20])
        self.assertTrue(any("File collision" in w for w in warnings))


class TestCheckoutInspection(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.repo_dir = Path(self.temp_dir) / "test_repo"
        self.repo_dir.mkdir()
        subprocess.run(["git", "init"], cwd=self.repo_dir, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=self.repo_dir, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=self.repo_dir, check=True)

        # Initial commit
        (self.repo_dir / "README.md").write_text("Hello")
        subprocess.run(["git", "add", "README.md"], cwd=self.repo_dir, check=True)
        subprocess.run(["git", "commit", "-m", "initial commit"], cwd=self.repo_dir, check=True)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_clean_repo_inspection(self):
        info = inspect_checkout(self.repo_dir)
        self.assertTrue(info["is_git"])
        self.assertEqual(info["checkout_type"], "standalone_clone")
        self.assertTrue(info["is_clean"])
        self.assertEqual(info["stash_count"], 0)

    def test_dirty_repo_disposition(self):
        (self.repo_dir / "dirty.txt").write_text("uncommitted")
        info = inspect_checkout(self.repo_dir)
        self.assertFalse(info["is_clean"])
        self.assertEqual(info["disposition"], "PRESERVE_DIRTY")

    def test_driver_lock_inspection(self):
        lock_file = self.repo_dir / ".git" / "relay-driver.lock"
        lock_file.write_text(f"pid={os.getpid()}\nholder=test\n")
        lock_info = inspect_driver_lock(self.repo_dir)
        self.assertTrue(lock_info["locked"])
        self.assertTrue(lock_info["alive"])
        self.assertEqual(lock_info["pid"], os.getpid())


class TestPrimaryCheckoutIsInspectedFirst(unittest.TestCase):
    """Phase 0: the primary on-disk checkout is reviewed before any PR (fixed 2026-09-09).

    Two defects, both observed on a real run:
      1. `scan_directories` only inspected the primary if a SAFE_ROOT walk happened to reach it
         AND its directory name matched `--prefix`. A primary outside those roots, or under a
         non-matching prefix, was absent from the audit entirely while Phase 5 went on merging
         PRs into it and running reconciliation there.
      2. Nothing asserted the primary could actually RECEIVE the landing. Phase 5 merged every
         PR remotely and only then tried `git merge --ff-only`, so a dirty tree or a feature
         branch was discovered after the merges were already irreversible.
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.origin = Path(self.temp_dir) / "origin.git"
        self.primary = Path(self.temp_dir) / "primary"
        self.elsewhere = Path(self.temp_dir) / "roots"
        self.elsewhere.mkdir()
        subprocess.run(["git", "init", "--bare", "-b", "development", str(self.origin)], capture_output=True, check=True)
        subprocess.run(["git", "clone", str(self.origin), str(self.primary)], capture_output=True, check=True)
        for k, v in (("user.name", "Test User"), ("user.email", "test@example.com")):
            subprocess.run(["git", "config", k, v], cwd=self.primary, check=True)
        (self.primary / "README.md").write_text("hello")
        subprocess.run(["git", "add", "README.md"], cwd=self.primary, check=True)
        subprocess.run(["git", "commit", "-m", "initial"], cwd=self.primary, capture_output=True, check=True)
        subprocess.run(["git", "push", "-u", "origin", "development"], cwd=self.primary, capture_output=True, check=True)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_primary_is_scanned_even_when_prefix_and_roots_miss_it(self):
        """THE PIN: the primary is inspected because it is the primary, not because a scan found it."""
        found = scan_directories([self.elsewhere], prefix_filter="no-such-prefix", primary_repo=self.primary)
        names = [c["name"] for c in found]
        self.assertIn("primary", names, f"primary vanished from the audit: {names}")
        primary_rows = [c for c in found if c["disposition"] == "PRIMARY_CHECKOUT"]
        self.assertEqual(len(primary_rows), 1)
        # It is reported FIRST — the operator reads their own checkout before anyone else's.
        self.assertEqual(found[0]["disposition"], "PRIMARY_CHECKOUT")

    def test_primary_is_not_duplicated_when_the_scan_also_finds_it(self):
        found = scan_directories([Path(self.temp_dir)], prefix_filter="", primary_repo=self.primary)
        primary_rows = [c for c in found if c["disposition"] == "PRIMARY_CHECKOUT"]
        self.assertEqual(len(primary_rows), 1, "primary counted twice when the scan reached it too")

    def test_discovered_primary_is_promoted_above_an_earlier_sorting_sibling(self):
        """Round-1 QA (Codex): prepending only when unseen left a sibling repo above the operator's tree."""
        sibling = Path(self.temp_dir) / "aaa-sorts-first"
        sibling.mkdir()
        subprocess.run(["git", "init", str(sibling)], capture_output=True, check=True)
        found = scan_directories([Path(self.temp_dir)], prefix_filter="", primary_repo=self.primary)
        names = [c["name"] for c in found]
        self.assertIn("aaa-sorts-first", names, f"sibling missing from the scan: {names}")
        self.assertEqual(found[0]["disposition"], "PRIMARY_CHECKOUT",
                         f"primary was not first: {names}")

    def test_clean_primary_on_integration_branch_is_landing_ready(self):
        info = inspect_primary_landing(self.primary, integration_branch="development")
        self.assertTrue(info["landing_ready"], info["blockers"])
        self.assertEqual(info["blockers"], [])

    def test_dirty_primary_is_not_landing_ready(self):
        (self.primary / "scratch.txt").write_text("uncommitted")
        info = inspect_primary_landing(self.primary, integration_branch="development")
        self.assertFalse(info["landing_ready"])
        self.assertTrue(any("uncommitted" in b for b in info["blockers"]), info["blockers"])

    def test_primary_on_a_feature_branch_is_not_landing_ready(self):
        subprocess.run(["git", "checkout", "-b", "feat/whatever"], cwd=self.primary, capture_output=True, check=True)
        info = inspect_primary_landing(self.primary, integration_branch="development")
        self.assertFalse(info["landing_ready"])
        self.assertTrue(any("integration branch" in b for b in info["blockers"]), info["blockers"])

    def test_unpushed_commits_on_the_integration_branch_block_the_landing(self):
        """A squash-merge landing would silently skip these, which is how local work is lost."""
        (self.primary / "local-only.txt").write_text("never pushed")
        subprocess.run(["git", "add", "local-only.txt"], cwd=self.primary, check=True)
        subprocess.run(["git", "commit", "-m", "local only"], cwd=self.primary, capture_output=True, check=True)
        info = inspect_primary_landing(self.primary, integration_branch="development")
        self.assertEqual(info["unpushed_on_integration"], 1)
        self.assertFalse(info["landing_ready"])
        self.assertTrue(any("not on origin" in b for b in info["blockers"]), info["blockers"])

    def test_non_git_primary_reports_not_ready_rather_than_raising(self):
        info = inspect_primary_landing(Path(self.temp_dir) / "nowhere", integration_branch="development")
        self.assertFalse(info["landing_ready"])
        self.assertTrue(info["blockers"])


class TestPrimaryLandingEvidence(unittest.TestCase):
    """Round-1/2 QA (Codex): readiness must be AFFIRMATIVE, never the absence of a failure.

    Each case below mutates ONE condition away from a genuinely landing-ready baseline (a clone
    with a real `origin/development`), so it pins the condition it names. An earlier version
    built its fixture without a tracking ref, which made every case not-ready for the same
    reason and could not attest the operation gate independently (R2-5).
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.origin = Path(self.temp_dir) / "origin.git"
        self.repo = Path(self.temp_dir) / "primary"
        subprocess.run(["git", "init", "--bare", "-b", "development", str(self.origin)], capture_output=True, check=True)
        subprocess.run(["git", "clone", str(self.origin), str(self.repo)], capture_output=True, check=True)
        for k, v in (("user.name", "Test User"), ("user.email", "test@example.com")):
            subprocess.run(["git", "config", k, v], cwd=self.repo, check=True)
        (self.repo / "README.md").write_text("hello")
        subprocess.run(["git", "add", "README.md"], cwd=self.repo, check=True)
        subprocess.run(["git", "commit", "-m", "initial"], cwd=self.repo, capture_output=True, check=True)
        subprocess.run(["git", "push", "-u", "origin", "development"], cwd=self.repo, capture_output=True, check=True)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_baseline_is_genuinely_ready(self):
        """Control: every other case in this class mutates one condition away from THIS."""
        info = inspect_primary_landing(self.repo, integration_branch="development")
        self.assertTrue(info["landing_ready"], info["blockers"])
        self.assertTrue(info["evidence_complete"])

    def test_missing_tracking_ref_is_not_ready(self):
        """THE PIN: no origin/<branch> means unknown, not ready."""
        solo = Path(self.temp_dir) / "solo"
        solo.mkdir()
        subprocess.run(["git", "init", "-b", "development", str(solo)], capture_output=True, check=True)
        for k, v in (("user.name", "T"), ("user.email", "t@e.com")):
            subprocess.run(["git", "config", k, v], cwd=solo, check=True)
        (solo / "f.txt").write_text("x")
        subprocess.run(["git", "add", "f.txt"], cwd=solo, check=True)
        subprocess.run(["git", "commit", "-m", "c"], cwd=solo, capture_output=True, check=True)
        info = inspect_primary_landing(solo, integration_branch="development")
        self.assertFalse(info["landing_ready"], "a checkout with no landing target was declared ready")
        self.assertFalse(info["evidence_complete"])
        self.assertTrue(any("could not be resolved" in b for b in info["blockers"]), info["blockers"])

    def test_unfinished_merge_blocks_an_otherwise_ready_checkout(self):
        """THE PIN: mutates ONLY the operation condition away from the ready baseline."""
        self.assertTrue(inspect_primary_landing(self.repo, integration_branch="development")["landing_ready"])
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo,
                              capture_output=True, text=True, check=True).stdout.strip()
        (self.repo / ".git" / "MERGE_HEAD").write_text(head + "\n")
        info = inspect_primary_landing(self.repo, integration_branch="development")
        self.assertEqual(info["operation_in_progress"], "merge")
        self.assertFalse(info["landing_ready"])
        self.assertTrue(any("unfinished merge" in b for b in info["blockers"]), info["blockers"])

    def test_failed_operation_probe_is_not_ready(self):
        """THE PIN (R2-3): a probe that cannot answer must not read as 'no operation in progress'."""
        real = scan_clones.run_git

        def flaky(cwd, args, **kw):
            if args[:2] == ["rev-parse", "--git-path"]:
                return subprocess.CompletedProcess(args=args, returncode=1, stdout="", stderr="probe refused")
            return real(cwd, args, **kw)

        with mock.patch.object(scan_clones, "run_git", side_effect=flaky):
            info = inspect_primary_landing(self.repo, integration_branch="development")
        self.assertFalse(info["operation_evidence_ok"])
        self.assertFalse(info["landing_ready"], "a checkout with unknown operation state was declared ready")
        self.assertTrue(any("readiness is unknown" in b for b in info["blockers"]), info["blockers"])

    def test_unresolvable_home_path_reports_not_ready_instead_of_raising(self):
        """R2-4: ~unknown-user raises RuntimeError, not OSError."""
        info = inspect_primary_landing(Path("~no-such-user-xyz/repo"), integration_branch="development")
        self.assertFalse(info["landing_ready"])
        self.assertTrue(info["blockers"])

    def test_unreadable_git_reports_not_ready_instead_of_raising(self):
        with mock.patch("scan_clones.subprocess.run", side_effect=OSError("git not found")):
            info = inspect_primary_landing(self.repo, integration_branch="development")
        self.assertFalse(info["landing_ready"])
        self.assertTrue(info["blockers"])


class TestMergeCleanupOrchestration(unittest.TestCase):
    """Round-1 QA (Codex): the orchestrator's own paths, not just the helpers.

    Three defects lived above the helper layer: `--reconcile-pr` returned before Phase 0 was
    computed at all, `--integration-branch` was checked but `origin/development` was landed, and
    a primary the scan also found was left below its siblings in the audit.
    """

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.primary = Path(self.temp_dir) / "primary"
        self.primary.mkdir()
        subprocess.run(["git", "init", "-b", "development", str(self.primary)], capture_output=True, check=True)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _run_main(self, argv, landing_ready):
        verdict = {
            "path": str(self.primary), "integration_branch": "development", "current_branch": "development",
            "is_clean": landing_ready, "dirty_count": 0, "on_integration_branch": True,
            "unpushed_on_integration": 0, "can_ff": landing_ready, "operation_in_progress": "",
            "evidence_complete": landing_ready, "landing_ready": landing_ready,
            "blockers": [] if landing_ready else ["synthetic blocker"],
        }
        with mock.patch.object(sys, "argv", ["merge_cleanup.py"] + argv), \
             mock.patch.object(merge_cleanup, "inspect_primary_landing", return_value=verdict) as insp, \
             mock.patch.object(merge_cleanup, "run_post_merge_reconcile") as reconcile, \
             mock.patch.object(merge_cleanup, "refresh_pr_with_retry", return_value={
                 "number": 42, "state": "MERGED", "headRefOid": "h" * 40, "mergeCommit": {"oid": "m" * 40}}), \
             mock.patch.object(merge_cleanup, "scan_directories", return_value=[]), \
             mock.patch.object(merge_cleanup, "fetch_open_prs", return_value=[]):
            rc = merge_cleanup.main()
        return rc, insp, reconcile

    def test_reconcile_pr_refuses_on_an_unready_primary(self):
        """THE PIN: --reconcile-pr must not launch governance writers into an unready tree."""
        rc, insp, reconcile = self._run_main(
            ["--primary", str(self.primary), "--reconcile-pr", "42", "--execute"], landing_ready=False)
        self.assertEqual(rc, 2)
        self.assertTrue(insp.called, "Phase 0 was never computed before --reconcile-pr")
        reconcile.assert_not_called()

    def test_reconcile_pr_proceeds_on_a_ready_primary(self):
        with mock.patch.object(merge_cleanup, "commit_and_push_phase5_writes", return_value=True) as publish:
            rc, insp, reconcile = self._run_main(
                ["--primary", str(self.primary), "--reconcile-pr", "42", "--execute"], landing_ready=True)
        publish.assert_called_once_with(42, self.primary.resolve(), "development")
        self.assertEqual(rc, 0)
        self.assertTrue(insp.called)
        reconcile.assert_called_once()
        self.assertEqual(reconcile.call_args.kwargs.get("pr_head"), "h" * 40)
        self.assertEqual(reconcile.call_args.kwargs.get("merged_head"), "m" * 40)

    def test_integration_branch_is_threaded_into_the_readiness_check(self):
        _, insp, _ = self._run_main(
            ["--primary", str(self.primary), "--integration-branch", "main", "--scan-only"], landing_ready=True)
        self.assertEqual(insp.call_args.kwargs.get("integration_branch"), "main")

    def test_standalone_preview_preserves_exclude_and_execute_adds_rule_once(self):
        # GH-1692: --prs triggers the ignore preflight even in a standalone dry run.
        subprocess.run(["git", "-C", str(self.primary), "config", "core.excludesFile", os.devnull], check=True)
        exclude = self.primary / ".git" / "info" / "exclude"
        exclude.parent.mkdir(exist_ok=True)
        before = b"*.local"  # Preserve a hand-edited file with no trailing newline.
        exclude.write_bytes(before)
        argv = ["--primary", str(self.primary), "--root", str(self.primary), "--standalone", "--prs", "42"]
        with mock.patch.object(merge_cleanup, "standalone_prerequisites", return_value=([], [])), \
             mock.patch.object(merge_cleanup, "warn_gh_version_if_needed"), \
             mock.patch.object(merge_cleanup, "pin_selection", return_value=True), \
             mock.patch.object(merge_cleanup, "jog_primary_precondition", return_value=None), \
             mock.patch.object(merge_cleanup, "preflight_warnings", return_value=[]), \
             mock.patch.object(merge_cleanup, "prune_dangling_skill_symlinks"), \
             mock.patch.object(merge_cleanup, "log") as log:
            rc, _, _ = self._run_main(argv, landing_ready=True)
            self.assertEqual(rc, 0)
            self.assertEqual(exclude.read_bytes(), before)
            self.assertTrue(any("would add /.tick/" in call.args[0] for call in log.call_args_list))

            for _ in range(2):
                rc, _, _ = self._run_main(argv + ["--scan-only", "--execute"], landing_ready=True)
                self.assertEqual(rc, 0)
                self.assertEqual(exclude.read_bytes(), before + b"\n/.tick/\n")

    def _drive_phase5(self, argv, landing_ready=True, prs=None, fetch_rc=0, verdicts=None,
                      ff_rc=0, final_fetch_rc=0, checkouts=None, refresh_values=None, checks=None, fetch=None,
                      gh_hook=None, prep=None, merge_effect=None):
        """Drive main() through a NONEMPTY Phase 5, capturing the git commands it issues.

        Phase 5's tail calls `prune_dangling_skill_symlinks(dry_run=False)`, which walks the REAL
        `Path.home()` and unlinks dangling skill symlinks under `~/.claude`, `~/.codex` and
        `~/.gemini`. An orchestration test that leaves it live would delete the operator's own
        links from a disposable clone (R3-1). It is mocked here, and `Path.home` is redirected at
        a sentinel home besides, so a future unmocking fails a test instead of the operator's
        machine. Real pruning behaviour stays in TestDanglingSymlinkPrune, which owns its own
        temporary home.
        """
        def _verdict(ready):
            return {
                "path": str(self.primary), "integration_branch": "development", "current_branch": "development",
                "is_clean": ready, "dirty_count": 0, "on_integration_branch": True,
                "unpushed_on_integration": 0, "can_ff": ready, "operation_in_progress": "",
                "operation_evidence_ok": True, "evidence_complete": ready,
                "landing_ready": ready, "blockers": [] if ready else ["synthetic blocker"],
            }

        fake_home = Path(self.temp_dir) / "sentinel-home"
        (fake_home / ".claude" / "skills" / "ghost").mkdir(parents=True)
        self.sentinel = fake_home / ".claude" / "skills" / "ghost" / "SKILL.md"
        self.sentinel.symlink_to(fake_home / "deleted-source" / "SKILL.md")  # deliberately dangling

        git_calls = []
        fetches = [0]

        def fake_git(cwd, args, timeout=None):
            # GH-623: _net_git forwards a finite timeout to run_git; the harness accepts and
            # ignores it (these tests exercise orchestration, not the network bound).
            git_calls.append(list(args))
            if args and args[0] == "fetch":
                # The first fetch is the pre-merge refresh (fetch_rc); later ones are the
                # post-merge landing fetches (final_fetch_rc).
                fetches[0] += 1
                rc = fetch_rc if fetches[0] == 1 else final_fetch_rc
            else:
                rc = ff_rc if args[:2] == ["merge", "--ff-only"] else 0
            return subprocess.CompletedProcess(args=args, returncode=rc, stdout=("f" * 40 + "\n") if args[:1] == ["rev-parse"] else "", stderr="boom" if rc else "")

        insp_kwargs = ({"side_effect": [_verdict(v) for v in verdicts]} if verdicts
                       else {"return_value": _verdict(landing_ready)})

        scanned = [] if checkouts is None else checkouts
        # GH-1226: a merging --execute needs --prs and a dry-run pin. Orchestration tests name every
        # PR and stand in for the pin (its own behaviour is in the end-to-end suite and the manual check).
        # GH-1858: these orchestration fixtures have no closing links. Supply the actual API
        # response at the same GitHub transport seam mocked by the helper tests below; leave
        # pr_closing_refs and the fail-closed confirmation guard live. The landing "clone" is
        # deliberately only a directory, so gh must never try to infer a repo from its cwd.
        if "--closes" not in argv:
            argv = argv + ["--closes", "none"]

        def fake_gh(args, cwd, timeout=180):
            if gh_hook is not None:  # GH-1903: a test's own GitHub seam (PR comments, label edits)
                hooked = gh_hook(args)
                if hooked is not None:
                    return hooked
            if args == ["--version"]:
                return subprocess.CompletedProcess(args, 0, "gh version 2.18.0\n", "")
            if args[:2] in (["label", "create"], ["issue", "create"], ["issue", "view"], ["issue", "edit"]):
                # Batch records remain local: the directory fixture has no GitHub repository.
                return subprocess.CompletedProcess(args, 1, "", "fixture has no GitHub repository")
            if args[:2] != ["api", "graphql"] or not any("closingIssuesReferences" in a for a in args):
                raise AssertionError(f"unexpected GitHub call in orchestration fixture: {args}")
            response = {"data": {"repository": {"nameWithOwner": "fixture/repo", "pullRequest": {
                "closingIssuesReferences": {"nodes": [], "pageInfo": {"hasNextPage": False, "endCursor": None}}
            }}}}
            return subprocess.CompletedProcess(args, 0, json.dumps(response), "")

        merging = "--execute" in argv and not {"--teardown-only", "--scan-only", "--prs-only"} & set(argv)
        if merging and prs and "--prs" not in argv:
            argv = argv + ["--prs", ",".join(str(p["number"]) for p in prs)]
        refresh = (mock.Mock(side_effect=refresh_values) if refresh_values is not None else
                   mock.Mock(side_effect=lambda n, repo: {"number": n, "state": "OPEN", "mergeable": "MERGEABLE", "headRefOid": "a" * 40, "headRefName": "feat/x", "baseRefName": next(p.get("baseRefName") for p in (prs or []) if p["number"] == n), "labels": [], "mergeCommit": None}))
        with mock.patch.object(sys, "argv", ["merge_cleanup.py"] + argv), \
             mock.patch.object(Path, "home", return_value=fake_home), \
             mock.patch.object(merge_cleanup, "prune_dangling_skill_symlinks") as pruner, \
             mock.patch.object(merge_cleanup, "inspect_primary_landing", **insp_kwargs) as insp, \
             mock.patch.object(merge_cleanup, "run_git", side_effect=fake_git), \
             mock.patch.object(merge_cleanup, "_gh", side_effect=fake_gh), \
             mock.patch.object(merge_cleanup, "refresh_pr", refresh), \
             mock.patch.object(merge_cleanup, "verify_selection", side_effect=lambda primary, branch, listed, open_prs: {n: "a" * 40 for n in listed}), \
             mock.patch.object(merge_cleanup, "required_checks_state",
                               **({"side_effect": checks} if checks else {"return_value": ("ok", "no required checks")})), \
             mock.patch.object(merge_cleanup, "prepare_landing_clone", side_effect=prep or (lambda pr, primary, branch, wd: {"clone": wd, "merge_rc": 0, "error": ""})), \
             mock.patch.object(merge_cleanup, "pre_merge_ledger_gate", return_value={"green": True, "failures": [], "diagnostics": []}), \
             mock.patch.object(merge_cleanup, "execute_pr_merge",
                               **({"side_effect": merge_effect} if merge_effect else {"return_value": (True, "f" * 40)})) as merged, \
             mock.patch.object(merge_cleanup, "run_post_merge_reconcile") as reconcile, \
             mock.patch.object(merge_cleanup, "teardown_checkout") as teardown, \
             mock.patch.object(merge_cleanup, "scan_directories", return_value=scanned), \
             mock.patch.object(merge_cleanup, "refresh_for_teardown", return_value=scanned), \
             mock.patch.object(merge_cleanup, "fetch_open_prs",
                               **({"side_effect": fetch} if fetch else {"return_value": prs or []})):
            rc = merge_cleanup.main()
        self.pruner = pruner
        self.inspections = insp
        return rc, git_calls, merged, reconcile, teardown

    def _removable_candidate(self):
        return {
            "path": str(Path(self.temp_dir) / "finished-clone"),
            "name": "finished-clone",
            "checkout_type": "standalone_clone",
            "current_branch": "done",
            "is_clean": True,
            "dirty_count": 0,
            "stash_count": 0,
            "has_unpushed": False,
            "unpushed_branches": [],
            "disposition": "SAFE_REMOVE_CLONE",
            "disposition_reason": "synthetic removable clone",
        }

    def test_orchestration_tests_never_prune_the_real_home(self):
        """THE PIN (R3-1): containment. Unmocking the pruner must fail HERE, not on a real machine."""
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        rc, _, _, _, _ = self._drive_phase5(["--primary", str(self.primary), "--execute"], prs=prs)
        self.assertEqual(rc, 0)
        self.pruner.assert_called_once()
        self.assertTrue(self.sentinel.is_symlink(),
                        "a dangling sentinel link was pruned — the real home was reachable from this test")

    def test_readiness_that_changes_after_a_successful_fetch_stops_the_merge(self):
        """THE PIN (R3-2): the SECOND inspection is what catches divergence found by the fetch."""
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        rc, _, merged, reconcile, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--execute"], prs=prs, verdicts=[True, False])
        self.assertEqual(self.inspections.call_count, 2, "the post-fetch re-inspection did not happen")
        self.assertEqual(rc, 2)
        merged.assert_not_called()
        reconcile.assert_not_called()
        teardown.assert_not_called()
        self.pruner.assert_not_called()

    def test_failed_fast_forward_stops_before_teardown(self):
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        rc, _, merged, _, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--execute"], prs=prs, ff_rc=1)
        merged.assert_called_once()
        self.assertNotEqual(rc, 0)
        teardown.assert_not_called()
        self.pruner.assert_not_called()

    def test_failed_final_fetch_stops_before_fast_forward_and_teardown(self):
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        rc, calls, merged, _, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--execute"], prs=prs, final_fetch_rc=1)
        merged.assert_called_once()
        self.assertNotEqual(rc, 0)
        self.assertFalse(any(c[:2] == ["merge", "--ff-only"] for c in calls))
        teardown.assert_not_called()
        self.pruner.assert_not_called()

    def test_fast_forward_targets_the_branch_that_was_checked(self):
        """THE PIN (R2-5): the ACTUAL git argument, not a string in the source."""
        prs = [{"number": 7, "baseRefName": "main", "title": "t", "files": [], "body": ""}]
        rc, git_calls, merged, _, _ = self._drive_phase5(
            ["--primary", str(self.primary), "--integration-branch", "main", "--execute"], prs=prs)
        self.assertEqual(rc, 0)
        merged.assert_called_once()
        ff = [c for c in git_calls if c[:2] == ["merge", "--ff-only"]]
        self.assertEqual(ff, [["merge", "--ff-only", "origin/main"]], git_calls)

    def test_failed_fetch_refuses_rather_than_certifying_cached_refs(self):
        """THE PIN (R2-1): READY cached evidence + a failed refresh must not merge."""
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        rc, _, merged, reconcile, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--execute"], prs=prs, fetch_rc=1)
        self.assertEqual(rc, 2)
        merged.assert_not_called()
        reconcile.assert_not_called()
        teardown.assert_not_called()

    def test_pr_targeting_another_base_is_refused(self):
        """THE PIN (R2-2): Phase 0 only vouches for the branch it checked."""
        prs = [{"number": 7, "baseRefName": "main", "title": "t", "files": [], "body": ""}]
        rc, _, merged, reconcile, _ = self._drive_phase5(
            ["--primary", str(self.primary), "--execute"], prs=prs)
        self.assertEqual(rc, 2)
        merged.assert_not_called()
        reconcile.assert_not_called()

    def test_unlisted_pr_is_never_sequenced(self):
        # GH-1226: --prs is an allowlist; an open PR outside it (here one that would also fail the
        # base check) is never sequenced, whatever opened since the dry run.
        prs = [
            {"number": 7, "baseRefName": "development", "title": "land", "files": [], "body": ""},
            {"number": 8, "baseRefName": "main", "title": "unlisted", "files": [], "body": ""},
        ]
        rc, _, merged, _, _ = self._drive_phase5(
            ["--primary", str(self.primary), "--prs", "7", "--execute"], prs=prs)
        self.assertEqual(rc, 0)
        self.assertEqual([call.args[0] for call in merged.call_args_list], [7])

    def test_required_checks_that_finish_during_the_wait_let_the_pr_land(self):
        # GH-1226 (from #1231): a pinned head whose required check is still running is waited for.
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        with mock.patch.object(merge_cleanup, "_sleep") as sleep, \
             mock.patch.dict(os.environ, {"MERGE_CLEANUP_CHECKS_WAIT_S": "60", "MERGE_CLEANUP_CHECKS_POLL_S": "30"}):
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--execute"], prs=prs,
                checks=[("pending", "pytest db fast"), ("ok", "1 required check(s) green")])
        self.assertEqual(rc, 0)
        merged.assert_called_once()
        sleep.assert_called_once_with(30.0)

    def test_required_checks_still_running_after_the_wait_defer_and_never_merge(self):
        # GH-1226: the #841 shape — a pending required check never merges; the PR is deferred (rc 3).
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        with mock.patch.object(merge_cleanup, "_sleep") as sleep, \
             mock.patch.dict(os.environ, {"MERGE_CLEANUP_CHECKS_WAIT_S": "60", "MERGE_CLEANUP_CHECKS_POLL_S": "30"}):
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--execute"], prs=prs,
                checks=[("pending", "pytest db fast")] * 3)
        self.assertEqual(rc, 3)
        merged.assert_not_called()
        self.assertEqual(sleep.call_count, 2)

    def test_listed_pr_held_by_an_unlisted_dependency_exits_3(self):
        # GH-1226 (CodeRabbit): a listed PR that never reaches Phase 5 because it hard-depends on an
        # unlisted PR did not land — the run must say so (rc 3), not report success.
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": "depends on #8"},
               {"number": 8, "baseRefName": "development", "title": "unlisted", "files": [], "body": ""}]
        rc, _, merged, _, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--prs", "7", "--execute"], prs=prs)
        self.assertEqual(rc, 3)
        merged.assert_not_called()
        teardown.assert_not_called()

    def test_pinned_pr_gone_by_phase4_discovery_exits_3(self):
        # GH-1226 (CodeRabbit): PR 7 passes the startup pin check, then closes before Phase 4's second
        # discovery. It never lands, so the run must not report success.
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        listing = [prs, []]
        rc, _, merged, _, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--prs", "7", "--execute"], prs=prs,
            fetch=lambda repo: listing.pop(0))
        self.assertEqual(rc, 3)
        merged.assert_not_called()
        teardown.assert_not_called()

    def test_unknown_then_mergeable_is_polled_and_lands(self):
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        base = {"number": 7, "state": "OPEN", "headRefOid": "a" * 40, "headRefName": "feat/x",
                "baseRefName": "development", "labels": [], "mergeCommit": None}
        with mock.patch.object(merge_cleanup, "_sleep") as sleep:
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--execute"], prs=prs,
                refresh_values=[dict(base, mergeable="UNKNOWN"), dict(base, mergeable="MERGEABLE"),
                                dict(base, mergeable="MERGEABLE", isDraft=False)])
        self.assertEqual(rc, 0)
        merged.assert_called_once()
        sleep.assert_called_once_with(merge_cleanup.MERGEABLE_POLL_S)

    def test_unknown_seven_observations_stops(self):
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        unknown = {"number": 7, "state": "OPEN", "mergeable": "UNKNOWN", "headRefOid": "a" * 40,
                   "headRefName": "feat/x", "baseRefName": "development", "labels": [], "mergeCommit": None}
        with mock.patch.object(merge_cleanup, "_sleep") as sleep:
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--execute"], prs=prs,
                refresh_values=[dict(unknown) for _ in range(7)])
        self.assertEqual(rc, 2)
        merged.assert_not_called()
        self.assertEqual(sleep.call_count, merge_cleanup.MERGEABLE_POLL_ATTEMPTS)

    def test_stacked_pr_is_retargeted_before_base_merge(self):
        info = {"number": 7, "headRefName": "feat/base"}
        prs = [info, {"number": 8, "baseRefName": "feat/base"}]
        ok = subprocess.CompletedProcess(args=[], returncode=0, stdout="", stderr="")
        with mock.patch.object(merge_cleanup, "_gh", return_value=ok) as gh:
            self.assertTrue(merge_cleanup._protect_stacked_dependents(
                info, prs, self.primary, "development"))
        gh.assert_called_once_with(["pr", "edit", "8", "--base", "development"], self.primary)

    def test_failed_stacked_retarget_preserves_branch(self):
        info = {"number": 7, "headRefName": "feat/base"}
        prs = [info, {"number": 8, "baseRefName": "feat/base"}]
        failed = subprocess.CompletedProcess(args=[], returncode=1, stdout="", stderr="protected")
        merged = subprocess.CompletedProcess(args=[], returncode=0, stdout="", stderr="")
        with mock.patch.object(merge_cleanup, "_gh", side_effect=[failed, merged]) as gh, \
             mock.patch.object(merge_cleanup, "refresh_pr", return_value={
                 "state": "MERGED", "mergeCommit": {"oid": "a" * 40}}):
            self.assertFalse(merge_cleanup._protect_stacked_dependents(
                info, prs, self.primary, "development"))
            landed, oid = merge_cleanup.execute_pr_merge(7, self.primary, dry_run=False)
            self.assertTrue(landed)
            self.assertEqual(oid, "a" * 40)
        self.assertNotIn("--delete-branch", gh.call_args_list[1].args[0])

    def test_matching_base_on_a_non_default_target_proceeds(self):
        prs = [{"number": 7, "baseRefName": "main", "title": "t", "files": [], "body": ""}]
        rc, _, merged, reconcile, _ = self._drive_phase5(
            ["--primary", str(self.primary), "--integration-branch", "main", "--execute"], prs=prs)
        self.assertEqual(rc, 0)
        merged.assert_called_once()
        reconcile.assert_called_once()

    def test_unready_primary_refuses_before_any_merge(self):
        prs = [{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}]
        rc, _, merged, reconcile, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--execute"], prs=prs, landing_ready=False)
        self.assertEqual(rc, 2)
        merged.assert_not_called()
        reconcile.assert_not_called()
        teardown.assert_not_called()

    def test_unready_primary_refuses_zero_pr_cleanup_before_any_mutation(self):
        """THE PIN (GH-595): zero open PRs must not silently bypass the primary decision."""
        candidate = self._removable_candidate()
        rc, _, merged, reconcile, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--execute"],
            landing_ready=False, checkouts=[candidate])
        self.assertEqual(rc, 2)
        merged.assert_not_called()
        reconcile.assert_not_called()
        teardown.assert_not_called()
        self.pruner.assert_not_called()

    def test_unready_primary_refuses_teardown_only_before_any_mutation(self):
        """THE PIN (GH-595): teardown-only is still cleanup, so deferral must be explicit."""
        candidate = self._removable_candidate()
        rc, _, merged, reconcile, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--teardown-only", "--execute"],
            landing_ready=False, checkouts=[candidate])
        self.assertEqual(rc, 2)
        merged.assert_not_called()
        reconcile.assert_not_called()
        teardown.assert_not_called()
        self.pruner.assert_not_called()

    def test_operator_can_explicitly_defer_unready_primary_cleanup(self):
        candidate = self._removable_candidate()
        rc, _, _, _, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--teardown-only", "--execute",
             "--allow-unready-primary"],
            landing_ready=False, checkouts=[candidate])
        self.assertEqual(rc, 0)
        teardown.assert_called_once_with(candidate, dry_run=False,
                                         safe_roots=merge_cleanup.primary_safe_roots(self.primary),
                                         primary=self.primary.resolve())
        self.pruner.assert_called_once_with(dry_run=False)

    def test_merging_execute_without_prs_refuses_before_any_mutation(self):
        # GH-1226: a merging --execute must name its PRs up front; cleanup alone is --teardown-only.
        candidate = self._removable_candidate()
        rc, _, merged, _, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--execute"],
            landing_ready=True, checkouts=[candidate])
        self.assertEqual(rc, 2)
        self.assertFalse(self.inspections.called)
        merged.assert_not_called()
        teardown.assert_not_called()
        self.pruner.assert_not_called()

    def test_scan_only_does_not_require_primary_override(self):
        rc, _, _, _, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--scan-only", "--execute"],
            landing_ready=False)
        self.assertEqual(rc, 0)
        teardown.assert_not_called()
        self.pruner.assert_not_called()

    def test_prs_only_does_not_require_primary_override(self):
        rc, _, _, _, teardown = self._drive_phase5(
            ["--primary", str(self.primary), "--prs-only", "--execute"],
            landing_ready=False)
        self.assertEqual(rc, 0)
        teardown.assert_not_called()
        self.pruner.assert_not_called()


    def _seed_qa_pending_batch(self):
        import batch_record
        rec_dir = batch_record._dir(Path(self.primary), "")
        rec_dir.mkdir(parents=True, exist_ok=True)
        rec = {"schema": 1, "repo": "", "integration": "development", "created": "t",
               "issue": 41, "issue_url": "u", "issue_error": "",
               "planned": [{"pos": 1, "pr": 41, "title": "old", "files": ["z"], "hard": [], "soft": {}}],
               "outcomes": {"41": {"status": "merged", "merge_oid": "c" * 40}},
               "landed_order": [41], "sweep_inputs": {}, "verdict": None,
               "path": str(rec_dir / "batch-20261017T000000Z-41.json")}
        batch_record.save(rec)
        return rec

    _real_policy = staticmethod(merge_cleanup.resolve_merge_policy)

    def _per_batch_policy(self, repo, *rest):
        # An adopted batch recomputes its sweep inputs from the repo policy after landing.
        policy = dict(self._real_policy(repo, *rest))
        policy["qualification"] = {"full_suite": "per_batch", "sweep_command": "echo green"}
        return policy

    def test_plain_rerun_one_pr_queue_surfaces_owed_qa_as_exit_4(self):
        # GH-1140/#1084 Major: a QA-pending batch this run never adopted must surface at final
        # status — here a one-PR queue (select_batch returns None at <2) after a prior landing.
        self._seed_qa_pending_batch()
        with mock.patch.object(merge_cleanup, "log") as lg:
            rc, _, _, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute"],
                prs=[{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}])
        self.assertEqual(rc, 4)
        # GH-1780: the surfaced batch is labelled as not this run's, not offered as its verdict target.
        status = [c.args[0] for c in lg.call_args_list if c.args and "STATUS: landed, QA pending" in str(c.args[0])]
        self.assertTrue(status and all("did not adopt" in m for m in status), status)

    def test_auto_sweep_clean_records_verdict_and_exits_0(self):
        # GH-1383: Auto-execute the post-merge regression sweep by default on clean run
        batch = self._seed_qa_pending_batch()
        batch["sweep_inputs"] = {"command": "echo 'all tests green'", "deferred": False}
        batch["_sweep_touched"] = True
        import batch_record
        batch_record.save(batch)

        # GH-1757: the batch must be this run's; here it is named explicitly with --resume --batch.
        with mock.patch("merge_cleanup.run_auto_sweep", return_value=0) as m_sweep, \
             mock.patch.object(merge_cleanup, "resolve_merge_policy", side_effect=self._per_batch_policy):
            rc, _, _, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute",
                 "--resume", "--batch", "batch-20261017T000000Z-41"],
                prs=[{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}])
            self.assertEqual(rc, 0)
            m_sweep.assert_called_once()

    def test_auto_sweep_never_records_on_a_batch_this_run_did_not_adopt(self):
        # GH-1757 defect 2: a fresh one-PR landing must not auto-sweep (and record `clean` on) an
        # unrelated QA-pending batch; it surfaces it as exit 4 and leaves the record untouched.
        batch = self._seed_qa_pending_batch()
        batch["sweep_inputs"] = {"command": "echo 'all tests green'", "deferred": False}
        batch["_sweep_touched"] = True
        import batch_record
        batch_record.save(batch)
        before = Path(batch["path"]).read_text()
        with mock.patch("merge_cleanup.run_auto_sweep", return_value=0) as m_sweep:
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute"],
                prs=[{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}])
        self.assertEqual(rc, 4)
        merged.assert_called_once()
        m_sweep.assert_not_called()
        self.assertEqual(Path(batch["path"]).read_text(), before)

    def test_resume_refuses_a_batch_planning_none_of_the_queue(self):
        # GH-1757 defect 1: --resume --execute must not adopt (extend, re-pin, sweep) another run's
        # batch; it refuses before the first merge, naming the batch, and writes nothing.
        batch = self._seed_qa_pending_batch()
        before = Path(batch["path"]).read_text()
        with mock.patch("merge_cleanup.run_auto_sweep") as m_sweep, \
             mock.patch.object(merge_cleanup, "log_err") as err:
            rc, _, merged, _, teardown = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute", "--resume"],
                prs=[{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}])
        self.assertEqual(rc, 2)
        merged.assert_not_called()
        teardown.assert_not_called()
        m_sweep.assert_not_called()
        self.assertTrue(any("batch-20261017T000000Z-41" in c.args[0] for c in err.call_args_list))
        self.assertEqual(Path(batch["path"]).read_text(), before)

    def test_resume_with_an_empty_queue_refuses_unless_the_batch_is_named(self):
        # GH-1757 defect 1: an empty effective queue (every listed PR deferred) owns no batch.
        import argparse
        batch = self._seed_qa_pending_batch()
        before = Path(batch["path"]).read_text()
        args = argparse.Namespace(execute=True, teardown_only=False, resume=True, batch="",
                                  integration_branch="development", landing_plan=None, _pins=None)
        with self.assertRaises(merge_cleanup.BatchRefused):
            merge_cleanup.select_batch(Path(self.primary), args, [])
        self.assertEqual(Path(batch["path"]).read_text(), before)
        args.batch = "20261017T000000Z-41"
        self.assertEqual(merge_cleanup.select_batch(Path(self.primary), args, [])["path"], batch["path"])
        args.batch = "batch-nope"
        with self.assertRaises(merge_cleanup.BatchRefused):
            merge_cleanup.select_batch(Path(self.primary), args, [])

    def test_batch_is_refused_with_a_restored_group_plan(self):
        # GH-1757 review r2: a group plan restored on --resume must not silently ignore --batch.
        import batch_record
        rec_dir = batch_record._dir(Path(self.primary), "")
        rec_dir.mkdir(parents=True, exist_ok=True)
        rows = [{"pos": i + 1, "pr": n, "title": "t", "files": ["z"], "hard": [], "soft": {}} for i, n in enumerate((7, 8, 9))]
        batch_record.save({"schema": 1, "repo": "", "integration": "development", "created": "t", "issue": None,
                           "issue_url": "", "issue_error": "", "planned": rows,
                           "landing_plan": {"decision": "group", "reason": "r", "prs": [7, 8, 9]},
                           "outcomes": {str(n): {"status": "unattempted"} for n in (7, 8, 9)},
                           "landed_order": [], "sweep_inputs": {}, "verdict": None,
                           "path": str(rec_dir / "batch-20261018T000000Z-7.json")})
        prs = [{"number": n, "baseRefName": "development", "title": "t", "files": [], "body": ""} for n in (7, 8, 9)]
        with mock.patch.object(batch_record, "new") as new:
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--execute", "--resume", "--batch", "batch-20261018T000000Z-7"], prs=prs)
        self.assertEqual(rc, 2)
        new.assert_not_called()
        merged.assert_not_called()

    def test_batch_is_refused_where_it_would_be_ignored(self):
        # GH-1757 review r1: --batch outside the --resume landing path is a usage error, not a no-op.
        for extra in ([], ["--resume", "--record-sweep", "v.txt"], ["--resume", "--reconcile-pr", "7"],
                      ["--resume", "--landing-plan", "group", "--landing-reason", "r"],
                      ["--resume", "--scan-only"], ["--resume", "--prs-only"], ["--resume", "--teardown-only"],
                      ["--resume", "--show-merge-policy"], ["--record-sweep", "v.txt", "--show-merge-policy"]):
            with mock.patch.object(sys, "argv", ["merge_cleanup.py", "--primary", str(self.primary),
                                                 "--execute", "--batch", "x"] + extra), \
                 mock.patch.object(merge_cleanup, "record_sweep") as rec, \
                 self.assertRaises(SystemExit) as cm:
                merge_cleanup.main()
            self.assertEqual(cm.exception.code, 2, extra)
            rec.assert_not_called()

    def _seed_sweep_batches(self):
        # GH-1780: the newest QA-pending batch by name (#41), an older one (#42) and a finished one (#43, verdict covers it).
        import batch_record
        newest = self._seed_qa_pending_batch()
        rec_dir = Path(newest["path"]).parent
        def rec(n, verdict):
            return {"schema": 1, "repo": "", "integration": "development", "created": "t", "issue": n,
                    "issue_url": f"u{n}", "issue_error": "",
                    "planned": [{"pos": 1, "pr": n, "title": "t", "files": ["z"], "hard": [], "soft": {}}],
                    "outcomes": {str(n): {"status": "merged", "merge_oid": "c" * 40, "reconcile": "ok"}},
                    "landed_order": [n], "sweep_inputs": {}, "verdict": verdict,
                    "path": str(rec_dir / f"batch-2026101{n - 40}T000000Z-{n}.json")}
        older, done = rec(42, None), rec(43, {"value": "clean", "covers": [43], "at": "t", "body": "ok"})
        batch_record.save(older)
        batch_record.save(done)
        return newest, older, done

    def _record_sweep(self, *extra):
        vf = Path(self.primary) / "v.txt"
        vf.write_text("verdict: clean\nran the Small suite in a throwaway clone\n")
        argv = ["merge_cleanup.py", "--primary", str(self.primary), "--integration-branch", "development",
                "--record-sweep", str(vf), *extra]
        with mock.patch.object(sys, "argv", argv), mock.patch.object(merge_cleanup.batch_record, "update") as upd, \
             mock.patch.object(merge_cleanup, "log_err") as err, mock.patch.object(merge_cleanup, "log"):
            rc = merge_cleanup.main()
        return rc, upd, " ".join(c.args[0] for c in err.call_args_list)

    def test_record_sweep_without_batch_records_nothing_and_lists_candidates(self):
        # GH-1780: it used to record on the newest QA-pending batch, which may be another run's.
        newest, older, done = self._seed_sweep_batches()
        before = {b["path"]: Path(b["path"]).read_text() for b in (newest, older, done)}
        rc, upd, err = self._record_sweep()
        self.assertEqual(rc, 2)
        upd.assert_not_called()
        self.assertEqual({p: Path(p).read_text() for p in before}, before)
        self.assertIn("batch-20261017T000000Z-41", err)
        self.assertIn("batch-20261012T000000Z-42", err)
        self.assertNotIn("20261013T000000Z-43", err)  # a batch with a covering verdict is not a candidate

    def test_record_sweep_records_on_exactly_the_named_batch(self):
        import batch_record
        newest, older, _ = self._seed_sweep_batches()
        rc, upd, _ = self._record_sweep("--batch", "batch-20261012T000000Z-42")  # not the newest, #41 is
        self.assertEqual(rc, 0)
        upd.assert_called_once()
        self.assertTrue(merge_cleanup.batch_record.is_batch(upd.call_args.args[0], "20261012T000000Z-42"))
        self.assertFalse(batch_record.qa_pending(json.loads(Path(older["path"]).read_text())))
        self.assertTrue(batch_record.qa_pending(json.loads(Path(newest["path"]).read_text())))

    def test_qa_pending_line_names_the_batch_and_its_integration_branch(self):
        # GH-1780 review r2: the rendered command must work as written for a non-default branch.
        for integration, flag in (("development", ""), ("main", " --integration-branch main")):
            rec = dict(self._seed_qa_pending_batch(), integration=integration)
            self.assertIn(f"--primary <path>{flag} --record-sweep <file> --batch batch-20261017T000000Z-41`",
                          merge_cleanup.batch_record.script_block(rec))

    def test_record_sweep_refuses_a_missing_or_not_qa_pending_batch(self):
        newest, older, done = self._seed_sweep_batches()
        before = {b["path"]: Path(b["path"]).read_text() for b in (newest, older, done)}
        for batch, said in (("batch-20991231T000000Z-9", "no merge batch"), ("batch-20261013T000000Z-43", "not QA pending")):
            rc, upd, err = self._record_sweep("--batch", batch)
            self.assertEqual(rc, 2, batch)
            upd.assert_not_called()
            self.assertIn(said, err)
            self.assertEqual({p: Path(p).read_text() for p in before}, before)

    def test_no_auto_sweep_flag_defers_and_exits_4(self):
        # GH-1383: --no-auto-sweep skips auto-execution and preserves exit 4
        batch = self._seed_qa_pending_batch()
        batch["sweep_inputs"] = {"command": "echo 'all tests green'", "deferred": False}
        batch["_sweep_touched"] = True
        import batch_record
        batch_record.save(batch)

        with mock.patch("merge_cleanup.run_auto_sweep") as m_sweep:
            rc, _, _, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute", "--no-auto-sweep"],
                prs=[{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}])
            self.assertEqual(rc, 4)
            m_sweep.assert_not_called()

    def test_auto_sweep_findings_exits_4(self):
        # GH-1383: When sweep fails, exit 4
        batch = self._seed_qa_pending_batch()
        batch["sweep_inputs"] = {"command": "echo 'assertion failed' && exit 1", "deferred": False}
        batch["_sweep_touched"] = True
        import batch_record
        batch_record.save(batch)

        with mock.patch("merge_cleanup.run_auto_sweep", return_value=4) as m_sweep, \
             mock.patch.object(merge_cleanup, "resolve_merge_policy", side_effect=self._per_batch_policy):
            rc, _, _, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute",
                 "--resume", "--batch", "batch-20261017T000000Z-41"],
                prs=[{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}])
            self.assertEqual(rc, 4)
            m_sweep.assert_called_once()

    def test_run_auto_sweep_clean(self):
        # GH-1383: run_auto_sweep records clean verdict and returns 0
        batch = self._seed_qa_pending_batch()
        batch["sweep_inputs"] = {"command": "echo 'all green'", "deferred": False}
        with mock.patch("merge_cleanup._gh") as m_gh, \
             mock.patch("merge_cleanup.run_isolated_check", return_value=(0, "all green\n", "")) as m_run:
            rc = merge_cleanup.run_auto_sweep(Path(self.primary), batch, "echo 'all green'")
            self.assertEqual(rc, 0)
            loaded = json.loads(Path(batch["path"]).read_text())
            self.assertEqual(loaded.get("verdict", {}).get("value"), "clean")

    def test_run_auto_sweep_findings(self):
        # GH-1383: run_auto_sweep records findings verdict and returns 4
        batch = self._seed_qa_pending_batch()
        batch["sweep_inputs"] = {"command": "echo 'failed' && exit 1", "deferred": False}
        with mock.patch("merge_cleanup._gh") as m_gh, \
             mock.patch("merge_cleanup.run_isolated_check", return_value=(1, "", "failed\n")) as m_run:
            rc = merge_cleanup.run_auto_sweep(Path(self.primary), batch, "echo 'failed' && exit 1")
            self.assertEqual(rc, 4)
            loaded = json.loads(Path(batch["path"]).read_text())
            self.assertEqual(loaded.get("verdict", {}).get("value"), "findings")

    def test_commit_and_push_phase5_writes_skip_ci_on_intermediate(self):
        # GH-1383: Intermediate reconcile commits include [skip ci] to prevent CI push storms
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-b", "development", str(repo)], check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=str(repo), check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=str(repo), check=True)
            (repo / "f.txt").write_text("hello")
            subprocess.run(["git", "add", "f.txt"], cwd=str(repo), check=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=str(repo), check=True)
            initial = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
            subprocess.run(["git", "update-ref", "refs/remotes/origin/development", initial], cwd=repo, check=True)
            # Create a dirty write
            (repo / "f.txt").write_text("modified")

            def fake_net(repo_path, cmd, **kwargs):
                if cmd[0] == "push":
                    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(repo_path), capture_output=True, text=True).stdout.strip()
                    subprocess.run(["git", "update-ref", "refs/remotes/origin/development", head], cwd=str(repo_path), check=True)
                return subprocess.CompletedProcess([], 0, stdout="", stderr="")

            with mock.patch("merge_cleanup._net_git", side_effect=fake_net):
                ok = merge_cleanup.commit_and_push_phase5_writes(42, repo, "development", is_intermediate=True)
                self.assertTrue(ok)
                # Check commit message of HEAD
                msg = subprocess.run(["git", "log", "-1", "--format=%B"], cwd=str(repo), capture_output=True, text=True).stdout
                self.assertIn("chore: reconcile after PR #42 [skip ci]", msg)

                # Final write (not intermediate) should NOT have [skip ci]
                (repo / "f.txt").write_text("modified again")
                ok = merge_cleanup.commit_and_push_phase5_writes(43, repo, "development", is_intermediate=False)
                self.assertTrue(ok)
                msg2 = subprocess.run(["git", "log", "-1", "--format=%B"], cwd=str(repo), capture_output=True, text=True).stdout
                self.assertIn("chore: reconcile after PR #43", msg2)
                self.assertNotIn("[skip ci]", msg2)

    def test_run_auto_sweep_timeout(self):
        # GH-1383: Subprocess timeout in run_auto_sweep records findings verdict and exits 4
        batch = self._seed_qa_pending_batch()
        batch["sweep_inputs"] = {"command": "sleep 100", "deferred": False}
        batch["_sweep_touched"] = True
        import batch_record
        batch_record.save(batch)

        with mock.patch("merge_cleanup._gh") as m_gh, \
             mock.patch("merge_cleanup.run_isolated_check", side_effect=subprocess.TimeoutExpired(cmd="sleep 100", timeout=5, output="test timeout", stderr="")):
            rc = merge_cleanup.run_auto_sweep(Path(self.primary), batch, "sleep 100", timeout=5)
            self.assertEqual(rc, 4)
            loaded = json.loads(Path(batch["path"]).read_text())
            self.assertEqual(loaded.get("verdict", {}).get("value"), "findings")
            self.assertIn("timed out after 5s", loaded.get("verdict", {}).get("body", ""))

    def test_resolve_merge_policy_accepts_canary_command(self):
        # GH-1383: resolve_merge_policy accepts optional qualification.canary_command
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            policy_file = repo / ".merge-cleanup.json"
            policy_file.write_text(json.dumps({
                "preserve_commit_history": False,
                "qualification": {
                    "full_suite": "per_batch",
                    "sweep_command": "echo 'sweep'",
                    "canary_command": "echo 'canary'"
                }
            }))
            policy = merge_cleanup.resolve_merge_policy(repo)
            self.assertEqual(policy["qualification"]["canary_command"], "echo 'canary'")

    def test_intermediate_canary_failure_stops_batch(self):
        # GH-1383: A failing intermediate canary stops the batch with exit 2 before next PR
        policy = {
            "preserve_commit_history": False,
            "strategy": "squash",
            "source": "test",
            "qualification": {
                "full_suite": "per_batch",
                "canary_command": "exit 1"
            }
        }
        with mock.patch.object(merge_cleanup, "resolve_merge_policy", return_value=policy), \
             mock.patch("merge_cleanup.run_isolated_check", return_value=(1, "", "canary broken")):
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute"],
                prs=[
                    {"number": 7, "baseRefName": "development", "title": "t1", "files": ["a"], "body": ""},
                    {"number": 8, "baseRefName": "development", "title": "t2", "files": ["b"], "body": ""}
                ])
            # Exits 2 because intermediate canary failed on PR #7
            self.assertEqual(rc, 2)
            # Only PR #7 was attempted/merged, PR #8 was stopped before execution
            self.assertEqual(merged.call_count, 1)

    def test_intermediate_canary_runs_in_isolated_clone(self):
        # GH-1383 Codex Sol QA P1: intermediate canary must run in disposable clone, not primary
        policy = {
            "preserve_commit_history": False,
            "strategy": "squash",
            "source": "test",
            "qualification": {
                "full_suite": "per_batch",
                "canary_command": "echo canary"
            }
        }
        canary_cwds = []
        def fake_run_session(primary, cmd, timeout=None):
            canary_cwds.append(str(primary))
            return 0, "canary ok\n", ""

        with mock.patch.object(merge_cleanup, "resolve_merge_policy", return_value=policy), \
             mock.patch("merge_cleanup.run_isolated_check", side_effect=fake_run_session):
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute"],
                prs=[
                    {"number": 7, "baseRefName": "development", "title": "t1", "files": ["a"], "body": ""},
                    {"number": 8, "baseRefName": "development", "title": "t2", "files": ["b"], "body": ""}
                ])
            # Exits 4 because QA is pending for the batch (no sweep command declared in test policy)
            self.assertEqual(rc, 4)
            self.assertEqual(len(canary_cwds), 1)
            # The isolation helper receives primary; its actual clone boundary is tested below.
            self.assertEqual(Path(canary_cwds[0]).resolve(), self.primary.resolve())  # real isolation below

    def test_batch_finalization_failure_returns_2(self):
        # GH-1383 Codex Sol QA P1: batch finalization issue-doc-sync failure must return 2
        pdda_sh = self.primary / "utils" / "pdda" / "pdda.sh"
        pdda_sh.parent.mkdir(parents=True, exist_ok=True)
        pdda_sh.write_text("#!/bin/bash\nexit 1\n")
        pdda_sh.chmod(0o755)

        def fake_refresh(n, repo):
            if n == 7:
                return {"number": 7, "state": "OPEN", "mergeable": "MERGEABLE", "headRefOid": "a" * 40, "headRefName": "feat/x", "baseRefName": "development", "labels": [], "mergeCommit": None}
            return {"number": 8, "state": "OPEN", "mergeable": "MERGEABLE", "headRefOid": "b" * 40, "headRefName": "feat/y", "baseRefName": "development", "labels": ["hold"], "title": "hold: t2", "mergeCommit": None}

        with mock.patch("subprocess.run") as m_run:
            m_run.return_value = subprocess.CompletedProcess(["bash", str(pdda_sh), "issue-doc-sync"], 1, stdout="", stderr="sync failed")
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute"],
                prs=[
                    {"number": 7, "baseRefName": "development", "title": "t1", "files": ["a"], "body": ""},
                    {"number": 8, "baseRefName": "development", "title": "hold: t2", "files": ["b"], "body": ""}
                ],
                refresh_values=fake_refresh)
            # Exits 2 because batch finalization failed
            self.assertEqual(rc, 2)
            # PR #7 merged, PR #8 held
            self.assertEqual(merged.call_count, 1)

    def test_batch_finalization_durability_failure_returns_2(self):
        # GH-1383 Codex Sol QA P1: durability check failure during batch finalization returns 2
        pdda_sh = self.primary / "utils" / "pdda" / "pdda.sh"
        pdda_sh.parent.mkdir(parents=True, exist_ok=True)
        pdda_sh.write_text("#!/bin/bash\nexit 0\n")
        pdda_sh.chmod(0o755)

        def fake_refresh(n, repo):
            if n == 7:
                return {"number": 7, "state": "OPEN", "mergeable": "MERGEABLE", "headRefOid": "a" * 40, "headRefName": "feat/x", "baseRefName": "development", "labels": [], "mergeCommit": None}
            return {"number": 8, "state": "OPEN", "mergeable": "MERGEABLE", "headRefOid": "b" * 40, "headRefName": "feat/y", "baseRefName": "development", "labels": ["hold"], "title": "hold: t2", "mergeCommit": None}

        with mock.patch("subprocess.run") as m_run, \
             mock.patch.object(merge_cleanup, "commit_and_push_phase5_writes", side_effect=[True, False]):
            m_run.return_value = subprocess.CompletedProcess(["bash", str(pdda_sh), "issue-doc-sync"], 0, stdout="clean", stderr="")
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--integration-branch", "development", "--execute"],
                prs=[
                    {"number": 7, "baseRefName": "development", "title": "t1", "files": ["a"], "body": ""},
                    {"number": 8, "baseRefName": "development", "title": "hold: t2", "files": ["b"], "body": ""}
                ],
                refresh_values=fake_refresh)
            # Exits 2 because batch finalization durability failed
            self.assertEqual(rc, 2)

    def test_run_command_in_session_kills_process_group_on_timeout(self):
        # GH-1383 Codex Sol QA P1: run_command_in_session must terminate process group descendants on timeout
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            pid_file = tmp_path / "child.pid"
            # Bash script that spawns a background child process and records its pid
            cmd = f'sh -c "sleep 60 & echo \\$! > {pid_file}; wait"'
            with self.assertRaises(subprocess.TimeoutExpired):
                merge_cleanup.run_command_in_session(cmd, cwd=tmp_path, timeout=1)
            self.assertTrue(pid_file.exists(), "child pid file was not created")
            child_pid = int(pid_file.read_text().strip())
            # A killed grandchild may await its new parent's reap; zombies are not running.
            state = subprocess.run(["ps", "-p", str(child_pid), "-o", "stat="],
                                   capture_output=True, text=True)
            alive = state.returncode == 0 and not state.stdout.strip().startswith("Z")
            self.assertFalse(alive, f"Descendant process {child_pid} was not killed on timeout")



    def _noop_publication_repo(self):
        self._takeover_seed()
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.primary, text=True).strip()
        subprocess.run(["git", "update-ref", "refs/remotes/origin/development", head], cwd=self.primary, check=True)
        return head

    def test_noop_publication_already_remote_skips_push(self):
        self._noop_publication_repo()
        calls = []
        def network(repo, cmd, **kw):
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd, 0 if cmd[0] == "fetch" else 1, "", "unneeded push invoked")
        with mock.patch.object(merge_cleanup, "_net_git", side_effect=network):
            self.assertTrue(merge_cleanup.commit_and_push_phase5_writes(1390, self.primary, "development"))
        self.assertFalse(any(x[0] == "push" for x in calls))
        self.assertTrue(any(x[0] == "fetch" for x in calls))

    def test_noop_publication_unpublished_commit_still_pushes(self):
        self._noop_publication_repo()
        (self.primary / "seed").write_text("unpublished")
        subprocess.run(["git", "add", "seed"], cwd=self.primary, check=True)
        subprocess.run(["git", "commit", "-qm", "unpublished"], cwd=self.primary, check=True)
        calls = []
        def network(repo, cmd, **kw):
            calls.append(cmd)
            if cmd[0] == "push":
                head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
                subprocess.run(["git", "update-ref", "refs/remotes/origin/development", head], cwd=repo, check=True)
            return subprocess.CompletedProcess(cmd, 0, "", "")
        with mock.patch.object(merge_cleanup, "_net_git", side_effect=network):
            self.assertTrue(merge_cleanup.commit_and_push_phase5_writes(1390, self.primary, "development"))
        self.assertEqual(sum(x[0] == "push" for x in calls), 1)

    def test_noop_publication_fetch_failure_never_pushes(self):
        self._noop_publication_repo()
        calls = []
        def network(repo, cmd, **kw):
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd, 1 if cmd[0] == "fetch" else 0, "", "offline")
        with mock.patch.object(merge_cleanup, "_net_git", side_effect=network):
            self.assertFalse(merge_cleanup.commit_and_push_phase5_writes(1390, self.primary, "development"))
        self.assertFalse(any(x[0] == "push" for x in calls))

    def test_noop_publication_empty_refs_fail_closed(self):
        self._noop_publication_repo()
        original = merge_cleanup.run_git
        def git(repo, cmd, **kw):
            if cmd[0] == "rev-parse":
                return subprocess.CompletedProcess(cmd, 0, "", "")
            return original(repo, cmd, **kw)
        with mock.patch.object(merge_cleanup, "run_git", side_effect=git), \
             mock.patch.object(merge_cleanup, "_net_git", return_value=subprocess.CompletedProcess([], 0, "", "")):
            self.assertFalse(merge_cleanup.commit_and_push_phase5_writes(1390, self.primary, "development"))

    def _takeover_seed(self):
        subprocess.run(["git", "config", "user.name", "fixture"], cwd=self.primary, check=True)
        subprocess.run(["git", "config", "user.email", "fixture@example.invalid"], cwd=self.primary, check=True)
        (self.primary / "seed").write_text("fixture")
        subprocess.run(["git", "add", "seed"], cwd=self.primary, check=True)
        subprocess.run(["git", "commit", "-qm", "fixture"], cwd=self.primary, check=True)

    def test_takeover_sweep_keeps_guard_and_has_no_cleanup_trap(self):
        self._takeover_seed()
        batch = self._seed_qa_pending_batch()
        command = ('T=$(mktemp -d) && git clone --no-local ' + str(self.primary)
                   + ' "$T" && cd "$T" && echo checked')
        with mock.patch.object(merge_cleanup, "_gh"), mock.patch.object(
                merge_cleanup, "run_command_in_session", return_value=(0, "checked", "")) as run:
            self.assertEqual(merge_cleanup.run_auto_sweep(self.primary, batch, command), 0)
        args, kwargs = run.call_args
        self.assertNotIn("rm -rf", args[0])
        self.assertNotEqual(Path(kwargs["cwd"]).resolve(), self.primary.resolve())
        self.assertTrue(Path(kwargs["cwd"]).is_dir())

    def test_takeover_sweep_real_clone_retains_sentinel_and_independent_objects(self):
        self._takeover_seed()
        batch = self._seed_qa_pending_batch()
        with mock.patch.object(merge_cleanup, "_gh"), mock.patch.object(
                merge_cleanup, "run_command_in_session", wraps=merge_cleanup.run_command_in_session) as run:
            self.assertEqual(merge_cleanup.run_auto_sweep(
                self.primary, batch, "printf checked > takeover-sentinel"), 0)
        clone = Path(run.call_args.kwargs["cwd"])
        self.assertFalse((self.primary / "takeover-sentinel").exists())
        self.assertEqual((clone / "takeover-sentinel").read_text(), "checked")
        self.assertTrue((clone / ".git").is_dir())
        self.assertFalse((clone / ".git/objects/info/alternates").exists())

    def test_takeover_empty_allocation_never_clones_or_dispatches(self):
        batch = self._seed_qa_pending_batch()
        with mock.patch.object(merge_cleanup, "_gh"), mock.patch.object(
                merge_cleanup.tempfile, "mkdtemp", return_value=""), mock.patch.object(
                merge_cleanup, "_net_git") as clone, mock.patch.object(
                merge_cleanup, "run_command_in_session", return_value=(0, "wrong", "")) as run:
            self.assertEqual(merge_cleanup.run_auto_sweep(self.primary, batch, "echo check"), 4)
        clone.assert_not_called()
        run.assert_not_called()

    def test_takeover_early_canary_failure_keeps_reconciliation_debt(self):
        policy = {"preserve_commit_history": False, "strategy": "squash", "source": "fixture",
                  "qualification": {"full_suite": "per_batch", "canary_command": "exit 1"}}
        with mock.patch.object(merge_cleanup, "resolve_merge_policy", return_value=policy), \
             mock.patch.object(merge_cleanup, "run_isolated_check", create=True, return_value=(1, "", "red")), \
             mock.patch.object(merge_cleanup, "run_command_in_session", return_value=(1, "", "red")), \
             mock.patch.object(merge_cleanup, "_record_batch_outcomes",
                               wraps=merge_cleanup._record_batch_outcomes) as recorded:
            rc, _, merged, _, _ = self._drive_phase5(
                ["--primary", str(self.primary), "--execute"], prs=[
                    {"number": 7, "baseRefName": "development", "title": "one", "files": [], "body": ""},
                    {"number": 8, "baseRefName": "development", "title": "two", "files": [], "body": ""}])
        self.assertEqual(rc, 2)
        self.assertEqual(merged.call_count, 1)
        self.assertNotIn(7, recorded.call_args.args[2]["reconciled"])

    def test_takeover_nonzero_leader_does_not_leave_redirected_descendant(self):
        import shlex
        pidfile = Path(self.temp_dir) / "descendant.pid"
        child = "import signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); time.sleep(60)"
        leader = ("import subprocess,sys,time,pathlib; p=subprocess.Popen([sys.executable,'-c',"
                  + repr(child) + "],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); "
                  + "pathlib.Path(" + repr(str(pidfile)) + ").write_text(str(p.pid)); time.sleep(.2); sys.exit(1)")
        rc, _, _ = merge_cleanup.run_command_in_session(
            shlex.quote(sys.executable) + " -c " + shlex.quote(leader), self.primary, timeout=5)
        self.assertEqual(rc, 1)
        pid = int(pidfile.read_text())
        state = subprocess.run(["ps", "-p", str(pid), "-o", "stat="], capture_output=True, text=True)
        live = state.returncode == 0 and not state.stdout.strip().startswith("Z")
        if live:  # only our deliberately created fixture child; retain a truthful red result
            os.kill(pid, 9)
        self.assertFalse(live, "redirected TERM-ignoring descendant survived the failed leader")

    def _open(self, n, base="development", **over):
        d = {"number": n, "state": "OPEN", "mergeable": "MERGEABLE", "headRefOid": "a" * 40,
             "headRefName": "feat/x", "baseRefName": base, "labels": [], "mergeCommit": None}
        d.update(over)
        return d

    def test_held_predecessor_blocks_its_hard_dependent(self):
        # GH-1140 fq2-r2: a hold protects the successor too — PR 8 (hard-depends on held PR 7)
        # must not merge and must be reported blocked; neither PR lands.
        rc, _, merged, _, _ = self._drive_phase5(
            ["--primary", str(self.primary), "--integration-branch", "development", "--execute"],
            prs=[{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": "",
                  "_hard_deps": [], "_soft_deps": []},
                 {"number": 8, "baseRefName": "development", "title": "d", "files": [],
                  "body": "depends on #7", "_hard_deps": [7], "_soft_deps": []}],
            refresh_values=[self._open(7), self._open(7, labels=[{"name": "do-not-merge"}]),
                            self._open(8)])
        self.assertFalse(merged.called)          # neither the held PR nor its dependent merges
        self.assertEqual(rc, 3)                  # the blocked dependent is a real handoff

    def test_late_hold_label_prevents_the_merge(self):
        # GH-1140/#444: a hold label that appears only at the final eligibility refresh must
        # stop the merge; like the initial check's holds it is an expected skip, not rc 3.
        rc, _, merged, _, _ = self._drive_phase5(
            ["--primary", str(self.primary), "--integration-branch", "development", "--execute"],
            prs=[{"number": 7, "baseRefName": "development", "title": "t", "files": [], "body": ""}],
            # first refresh: a word-boundary non-hold title ("wipe" ≠ "wip"); final refresh: a late
            # TITLE hold marker (GH-1140 trim: folds the title-regex check into this case)
            refresh_values=[self._open(7, title="wipe the fixtures"),
                            self._open(7, title="feat: x (do not merge: soak owed)")])
        self.assertEqual(rc, 0)
        self.assertFalse(merged.called)
        self.assertTrue(self.pruner.called)

    # --- GH-1903: --slow-path-receipt (driver-enforced Slow Path hold clearing) -------------------
    A40, B40 = "a" * 40, "b" * 40
    SP = [{"name": "hold: slow-path"}]

    @staticmethod
    def _receipt(head, marker="## SHA-Bound Slow Path Receipt", extra=""):
        return f"{marker}\n\nHead SHA: `{head}`\n{extra}"

    def _slow_path(self, refresh, bodies, execute=True, flagged=True, **kw):
        """Drive one PR (#7) through the loop with a scripted comment list and one ordered action trace.
        `bodies` is a list of comment bodies, or a callable returning that list per comments read."""
        trace, logs = [], []
        shutil.rmtree(Path(self.temp_dir) / "sentinel-home", ignore_errors=True)  # one test drives the loop repeatedly

        def gh_hook(args):
            if args[:3] == ["pr", "view", "7"] and args[-1] == "comments":
                trace.append("comments")
                got = bodies() if callable(bodies) else bodies
                return subprocess.CompletedProcess(args, 0, json.dumps({"comments": [{"body": b} for b in got]}), "")
            if args[:3] == ["pr", "edit", "7"] and "--remove-label" in args:
                trace.append(("edit", args[args.index("--remove-label") + 1]))
                return subprocess.CompletedProcess(args, 0, "", "")
            return None

        merge_effect = kw.pop("merge_effect", None) or (lambda *a, **k: (True, "f" * 40))

        def merging(*a, **k):
            trace.append("merge")
            return merge_effect(*a, **k)

        argv = ["--primary", str(self.primary), "--integration-branch", "development", "--prs", f"7@{self.A40}"]
        argv += ["--slow-path-receipt", f"7@{self.A40}"] if flagged else []
        argv += ["--execute"] if execute else []
        argv += kw.pop("extra_argv", [])
        real_record = merge_cleanup._record_merge_outcome
        with mock.patch.object(merge_cleanup, "_record_merge_outcome",
                               side_effect=lambda *a, **k: (trace.append("recorded"), real_record(*a, **k))[1]), \
             mock.patch.object(merge_cleanup, "_sleep"), \
             mock.patch.object(merge_cleanup, "log", side_effect=logs.append), \
             mock.patch.object(merge_cleanup, "log_err", side_effect=logs.append):
            rc, _, merged, _, _ = self._drive_phase5(
                argv, prs=[{"number": 7, "baseRefName": "development", "title": "Critical: x", "files": [], "body": "",
                            "headRefOid": self.A40, "headRefName": "feat/x"}],
                refresh_values=refresh, gh_hook=gh_hook, merge_effect=merging, **kw)
        return rc, merged, trace, "\n".join(str(m) for m in logs)

    def _held(self, **over):
        return self._open(7, labels=over.pop("labels", self.SP), title=over.pop("title", "Critical: x"), **over)

    def test_slow_path_receipt_lands_held_pr_and_clears_hold_after_merge(self):
        # A1: the unchanged loop skips this held PR. Plain-line and heading markers both count.
        for marker in ("SHA-Bound Slow Path Receipt", "## SHA-Bound Slow Path Receipt"):
            rc, merged, trace, _ = self._slow_path(lambda n, repo: self._held(),
                                                   [self._receipt(self.A40, marker)])
            self.assertEqual(rc, 0)
            self.assertEqual(merged.call_count, 1)
            edits = [t for t in trace if isinstance(t, tuple)]
            self.assertEqual(edits, [("edit", "hold: slow-path")])
            self.assertLess(trace.index("merge"), trace.index("recorded"))
            self.assertLess(trace.index("recorded"), trace.index(edits[0]))  # only after the confirmed landing

    def test_slow_path_unconfirmed_merge_never_touches_the_hold(self):
        # A1b: the merge helper is reached and reports no landing; the hold stays.
        rc, merged, trace, _ = self._slow_path(lambda n, repo: self._held(), [self._receipt(self.A40)],
                                               merge_effect=lambda *a, **k: (False, ""))
        self.assertEqual((rc, merged.call_count), (2, 1))
        self.assertFalse([t for t in trace if isinstance(t, tuple)])

    def test_slow_path_receipt_must_declare_the_pinned_head(self):
        # A2: a receipt for another head that mentions the pin, and a template marker line, both refuse
        # with exit 3 (not a completed run). A2b: a receipt valid at the first read and gone at the last.
        stale = self._receipt(self.B40, extra=f"Previously reviewed: {self.A40}")
        template = self._receipt(self.A40, marker="SHA-Bound Slow Path Receipt (TEMPLATE — not issued)")
        two_heads = self._receipt(self.A40, extra=f"Head SHA: {self.B40}")
        vtab_marker = f"SHA-Bound Slow Path Receipt\x0b(TEMPLATE — not issued)\nHead SHA: {self.A40}"
        vtab_head = f"SHA-Bound Slow Path Receipt\nHead SHA: {self.A40}\x0b(TEMPLATE — not issued)"
        odd_tick = f"SHA-Bound Slow Path Receipt\nHead SHA: {self.A40}`"
        for bodies in ([stale], [template], [two_heads], [f"mentions {self.A40} only"], [],
                       [vtab_marker], [vtab_head], [odd_tick]):
            rc, merged, trace, logs = self._slow_path(lambda n, repo: self._held(), bodies)
            self.assertEqual(rc, 3, bodies)
            self.assertFalse(merged.called)
            self.assertFalse([t for t in trace if isinstance(t, tuple)])
            self.assertIn("slow-path receipt", logs)
            self.assertFalse(self.pruner.called)  # Phase 6 teardown is not entered
        reads = []

        def vanishing():
            reads.append(1)
            return [self._receipt(self.A40)] if len(reads) < 3 else []  # first read, poll re-read, final read

        rc, merged, trace, logs = self._slow_path(lambda n, repo: self._held(), vanishing)
        self.assertEqual((rc, merged.called, len(reads)), (3, False, 3))
        self.assertIn("at final eligibility", logs)

    def test_slow_path_receipt_waives_only_the_sole_canonical_hold(self):
        # A3: any second veto, a look-alike label or a title marker refuses. A3b: no hold at all refuses.
        good = [self._receipt(self.A40)]
        for over in ({"labels": self.SP + [{"name": "hold: slow-path human signoff"}]},
                     {"labels": [{"name": "blocked: slow-path"}]},
                     {"labels": self.SP + [{"name": "do-not-merge"}]},
                     {"title": "Critical: x (DNM: human signoff)"},
                     {"labels": []}):
            rc, merged, trace, logs = self._slow_path(lambda n, repo, o=over: self._held(**o), good)
            self.assertEqual((rc, merged.called), (3, False), over)
            self.assertFalse([t for t in trace if isinstance(t, tuple)])
        # a second veto that arrives only at the final refresh
        seq = iter([self._held(), self._held(labels=self.SP + [{"name": "do-not-merge"}])])
        rc, merged, _, logs = self._slow_path(lambda n, repo: next(seq), good)
        self.assertEqual((rc, merged.called), (3, False))
        self.assertIn("at final eligibility", logs)

    def test_changes_requested_is_never_merged(self):
        # A4/A4b: unflagged and otherwise green; the unchanged loop merges both. A4c: flagged with a valid receipt.
        seq = iter([self._open(7), self._open(7, reviewDecision="CHANGES_REQUESTED")])
        rc, merged, _, logs = self._slow_path(lambda n, repo: next(seq), [], flagged=False)
        self.assertEqual((rc, merged.called), (3, False))
        self.assertIn("at final eligibility", logs)
        prep = mock.Mock(side_effect=lambda pr, primary, branch, wd: {"clone": wd, "merge_rc": 0, "error": ""})
        rc, merged, _, _ = self._slow_path(lambda n, repo: self._open(7, reviewDecision="CHANGES_REQUESTED"), [],
                                           flagged=False, prep=prep)
        self.assertEqual((rc, merged.called, prep.called), (3, False, False))
        rc, merged, trace, logs = self._slow_path(lambda n, repo: self._held(reviewDecision="CHANGES_REQUESTED"),
                                                  [self._receipt(self.A40)])
        self.assertEqual((rc, merged.called, trace), (3, False, []))
        self.assertIn("CHANGES_REQUESTED", logs)

    def test_slow_path_conflict_is_handed_off_never_repaired(self):
        # A5: the landing merge conflicts in overlay mode -> handoff before any repair slot or resolver.
        conflict = lambda pr, primary, branch, wd: {"clone": wd, "merge_rc": 1, "error": ""}
        with mock.patch.object(merge_cleanup, "resolve_ledger_conflict") as resolver, \
             mock.patch.object(merge_cleanup.attempt_record, "reserve") as reserve, \
             mock.patch.object(merge_cleanup.ledger_merge, "extract_conflict_set", return_value=(True, {"x.py"}, "")):
            rc, merged, trace, logs = self._slow_path(lambda n, repo: self._held(), [self._receipt(self.A40)],
                                                      prep=conflict)
        self.assertEqual((rc, merged.called, resolver.called, reserve.called), (3, False, False, False))
        self.assertIn("never repaired in place", logs)
        # A5b: MERGEABLE at the first read, CONFLICTING only at the final read, merge strategy -> no rung at all.
        seq = iter([self._held(), self._held(mergeable="CONFLICTING")])
        with mock.patch.object(merge_cleanup, "land_via_local_merge") as local_rung:
            rc, merged, trace, logs = self._slow_path(lambda n, repo: next(seq), [self._receipt(self.A40)],
                                                      extra_argv=["--strategy", "merge"])
        self.assertEqual((rc, merged.called, local_rung.called), (3, False, False))
        self.assertFalse([t for t in trace if isinstance(t, tuple)])

    def test_slow_path_dry_run_forecast_matches_execute(self):
        good = [self._receipt(self.A40)]
        # A5c: a CONFLICTING flagged PR previews as a handoff, never as a landing.
        rc, _, _, logs = self._slow_path(lambda n, repo: self._held(mergeable="CONFLICTING"), good, execute=False)
        self.assertIn("would hand it off", logs)
        self.assertNotIn("Would merge", logs)
        # A8: the mergeability poll substitutes a snapshot at another head -> refused before preparation.
        prep = mock.Mock(side_effect=lambda pr, primary, branch, wd: {"clone": wd, "merge_rc": 0, "error": ""})
        seq = iter([self._held(mergeable="UNKNOWN"), self._held(headRefOid=self.B40)])
        rc, _, _, logs = self._slow_path(lambda n, repo: next(seq), good, execute=False, prep=prep)
        self.assertEqual((rc, prep.called), (3, False))
        self.assertIn("after the mergeability poll", logs)
        self.assertNotIn("would land", logs)
        # A8 control: the same poll with the head unchanged previews the landing.
        seq = iter([self._held(mergeable="UNKNOWN"), self._held()])
        rc, _, _, logs = self._slow_path(lambda n, repo: next(seq), good, execute=False)
        self.assertEqual(rc, 0)
        self.assertIn(f"would land it under the receipt at {self.A40[:10]}", logs)
        # A8b: a second veto, or a review veto, that arrives with the poll snapshot.
        for late in (self._held(labels=self.SP + [{"name": "do-not-merge"}]),
                     self._held(reviewDecision="CHANGES_REQUESTED")):
            prep.reset_mock()
            seq = iter([self._held(mergeable="UNKNOWN"), late])
            rc, _, _, _ = self._slow_path(lambda n, repo: next(seq), good, execute=False, prep=prep)
            self.assertEqual((rc, prep.called), (3, False))
        # A poll snapshot that is no longer OPEN is never prepared, even though nothing on it is a veto.
        prep.reset_mock()
        seq = iter([self._held(mergeable="UNKNOWN"), self._open(7, state="CLOSED")])
        rc, _, _, _ = self._slow_path(lambda n, repo: next(seq), good, execute=False, prep=prep)
        self.assertFalse(prep.called)
        # A9: pending is conditional, unreadable is deferred, neither is an unconditional would-merge.
        for state, expect in (("pending", "once its required checks pass"), ("unknown", "no landing forecast")):
            rc, _, _, logs = self._slow_path(lambda n, repo: self._held(), good, execute=False,
                                             checks=lambda *a, **k: (state, "ci"))
            self.assertIn(expect, logs)
            self.assertNotIn("Would merge", logs)

    def test_slow_path_receipt_flag_parse_refusals(self):
        base = ["merge_cleanup.py", "--primary", str(self.primary)]
        for extra, msg in ((["--prs", f"7@{self.A40}", "--slow-path-receipt", "7@abc1234"], "full 40-hex"),
                           (["--prs", "8", "--slow-path-receipt", f"7@{self.A40}"], "is not in --prs"),
                           (["--prs", "7", "--slow-path-receipt", f"7@{self.A40}"], "must pin #7"),
                           (["--prs", f"7@{self.B40}", "--slow-path-receipt", f"7@{self.A40}"], "must pin #7")):
            err = io.StringIO()
            with mock.patch.object(sys, "argv", base + extra), contextlib.redirect_stderr(err), \
                 self.assertRaises(SystemExit) as stop:
                merge_cleanup.main()
            self.assertEqual(stop.exception.code, 2)
            self.assertIn(msg, err.getvalue())

class TestDanglingSymlinkPrune(unittest.TestCase):
    """Phase 6 prune missed two whole classes of dangling link (fixed 2026-09-05).

    Found when a run reported a clean prune and two dead links survived it:
      1. a hardcoded dir list skipped real installs (~/.gemini/antigravity-cli/skills)
      2. a depth-1 iterdir() could not see a dead link INSIDE a real skill directory
         (~/.claude/skills/front-door/SKILL.md)
    Sibling defect from the same run — Phase 5 merging vetoed PRs — is GH-444.
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self._real_home = Path.home
        # merge_cleanup resolves search roots through Path.home() at call time.
        Path.home = staticmethod(lambda: self.tmp)
        self.gone = self.tmp / "deleted-source-repo"

    def tearDown(self):
        Path.home = self._real_home
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _link(self, rel_path):
        p = self.tmp / rel_path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.symlink_to(self.gone / rel_path.split("/")[-1])
        return p

    def test_finds_globbed_and_nested_dangling_links(self):
        # (2) dead link nested inside a real skill dir — invisible to a depth-1 scan
        nested = self._link(".claude/skills/front-door/SKILL.md")
        # (1) a skills dir that was never in the hardcoded list
        globbed = self._link(".gemini/antigravity-cli/skills/recon")
        live_target = self.tmp / "live-repo" / "real"
        live_target.mkdir(parents=True)
        healthy = self.tmp / ".claude" / "skills" / "healthy"
        healthy.symlink_to(live_target)

        prune_dangling_skill_symlinks(dry_run=False)

        self.assertFalse(nested.is_symlink(), "nested dangling link survived the prune")
        self.assertFalse(globbed.is_symlink(), "globbed-dir dangling link survived the prune")
        self.assertTrue(healthy.is_symlink(), "prune must not remove a healthy link")
        self.assertFalse(
            nested.parent.exists(), "skill dir left empty by the prune should be cleared"
        )

    def test_dry_run_mutates_nothing(self):
        nested = self._link(".claude/skills/front-door/SKILL.md")
        prune_dangling_skill_symlinks(dry_run=True)
        self.assertTrue(nested.is_symlink(), "dry run must not delete anything")

    def test_never_descends_through_a_symlinked_skills_dir(self):
        # A skills/ dir that is itself a symlink points back at a source repo; walking it
        # would delete real links there rather than install stubs.
        source = self.tmp / "source-repo" / "skills"
        source.mkdir(parents=True)
        (source / "dead").symlink_to(self.gone / "dead")
        linked_root = self.tmp / ".codex" / "skills"
        linked_root.parent.mkdir(parents=True, exist_ok=True)
        linked_root.symlink_to(source)

        prune_dangling_skill_symlinks(dry_run=False)

        self.assertTrue(
            (source / "dead").is_symlink(),
            "prune walked through a symlinked skills root into the source repo",
        )


class TestMergeCleanupActivityAndCompletion(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.tmp = Path(self.tmp_dir.name)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_inspect_file_activity_windows(self):
        repo = self.tmp / "test_repo"
        repo.mkdir(parents=True)
        now = 1700000000.0

        # File modified 5 minutes ago (300s) -> active writing (10m)
        f_recent = repo / "recent.py"
        f_recent.write_text("print('recent')")
        os.utime(f_recent, (now - 300, now - 300))

        # File modified 30 minutes ago (1800s) -> idle (60m)
        f_idle = repo / "idle.py"
        f_idle.write_text("print('idle')")
        os.utime(f_idle, (now - 1800, now - 1800))

        # File modified 2 hours ago (7200s)
        f_old = repo / "old.py"
        f_old.write_text("print('old')")
        os.utime(f_old, (now - 7200, now - 7200))

        # Ephemeral files that must be ignored
        git_dir = repo / ".git"
        git_dir.mkdir()
        (git_dir / "index").write_text("git")
        os.utime(git_dir / "index", (now - 100, now - 100))

        node_mod = repo / "node_modules" / "pkg"
        node_mod.mkdir(parents=True)
        (node_mod / "pkg.js").write_text("js")
        os.utime(node_mod / "pkg.js", (now - 100, now - 100))

        wal = repo / "data.sqlite-wal"
        wal.write_text("wal")
        os.utime(wal, (now - 100, now - 100))

        act = inspect_file_activity(repo, now_ts=now)
        self.assertEqual(act["activity_tier"], "ACTIVE_WRITING")
        self.assertEqual(act["modified_10m_count"], 1)
        self.assertIn("recent.py", act["modified_10m_files"])
        self.assertEqual(act["modified_60m_count"], 2)

        # Remove the 10m file, re-evaluate -> RECENT_IDLE
        f_recent.unlink()
        act_idle = inspect_file_activity(repo, now_ts=now)
        self.assertEqual(act_idle["activity_tier"], "RECENT_IDLE")
        self.assertEqual(act_idle["modified_10m_count"], 0)
        self.assertEqual(act_idle["modified_60m_count"], 1)

        # Remove the 60m file, re-evaluate -> DORMANT
        f_idle.unlink()
        act_dormant = inspect_file_activity(repo, now_ts=now)
        self.assertEqual(act_dormant["activity_tier"], "DORMANT")
        self.assertEqual(act_dormant["modified_10m_count"], 0)
        self.assertEqual(act_dormant["modified_60m_count"], 0)

    def test_resolve_canonical_issue(self):
        repo = self.tmp / "gh-radar-umbrella-rescore"
        repo.mkdir()

        # 1. From branch name
        self.assertEqual(resolve_canonical_issue(repo, branch_name="feat/gh593-radar-umbrella-rescore"), 593)
        self.assertEqual(resolve_canonical_issue(repo, branch_name="fix/gh-440-review-findings"), 440)

        # 2. From folder name
        repo_named = self.tmp / "XYZ-forge-gh595"
        repo_named.mkdir()
        self.assertEqual(resolve_canonical_issue(repo_named, branch_name="development"), 595)

    def test_inspect_completion_confidence(self):
        repo = self.tmp / "repo"
        repo.mkdir()
        (repo / ".git").mkdir()

        # Dirty working tree -> Incomplete
        res_dirty = inspect_completion_confidence(repo, {"dirty_count": 3, "is_clean": False, "has_unpushed": False})
        self.assertFalse(res_dirty["completed"])
        self.assertEqual(res_dirty["confidence"], "HIGH")
        self.assertIn("3 dirty files", res_dirty["summary"])

        # Clean with unpushed commits and no QA attestation -> recommend deep scan
        res_unpushed = inspect_completion_confidence(repo, {"dirty_count": 0, "is_clean": True, "has_unpushed": True})
        self.assertFalse(res_unpushed["completed"])
        self.assertTrue(res_unpushed["recommend_deep_scan"])
        self.assertEqual(res_unpushed["confidence"], "MEDIUM")

    def test_format_issue_marker_body(self):
        info = {
            "name": "gh592-express-receipt",
            "path": "/Users/noelsaw/marathon-clones/gh592-express-receipt",
            "current_branch": "fix/gh592-express-receipt",
            "head_sha": "eea51a34",
            "is_clean": True,
            "dirty_count": 0,
            "activity": {
                "activity_tier": "DORMANT",
                "modified_10m_count": 0,
                "modified_60m_count": 0,
                "latest_file": "test/gh592.py"
            },
            "completion": {
                "summary": "QA approval attestation found; code complete"
            },
            "agent_followup": None
        }
        body = format_issue_marker_body(info)
        self.assertIn("gh592-express-receipt", body)
        self.assertIn("fix/gh592-express-receipt", body)
        self.assertIn("DORMANT", body)
        self.assertIn("QA approval attestation found", body)


# GH-534 Phase A suites live in their own module and are collected here so this file stays the
# one registered entry point (A.6). `from ... import *` is deliberate: unittest discovers classes
# by module attribute, and a named list would silently drop a new class.
from gh534_phase_a_tests import *  # noqa: E402,F401,F403
from gh534_phase_b_tests import *  # noqa: E402,F401,F403
from gh534_phase_c_tests import *  # noqa: E402,F401,F403


class TestGh1226AllowlistHelpers(unittest.TestCase):
    """GH-1226: the --prs parser, the pin verifier, the required-checks reader and the merge
    confirmation's pin rule (Kimi K3 review on #1227; cases adapted from #1231)."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="gh1226-")
        self.addCleanup(shutil.rmtree, self.temp_dir, True)
        self.primary = Path(self.temp_dir)
        origin = mock.patch.object(merge_cleanup, "origin_url", return_value="")
        origin.start()
        self.addCleanup(origin.stop)

    @staticmethod
    def _open(n, head, draft=False):
        return {"number": n, "headRefOid": head, "isDraft": draft}

    def _record(self, pins):
        path = merge_cleanup.selection_path(self.primary, "", "development")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"prs": {str(n): sha for n, sha in pins.items()}}))

    def test_parse_accepts_bare_pinned_and_hash_entries(self):
        self.assertEqual(merge_cleanup.parse_pr_list("783, #811@ABCDEF1"), [(783, None), (811, "abcdef1")])

    def test_parse_rejects_malformed_entries(self):
        for bad in ("0", "x", "783@zz", "783@abc", ","):
            with self.assertRaises(Exception, msg=bad):
                merge_cleanup.parse_pr_list(bad)

    def test_inline_pin_needs_no_record_and_returns_the_full_head(self):
        got = merge_cleanup.verify_selection(self.primary, "development", {7: "aaaaaaa"}, [self._open(7, "a" * 40)])
        self.assertEqual(got, {7: "a" * 40})

    def test_bare_entry_without_a_dry_run_record_refuses(self):
        self.assertIsNone(merge_cleanup.verify_selection(self.primary, "development", {7: None},
                                                         [self._open(7, "a" * 40)]))

    def test_bare_entry_uses_the_record_and_an_unrecorded_pr_refuses(self):
        self._record({7: "a" * 40})
        opened = [self._open(7, "a" * 40), self._open(8, "b" * 40)]
        self.assertEqual(merge_cleanup.verify_selection(self.primary, "development", {7: None}, opened), {7: "a" * 40})
        self.assertIsNone(merge_cleanup.verify_selection(self.primary, "development", {7: None, 8: None}, opened))

    def test_moved_draft_or_closed_listed_pr_refuses(self):
        for opened in ([self._open(7, "b" * 40)], [self._open(7, "a" * 40, draft=True)], []):
            self.assertIsNone(merge_cleanup.verify_selection(self.primary, "development", {7: "a" * 40}, opened),
                              opened)

    def test_required_checks_are_read_from_buckets(self):
        def state(rc, out="", err=""):
            with mock.patch.object(merge_cleanup, "_gh", return_value=subprocess.CompletedProcess([], rc, out, err)):
                return merge_cleanup.required_checks_state(7, self.primary)[0]
        row = lambda b: json.dumps([{"name": "pytest", "bucket": b}])
        self.assertEqual(state(0, row("pass")), "ok")
        self.assertEqual(state(0, row("skipping")), "ok")
        self.assertEqual(state(8, row("pending")), "pending")
        self.assertEqual(state(1, row("fail")), "failing")
        self.assertEqual(state(1, err="no required checks reported on the 'development' branch"), "ok")
        self.assertEqual(state(1, err="HTTP 502"), "unknown")

    def test_merge_confirmation_counts_only_the_pinned_head(self):
        # Kimi K3 on #1227: both the zero-exit and the failed-command path must reject an off-pin merge.
        policy = {"strategy": "squash", "preserve_commit_history": False, "source": "t"}
        for rc in (0, 1):
            for head, landed in (("b" * 40, False), ("a" * 40, True)):
                merge_cleanup._MATCH_HEAD[7] = "a" * 40
                merged = {"state": "MERGED", "headRefOid": head, "mergeCommit": {"oid": "c" * 40}}
                with mock.patch.object(merge_cleanup, "resolve_merge_policy", return_value=policy), \
                     mock.patch.object(merge_cleanup, "check_merge_capability"), \
                     mock.patch.object(merge_cleanup.time, "sleep"), \
                     mock.patch.object(merge_cleanup, "_gh", return_value=subprocess.CompletedProcess([], rc, "", "")) as gh, \
                     mock.patch.object(merge_cleanup, "refresh_pr", return_value=merged):
                    ok, _ = merge_cleanup.execute_pr_merge(7, self.primary, dry_run=False)
                self.assertEqual(ok, landed, (rc, head[:1]))
                self.assertIn("--match-head-commit", gh.call_args_list[0].args[0])

    def test_batch_issue_records_the_allowlist_and_a_resume_adds_to_it(self):
        import batch_record
        rec = batch_record.new(self.primary, "", "development", [{"number": 7, "title": "t"}])
        batch_record.set_allowlist(rec, {7: "a" * 40})
        batch_record.set_allowlist(rec, {8: "b" * 40})
        block = batch_record.script_block(rec)
        self.assertIn("## Allowlist (--prs, GH-1226)", block)
        self.assertIn("#7 @ `aaaaaaaaaa`", block)
        self.assertIn("#8 @ `bbbbbbbbbb`", block)


class TestBatchRecordStaleState(unittest.TestCase):
    """GH-1140: the batch record must not trust captured-once state — pins the resume refresh,
    the save-time merge, QA-debt reachability, the title veto, and the executable sweep command."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="gh1140-helper-")
        self.primary = Path(self.temp_dir) / "primary"
        self.primary.mkdir(parents=True)

    def _rec(self, tmpdir, planned=None, outcomes=None, landed=None, verdict=None, sweep=None):
        import batch_record
        # the real layout: batch files live in the coordinator dir attempt_record derives from
        # (primary, origin) — not the bare tempdir
        rec_dir = batch_record._dir(Path(tmpdir), "ex/ample")
        rec_dir.mkdir(parents=True, exist_ok=True)
        path = str(rec_dir / "batch-20261018T000000Z-1.json")
        rec = {"schema": 1, "repo": "ex/ample", "integration": "development", "created": "t",
               "issue": 55, "issue_url": "u", "issue_error": "",
               "planned": planned if planned is not None else
                   [{"pos": 1, "pr": 1, "title": "old", "files": ["a"], "hard": [], "soft": {}}],
               "outcomes": outcomes if outcomes is not None else {"1": {"status": "unattempted"}},
               "landed_order": landed or [], "sweep_inputs": sweep or {}, "verdict": verdict,
               "path": path}
        batch_record.save(rec)
        return rec

    def test_resume_refresh_updates_known_row_and_appends_new(self):
        import batch_record
        with tempfile.TemporaryDirectory() as tmp:
            rec = self._rec(tmp)
            discovery = [{"number": 1, "title": "new title",
                          "files": [{"path": "a"}, {"path": "b"}],
                          "_hard_deps": [7], "_soft_reasons": {7: ["overlap"]}},
                         {"number": 2, "title": "added", "files": ["c"], "_hard_deps": [], "_soft_reasons": {}}]
            batch_record.extend(rec, discovery)
            disk = json.loads(open(rec["path"]).read())
            row1 = next(r for r in disk["planned"] if r["pr"] == 1)
            self.assertEqual(row1["files"], ["a", "b"])       # GH-1140/#1075
            self.assertEqual(row1["hard"], [7])               # GH-1140/#1073
            self.assertEqual(row1["soft"], {"7": ["overlap"]})
            self.assertIn(2, [r["pr"] for r in disk["planned"]])
            self.assertNotIn("_refreshed", row1)              # marker is one-shot, stripped on save
        # folded GH-1140 (#1075 data-loss guard): an empty discovery list never blanks a known row
        with tempfile.TemporaryDirectory() as tmp:
            rec = self._rec(tmp)
            batch_record.extend(rec, [{"number": 1, "title": "x", "files": []}])
            disk = json.loads(open(rec["path"]).read())
            self.assertEqual(disk["planned"][0]["files"], ["a"])

    def test_stale_writer_cannot_erase_a_recorded_merge(self):
        import batch_record
        with tempfile.TemporaryDirectory() as tmp:
            rec = self._rec(tmp)
            stale = json.loads(json.dumps(rec))               # held before the merge was recorded
            batch_record.set_outcome(rec, 1, status="merged", merge_oid="d" * 40, reconcile="ok")
            batch_record.save(stale)                           # last-writer-wins must NOT lose the merge
            disk = json.loads(open(rec["path"]).read())
            self.assertEqual(disk["outcomes"]["1"]["status"], "merged")
            self.assertEqual(disk["outcomes"]["1"]["merge_oid"], "d" * 40)
            self.assertEqual(disk["outcomes"]["1"]["reconcile"], "ok")
            self.assertEqual(disk["landed_order"], [1])
            self.assertEqual(disk["issue"], 55)                # issue identity survives
        # folded GH-1140 (#1072 QA half): a same-second stale verdict/sweep never resurrects
        with tempfile.TemporaryDirectory() as tmp:
            rec = self._rec(tmp, outcomes={"1": {"status": "merged", "merge_oid": "d" * 40},
                                           "2": {"status": "merged", "merge_oid": "e" * 40}}, landed=[1])
            live = json.loads(json.dumps(rec))
            live["landed_order"] = [1, 2]
            self.assertTrue(batch_record.record_verdict(live, "verdict: clean\nnew body")[0])
            at = json.loads(open(rec["path"]).read())["verdict"]["at"]
            stale = json.loads(json.dumps(live))
            stale["verdict"] = {"value": "clean", "covers": [1], "body": "old", "at": at}  # same second
            stale["sweep_inputs"] = {"range": "old", "computed_at": "2026-10-18T09:00:00Z"}
            batch_record.save(stale)
            disk = json.loads(open(rec["path"]).read())
            self.assertEqual(disk["verdict"]["covers"], [1, 2])
            self.assertEqual(disk["verdict"]["body"], "new body")
            self.assertNotEqual(disk["sweep_inputs"].get("range"), "old")

    def test_emitted_sweep_command_parses(self):
        import batch_record
        with tempfile.TemporaryDirectory() as tmp:
            rec = self._rec(tmp, outcomes={"1": {"status": "merged", "merge_oid": "d" * 40}}, landed=[1])
            batch_record.finalize_sweep_inputs(rec, Path("/tmp"), "ex/ample", {
                "full_suite": "promotion",  # GH-1159: Forge's committed setting
                "sweep_command": "gh workflow run wave-reconcile.yml --ref development"})
            cmd = rec["sweep_inputs"]["command"]
            self.assertNotIn("<tmp>", cmd)                     # GH-1140/#1084: no literal placeholder
            substituted = cmd.replace('T=$(mktemp -d)', 'T=/tmp/x')
            check = subprocess.run(["bash", "-n", "-c", substituted], capture_output=True, text=True)
            self.assertEqual(check.returncode, 0, check.stderr)

    def test_verified_oid_survives_confirmation_failure(self):
        calls = {}
        import batch_record
        with mock.patch.object(merge_cleanup, "refresh_pr_with_retry",
                               return_value={"error": "network gone"}), \
             mock.patch.object(batch_record, "set_outcome",
                               side_effect=lambda rec, n, **kw: calls.update(kw)):
            merge_cleanup._record_merge_outcome({"planned": []}, 7, "f" * 40, self.primary)
        self.assertEqual(calls.get("status"), "merged")
        self.assertEqual(calls.get("merge_oid"), "f" * 40)     # the verified OID, not the re-query

    def test_refresh_row_updates_repaired_files_with_intent(self):
        # GH-1140/#1073 in-run shape: after a repair pushes a new head, the captured row is
        # refreshed from the live file list and marked as an intentional write.
        import batch_record
        with tempfile.TemporaryDirectory() as tmp:
            rec = self._rec(tmp)
            batch_record.refresh_row(rec, 1, ["a", "b"])
            disk = json.loads(open(rec["path"]).read())
            self.assertEqual(disk["planned"][0]["files"], ["a", "b"])
            self.assertNotIn("_refreshed", disk["planned"][0])
            batch_record.refresh_row(rec, 1, [])  # a failed lookup never blanks the row
            disk = json.loads(open(rec["path"]).read())
            self.assertEqual(disk["planned"][0]["files"], ["a", "b"])


class TestPinnedPrimaryOnlyGuardsWrites(unittest.TestCase):
    """GH-1797: a plan-only dry run from a fresh clone is not refused by the Jog primary pin (GH-1108);
    a run that can write still is, and an off-pin plan persists no selection snapshot."""

    def setUp(self):
        self.clone = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.clone, ignore_errors=True)
        subprocess.run(["git", "init", "-q", "-b", "development", str(self.clone)], check=True)

    def _main(self, extra, pinned="/elsewhere/real-primary"):
        policy = mock.Mock(primary_root=mock.Mock(return_value=pinned))
        ready = {"path": str(self.clone), "integration_branch": "development", "current_branch": "development",
                 "is_clean": True, "dirty_count": 0, "on_integration_branch": True, "unpushed_on_integration": 0,
                 "can_ff": True, "operation_in_progress": "", "evidence_complete": True, "landing_ready": True,
                 "blockers": []}
        with mock.patch.object(sys, "argv", ["merge_cleanup.py", "--primary", str(self.clone), *extra]), \
             mock.patch.object(merge_cleanup.ledger_merge, "harness_paths_module", return_value=policy), \
             mock.patch.object(merge_cleanup, "inspect_primary_landing", return_value=ready), \
             mock.patch.object(merge_cleanup, "scan_directories", return_value=[]), \
             mock.patch.object(merge_cleanup, "fetch_open_prs", return_value=[]), \
             mock.patch.object(merge_cleanup, "warn_gh_version_if_needed"), \
             mock.patch.object(merge_cleanup, "preflight_warnings", return_value=[]), \
             mock.patch.object(merge_cleanup, "pin_selection", return_value=True) as pin, \
             mock.patch.object(merge_cleanup, "log_warn") as warn, \
             mock.patch.object(merge_cleanup, "log_err") as err, \
             mock.patch("builtins.print"):
            rc = merge_cleanup.main()
        pin_warnings = [c.args[0] for c in warn.call_args_list if "pinned Jog primary" in c.args[0]]
        return rc, pin_warnings, " ".join(c.args[0] for c in err.call_args_list), pin

    def test_dry_run_with_unpinned_primary_warns_once_and_proceeds(self):
        for extra in (["--prs-only"], ["--scan-only"], ["--prs-only", "--prs", "42"]):
            rc, warned, errors, pin = self._main(extra)
            self.assertEqual(rc, 0, extra)
            self.assertEqual(len(warned), 1, extra)
            self.assertIn("a real run (--execute) would refuse here", warned[0])
            self.assertNotIn("pinned Jog primary", errors)
        self.assertIs(pin.call_args.kwargs["persist"], False)  # the --prs case: inline pins only
        # Repair history (attempt records) is read from the pinned coordinator, not the fresh clone.
        self.assertEqual(merge_cleanup.attempt_record.record_path(merge_cleanup.repair_history_root(self.clone), "o/r", 7),
                         merge_cleanup.attempt_record.record_path(Path("/elsewhere/real-primary"), "o/r", 7))

    def test_matching_primary_still_persists_the_selection(self):
        rc, warned, _, pin = self._main(["--prs-only", "--prs", "42"], pinned=str(self.clone))
        self.assertEqual((rc, warned), (0, []))
        self.assertIs(pin.call_args.kwargs["persist"], True)
        self.assertEqual(merge_cleanup.repair_history_root(self.clone), self.clone)  # reset per run

    def test_writing_runs_with_unpinned_primary_are_still_refused(self):
        for extra in (["--execute"], ["--execute", "--prs-only"], ["--record-sweep", "/dev/null"],
                      ["--scan-only", "--marker"]):
            rc, _, errors, _ = self._main(extra)
            self.assertEqual(rc, 2, extra)
            self.assertIn("--primary differs from the pinned Jog primary: /elsewhere/real-primary", errors)

    def test_off_pin_split_forecast_prints_pass_one_with_inline_heads(self):
        # Round-4 blocker: a bare `--prs 7,8,9` would verify against whatever snapshot the pinned primary holds.
        fc = {"recommendation": "direct", "reason": "t", "passes": [[7, 8, 9], [10, 11]],
              "prs": {str(n): {"head": c * 40} for n, c in zip((7, 8, 9, 10, 11), "abcde")}}
        out = merge_cleanup.format_landing_forecast(fc, "development", inline_pins=True)
        self.assertIn(f"pass 1: --prs 7@{'a' * 40},8@{'b' * 40},9@{'c' * 40}   ", out)
        self.assertIn("pass 2: --prs 10,11   ", out)  # pass 2 still re-pins in a fresh dry run
        self.assertIn("pass 1: --prs 7,8,9   ", merge_cleanup.format_landing_forecast(fc, "development"))

    def test_off_pin_selection_writes_no_snapshot(self):
        open_prs = [{"number": 42, "headRefOid": "a" * 40}]
        with mock.patch.object(merge_cleanup, "origin_url", return_value="https://github.com/o/r"), \
             mock.patch.object(merge_cleanup, "log_warn") as warn, \
             mock.patch.object(merge_cleanup, "log") as log:
            self.assertTrue(merge_cleanup.pin_selection(self.clone, "development", {42: "b" * 7}, open_prs,
                                                        persist=False))
        self.assertFalse((self.clone / ".tick").exists())
        self.assertEqual(log.call_args.args[0], "Pinned for --execute: --prs 42@" + "a" * 40)  # the documented label
        self.assertIn("inline pin(s) no longer match", warn.call_args.args[0])  # a moved head still warns


class TestVendoredHostHookPolicy(unittest.TestCase):
    """GH-1753: a vendored host with no githooks/install.sh (BinoidCBD/LTVera-Pandas) follows its own hook
    policy, as Jog does (jog_run._require_gate_wired); the same scripts run from a Forge checkout keep the
    GH-1576 refusal. Each probe runs in a subprocess so the module-wide gate stub above does not apply and
    `harness_paths.is_vendored` sees the real layout: the scripts are copied into `<host>/.xyz/`. The Forge
    probes run with XYZ_VENDORED=1 and XYZ_HARNESS=<host>/.xyz set, so an environment override cannot widen
    the exemption; the vendored probes run with both unset."""

    PROBE = r'''
import json, sys
from pathlib import Path
scripts, kickstart, clone, what = sys.argv[1:5]
sys.path[:0] = [scripts, kickstart]
import merge_cleanup as mc
clone = Path(clone)
if what == "default-mode":
    out = {"gate": mc.gate_unwired_reason(clone), "preflight": mc.default_mode_preflight(clone)}
elif what == "post-merge-push":
    out = {"pushed": mc.commit_and_push_phase5_writes(0, clone, "main", commit_msg="post-merge write")}
else:
    import run_record
    try:
        run_record._require_gate_wired(clone)
        out = {"refusal": ""}
    except ValueError as exc:
        out = {"refusal": str(exc)}
print(json.dumps(out))
'''

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="gh1753-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        repo = Path(__file__).resolve().parent.parent
        self.forge = (repo / "skills" / "2-daily" / "merge-cleanup" / "scripts",
                      repo / "skills" / "1-hourly" / "kickstart" / "scripts")
        xyz = self.tmp / "host" / ".xyz"
        self.vendored = (xyz / "skills" / "2-daily" / "merge-cleanup" / "scripts",
                         xyz / "skills" / "1-hourly" / "kickstart" / "scripts")
        shutil.copytree(self.forge[0], self.vendored[0], ignore=shutil.ignore_patterns("__pycache__"))
        self.vendored[1].mkdir(parents=True)
        shutil.copy2(self.forge[1] / "run_record.py", self.vendored[1] / "run_record.py")
        (xyz / "utils" / "py").mkdir(parents=True)
        shutil.copy2(repo / "utils" / "py" / "harness_paths.py", xyz / "utils" / "py" / "harness_paths.py")
        self.env = {k: v for k, v in os.environ.items() if k not in ("XYZ_VENDORED", "XYZ_HARNESS")}
        self.env.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
        self.origin = self.tmp / "origin.git"
        seed = self.tmp / "seed"
        for argv in (["init", "-q", "--bare", "-b", "main", str(self.origin)],
                     ["init", "-q", "-b", "main", str(seed)]):
            subprocess.run(["git", *argv], check=True, capture_output=True)
        (seed / "README.md").write_text("host without githooks/\n")
        for argv in (["add", "-A"], ["commit", "-q", "-m", "seed"], ["push", "-q", str(self.origin), "main"]):
            subprocess.run(["git", "-C", str(seed), *argv], check=True, capture_output=True, env=self.env)

    def probe(self, vendored: bool, what: str):
        clone = self.tmp / f"clone-{'v' if vendored else 'f'}-{what}"
        subprocess.run(["git", "clone", "-q", str(self.origin), str(clone)], check=True, capture_output=True)
        self.assertFalse((clone / "githooks").exists())
        (clone / "reconcile.txt").write_text("post-merge write\n")
        scripts, kickstart = self.vendored if vendored else self.forge
        env = dict(self.env) if vendored else dict(self.env, XYZ_VENDORED="1", XYZ_HARNESS=str(self.tmp / "host" / ".xyz"))
        p = subprocess.run([sys.executable, "-c", self.PROBE, str(scripts), str(kickstart), str(clone), what],
                           capture_output=True, text=True, env=env, timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(p.stdout.strip(), p.stderr)
        return json.loads(p.stdout.strip().splitlines()[-1]), p.stderr

    def origin_tip(self):
        return subprocess.run(["git", "--git-dir", str(self.origin), "rev-parse", "main"],
                              capture_output=True, text=True, check=True).stdout.strip()

    def test_default_mode_preflight_follows_vendored_host_policy(self):
        got, _ = self.probe(True, "default-mode")
        self.assertEqual(got["gate"], "")
        self.assertFalse([w for w in got["preflight"] if "GH-1576" in w], got["preflight"])
        got, _ = self.probe(False, "default-mode")
        self.assertIn("githooks/install.sh is missing", got["gate"])
        self.assertTrue([w for w in got["preflight"] if "GH-1576" in w], got["preflight"])

    def test_post_merge_push_follows_vendored_host_policy(self):
        before = self.origin_tip()
        got, err = self.probe(False, "post-merge-push")
        self.assertIs(got["pushed"], False)
        self.assertIn("refusing to push post-merge writes", err)
        self.assertEqual(self.origin_tip(), before)
        got, err = self.probe(True, "post-merge-push")
        self.assertIs(got["pushed"], True, err)
        self.assertNotEqual(self.origin_tip(), before)

    def test_run_record_push_follows_vendored_host_policy(self):
        got, _ = self.probe(True, "run-record")
        self.assertEqual(got["refusal"], "")
        got, _ = self.probe(False, "run-record")
        self.assertIn("refusing push: githooks/install.sh is missing", got["refusal"])


if __name__ == "__main__":
    unittest.main()
