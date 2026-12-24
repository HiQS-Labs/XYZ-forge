#!/usr/bin/env python3
"""test/gh534_phase_b_tests.py — GH-534 Phase B: the Phase 5 feedback loop (E), the pre-merge
ledger gate (E.6) and disjoint-only ledger conflict resolution (B1).

Collected by test/gh436-merge-cleanup.py. Fixtures are REAL: a bare origin, a ledger created with
`releases init` and rows parked through `roadmap add`, PR branches pushed to the origin, and a
`gh` stub that answers `pr view/list` from a state file, computes `mergeable` with
`git merge-tree`, and performs a genuine squash merge into the origin on `pr merge`.
"""

import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock as mock
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "skills" / "2-daily" / "merge-cleanup" / "scripts"))

import ledger_merge  # noqa: E402
import merge_cleanup  # noqa: E402
import scan_clones  # noqa: E402
from ledger_merge import classify, parse_dump, pre_merge_ledger_gate, resolve_ledger_conflict  # noqa: E402
from scan_clones import GH_BIN_ENV  # noqa: E402

APP_SRC = REPO / "utils" / "py" / "releases_app.py"
RESOLVER_SRC = REPO / "utils" / "releases-merge-resolve.sh"


def _git(cwd, *args, check=True):
    return subprocess.run(["git", "-C", str(cwd)] + list(args), capture_output=True, text=True, check=check)


def _app(root, *args, check=True):
    r = subprocess.run([sys.executable, str(Path(root) / "utils/py/releases_app.py"), "--root", str(root)] + list(args),
                       capture_output=True, text=True)
    if check and r.returncode != 0:
        raise AssertionError(f"releases_app {' '.join(args)} failed rc={r.returncode}: {r.stderr}\n{r.stdout}")
    return r


def park(root, n, title="row", rated=None, section=None):
    raw = f"- **GH-{n} · {title}** 🆕" + (f" rated {rated}" if rated else "")
    _app(root, "roadmap", "add", "--issue-num", str(n), "--issue-url", f"https://github.com/o/r/issues/{n}",
         "--title", title, "--created", "2026-09-01", "--doc-path", f"PROJECT/1-INBOX/GH-{n}.md", "--raw-text", raw)
    if section:
        _app(root, "roadmap", "update", "--issue-num", str(n), "--section", section)


def commit_all(root, msg):
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", msg)
    return _git(root, "rev-parse", "HEAD").stdout.strip()


GH_STUB = r'''#!/usr/bin/env python3
"""gh stub: state in $GH_STATE (json). Subcommands: repo view, pr list, pr view, pr merge, issue view."""
import json, os, subprocess, sys, tempfile, shutil
S = os.environ["GH_STATE"]
def load(): return json.load(open(S))
def save(st): json.dump(st, open(S, "w"), indent=1)
def git(cwd, *a): return subprocess.run(["git", "-C", cwd] + list(a), capture_output=True, text=True)
def mergeable(st, pr):
    probe = st["probe"]
    git(probe, "fetch", "-q", "origin")
    r = git(probe, "merge-tree", "--write-tree", "origin/" + pr.get("baseRefName", st["base"]),
            "origin/" + pr["headRefName"])
    return "MERGEABLE" if r.returncode == 0 else ("CONFLICTING" if r.returncode == 1 else "UNKNOWN")
def infer_merged(st, pr):
    """GH-1656: GitHub marks an OPEN PR MERGED once its head is reachable from the base (a direct
    push). Opt-in per test (`infer_merged`), from real origin ancestry only; `confirm_lag` N skips
    the inference N times, `confirm_withheld` never infers, `confirm_oid` reports another commit."""
    if not st.get("infer_merged") or pr["state"] != "OPEN" or st.get("confirm_withheld"):
        return
    probe = st["probe"]
    head = git(probe, "rev-parse", "origin/" + pr["headRefName"]).stdout.strip()
    if not head or git(probe, "merge-base", "--is-ancestor", head, "origin/" + st["base"]).returncode != 0:
        return
    if st.get("confirm_lag", 0) > 0:  # counts only reads made after the head reached the base
        st["confirm_lag"] -= 1
        save(st)
        return
    merges = git(probe, "rev-list", "--ancestry-path", "--merges", "--reverse", f"{head}..origin/{st['base']}").stdout.split()
    pr.update(state="MERGED", headRefOid=head, mergeCommit=st.get("confirm_oid") or (merges[0] if merges else head))
    save(st)
def view(st, pr):
    git(st["probe"], "fetch", "-q", "origin")
    infer_merged(st, pr)
    head = git(st["probe"], "rev-parse", "origin/" + pr["headRefName"]).stdout.strip() if pr["state"] == "OPEN" else pr.get("headRefOid")
    d = {"number": pr["number"], "state": pr["state"], "headRefName": pr["headRefName"], "baseRefName": pr.get("baseRefName", st["base"]),
         "isDraft": pr.get("isDraft", False), "labels": [{"name": l} for l in pr.get("labels", [])], "headRefOid": head or pr.get("headRefOid"),
         "mergeCommit": ({"oid": pr["mergeCommit"]} if pr.get("mergeCommit") else None),
         "url": f"https://example.invalid/pr/{pr['number']}", "title": f"PR {pr['number']}", "body": pr.get("body", ""),
         "files": pr.get("files", []), "createdAt": f"2026-09-01T0{pr['number'] % 10}:00:00Z", "statusCheckRollup": []}
    if "reviewDecision" in pr:
        d["reviewDecision"] = pr["reviewDecision"]
    forced = st.get("force_mergeable", {}).get(str(pr["number"]))
    if isinstance(forced, dict):  # GH-736: {"value": ..., "remaining": N} reads `value` N times, then the truth
        if forced.get("remaining", 0) > 0:
            forced["remaining"] -= 1
            save(st)
            forced = forced["value"]
        else:
            forced = None
    d["mergeable"] = forced or (mergeable(st, pr) if pr["state"] == "OPEN" else "UNKNOWN")
    return d
def stub_fail(st, key, prnum=None):
    """GH-623: a failure injector. `True` -> fixed non-transient message (back-compat);
    {"remaining": N, "msg": ...} -> a global countdown; {"<pr#>": {...}} -> per-PR countdown.
    Counts down only when it fires, so a test can make exactly the first N calls fail."""
    spec = st.get(key)
    if not spec:
        return None
    if isinstance(spec, dict):
        entry = spec.get(str(prnum), spec if "remaining" in spec else None)
        if entry and entry.get("remaining", 0) > 0:
            entry["remaining"] -= 1
            save(st)
            return entry.get("msg") or f"stub: {key} failed"
        return None
    return f"stub: {key} failed"
a = sys.argv[1:]
st = load()
st.setdefault("calls", []).append(a); save(st)
if a[:2] == ["repo", "view"]:
    print(json.dumps({"url": st["origin"]})); sys.exit(0)
# GH-1064: the batch issue. Bodies live in st["issues"].
if a[:2] == ["label", "create"]:
    sys.exit(0)
if a[:2] == ["issue", "create"]:
    n = str(900 + len(st.setdefault("issues", {})))
    st["issues"][n] = open(a[a.index("--body-file") + 1]).read(); save(st)
    print(f"https://example.invalid/issues/{n}"); sys.exit(0)
if a[:2] == ["issue", "edit"]:
    st.setdefault("issues", {})[a[2]] = open(a[a.index("--body-file") + 1]).read(); save(st); sys.exit(0)
if a[:2] == ["issue", "view"] and "body" in a:
    if a[2] not in st.get("issues", {}):
        print("stub: no such issue", file=sys.stderr); sys.exit(1)
    print(json.dumps({"body": st["issues"][a[2]]})); sys.exit(0)
if a[:2] == ["issue", "view"]:
    print(json.dumps({"state": "OPEN", "stateReason": None})); sys.exit(0)
if a[:2] == ["pr", "list"]:
    if "--state" in a and a[a.index("--state") + 1] == "merged":
        print(json.dumps([{"number": p["number"], "state": "MERGED", "headRefOid": p.get("headRefOid"),
                           "mergeCommit": {"oid": p.get("mergeCommit")}, "baseRefName": st["base"]}
                          for p in st["prs"].values() if p["state"] == "MERGED"])); sys.exit(0)
    fail = stub_fail(st, "list_fail")
    if fail:
        print(fail, file=sys.stderr); sys.exit(1)
    print(json.dumps([view(st, p) for p in st["prs"].values() if p["state"] == "OPEN"])); sys.exit(0)
if a[:2] == ["pr", "view"]:
    pr = st["prs"].get(a[2])
    fail = stub_fail(st, "view_fail", a[2]) if pr is not None else "stub: view failed"
    if fail:
        print(fail, file=sys.stderr); sys.exit(1)
    print(json.dumps(view(st, pr))); sys.exit(0)
if a[:2] == ["pr", "merge"]:
    pr = st["prs"][a[2]]
    if st.get("merge_lies"): sys.exit(0)
    if st.get("force_mergeable", {}).get(a[2]) == "CONFLICTING":  # GH-1656: GitHub refuses what it calls CONFLICTING
        print(f"X Pull request example/repo#{a[2]} is not mergeable: the merge commit cannot be cleanly created.", file=sys.stderr)
        sys.exit(1)
    w = tempfile.mkdtemp(prefix="ghstub-merge.")
    try:
        assert subprocess.run(["git", "clone", "-q", st["origin"], w]).returncode == 0
        git(w, "config", "user.email", "gh@stub"); git(w, "config", "user.name", "gh")
        git(w, "checkout", "-q", st["base"])
        r = git(w, "merge", "--squash", "origin/" + pr["headRefName"])
        if r.returncode != 0: print(r.stderr, file=sys.stderr); sys.exit(1)
        git(w, "commit", "-q", "-m", f"squash #{pr['number']}")
        mc = git(w, "rev-parse", "HEAD").stdout.strip()
        head = git(w, "rev-parse", "origin/" + pr["headRefName"]).stdout.strip()
        if git(w, "push", "-q", "origin", st["base"]).returncode != 0: sys.exit(1)
        git(w, "push", "-q", "origin", "--delete", pr["headRefName"])
        pr.update(state="MERGED", mergeCommit=mc, headRefOid=head); save(st)
    finally:
        shutil.rmtree(w, ignore_errors=True)
    sys.exit(0)
if a[:2] == ["api", "graphql"]:  # GH-1785: closingIssuesReferences, emulated from the body unless st sets "closing"
    import re
    num = next(x.split("=", 1)[1] for x in a if x.startswith("number="))
    pr = st["prs"].get(num)
    fail = stub_fail(st, "closing_fail", num) if pr is not None else "stub: no such PR"
    if fail:
        print(fail, file=sys.stderr); sys.exit(1)
    if st.get("closing_malformed"):
        print('{"data": {"repository": null}}'); sys.exit(0)
    slug = st.get("slug", "example/repo")
    refs = pr.get("closing")
    if refs is None:
        refs = [(m[1] or slug) + "#" + m[2] for m in re.finditer(
            r"(?i)\b(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?):?[ \t]+([\w.-]+/[\w.-]+)?#([0-9]+)", pr.get("body", ""))]
    nodes = [{"number": int(r.split("#")[1]), "repository": {"nameWithOwner": r.split("#")[0]}} for r in refs]
    print(json.dumps({"data": {"repository": {"nameWithOwner": slug, "pullRequest": {"closingIssuesReferences": {
        "nodes": nodes, "pageInfo": {"hasNextPage": False, "endCursor": None}}}}}})); sys.exit(0)
if a[:2] == ["pr", "checks"]:  # GH-1226: st["checks"][N] = [{"name":..,"bucket":..}]; absent = none required
    checks = st.get("checks", {}).get(a[2])
    if checks is None:
        print(f"no required checks reported on the '{st['base']}' branch", file=sys.stderr); sys.exit(1)
    print(json.dumps(checks))
    buckets = {c["bucket"] for c in checks}
    sys.exit(1 if buckets & {"fail", "cancel"} else 8 if "pending" in buckets else 0)
print("stub: unknown " + " ".join(a), file=sys.stderr); sys.exit(9)
'''


class LedgerFixture(unittest.TestCase):
    """A bare origin on `development`, a ledger with two parked rows, and a primary clone."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="gh534b."))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        scan_clones._merged_pr_cache.clear()
        self.origin = self.tmp / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "development", str(self.origin)], check=True)
        self.seed = self.clone("seed")
        (self.seed / "utils" / "py").mkdir(parents=True)
        shutil.copy(APP_SRC, self.seed / "utils" / "py" / "releases_app.py")
        shutil.copy(RESOLVER_SRC, self.seed / "utils" / "releases-merge-resolve.sh")
        shutil.copy(REPO / ".gitattributes", self.seed / ".gitattributes")
        (self.seed / "README.md").write_text("fixture\n")
        (self.seed / ".gitignore").write_text(".tick/\n")  # as the real repo: the Phase C record is untracked state
        _app(self.seed, "init", "--slug", "fx")
        park(self.seed, 100, "first")
        park(self.seed, 101, "second", rated="50/50/50/50")
        commit_all(self.seed, "base ledger")
        _git(self.seed, "push", "-q", "-u", "origin", "development")
        self.primary = self.clone("primary")
        self.probe = self.clone("probe")
        self.state = self.tmp / "gh-state.json"
        self.gh = self.tmp / "gh"
        self.gh.write_text(GH_STUB)
        self.gh.chmod(0o755)
        self.st = {"origin": str(self.origin), "base": "development", "probe": str(self.probe), "prs": {}, "calls": []}
        self.save()
        env = mock.patch.dict(os.environ, {GH_BIN_ENV: str(self.gh), "GH_STATE": str(self.state), "RELEASES_GH_BIN": str(self.gh)})
        env.start()
        self.addCleanup(env.stop)
        # GH-1576: merge-cleanup refuses to push from a clone whose `githooks/install.sh --check` fails, and this
        # fixture's synthetic seed repo has no `githooks/`. The suites built on it exercise landing, repair and
        # ledger behaviour, not hook wiring (the refusal itself is witnessed by TESTS-RESULTS/2026-11-21+GH-1576/),
        # so the probe is stubbed here, scoped to each fixture test and restored afterwards. test/gh436-merge-cleanup.py
        # stubs it module-wide for its own process; this keeps the standalone phase B and C runs truthful too (GH-1615).
        wiring = mock.patch.object(merge_cleanup, "gate_unwired_reason", lambda clone, install=False: "")
        wiring.start()
        self.addCleanup(wiring.stop)

    def save(self):
        self.state.write_text(json.dumps(self.st, indent=1))

    def load(self):
        self.st = json.loads(self.state.read_text())
        return self.st

    def clone(self, name):
        c = self.tmp / name
        subprocess.run(["git", "clone", "-q", str(self.origin), str(c)], check=True, capture_output=True)
        for k, v in (("user.name", "t"), ("user.email", "t@e.com")):
            _git(c, "config", k, v)
        return c

    def branch(self, name, number, fn, labels=(), message=None):
        """Cut a PR branch off origin/development, apply fn(root), push, register in gh state."""
        w = self.clone(f"w-{number}")
        _git(w, "checkout", "-q", "-b", name, "origin/development")
        fn(w)
        head = commit_all(w, message if message is not None else f"PR {number}")
        _git(w, "push", "-q", "-u", "origin", name)
        self.st["prs"][str(number)] = {"number": number, "state": "OPEN", "headRefName": name, "labels": list(labels)}
        self.save()
        return head

    def pin(self, prs=None, branch="development"):
        """GH-1226: stand in for the dry run — pin the open PRs (or `prs`) at their current heads."""
        open_prs = {int(n): p for n, p in self.st["prs"].items() if p["state"] == "OPEN"}
        nums = sorted(open_prs) if prs is None else list(prs)
        heads = {str(n): _git(self.probe, "ls-remote", str(self.origin), "refs/heads/" + open_prs[n]["headRefName"]).stdout.split()[0]
                 for n in nums if n in open_prs}
        path = merge_cleanup.selection_path(self.primary.resolve(), merge_cleanup.origin_url(self.primary) or "", branch)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"integration": branch, "prs": heads}))
        return nums

    def assert_repinned(self, n):
        """GH-1475 (P2.1): a B1-repaired head lands in the run that pushed it, once its checks pass
        on that exact commit; the run re-pins it instead of deferring it to a second dry run."""
        self.assertNotIn(f"PR #{n}: DEFERRED — head", self.err)
        pr = self.load()["prs"][str(n)]
        self.assertEqual(pr["state"], "MERGED", self.err)
        path = merge_cleanup.selection_path(self.primary.resolve(), merge_cleanup.origin_url(self.primary) or "",
                                            "development")
        self.assertEqual(json.loads(path.read_text())["prs"][str(n)], pr["headRefOid"],
                         "the published selection must pin the repaired head that merged")

    def run_main(self, execute=True, extra=(), closes="none"):
        extra = list(extra)
        if closes is not None and "--closes" not in extra:
            extra += ["--closes", closes]
        self.load()
        if (execute and "--prs" not in extra and not {"--teardown-only", "--scan-only", "--prs-only"} & set(extra)):
            nums = self.pin()
            if nums:
                extra += ["--prs", ",".join(map(str, nums))]
        argv = ["merge_cleanup.py", "--primary", str(self.primary), "--root", str(self.tmp / "no-roots")] + extra
        if execute:
            argv.append("--execute")
        err = io.StringIO()
        with mock.patch.object(sys, "argv", argv), \
             mock.patch.object(merge_cleanup, "prune_dangling_skill_symlinks") as pruner, \
             mock.patch.object(merge_cleanup, "teardown_checkout") as teardown, \
             mock.patch.object(merge_cleanup, "scan_directories", return_value=[]), \
             contextlib.redirect_stderr(err):
            rc = merge_cleanup.main()
        self.pruner, self.teardown, self.err = pruner, teardown, err.getvalue()
        return rc

    def dev_rows(self):
        c = self.clone("reader-" + str(len(os.listdir(self.tmp))))
        r = subprocess.run([sys.executable, "-c",
                            "import sqlite3,sys;c=sqlite3.connect(sys.argv[1]);print(sorted(int(r[0]) for r in c.execute('select gh_number from roadmap_items')))",
                            str(c / "releases.db")], capture_output=True, text=True)
        return json.loads(r.stdout)

    def origin_dev(self):
        return _git(self.probe, "ls-remote", str(self.origin), "refs/heads/development").stdout.split()[0]


# --- B1: pure classification -------------------------------------------------------------------

class TestB1Classify(LedgerFixture):
    def dumps(self, ours_fn, theirs_fn):
        base = (self.seed / "releases.sql").read_text()
        o = self.clone("o")
        ours_fn(o)
        t = self.clone("t")
        theirs_fn(t)
        return base, (o / "releases.sql").read_text(), (t / "releases.sql").read_text()

    def test_disjoint_additions_are_disjoint(self):
        b, o, t = self.dumps(lambda r: park(r, 200, "pr side"), lambda r: park(r, 201, "dev side"))
        c = classify(b, o, t)
        self.assertTrue(c["disjoint"], c["reasons"])
        self.assertEqual([op["op"] for op in c["replay"]], ["add"])
        self.assertEqual(c["replay"][0]["row"]["gh_number"], "200" if c["keep"] == "theirs" else "201")

    def test_same_key_update_vs_update_is_handoff(self):
        b, o, t = self.dumps(lambda r: _app(r, "roadmap", "update", "--issue-num", "100", "--section", "In progress"),
                             lambda r: _app(r, "roadmap", "update", "--issue-num", "100", "--section", "Completed"))
        c = classify(b, o, t)
        self.assertFalse(c["disjoint"])
        self.assertTrue(any("same-key" in r for r in c["reasons"]), c["reasons"])

    def test_update_vs_delete_is_handoff(self):
        def delete_100(r):
            s = (r / "releases.sql").read_text()
            s = "\n".join(l for l in s.splitlines() if not (l.startswith("INSERT INTO roadmap_items") and "'100'" in l)) + "\n"
            (r / "releases.sql").write_text(s)
        b, o, t = self.dumps(lambda r: _app(r, "roadmap", "update", "--issue-num", "100", "--section", "In progress"), delete_100)
        c = classify(b, o, t)
        self.assertFalse(c["disjoint"])
        self.assertTrue(any("deleted" in r and "same-key" in r for r in c["reasons"]), c["reasons"])

    def test_reference_to_a_deleted_row_is_handoff(self):
        def delete_repo(r):
            s = (r / "releases.sql").read_text()
            (r / "releases.sql").write_text("\n".join(l for l in s.splitlines() if not l.startswith("INSERT INTO repos")) + "\n")
        b, o, t = self.dumps(lambda r: park(r, 300, "new row referencing the repo"), delete_repo)
        c = classify(b, o, t)
        self.assertFalse(c["disjoint"])
        self.assertTrue(any("still references" in r for r in c["reasons"]), c["reasons"])

    def test_duplicate_gh_number_across_sides_is_handoff(self):
        b, o, t = self.dumps(lambda r: park(r, 400, "pr version"), lambda r: park(r, 400, "dev version"))
        c = classify(b, o, t)
        self.assertFalse(c["disjoint"])
        self.assertTrue(any("gh_number 400" in r for r in c["reasons"]), c["reasons"])

    def test_gid_remint_of_unchanged_base_row_is_disjoint_but_an_edit_is_not(self):
        root = self.clone("remint-base")
        park(root, 678, "remint source")
        base = (root / "releases.sql").read_text()
        ours_root = self.tmp / "remint-ours"
        theirs_root = self.tmp / "remint-theirs"
        shutil.copytree(root, ours_root)
        shutil.copytree(root, theirs_root)
        park(ours_root, 680, "ours only")
        park(theirs_root, 679, "theirs only")
        ours = (ours_root / "releases.sql").read_text()
        theirs = (theirs_root / "releases.sql").read_text()

        base_row = next(row for row in parse_dump(base)["tables"]["roadmap_items"].values()
                        if row["gh_number"] == "678")
        old_gid = base_row["global_id"]
        new_gid = old_gid[:-1] + ("0" if old_gid[-1] != "0" else "1")
        theirs = theirs.replace(f"VALUES('{old_gid}',", f"VALUES('{new_gid}',", 1)

        c = classify(base, ours, theirs)
        self.assertTrue(c["disjoint"], c["reasons"])
        self.assertEqual(c["keep"], "theirs")
        self.assertEqual([op["row"]["gh_number"] for op in c["replay"]], ["680"])

        edited_ours = ours.replace("'remint source'", "'remint source edited'", 1)
        red = classify(base, edited_ours, theirs)
        self.assertFalse(red["disjoint"])
        self.assertTrue(any("same-key" in reason or "gh_number 678" in reason
                            for reason in red["reasons"]), red["reasons"])

    def test_change_in_an_inexpressible_table_is_handoff(self):
        def add_release(r):
            _app(r, "add", "--version", "9.9.9", "--status", "draft", "--tracking-issue", "TMP-ZZZZZZ", "--description", "x")
        b, o, t = self.dumps(add_release, lambda r: park(r, 500, "dev side"))
        c = classify(b, o, t)
        self.assertFalse(c["disjoint"])
        self.assertTrue(any("writer path cannot express" in r for r in c["reasons"]), c["reasons"])

    def test_kept_side_is_the_higher_generation(self):
        def many(r):
            for n in (600, 601, 602):
                park(r, n, "pr")
        b, o, t = self.dumps(many, lambda r: park(r, 700, "dev"))
        c = classify(b, o, t)
        self.assertTrue(c["disjoint"], c["reasons"])
        self.assertEqual(c["keep"], "ours")
        self.assertEqual([op["row"]["gh_number"] for op in c["replay"]], ["700"])


# --- E / E.6 / B1 end to end --------------------------------------------------------------------

class TestPhase5EndToEnd(LedgerFixture):
    def b1_conflict_clone(self, message=None):
        """Land PR 1, then return PR 2's real conflicted landing clone."""
        self.branch("feat/a", 1, lambda r: park(r, 200, "from PR 1"))
        self.branch("feat/b", 2, lambda r: park(r, 201, "from PR 2"), message=message)
        subprocess.run([str(self.gh), "pr", "merge", "1"], check=True, capture_output=True, text=True)
        info = merge_cleanup.refresh_pr(2, self.primary)
        prep = merge_cleanup.prepare_landing_clone(info, self.primary, "development", self.tmp)
        self.assertNotEqual(prep["merge_rc"], 0, "fixture did not produce a B1 ledger conflict")
        return prep["clone"]

    def test_b1_success_removes_only_the_rebuild_backup(self):
        clone = self.b1_conflict_clone()
        outside_backup = self.tmp / "releases.db.bak"
        outside_backup.write_bytes(b"outside")
        result = resolve_ledger_conflict(clone, execute=True)
        self.assertTrue(result["resolved"], result)
        self.assertFalse((clone / "releases.db.bak").exists(), "successful B1 left rebuild backup")
        self.assertEqual(outside_backup.read_bytes(), b"outside", "cleanup escaped the landing clone")
        status = _git(clone, "status", "--porcelain", "--untracked-files=all").stdout.splitlines()
        self.assertFalse([line for line in status if line.startswith("?? ")], status)

    def test_b1_failed_rebuild_preserves_recovery_backup(self):
        clone = self.b1_conflict_clone()
        real = ledger_merge._run

        def fail_rebuild(argv, cwd, **kwargs):
            if list(argv)[-2:] == ["check", "--rebuild"]:
                (Path(cwd) / "releases.db.bak").write_bytes(b"recovery evidence")
                return subprocess.CompletedProcess(argv, 1, stdout="", stderr="injected rebuild failure")
            return real(argv, cwd, **kwargs)

        with mock.patch.object(ledger_merge, "_run", side_effect=fail_rebuild):
            result = resolve_ledger_conflict(clone, execute=True)
        self.assertFalse(result["resolved"], result)
        self.assertEqual((clone / "releases.db.bak").read_bytes(), b"recovery evidence")

    def test_two_prs_second_conflicts_after_first_lands_and_b1_resolves_it(self):
        """THE run: PR 2 is re-fetched after PR 1 lands, reads CONFLICTING, is resolved through the
        writer path + resolver, validated in a second clone, pushed, re-gated, and merged."""
        self.branch("feat/a", 1, lambda r: park(r, 200, "from PR 1"))
        self.branch("feat/b", 2, lambda r: park(r, 201, "from PR 2", rated="60/40/50/70"))
        rc = self.run_main()
        self.assert_repinned(2)  # GH-1475 (P2.1): PR 2's repaired head is re-pinned in the same run
        self.assertEqual(rc, 4, self.err)  # GH-1064: landed, QA pending (no sweep verdict yet); Phase 6 still ran
        st = self.load()
        self.assertEqual({p["state"] for p in st["prs"].values()}, {"MERGED"})
        self.assertEqual(self.dev_rows(), [100, 101, 200, 201])
        views = [c for c in st["calls"] if c[:2] == ["pr", "view"]]
        self.assertGreaterEqual(len([v for v in views if v[2] == "2"]), 2, "PR 2 was not re-fetched after PR 1 landed")
        # The primary followed the landing and its ledger checks clean.
        self.assertEqual(_git(self.primary, "rev-parse", "HEAD").stdout.strip(), self.origin_dev())
        self.assertEqual(_app(self.primary, "check").returncode, 0)
        self.pruner.assert_called_once()

    def test_dry_run_mutates_nothing(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "from PR 1"))
        self.branch("feat/b", 2, lambda r: park(r, 201, "from PR 2"))
        before = _git(self.probe, "ls-remote", str(self.origin)).stdout
        rc = self.run_main(execute=False)
        self.assertEqual(rc, 0)
        self.assertEqual(_git(self.probe, "ls-remote", str(self.origin)).stdout, before, "dry run changed the origin")
        self.assertEqual({p["state"] for p in self.load()["prs"].values()}, {"OPEN"})

    def test_quoted_body_closures_require_explicit_exact_confirmation(self):
        # #1809 shape: GitHub interprets both quoted and negated examples as closing links,
        # even though the landing commits contain no closing keywords.
        head = self.branch("feat/quoted", 1, lambda r: (r / "quoted.txt").write_text("example\n"),
                           message="chore: demonstrate guard")
        self.st["prs"]["1"]["body"] = 'Examples: "close #1340" and "this does not close #12".'
        self.save()
        base = self.origin_dev()
        options = ("--prs", "1", "--strategy", "merge")
        for confirmed in (None, "none", "12", "12,1340,99", "other/repo#12,1340"):
            with self.subTest(confirmed=confirmed):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.run_main(execute=False, extra=options, closes=confirmed)
                    rc = self.run_main(extra=options, closes=confirmed)
                self.assertIn("closure confirmation required", out.getvalue() + self.err)
                self.assertEqual(rc, 2, self.err)
                self.assertIn("Landing will close: example/repo#12,example/repo#1340", out.getvalue())
                self.assertEqual(self.origin_dev(), base)
                self.assertFalse(any(c[:2] == ["pr", "merge"] for c in self.load()["calls"]))
        self.assertIn(self.run_main(extra=options, closes="EXAMPLE/REPO#12,1340"), (0, 4), self.err)
        self.assertEqual(self.load()["prs"]["1"]["state"], "MERGED")

    def test_squash_and_rebase_confirm_body_links_and_final_body_edits(self):
        for n, strategy in enumerate(("squash", "rebase"), 1):
            with self.subTest(strategy=strategy):
                self.load()["prs"].clear()
                self.save()
                self.branch(f"feat/{strategy}", n, lambda r: (r / f"{strategy}.txt").write_text("x"))
                self.st["prs"][str(n)]["body"] = "Closes #12"
                self.save()
                self.pin()
                options = ("--prs", str(n), "--strategy", strategy)
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(self.run_main(extra=options), 2, self.err)
                self.assertIn("closure confirmation required", self.err)
                # Simulate a body edit at final eligibility, before any dependent retarget write.
                real_veto = merge_cleanup._final_eligibility_veto
                def edit(live):
                    self.load()["prs"][str(n)]["body"] = "Closes #12; closes #1340"
                    self.save()
                    return real_veto(live)
                with mock.patch.object(merge_cleanup, "_final_eligibility_veto", side_effect=edit), \
                     mock.patch.object(merge_cleanup, "_protect_stacked_dependents") as retarget:
                    self.assertEqual(self.run_main(extra=options, closes="12"), 2, self.err)
                    retarget.assert_not_called()
                self.assertFalse(any(c[:2] == ["pr", "edit"] for c in self.load()["calls"]))
                self.assertIn("closure confirmation required", self.err)
                self.assertEqual(self.load()["prs"][str(n)]["state"], "OPEN")
                self.assertIn(self.run_main(extra=options, closes="12,1340"), (0, 4), self.err)

    def test_group_confirmation_uses_member_union_and_rechecks_body_without_head_change(self):
        rc, out = self._group_plan([("chore: one", 'Example "close #12"'),
                                   ("chore: two", "Closes #1340"), ("chore: three", "")], closes="12,1340")
        self.assertEqual(rc, 0, self.err)
        self.assertIn("Landing will close: example/repo#12,example/repo#1340", out)
        st = self.load()
        pin = merge_cleanup.refresh_pr(1, self.primary)["headRefOid"]
        _git(self.primary, "fetch", "-q", "origin", "feat/g1")
        base = self.origin_dev()
        options = ("--check-closers", f"{base}..{pin}", "--prs", f"1@{pin}")
        self.assertEqual(self.run_main(execute=False, extra=options, closes="12"), 0, self.err)
        self.load()["prs"]["1"].update(closing=["example/repo#12", "other/repo#12"])
        self.save()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(self.run_main(execute=False, extra=options, closes="12"), 2, self.err)
        self.assertIn("closure confirmation required", self.err)
        self.assertIn("Landing will close: example/repo#12,other/repo#12", out.getvalue())
        self.assertEqual(self.run_main(execute=False, extra=options, closes="12,OTHER/REPO#12"), 0, self.err)
        self.assertEqual(merge_cleanup.refresh_pr(1, self.primary)["headRefOid"], pin)

    def test_unintended_commit_closer_previews_and_refuses_before_publication(self):
        head = self.branch("feat/closure", 1, lambda r: (r / "change.txt").write_text("change\n"),
                           message="Describe the effect\n\nThis would close #1340/#1333 without the follow-up. "
                                   "Also fixes other/repo#1340.")
        self.st["prs"]["1"]["body"] = "Notes on the fix\n\n#1340 stays open; Refs #1340"
        self.save()
        base = self.origin_dev()
        options = ("--strategy", "merge", "--prs", "1")

        preview = io.StringIO()
        with contextlib.redirect_stdout(preview):
            self.assertEqual(self.run_main(execute=False, extra=options), 0, self.err)
        finding = f"unintended closing keyword: example/repo#1340 in {head[:10]}"
        self.assertIn(finding, preview.getvalue())
        self.assertIn(f"other/repo#1340 in {head[:10]}", preview.getvalue())
        self.assertNotIn("Would merge PR #1", preview.getvalue())
        self.assertEqual(self.origin_dev(), base)
        pin = merge_cleanup.selection_path(self.primary, str(self.origin), "development")
        self.assertEqual(json.loads(pin.read_text())["prs"], {"1": head})
        # Selection serialization already leaves its advisory lock file beside the pin.
        records = self.primary.resolve() / ".tick" / "merge-cleanup"
        self.assertEqual(
            {path for path in records.rglob("*") if path.is_file()},
            {pin, pin.with_name(pin.name + ".lock")},
        )

        self.assertEqual(self.run_main(extra=options), 2, self.err)
        self.assertIn(finding, self.err)
        self.assertNotIn("#1333", self.err, "a second reference requires its own keyword")
        self.assertEqual(self.origin_dev(), base)
        self.assertEqual(self.load()["prs"]["1"]["state"], "OPEN")
        self.assertFalse(any(c[:2] == ["pr", "merge"] for c in self.st["calls"]))

    def test_conflicted_commit_closer_stops_before_b1_reservation_or_push(self):
        self.b1_conflict_clone(message="This would close #1340")
        self.load()["prs"]["2"]["body"] = "Refs #1340"
        self.save()
        base = self.origin_dev()
        head = _git(self.probe, "ls-remote", str(self.origin), "refs/heads/feat/b").stdout.split()[0]
        self.pin([2])
        pin = merge_cleanup.selection_path(self.primary, str(self.origin), "development")
        before = pin.read_bytes()
        with mock.patch.object(merge_cleanup, "gate_toolchain_fault_reason", return_value=""), \
             mock.patch.object(merge_cleanup.attempt_record, "reserve", side_effect=AssertionError("B1 reserved")) as reserve, \
             mock.patch.object(merge_cleanup, "push_resolved_head") as push:
            self.assertEqual(self.run_main(extra=("--strategy", "merge", "--prs", "2")), 2, self.err)
        self.assertIn(f"unintended closing keyword: example/repo#1340 in {head[:10]}", self.err)
        reserve.assert_not_called()
        push.assert_not_called()
        self.assertEqual(pin.read_bytes(), before)
        self.assertEqual(self.origin_dev(), base)

    def test_stacked_preview_only_reports_the_childs_new_closer(self):
        parent = self.branch("feat/parent", 1, lambda r: (r / "parent.txt").write_text("parent\n"),
                             message="Closes #1340")
        self.st["prs"]["1"]["body"] = "Closes #1340"

        def stack_on_parent(repo):
            _git(repo, "merge", "--ff-only", parent)
            (repo / "child.txt").write_text("child\n")

        child = self.branch("feat/child", 2, stack_on_parent, message="Closes #1333")
        self.st["prs"]["2"].update(baseRefName="feat/parent", body="Depends on #1\nRefs #1333")
        self.save()
        preview = io.StringIO()
        with contextlib.redirect_stdout(preview):
            self.assertEqual(self.run_main(execute=False, extra=("--strategy", "merge", "--prs", "1,2"), closes="1340"),
                             0, self.err)
        out = preview.getvalue()
        self.assertIn(f"closing keyword for example/repo#1340 in {parent[:10]} is also in the PR", out)
        self.assertIn(f"PR #2: --execute would refuse to land — unintended closing keyword: example/repo#1333 in {child[:10]}.", out)

    def test_unreadable_commit_range_stops_before_publication(self):
        self.branch("feat/closure", 1, lambda r: (r / "change.txt").write_text("change\n"))
        base = self.origin_dev()
        real_run_git = merge_cleanup.run_git

        def unreadable_log(repo, args, **kwargs):
            if args[:1] == ["log"] and "--format=tformat:%H%x00%B" in args:
                return subprocess.CompletedProcess(args, 128, stdout="", stderr="injected unreadable range")
            return real_run_git(repo, args, **kwargs)

        with mock.patch.object(merge_cleanup, "run_git", side_effect=unreadable_log):
            self.assertEqual(self.run_main(extra=("--strategy", "merge")), 2, self.err)
        self.assertIn("incomplete closing-keyword scan", self.err)
        self.assertIn("injected unreadable range", self.err)
        self.assertEqual(self.origin_dev(), base)
        self.assertFalse(any(c[:2] == ["pr", "merge"] for c in self.load()["calls"]))

    def test_pr_body_closure_and_nonclosing_commit_reference_can_land(self):
        self.branch("feat/intentional", 1, lambda r: (r / "one.txt").write_text("first\n"),
                    message="FIXED: #1340")
        self.st["prs"]["1"]["body"] = "Closes #1340"
        self.branch("feat/reference", 2, lambda r: (r / "two.txt").write_text("second\n"),
                    message="chore: verify the fix\n\n#1340 stays open; Refs #1340")
        self.assertEqual(self.run_main(extra=("--strategy", "merge"), closes="1340"), 4, self.err)
        self.assertEqual({p["state"] for p in self.load()["prs"].values()}, {"MERGED"})

    def test_closer_urls_use_canonical_issue_keys(self):
        head = "a" * 40
        same = "https://github.com/HiQS-Labs/XYZ-forge/issues/1340"
        other = "https://github.com/Other/Repo/issues/42"
        self.st["slug"] = "HiQS-Labs/XYZ-forge"
        self.st["prs"].setdefault("1", {"number": 1, "state": "OPEN", "headRefName": "feat/none"})["body"] = "Refs #1340"
        self.save()
        with mock.patch.object(merge_cleanup, "run_git") as run:
            run.return_value = subprocess.CompletedProcess([], 0, f"{head}\0Closes {same}\nFixes {other}\0", "")
            refusal = merge_cleanup.closing_keyword_refusal(self.primary, "base", head, {"number": 1})
            self.assertIn(f"hiqs-labs/xyz-forge#1340 in {head[:10]}", refusal)
            self.assertIn(f"other/repo#42 in {head[:10]}", refusal)
            self.st["prs"]["1"]["body"] = "Closes #1340\nFixes other/repo#42"
            self.save()
            refusal = merge_cleanup.closing_keyword_refusal(self.primary, "base", head, {"number": 1})
        self.assertNotIn("xyz-forge#1340", refusal)
        self.assertIn(f"other/repo#42 in {head[:10]}", refusal, "a link to another repository never authorizes")

    def _refused_before_publication(self, message, body, expect="unintended closing keyword: example/repo#1340",
                                    pr_extra=None, st_extra=None):
        self.branch("feat/closure", 1, lambda r: (r / "change.txt").write_text("change\n"), message=message)
        self.st["prs"]["1"].update(body=body, **(pr_extra or {}))
        self.st.update(st_extra or {})
        self.save()
        base = self.origin_dev()
        options = ("--strategy", "merge", "--prs", "1")
        preview = io.StringIO()
        with contextlib.redirect_stdout(preview):
            self.assertEqual(self.run_main(execute=False, extra=options), 0, self.err)
        self.assertIn(expect, preview.getvalue() + self.err)
        self.assertNotIn("Would merge PR #1", preview.getvalue())
        self.assertEqual(self.run_main(extra=options), 2, self.err)
        self.assertIn(expect, self.err)
        self.assertEqual(self.origin_dev(), base)
        self.assertEqual(self.load()["prs"]["1"]["state"], "OPEN")
        self.assertFalse(any(c[:2] == ["pr", "merge"] for c in self.st["calls"]))

    def test_a_linked_issue_authorizes_a_commit_closer(self):
        """GH-1785 round 6: the authorized set is GitHub's closingIssuesReferences, so a manual link with no
        description keyword authorizes the commit's closer (the old text parser refused it)."""
        self.branch("feat/linked", 1, lambda r: (r / "linked.txt").write_text("linked\n"), message="Closes #1340")
        self.st["prs"]["1"].update(body="Tracks the fix; Refs #1340", closing=["example/repo#1340"])
        self.save()
        self.assertIn(self.run_main(extra=("--strategy", "merge"), closes="1340"), (0, 4), self.err)
        self.assertEqual(self.load()["prs"]["1"]["state"], "MERGED")

    def test_a_same_number_issue_in_another_repo_cannot_authorize(self):
        self._refused_before_publication("Closes #1340", "Closes other/repo#1340")

    def test_a_conventional_fix_subject_is_not_a_closer(self):
        self.branch("feat/subject", 1, lambda r: (r / "subject.txt").write_text("subject\n"),
                    message="fix(GH-1340): tidy the parser\n\nRefs #1340")
        self.assertIn(self.run_main(extra=("--strategy", "merge")), (0, 4), self.err)
        self.assertEqual(self.load()["prs"]["1"]["state"], "MERGED")
        self.assertIsNone(merge_cleanup._CLOSER_RE.search("fix(GH-1340): tidy"))
        for form in ("close", "closes", "closed", "fix", "fixes", "fixed", "resolve", "resolves", "resolved"):
            self.assertTrue(merge_cleanup._CLOSER_RE.search(f"{form}: #12"), form)
            self.assertTrue(merge_cleanup._CLOSER_RE.search(f"`{form.upper()} other/repo#12`"), form)

    def test_a_failed_or_malformed_closing_lookup_refuses(self):
        self._refused_before_publication("chore: tidy", "Closes #1340", expect="closing-issue lookup for PR #1 failed",
                                         st_extra={"closing_fail": True})
        self.assertIn("lag a PR body edit", self.err)
        self.st.pop("closing_fail")
        self.st["closing_malformed"] = True
        self.save()
        self.assertEqual(self.run_main(extra=("--strategy", "merge", "--prs", "1")), 2, self.err)
        self.assertIn("malformed closingIssuesReferences response", self.err)
        self.assertEqual(self.load()["prs"]["1"]["state"], "OPEN")

    def _group_plan(self, members, st_extra=None, closes="none"):
        for n, (message, body) in enumerate(members, 1):
            self.branch(f"feat/g{n}", n, lambda r, n=n: (r / f"g{n}.txt").write_text(f"{n}\n"), message=message)
            self.st["prs"][str(n)]["body"] = body
        self.st.update(st_extra or {})
        self.save()
        options = ("--strategy", "merge", "--prs", "1,2,3")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(self.run_main(execute=False, extra=options, closes=closes), 0, self.err)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.run_main(extra=options + ("--landing-plan", "group", "--landing-reason", "one candidate"), closes=closes)
        return rc, out.getvalue()

    def test_group_plan_runs_the_closer_check_before_recording(self):
        """GH-1785 round 6: the group path, which produced the #1756 incident, now checks its members' commits
        before it records anything (it used to print the check and exit 0)."""
        rc, _ = self._group_plan([("docs: note\n\nthis one will close #1340/#1333 without their P5", "Refs #1340"),
                                  ("chore: two", ""), ("chore: three", "")])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("REFUSING the group plan: PR #1: unintended closing keyword: example/repo#1340", self.err)
        self.assertFalse(self.load().get("issues"), "a refused group plan records no batch issue")
        self.assertFalse(any(c[:2] == ["pr", "merge"] for c in self.st["calls"]))

    def test_group_plan_refuses_a_foreign_link_and_a_failed_lookup(self):
        rc, _ = self._group_plan([("Closes #1340", "Closes other/repo#1340"), ("chore: two", ""), ("chore: three", "")])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("unintended closing keyword: example/repo#1340", self.err)
        self.load()
        self.st["prs"]["1"]["body"] = "Closes #1340"
        self.st["closing_fail"] = True
        self.save()
        rc = self.run_main(extra=("--strategy", "merge", "--prs", "1,2,3", "--landing-plan", "group",
                                  "--landing-reason", "one candidate"))
        self.assertEqual(rc, 2, self.err)
        self.assertIn("closing-issue lookup for PR #", self.err)
        self.assertFalse(self.load().get("issues"))

    def test_group_plan_records_when_every_closure_is_linked(self):
        rc, out = self._group_plan([("Closes #1340", "Closes #1340"), ("fix(GH-1340): tidy", ""), ("chore: three", "")], closes="1340")
        self.assertEqual(rc, 0, self.err)
        self.assertIn("GH-1066 GROUP LANDING CHECKLIST", out)
        self.assertTrue(self.load().get("issues"))

    def test_check_closers_reports_the_group_candidate_range(self):
        """GH-1785: the group path publishes a folded candidate outside land_prs; the read-only mode replays the
        recorded #1756 shape (prose `close #1340/#1333/#1329` in a commit, member body `Refs #1340`)."""
        base = self.origin_dev()
        head = self.branch("feat/member", 1, lambda r: (r / "one.txt").write_text("one\n"),
                           message="docs: note\n\nthis one will close #1340/#1333/#1329 without their P5")
        self.st["prs"]["1"]["body"] = "Refs #1340"
        self.save()
        _git(self.primary, "fetch", "-q", "origin", "feat/member")
        spec = f"{base}..{head}"
        pin = f"1@{head}"
        rc = self.run_main(execute=False, extra=("--check-closers", spec, "--prs", pin))
        self.assertEqual(rc, 2, self.err)
        self.assertIn("unintended closing keyword", self.err)
        self.assertEqual(self.origin_dev(), base)
        self.assertFalse(any(c[:2] == ["pr", "merge"] for c in self.load()["calls"]))
        # A member that really closes #1340 clears that finding (GitHub reads only the first reference after the
        # keyword, which is why #1340 alone was closed in batch #1756).
        self.st["prs"]["1"]["body"] = "Closes #1340"
        self.save()
        self.assertEqual(self.run_main(execute=False, extra=("--check-closers", spec, "--prs", pin), closes="1340"), 0, self.err)
        # Unresolved inputs refuse: an unknown candidate, an unpinned member, a member that moved off its pin.
        self.assertEqual(self.run_main(execute=False, extra=("--check-closers", f"{base}..{'0' * 40}", "--prs", pin)), 2)
        self.assertIn("unresolved input", self.err)
        self.assertEqual(self.run_main(execute=False, extra=("--check-closers", spec, "--prs", "1")), 2)
        self.assertEqual(self.run_main(execute=False, extra=("--check-closers", spec, "--prs", f"1@{'a' * 40}")), 2)
        self.assertIn("is not its pin", self.err)

    def test_check_closers_refuses_to_combine_with_a_writer_or_an_empty_range(self):
        with mock.patch.object(merge_cleanup, "record_sweep") as writer:
            for extra in (("--check-closers", "a..b", "--record-sweep", "verdict.txt"),
                          ("--check-closers", "", "--record-sweep", "verdict.txt")):
                with self.assertRaises(SystemExit) as raised, contextlib.redirect_stderr(io.StringIO()):
                    self.run_main(execute=False, extra=extra)
                self.assertEqual(raised.exception.code, 2)
        writer.assert_not_called()
        self.assertEqual(self.run_main(execute=False, extra=("--check-closers", "", "--prs", "1@" + "a" * 40)), 2)

    def test_unknown_mergeable_stops_before_any_merge(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.st["force_mergeable"] = {"1": "UNKNOWN"}
        self.save()
        sleeps = []  # GH-736: record the poll schedule without waiting it out
        with mock.patch.object(merge_cleanup, "_sleep", side_effect=sleeps.append):
            rc = self.run_main()
        self.assertEqual(rc, 2)
        self.assertEqual(self.load()["prs"]["1"]["state"], "OPEN")
        self.teardown.assert_not_called()
        self.pruner.assert_not_called()
        # GH-736: the stop comes only after the bounded poll, never on the first UNKNOWN read.
        polls = [s for s in sleeps if s == merge_cleanup.MERGEABLE_POLL_S]
        self.assertEqual(len(polls), merge_cleanup.MERGEABLE_POLL_ATTEMPTS, sleeps)

    def test_unknown_mergeable_settles_and_the_pr_lands(self):
        # GH-736: GitHub reads UNKNOWN for a few seconds after every landing on the base; a PR
        # that settles to MERGEABLE inside the poll lands instead of stopping the run.
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.st["force_mergeable"] = {"1": {"value": "UNKNOWN", "remaining": 3}}
        self.save()
        out, sleeps = io.StringIO(), []
        with contextlib.redirect_stdout(out), mock.patch.object(merge_cleanup, "_sleep", side_effect=sleeps.append):
            rc = self.run_main()
        self.assertEqual(rc, 0, self.err)
        self.assertEqual(self.load()["prs"]["1"]["state"], "MERGED")
        polls = [s for s in sleeps if s == merge_cleanup.MERGEABLE_POLL_S]
        self.assertTrue(1 <= len(polls) < merge_cleanup.MERGEABLE_POLL_ATTEMPTS, sleeps)
        self.assertIn("waiting 15s for GitHub to decide", out.getvalue())

    def test_unlisted_pr_is_never_sequenced(self):
        # GH-1226 (was GH-736's --exclude): --prs is an allowlist pinned by the dry run. PR 1 is
        # open but unlisted, so it is never sequenced or merged; PR 2 lands at its pinned head.
        self.branch("feat/a", 1, lambda r: park(r, 200, "unlisted"))
        self.branch("feat/b", 2, lambda r: park(r, 201, "kept"))
        self.pin([2])
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.run_main(extra=("--prs", "2"))
        self.assertEqual(rc, 0, self.err)
        st = self.load()
        self.assertEqual(st["prs"]["1"]["state"], "OPEN")
        self.assertEqual(st["prs"]["2"]["state"], "MERGED")
        self.assertIn("PR #1: not in --prs; not sequenced", out.getvalue())

    def _error_after_first_read(self, msg):
        """GH-736: the first land-loop read is real (UNKNOWN via force_mergeable); every read after
        it — i.e. the poll's — fails with `msg`."""
        real, calls = merge_cleanup.refresh_pr_with_retry, []
        def fake(n, repo):
            calls.append(n)
            return real(n, repo) if len(calls) == 1 else {"error": msg}
        return fake, calls

    def test_transient_error_during_the_poll_defers_not_undecided(self):
        # Agy QA r1 blocker 1: an error inside the poll was masked as "GitHub has not decided" and
        # stopped the run; a transient one must defer the PR under the GH-623 rules instead.
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.st["force_mergeable"] = {"1": "UNKNOWN"}
        self.save()
        fake, calls = self._error_after_first_read("gh: Could not resolve host: github.com")
        with mock.patch.object(merge_cleanup, "refresh_pr_with_retry", side_effect=fake), \
             mock.patch.object(merge_cleanup, "_sleep"):
            rc = self.run_main()
        self.assertEqual(rc, 3, self.err)
        self.assertIn("DEFERRED", self.err)
        self.assertNotIn("has not decided", self.err)
        self.assertEqual(len(calls), 2, "the poll must stop at the first failed read, not retry it")
        self.assertEqual(self.load()["prs"]["1"]["state"], "OPEN")

    def test_hard_error_during_the_poll_stops_with_that_error(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.st["force_mergeable"] = {"1": "UNKNOWN"}
        self.save()
        fake, _ = self._error_after_first_read("HTTP 404: Not Found (pr view)")
        with mock.patch.object(merge_cleanup, "refresh_pr_with_retry", side_effect=fake), \
             mock.patch.object(merge_cleanup, "_sleep"):
            rc = self.run_main()
        self.assertEqual(rc, 2, self.err)
        self.assertIn("HTTP 404: Not Found", self.err)
        self.assertNotIn("has not decided", self.err)
        self.assertEqual(self.load()["prs"]["1"]["state"], "OPEN")

    def test_gh_view_failure_stops(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.st["view_fail"] = True
        self.save()
        # fetch_open_prs (pr list) still works; the per-PR refresh fails.
        with mock.patch.object(merge_cleanup, "fetch_open_prs", return_value=[{"number": 1, "baseRefName": "development", "title": "t", "body": "", "files": [], "createdAt": "2026-09-01T01:00:00Z"}]):
            rc = self.run_main()
        self.assertEqual(rc, 2)
        self.assertEqual(self.load()["prs"]["1"]["state"], "OPEN")

    def test_hold_label_is_skipped_and_the_next_pr_still_lands(self):
        self.branch("feat/held", 1, lambda r: park(r, 200, "held"), labels=["do-not-merge"])
        self.branch("feat/b", 2, lambda r: park(r, 201, "free"))
        rc = self.run_main()
        self.assertEqual(rc, 4)  # GH-1064: PR 2 landed with no sweep verdict, whatever PR 1's hold
        st = self.load()
        self.assertEqual(st["prs"]["1"]["state"], "OPEN")
        self.assertEqual(st["prs"]["2"]["state"], "MERGED")

    def test_merge_exit_zero_without_MERGED_fails(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.st["merge_lies"] = True
        self.save()
        with mock.patch.object(merge_cleanup.time, "sleep"):
            rc = self.run_main()
        self.assertEqual(rc, 2)
        self.assertEqual(self.dev_rows(), [100, 101])
        self.pruner.assert_not_called()

    def test_failed_reconcile_stops_before_the_next_pr(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.branch("feat/b", 2, lambda r: park(r, 201, "y"))
        with mock.patch.object(merge_cleanup, "run_post_merge_reconcile", return_value=False):
            rc = self.run_main()
        self.assertEqual(rc, 2)
        st = self.load()
        self.assertEqual(st["prs"]["1"]["state"], "MERGED")
        self.assertEqual(st["prs"]["2"]["state"], "OPEN")
        self.teardown.assert_not_called()
        self.pruner.assert_not_called()

    def test_reconcile_pr_failure_propagates(self):
        # --reconcile-pr refuses an unmerged PR (GH-852); PR 7 is merged, so rc 2 is the reconcile's.
        self.st["prs"]["7"] = {"number": 7, "state": "MERGED", "headRefName": "feat/seven", "labels": [],
                               "headRefOid": "a" * 40, "mergeCommit": "b" * 40}
        self.save()
        with mock.patch.object(merge_cleanup, "run_post_merge_reconcile", return_value=False) as reconcile:
            rc = self.run_main(extra=["--reconcile-pr", "7"])
        self.assertEqual(rc, 2)
        reconcile.assert_called_once()

    def test_conflicting_pr_is_never_gh_merged_on_handoff(self):
        """Same gh_number parked on both sides: textual conflict, semantic conflict → handoff (rc 3)."""
        self.branch("feat/a", 1, lambda r: park(r, 200, "pr version"))
        self.branch("feat/b", 2, lambda r: park(r, 200, "other version"))
        rc = self.run_main()
        self.assertEqual(rc, 3)
        st = self.load()
        self.assertEqual(st["prs"]["1"]["state"], "MERGED")
        self.assertEqual(st["prs"]["2"]["state"], "OPEN")
        self.assertFalse(any(c[:3] == ["pr", "merge", "2"] for c in st["calls"]), "a handoff PR reached gh pr merge")

    def test_same_key_update_on_both_sides_is_handoff_and_nothing_is_overwritten(self):
        """THE PIN (B1): without the disjoint check the PR's update would be replayed over the
        integration side's, silently overwriting it. Dev's value must survive and the PR stays open."""
        self.branch("feat/a", 1, lambda r: _app(r, "roadmap", "update", "--issue-num", "100", "--section", "Completed"))
        self.branch("feat/b", 2, lambda r: _app(r, "roadmap", "update", "--issue-num", "100", "--section", "In progress"))
        rc = self.run_main()
        self.assertEqual(rc, 3)
        self.assertIn("same-key change on both sides", self.err)
        st = self.load()
        self.assertEqual(st["prs"]["1"]["state"], "MERGED")
        self.assertEqual(st["prs"]["2"]["state"], "OPEN")
        c = self.clone("verify-100")
        sec = subprocess.run([sys.executable, "-c", "import sqlite3,sys;print(sqlite3.connect(sys.argv[1]).execute(\"select section from roadmap_items where gh_number='100'\").fetchone()[0])", str(c / "releases.db")], capture_output=True, text=True).stdout.strip()
        self.assertEqual(sec, "Completed", "the integration side's update was overwritten")
        # And the PR branch itself was never pushed to.
        self.assertFalse(any(c[:3] == ["pr", "merge", "2"] for c in st["calls"]))

    def test_harnesses_conflict_is_handoff(self):
        def touch(r, text):
            (r / "harnesses.sql").write_text(text)
        self.branch("feat/a", 1, lambda r: touch(r, "INSERT one\n"))
        self.branch("feat/b", 2, lambda r: touch(r, "INSERT two\n"))
        rc = self.run_main()
        self.assertEqual(rc, 3)
        self.assertEqual(self.load()["prs"]["2"]["state"], "OPEN")

    def test_code_conflict_is_handoff(self):
        self.branch("feat/a", 1, lambda r: (r / "README.md").write_text("A\n"))
        self.branch("feat/b", 2, lambda r: (r / "README.md").write_text("B\n"))
        rc = self.run_main()
        self.assertEqual(rc, 3)

    def test_remote_head_moved_during_resolution_is_not_pushed(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.branch("feat/b", 2, lambda r: park(r, 201, "y"))
        real = merge_cleanup.validate_head_in_second_clone

        def move_then_validate(primary, clone, sha, wd):
            w = self.clone("mover")
            _git(w, "checkout", "-q", "-b", "feat/b", "origin/feat/b")
            (w / "late.txt").write_text("late\n")
            commit_all(w, "late commit on the PR branch")
            _git(w, "push", "-q", "origin", "feat/b")
            return real(primary, clone, sha, wd)
        with mock.patch.object(merge_cleanup, "validate_head_in_second_clone", side_effect=move_then_validate):
            rc = self.run_main()
        self.assertEqual(rc, 2)
        self.assertIn("remote head moved", self.err, "the refusal must come from the head comparison, not from git rejecting the push")
        head = _git(self.probe, "ls-remote", str(self.origin), "refs/heads/feat/b").stdout.split()[0]
        w = self.clone("check-late")
        self.assertIn("late commit", _git(w, "log", "-1", "--format=%s", head).stdout)
        self.assertEqual(self.load()["prs"]["2"]["state"], "OPEN")

    def test_second_clone_validation_failure_is_not_pushed(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.branch("feat/b", 2, lambda r: park(r, 201, "y"))
        before = _git(self.probe, "ls-remote", str(self.origin), "refs/heads/feat/b").stdout
        with mock.patch.object(merge_cleanup, "validate_head_in_second_clone", return_value=(False, "injected")), \
             mock.patch.object(merge_cleanup, "push_resolved_head", return_value=(True, "mocked")) as push:
            rc = self.run_main()
        self.assertEqual(rc, 2)
        push.assert_not_called()
        self.assertEqual(_git(self.probe, "ls-remote", str(self.origin), "refs/heads/feat/b").stdout, before)

    def test_generation_rewind_refusal_stops_and_keeps_the_clone(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.branch("feat/b", 2, lambda r: park(r, 201, "y"))
        real = ledger_merge.replay_ops

        def replay_then_rewind(root, ops):
            ok, log = real(root, ops)
            import re as _re
            s = _re.sub(r"^-- generation: \d+$", "-- generation: 1", (root / "releases.sql").read_text(), count=1, flags=_re.M)
            (root / "releases.sql").write_text(s)  # header rewound below both parents
            return ok, log
        with mock.patch.object(ledger_merge, "replay_ops", side_effect=replay_then_rewind), \
             mock.patch.object(merge_cleanup, "push_resolved_head", return_value=(True, "mocked")) as push:
            rc = self.run_main()
        self.assertEqual(rc, 2)
        push.assert_not_called()

    def test_extraction_error_is_handoff_not_no_conflict(self):
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.branch("feat/b", 2, lambda r: park(r, 201, "y"))
        real = scan_clones.run_git

        def flaky(cwd, args):
            if args[:2] == ["ls-files", "-u"]:
                return subprocess.CompletedProcess(args=args, returncode=1, stdout="", stderr="refused")
            return real(cwd, args)
        with mock.patch.object(ledger_merge, "run_git", side_effect=flaky):
            rc = self.run_main()
        self.assertEqual(rc, 3)
        self.assertIn("conflict-set extraction failed", self.err, "an extraction error must be reported as such, not as an empty conflict set")
        self.assertEqual(self.load()["prs"]["2"]["state"], "OPEN")


class TestE6Gate(LedgerFixture):
    def _merged_clone(self):
        """A clone at a PR head with origin/development merged cleanly (non-ledger PR)."""
        self.branch("feat/doc", 1, lambda r: (r / "NOTE.md").write_text("doc only\n"))
        c = self.clone("gate")
        _git(c, "checkout", "-q", "--detach", "origin/feat/doc")
        r = _git(c, "merge", "--no-edit", "origin/development", check=False)
        self.assertEqual(r.returncode, 0)
        return c

    def test_clean_merge_is_green_with_diagnostics_only(self):
        c = self._merged_clone()
        v = pre_merge_ledger_gate(c, gh_bin=str(self.gh))
        self.assertTrue(v["green"], v)

    def test_check_failure_names_the_rule(self):
        c = self._merged_clone()
        s = (c / "releases.sql").read_text().replace("-- generation: ", "-- generation: 9", 1)
        (c / "releases.sql").write_text(s)
        v = pre_merge_ledger_gate(c, gh_bin=str(self.gh))
        self.assertFalse(v["green"])
        self.assertTrue(any("rule=" in f for f in v["failures"]), v["failures"])

    def test_check_command_error_is_red(self):
        c = self._merged_clone()
        (c / "utils" / "py" / "releases_app.py").write_text("import sys; sys.exit(4)\n")
        v = pre_merge_ledger_gate(c, gh_bin=str(self.gh))
        self.assertFalse(v["green"])
        self.assertTrue(any("exit 4" in f for f in v["failures"]), v["failures"])

    def test_gate_red_prevents_the_merge(self):
        """THE PIN (E.6): a PR that is green alone but red once the integration head is merged in
        is never `gh pr merge`d. Simulated by a gate that goes red on the merged tree."""
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        with mock.patch.object(merge_cleanup, "pre_merge_ledger_gate", return_value={"green": False, "failures": ["releases check: FAIL: rule=synthetic"], "diagnostics": []}):
            rc = self.run_main()
        self.assertEqual(rc, 2)
        st = self.load()
        self.assertEqual(st["prs"]["1"]["state"], "OPEN")
        self.assertFalse(any(c[:2] == ["pr", "merge"] for c in st["calls"]))
        self.assertFalse(any(c[:2] == ["issue", "create"] for c in st["calls"]), "a 1-PR run opened a batch issue")

    def test_gate_runs_against_the_current_integration_head(self):
        """PR 2's gate must see PR 1's landing: assert the clone the gate ran in contains PR 1's row."""
        self.branch("feat/a", 1, lambda r: park(r, 200, "x"))
        self.branch("feat/b", 2, lambda r: (r / "NOTE.md").write_text("doc only\n"))
        seen = []
        real = merge_cleanup.pre_merge_ledger_gate

        def spy(clone, gh_bin="gh", **kw):
            seen.append((clone / "releases.sql").read_text())
            return real(clone, gh_bin, **kw)
        with mock.patch.object(merge_cleanup, "pre_merge_ledger_gate", side_effect=spy):
            rc = self.run_main()
        self.assertEqual(rc, 4)  # GH-1064: landed, QA pending
        self.assertEqual(len(seen), 2)
        self.assertIn("'200'", seen[1], "PR 2's gate did not run against a tree containing PR 1's landing")


class TestGh1656NonLedgerConflict(LedgerFixture):
    """GH-1656: GitHub reads CONFLICTING but the conflict is not in the ledger. A clean local merge
    lands through the gated local-merge rung (merge strategy); anything else stops BEFORE
    `gh pr merge`. The stub refuses `pr merge` for a forced-CONFLICTING PR, as GitHub does, and infers
    MERGED only from real origin ancestry after a direct push."""

    def setUp(self):
        super().setUp()
        self.st["infer_merged"] = True
        self.save()
        sl = mock.patch.object(merge_cleanup, "_sleep", lambda s: None)
        sl.start()
        self.addCleanup(sl.stop)

    def land(self, execute=True, extra=("--strategy", "merge")):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.run_main(execute=execute, extra=list(extra))
        self.out = out.getvalue()
        return rc

    def conflicting_pr(self, number=1, name="feat/a", two_commits=False, message=None):
        """A non-ledger PR cut from the current base (its simulation is up to date, no MERGE_HEAD)
        that GitHub nevertheless reports CONFLICTING."""
        def fn(r):
            (r / "docs").mkdir(exist_ok=True)
            if two_commits:
                (r / "docs" / f"pr{number}-1.md").write_text("first\n")
                commit_all(r, f"PR {number} first")
            (r / "docs" / f"pr{number}.md").write_text(f"pr {number}\n")
        head = self.branch(name, number, fn, message=message)
        self.st.setdefault("force_mergeable", {})[str(number)] = "CONFLICTING"
        self.save()
        return head

    def merge_calls(self, n):
        return [c for c in self.load()["calls"] if c[:3] == ["pr", "merge", str(n)]]

    def git_origin(self, *a):
        _git(self.probe, "fetch", "-q", "origin")
        return _git(self.probe, *a).stdout.strip()

    def push_child_of_origin(self, tag):
        w = self.clone(f"child-{tag}-{len(os.listdir(self.tmp))}")
        _git(w, "checkout", "-q", "development")
        (w / f"{tag}.txt").write_text(tag + "\n")
        sha = commit_all(w, tag)
        _git(w, "push", "-q", "origin", "development")
        return sha

    def issue_body(self):
        bodies = list((self.load().get("issues") or {}).values())
        return bodies[-1] if bodies else ""

    # --- R1 / R4 -----------------------------------------------------------------------------------

    def test_clean_conflicting_lands_through_rung(self):
        base = self.origin_dev()
        pin = self.conflicting_pr(1)
        self.branch("feat/b", 2, lambda r: (r / "b.txt").write_text("b\n"))
        rc = self.land()
        self.assertEqual(rc, 4, self.err)  # landed, QA pending (GH-1064)
        st = self.load()
        self.assertEqual({p["state"] for p in st["prs"].values()}, {"MERGED"}, self.err)
        self.assertEqual(self.merge_calls(1), [], "a CONFLICTING PR reached `gh pr merge`")
        self.assertTrue(self.merge_calls(2))
        mc = st["prs"]["1"]["mergeCommit"]
        self.assertEqual(self.git_origin("rev-parse", f"{mc}^1"), base, "first parent is not the gated base")
        self.assertEqual(self.git_origin("rev-parse", f"{mc}^2"), pin, "second parent is not the pin")
        self.assertIn("local-merge rung", self.out)
        self.assertIn("merged (local-merge rung)", self.issue_body())

    def test_local_merge_rung_refuses_candidate_with_unintended_commit_closer(self):
        base = self.origin_dev()
        head = self.conflicting_pr(message="Closes #1340")
        info = merge_cleanup.refresh_pr(1, self.primary)
        prep = merge_cleanup.prepare_landing_clone(info, self.primary, "development", self.tmp)
        self.assertEqual(prep["merge_rc"], 0, prep)
        with mock.patch.object(merge_cleanup, "_net_git") as publish:
            outcome, candidate, why = merge_cleanup.land_via_local_merge(
                info, prep["clone"], self.primary, "development", head,
            )
        self.assertEqual((outcome, candidate), ("refused", ""), why)
        self.assertIn(f"unintended closing keyword: example/repo#1340 in {head[:10]}", why)
        publish.assert_not_called()
        self.assertEqual(self.origin_dev(), base)

    def test_local_rung_rechecks_body_links_after_prepublication_setup(self):
        base = self.origin_dev()
        head = self.conflicting_pr()
        info = merge_cleanup.refresh_pr(1, self.primary)
        prep = merge_cleanup.prepare_landing_clone(info, self.primary, "development", self.tmp)
        self.assertEqual(prep["merge_rc"], 0, prep)
        # No head change: only the body changes during the last local push setup.
        def edit(_clone):
            self.load()["prs"]["1"]["body"] = 'Example "this does not close #12"'
            self.save()
            return ""
        out = io.StringIO()
        with mock.patch.object(merge_cleanup, "gate_unwired_reason", side_effect=edit), \
             mock.patch.object(merge_cleanup, "_net_git") as publish, contextlib.redirect_stdout(out):
            outcome, candidate, why = merge_cleanup.land_via_local_merge(
                info, prep["clone"], self.primary, "development", head, confirmed="none")
        self.assertEqual((outcome, candidate), ("refused", ""), why)
        self.assertIn("closure confirmation required", why)
        self.assertIn("Landing will close: example/repo#12", out.getvalue())
        publish.assert_not_called()
        self.assertEqual(self.origin_dev(), base)

    def test_rung_label_survives_recovery(self):
        import batch_record
        rec = {"planned": [{"pos": 1, "pr": 1, "title": "t", "hard": [], "soft": {}}], "outcomes": {}}
        rec["outcomes"]["1"] = {"status": "merged", "merge_oid": "c" * 40, "rung": "local-merge", "rung_oid": "c" * 40}
        self.assertIn("merged (local-merge rung)", batch_record.script_block(rec))
        rec["outcomes"]["1"]["merge_oid"] = "d" * 40
        block = batch_record.script_block(rec)
        self.assertNotIn("local-merge rung", block)

    # --- publication safety ------------------------------------------------------------------------

    def test_rejecting_hook_leaves_origin_unchanged(self):
        self.conflicting_pr(1)
        before = self.origin_dev()
        real = merge_cleanup.prepare_landing_clone

        def with_hook(*a, **k):
            prep = real(*a, **k)
            hook = Path(prep["clone"]) / ".git" / "hooks" / "pre-push"
            hook.write_text('#!/bin/sh\n[ "${XYZ_SKIP_PREPUSH:-0}" != "0" ] && exit 0\n'
                            'echo "rejected by the GH-1656 test hook" >&2\nexit 1\n')
            hook.chmod(0o755)
            return prep
        with mock.patch.object(merge_cleanup, "prepare_landing_clone", with_hook), \
             mock.patch.dict(os.environ, {"XYZ_SKIP_PREPUSH": "1"}):
            rc = self.land()
        self.assertEqual(rc, 2, self.err)
        self.assertEqual(self.origin_dev(), before, "the push bypassed the hook")
        self.assertEqual(self.load()["prs"]["1"]["state"], "OPEN")
        self.assertIn("rejected by the GH-1656 test hook", self.err)

    def test_moved_base_refused(self):
        pin = self.conflicting_pr(1, two_commits=True)
        first = self.git_origin("rev-parse", f"{pin}^1")  # reachable through the pinned parent
        fired = []

        def advance(clone, install=False):
            if not install and not fired:
                fired.append(1)
                _git(self.probe, "push", "-q", "origin", f"{first}:refs/heads/development")
            return ""
        with mock.patch.object(merge_cleanup, "gate_unwired_reason", advance):
            rc = self.land()
        self.assertTrue(fired)
        self.assertEqual(rc, 2, self.err)
        self.assertEqual(self.origin_dev(), first, "the lease did not hold the gated base")
        self.assertEqual(self.load()["prs"]["1"]["state"], "OPEN")

    def test_pr_closed_or_retargeted_before_push_stops(self):
        for n, field, value in ((1, "state", "CLOSED"), (3, "baseRefName", "main")):
            with self.subTest(field=field):
                self.load()
                self.st["prs"].clear()
                self.st.pop("force_mergeable", None)
                self.save()
                self.conflicting_pr(n, name=f"feat/{field}")
                before = self.origin_dev()
                real = merge_cleanup._final_eligibility_veto

                def mutate(live, _f=field, _v=value):
                    live[_f] = _v
                    return real(live)
                with mock.patch.object(merge_cleanup, "_final_eligibility_veto", mutate):
                    rc = self.land()
                self.assertEqual(rc, 2, self.err)
                self.assertEqual(self.origin_dev(), before)
                self.assertEqual(self.merge_calls(n), [])

    def test_confirmation_lag_then_tail_once(self):
        self.conflicting_pr(1)
        self.st["confirm_lag"] = 2
        self.save()
        real = merge_cleanup.run_post_merge_reconcile
        with mock.patch.object(merge_cleanup, "run_post_merge_reconcile", side_effect=real) as rec:
            rc = self.land()
        self.assertEqual(rc, 0, self.err)
        self.assertEqual(self.load()["prs"]["1"]["state"], "MERGED")
        self.assertEqual(self.load().get("confirm_lag"), 0, "confirmation never lagged")
        self.assertEqual(rec.call_count, 1)

    def test_confirmed_rung_reconciles_candidate(self):
        self.conflicting_pr(1)
        self.st["confirm_lag"] = 1
        self.save()
        pushed = []
        seen = []

        def sleep(_s):
            if not pushed:
                pushed.append(self.push_child_of_origin("descendant"))

        def hosted(merged_head, repo, branch, pr_head=None):
            seen.append((merged_head, pr_head))
            return "fallback"
        with mock.patch.object(merge_cleanup, "_sleep", sleep), \
             mock.patch.object(merge_cleanup, "wait_for_hosted_reconcile", hosted), \
             mock.patch.dict(os.environ, {merge_cleanup.USE_HOSTED_ENV: "1"}):
            rc = self.land()
        self.assertEqual(rc, 0, self.err)
        self.assertTrue(pushed, "the descendant was never published during confirmation")
        mc = self.load()["prs"]["1"]["mergeCommit"]
        self.assertEqual(len(seen), 1, seen)
        self.assertEqual(seen[0][0], mc, "hosted lookup did not receive the rung's candidate")
        self.assertNotEqual(_git(self.primary, "rev-parse", "HEAD").stdout.strip(), mc)

    def test_confirmation_withheld_stops_without_reconcile(self):
        for a, b, knob, word in ((1, 2, {"confirm_withheld": True}, "has not confirmed"),
                                 (3, 4, {"confirm_oid": "e" * 40}, "investigate")):
            with self.subTest(knob=knob):
                self.st = {k: v for k, v in self.load().items() if k not in ("confirm_withheld", "confirm_oid")}
                self.st["prs"] = {}
                self.st.pop("force_mergeable", None)
                self.st.update(knob)
                self.save()
                tag = list(knob)[0]
                pin = self.conflicting_pr(a, name=f"feat/a-{tag}")
                self.branch(f"feat/b-{tag}", b, lambda r, t=tag: (r / f"b-{t}.txt").write_text("b\n"))
                real = merge_cleanup.run_post_merge_reconcile
                with mock.patch.object(merge_cleanup, "run_post_merge_reconcile", side_effect=real) as rec:
                    rc = self.land()
                self.assertEqual(rc, 2, self.err)
                self.assertEqual(rec.call_count, 0)
                self.assertEqual(self.git_origin("rev-parse", "origin/development^2"), pin, "the candidate was not published")
                self.assertEqual(self.load()["prs"][str(b)]["state"], "OPEN", "the queue continued past an unconfirmed landing")
                self.assertIn(word, self.err)
                if "confirm_withheld" in knob:  # the printed recovery is a runnable, correctly quoted argv
                    import shlex
                    line = next(l for l in self.err.splitlines() if "--reconcile-pr" in l)
                    argv = shlex.split(line.split("`")[1])
                    self.assertEqual(Path(argv[argv.index("--primary") + 1]).resolve(), self.primary.resolve())
                    self.assertEqual(argv[argv.index("--reconcile-pr") + 1], str(a))
                    self.assertIn("--execute", argv)
                    self.assertTrue(Path(argv[1]).is_file(), argv[1])
                body = self.issue_body()
                self.assertIn("stopped: ", body)
                self.assertIn("local-merge rung published", body)
                self.assertNotIn("merged (local-merge rung)", body)

    def test_push_acknowledgement_lost(self):
        for n, descendant in ((1, False), (3, True)):
            with self.subTest(descendant=descendant):
                self.load()
                self.st["prs"].clear()
                self.st.pop("force_mergeable", None)
                self.save()
                self.conflicting_pr(n, name=f"feat/ack-{descendant}")
                real = merge_cleanup._net_git
                pushes = []

                def lossy(cwd, args, *a, **k):
                    r = real(cwd, args, *a, **k)
                    if args and args[0] == "push" and any(x.startswith("--force-with-lease") for x in args):
                        pushes.append(r.returncode)
                        if descendant:
                            self.push_child_of_origin(f"after-ack-{len(pushes)}")
                        return subprocess.CompletedProcess(args, 124, stdout="", stderr="timed out")
                    return r
                with mock.patch.object(merge_cleanup, "_net_git", lossy):
                    rc = self.land()
                self.assertEqual(len(pushes), 1, "the rung pushed more than once")
                self.assertEqual(pushes[0], 0, "the real push itself failed")
                self.assertEqual(rc, 0, self.err)
                self.assertEqual(self.load()["prs"][str(n)]["state"], "MERGED")

    # --- R2 ----------------------------------------------------------------------------------------

    def test_clean_conflicting_under_squash_stops(self):
        self.conflicting_pr(1)
        before = self.origin_dev()
        with mock.patch.object(merge_cleanup, "_protect_stacked_dependents") as stack:
            rc = self.land(extra=())
        self.assertEqual(rc, 2, self.err)
        self.assertIn("non-ledger conflict; local merge clean", self.err)
        self.assertEqual(self.merge_calls(1), [])
        self.assertEqual(self.origin_dev(), before)
        stack.assert_not_called()

    def test_dirty_non_ledger_conflict_message(self):
        self.branch("feat/a", 1, lambda r: (r / "README.md").write_text("from the PR\n"))
        (self.seed / "README.md").write_text("from development\n")
        commit_all(self.seed, "base edits README")
        _git(self.seed, "push", "-q", "origin", "development")
        rc = self.land()
        self.assertEqual(rc, 3, self.err)  # the existing B1 handoff exit
        self.assertIn("non-ledger conflict; local merge dirty: README.md", self.err)
        self.assertEqual(self.merge_calls(1), [])

    # --- R3 ----------------------------------------------------------------------------------------

    def test_dry_run_conflicting_clean_previews_rung(self):
        self.conflicting_pr(1)
        rc = self.land(execute=False)
        self.assertEqual(rc, 0, self.err)
        self.assertNotIn("Would merge PR #1", self.out)
        self.assertIn("local-merge rung", self.out)

    def test_dry_run_unknown_never_previews_merge(self):
        self.branch("feat/a", 1, lambda r: (r / "a.txt").write_text("a\n"))
        self.st["force_mergeable"] = {"1": "UNKNOWN"}
        self.save()
        rc = self.land(execute=False)
        self.assertEqual(rc, 2, self.err)
        self.assertNotIn("Would merge PR #1", self.out)
        self.assertIn("GitHub has not decided", self.err)


class TestGh736AwaitMergeable(unittest.TestCase):
    """GH-736 `_await_mergeable`: bounded, stops on the first error, never re-polls an error."""

    def _run(self, first, reads):
        seq = iter(reads)
        with mock.patch.object(merge_cleanup, "refresh_pr_with_retry", side_effect=lambda n, r: next(seq)) as rf, \
             mock.patch.object(merge_cleanup, "_sleep") as sl, \
             contextlib.redirect_stdout(io.StringIO()):
            out = merge_cleanup._await_mergeable(7, first, Path("."))
        return out, rf.call_count, sl.call_count

    def test_decided_first_read_is_not_polled(self):
        for state in ("MERGEABLE", "CONFLICTING"):
            out, refreshes, sleeps = self._run({"mergeable": state}, [])
            self.assertEqual((out["mergeable"], refreshes, sleeps), (state, 0, 0))

    def test_an_error_in_hand_is_not_polled(self):
        # Agy QA r1 blocker 2: a failed post-B1 re-fetch was re-polled six times.
        out, refreshes, sleeps = self._run({"error": "boom"}, [])
        self.assertEqual((out.get("error"), refreshes, sleeps), ("boom", 0, 0))

    def test_an_error_mid_poll_is_returned_at_once(self):
        out, refreshes, sleeps = self._run({"mergeable": "UNKNOWN"}, [{"mergeable": "UNKNOWN"}, {"error": "net"}])
        self.assertEqual((out.get("error"), refreshes, sleeps), ("net", 2, 2))

    def test_undecided_is_bounded_and_returned_undecided(self):
        reads = [{"mergeable": "UNKNOWN"}] * merge_cleanup.MERGEABLE_POLL_ATTEMPTS
        out, refreshes, sleeps = self._run({"mergeable": "UNKNOWN"}, reads)
        self.assertEqual(out["mergeable"], "UNKNOWN")
        self.assertEqual(refreshes, merge_cleanup.MERGEABLE_POLL_ATTEMPTS)
        self.assertEqual(sleeps, merge_cleanup.MERGEABLE_POLL_ATTEMPTS)


# --- GH-1383: --landing-plan local ---------------------------------------------------------------

LOCAL_SUITE_STUB = r"""#!/usr/bin/env bash
# GH-1383 fixture: stands in for the full suite. Logs the SHA it ran on and whether the bypass variable
# was set, then writes the exact-commit full receipt the real validate.sh writes on a clean green run.
sha=$(git rev-parse HEAD)
echo "$sha skip=${XYZ_SKIP_PREPUSH-unset}" >> "$LOCAL_SUITE_LOG"
[ -n "$LOCAL_SUITE_FAIL" ] && exit 1
[ -n "$LOCAL_SUITE_NO_RECEIPT" ] && exit 0
mkdir -p .xyz/receipts && echo '{"scope": "full"}' > ".xyz/receipts/$sha.json"
"""
GATE_RECEIPT_STUB = r"""import sys, pathlib
a = sys.argv[1:]
repo, sha = a[a.index("--repo") + 1], a[a.index("--sha") + 1]
sys.exit(0 if a[0] == "check" and "--require-full-gate" in a and (pathlib.Path(repo) / ".xyz" / "receipts" / f"{sha}.json").is_file() else 1)
"""


class _Interrupted(Exception):
    pass


class TestGh1383LocalLanding(LedgerFixture):
    """GH-1383: `--landing-plan local` folds 2+ pinned PRs as ordered --no-ff merges in one fresh clone, runs
    the (stub) full suite once on the candidate, pushes once, confirms MERGED, reconciles once and pushes once
    more. The writer is a recorder here; the real writer and hook run in the TESTS-RESULTS smoke."""

    def setUp(self):
        super().setUp()
        self.set_seed({".merge-cleanup.json": json.dumps({"preserve_commit_history": True}) + "\n",
                       ".gitignore": ".tick/\n.xyz/\n", "validate.sh": LOCAL_SUITE_STUB,
                       "githooks/install.sh": "#!/usr/bin/env bash\nexit 0\n",
                       "utils/py/gate_receipt.py": GATE_RECEIPT_STUB,
                       "utils/py/wave_reconcile.py": "raise SystemExit('replaced by the test recorder')\n",
                       "utils/pdda/pdda.sh": "#!/usr/bin/env bash\nexit 0\n"})
        self.st["infer_merged"] = True
        self.save()
        self.real_slug = getattr(merge_cleanup, "_origin_slug", None)  # before the fixture patches it
        self.suite_log = self.tmp / "suite.log"
        self.suite_log.write_text("")
        for patch in (mock.patch.dict(os.environ, {"LOCAL_SUITE_LOG": str(self.suite_log)}),
                      mock.patch.object(merge_cleanup, "_sleep", lambda s: None),
                      mock.patch.object(merge_cleanup, "_origin_slug", lambda primary: "hiqs-labs/xyz-forge"),
                      mock.patch.object(merge_cleanup, "run_local_wave_reconcile", self.writer),
                      mock.patch.object(merge_cleanup, "_net_git", self.net_git)):
            patch.start()
            self.addCleanup(patch.stop)
        self.writer_calls, self.net_calls, self.push_two_checks = [], [], []
        self.writer_writes, self.fail_push_two = True, 0

    # --- fixture helpers ----------------------------------------------------------------------------

    def set_seed(self, files):
        _git(self.seed, "pull", "-q", "origin", "development")
        for rel, body in files.items():
            f = self.seed / rel
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(body)
            if rel.endswith(".sh"):
                f.chmod(0o755)
        commit_all(self.seed, "fixture: Forge gate stubs")
        _git(self.seed, "push", "-q", "origin", "development")
        for c in (self.primary, self.probe):
            _git(c, "pull", "-q", "origin", "development")

    def writer(self, pr_num, clone, integration="development"):
        if not isinstance(pr_num, list):  # the direct path's per-PR call (A7): not the local writer under test
            return True
        st = self.load()
        self.writer_calls.append({"prs": list(pr_num), "states": [st["prs"][str(n)]["state"] for n in pr_num],
                                  "skip": os.environ.get("XYZ_SKIP_PREPUSH")})
        if self.writer_writes:
            (Path(clone) / "RECONCILED.txt").write_text(f"{list(pr_num)} {len(self.writer_calls)}\n")
        return True

    def net_git(self, cwd, args, timeout=merge_cleanup.NET_TIMEOUT_S, env=None):
        self.net_calls.append({"args": list(args), "skip": os.environ.get("XYZ_SKIP_PREPUSH")})
        if args[:1] == ["push"] and "HEAD:development" in args:
            rec = json.loads(self.receipt_path().read_text())
            head = _git(cwd, "rev-parse", "HEAD").stdout.strip()
            self.push_two_checks.append((rec.get("state"), rec.get("reconcile") == head))
            if self.fail_push_two:
                self.fail_push_two -= 1
                return subprocess.CompletedProcess(args, 1, "", "stub: push two failed")
        return self.real_net_git(cwd, args, timeout=timeout, env=env)

    real_net_git = staticmethod(merge_cleanup._net_git)

    def count(self, verb):
        return sum(1 for c in self.net_calls if c["args"][:1] == [verb])

    def receipt_path(self):
        return merge_cleanup._local_receipt_path(self.primary.resolve(), "development")

    def suite_runs(self):
        return [ln.split() for ln in self.suite_log.read_text().splitlines() if ln.strip()]

    def ledger_prs(self):
        p1 = self.branch("feat/a", 1, lambda r: park(r, 200, "pr one"))
        p2 = self.branch("feat/b", 2, lambda r: park(r, 201, "pr two"))
        return p1, p2

    def land(self, pins, extra=(), execute=True):
        prs = ",".join(f"{n}@{sha}" for n, sha in pins)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.run_main(execute=execute, extra=["--prs", prs, "--landing-plan", "local", "--landing-reason",
                                                         "ledger-only batch", *extra])
        self.out = out.getvalue()
        return rc

    def at_origin(self, *a):
        _git(self.probe, "fetch", "-q", "origin")
        return _git(self.probe, *a).stdout.strip()

    def gh_calls(self, *prefix):
        return [c for c in self.load()["calls"] if c[:len(prefix)] == list(prefix)]

    # --- A1 + guard controls -----------------------------------------------------------------------

    def test_a1_two_ledger_conflicting_prs_land_with_one_merge_push_and_one_reconcile_push(self):
        base = self.origin_dev()
        p1, p2 = self.ledger_prs()
        with mock.patch.dict(os.environ, {"XYZ_SKIP_PREPUSH": "1"}):
            rc = self.land([(1, p1), (2, p2)])
            self.assertEqual(os.environ.get("XYZ_SKIP_PREPUSH"), "1", "the bypass variable was not restored")
        self.assertEqual(rc, 4, self.err)
        st = self.load()
        m1, m2 = st["prs"]["1"]["mergeCommit"], st["prs"]["2"]["mergeCommit"]
        tip = self.at_origin("rev-parse", "origin/development")
        self.assertEqual(self.at_origin("rev-parse", f"{tip}^1"), m2, "the reconcile commit does not follow merge #2")
        self.assertEqual(self.at_origin("rev-parse", f"{m2}^1"), m1)
        self.assertEqual(self.at_origin("rev-parse", f"{m1}^1"), base)
        self.assertEqual((self.at_origin("rev-parse", f"{m1}^2"), self.at_origin("rev-parse", f"{m2}^2")), (p1, p2))
        self.assertEqual({p["state"] for p in st["prs"].values()}, {"MERGED"})
        self.assertEqual(self.gh_calls("pr", "merge"), [], "a local landing must not call gh pr merge")
        self.assertTrue({200, 201} <= set(self.dev_rows()))
        self.assertEqual(self.writer_calls, [{"prs": [1, 2], "states": ["MERGED", "MERGED"], "skip": None}])
        self.assertEqual(self.count("push"), 2, self.net_calls)
        self.assertTrue(all(c["skip"] is None for c in self.net_calls if c["args"][:1] == ["push"]))
        self.assertEqual(self.suite_runs(), [[m2, "skip=unset"]], "the suite must run once, on the candidate")
        self.assertEqual(self.push_two_checks, [("reconciling", True)], "the reconcile SHA must be saved before push two")
        self.assertEqual(len(st.get("issues") or {}), 1)
        self.assertIn("QA pending", self.out + self.err)

    def test_parser_refuses_local_with_another_mode(self):
        with self.assertRaises(SystemExit) as cm:
            self.land([(1, "a" * 40), (2, "b" * 40)], extra=["--build"])
        self.assertEqual(cm.exception.code, 2)

    # --- A2-A4: stops with nothing pushed -----------------------------------------------------------

    def assert_nothing_pushed(self, base):
        self.assertEqual(self.origin_dev(), base)
        self.assertEqual(self.count("push"), 0)
        self.assertEqual({p["state"] for p in self.load()["prs"].values()}, {"OPEN"})

    def test_a2a_code_conflict_stops_before_b1(self):
        base = self.origin_dev()
        p1 = self.branch("feat/a", 1, lambda r: (r / "README.md").write_text("one\n"))
        p2 = self.branch("feat/b", 2, lambda r: (r / "README.md").write_text("two\n"))
        with mock.patch.object(merge_cleanup, "resolve_ledger_conflict") as b1:
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("PR #2 conflicts outside the ledger on README.md", self.err)
        b1.assert_not_called()
        self.assert_nothing_pushed(base)
        self.assertEqual(self.suite_runs(), [])

    def test_a2b_changelog_only_conflict_stops_before_b1(self):
        base = self.origin_dev()
        p1 = self.branch("feat/a", 1, lambda r: (r / "CHANGELOG.md").write_text("# one\n"))
        p2 = self.branch("feat/b", 2, lambda r: (r / "CHANGELOG.md").write_text("# two\n"))
        with mock.patch.object(merge_cleanup, "resolve_ledger_conflict") as b1:
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("PR #2 conflicts outside the ledger on CHANGELOG.md", self.err)
        b1.assert_not_called()
        self.assert_nothing_pushed(base)

    def test_a3a_base_moving_during_the_suite_stops(self):
        p1, p2 = self.ledger_prs()
        real = merge_cleanup.run_local_full_gate
        def gate(clone, cand):
            why = real(clone, cand)
            w = self.clone("other-writer")
            (w / "other.txt").write_text("x\n")
            commit_all(w, "another writer")
            _git(w, "push", "-q", "origin", "development")
            return why
        with mock.patch.object(merge_cleanup, "run_local_full_gate", gate):
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("not the frozen base", self.err)
        self.assertEqual(self.count("push"), 0)
        self.assertEqual(self.at_origin("log", "-1", "--format=%s", "origin/development"), "another writer")

    def test_a3b_head_moving_during_the_suite_stops(self):
        base = self.origin_dev()
        p1, p2 = self.ledger_prs()
        real = merge_cleanup.run_local_full_gate
        def gate(clone, cand):
            why = real(clone, cand)
            w = self.clone("mover")
            _git(w, "checkout", "-q", "feat/b")
            (w / "late.txt").write_text("late\n")
            commit_all(w, "late commit")
            _git(w, "push", "-q", "origin", "feat/b")
            return why
        with mock.patch.object(merge_cleanup, "run_local_full_gate", gate):
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("live veto: #2 head moved", self.err)
        self.assert_nothing_pushed(base)

    def test_a4_failing_suite_stops(self):
        base = self.origin_dev()
        p1, p2 = self.ledger_prs()
        with mock.patch.dict(os.environ, {"LOCAL_SUITE_FAIL": "1"}):
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("the full suite failed on", self.err)
        self.assertEqual(len(self.suite_runs()), 1, "the suite must have run on the candidate")
        self.assert_nothing_pushed(base)

    def test_a4_suite_without_full_receipt_stops(self):
        base = self.origin_dev()
        p1, p2 = self.ledger_prs()
        with mock.patch.dict(os.environ, {"LOCAL_SUITE_NO_RECEIPT": "1"}):
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("left no full-gate receipt", self.err)
        self.assert_nothing_pushed(base)

    # --- A5: resume -------------------------------------------------------------------------------

    def test_a5_resume_after_withheld_confirmation_then_qa_pending_then_done(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        self.st["confirm_withheld"] = True
        self.save()
        self.assertEqual(self.land(pins), 3, self.err)
        self.assertIn("has not confirmed", self.err)
        self.assertEqual((self.count("push"), self.writer_calls), (1, []))
        merged_tip = self.origin_dev()
        self.load()
        self.st["confirm_withheld"] = False
        self.save()
        self.net_calls.clear()
        with mock.patch.dict(os.environ, {"XYZ_SKIP_PREPUSH": "1"}):
            self.assertEqual(self.land(pins), 4, self.err)
            self.assertEqual(os.environ.get("XYZ_SKIP_PREPUSH"), "1", "the bypass variable was not restored")
        self.assertIn("no merge is repeated", self.out + self.err)
        self.assertEqual(self.count("push"), 1, "the resume pushes only the reconcile commit")
        self.assertEqual([c["skip"] for c in self.net_calls if c["args"][:1] == ["push"]], [None],
                         "the resumed reconcile push ran with the bypass set")
        self.assertEqual(self.at_origin("rev-parse", "origin/development^1"), merged_tip)
        self.assertEqual(len(self.writer_calls), 1)
        self.assertEqual(len(self.suite_runs()), 1, "the resume must not rerun the suite")
        origin = merge_cleanup.origin_url(self.primary) or ""
        batches = merge_cleanup.batch_record.all_batches(self.primary.resolve(), origin, "development")
        self.assertEqual(len(batches), 1)
        self.assertEqual(len(self.load().get("issues") or {}), 1)
        batch_id = Path(batches[0]["path"]).stem
        # Run 3: QA still pending -> 4, nothing cloned or pushed.
        self.net_calls.clear()
        self.assertEqual(self.land(pins), 4, self.err)
        self.assertEqual((self.count("clone"), self.count("push")), (0, 0))
        self.assertIn(batch_id, self.out + self.err)
        # Record a covering verdict, then run 4 -> 0.
        verdict = self.tmp / "verdict.md"
        verdict.write_text("verdict: clean\nran the stub sweep\n")
        self.run_main(execute=False, extra=["--record-sweep", str(verdict), "--batch", batch_id], closes=None)
        self.net_calls.clear()
        self.assertEqual(self.land(pins), 0, self.err)
        self.assertIn("already landed and reconciled", self.out + self.err)
        self.assertEqual((self.count("clone"), self.count("push")), (0, 0))

    def test_a5_lost_reconcile_acknowledgement_does_not_replay_the_writer(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        self.assertEqual(self.land(pins), 4, self.err)
        rec = json.loads(self.receipt_path().read_text())
        rec["state"] = "reconciling"  # as if the receipt update after push two was lost
        self.receipt_path().write_text(json.dumps(rec))
        tip = self.origin_dev()
        self.net_calls.clear()
        self.assertEqual(self.land(pins), 4, self.err)
        self.assertEqual(len(self.writer_calls), 1, "the writer ran again after its commit was published")
        self.assertEqual((self.count("push"), self.origin_dev()), (0, tip))
        self.assertEqual(len(self.load().get("issues") or {}), 1)

    def test_a5_failed_reconcile_push_reconciles_once_on_resume(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        self.fail_push_two = 1
        self.assertEqual(self.land(pins), 3, self.err)
        rec = json.loads(self.receipt_path().read_text())
        self.assertEqual(rec["state"], "reconciling")
        self.assertNotEqual(rec["reconcile"], self.origin_dev())
        self.net_calls.clear()
        self.assertEqual(self.land(pins), 4, self.err)
        self.assertEqual(len(self.writer_calls), 2, "an unpublished reconcile commit must be redone from origin")
        self.assertEqual(self.count("push"), 1)
        self.assertEqual(self.at_origin("log", "-1", "--format=%s", "origin/development"), "chore: reconcile after PRs #1, #2")

    def test_a5_writer_with_no_change_makes_no_second_push(self):
        p1, p2 = self.ledger_prs()
        self.writer_writes = False
        self.assertEqual(self.land([(1, p1), (2, p2)]), 4, self.err)
        self.assertEqual(self.count("push"), 1)
        self.assertEqual(self.push_two_checks, [])

    def test_a5_interrupted_issue_creation_stops_instead_of_guessing(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        real_create = merge_cleanup.batch_record.create
        def create(rec, gh, cwd, slug, **kw):
            snapshot = dict(rec)
            real_create(rec, gh, cwd, slug, **kw)
            rec.clear()
            rec.update(snapshot)
            merge_cleanup.batch_record.attempt_record.save(Path(rec["path"]), rec)  # the issue never reached the record
            raise _Interrupted()
        with mock.patch.object(merge_cleanup.batch_record, "create", create):
            with self.assertRaises(_Interrupted):
                self.land(pins)
        creates = len(self.gh_calls("issue", "create"))
        self.assertEqual(self.land(pins), 3, self.err)
        self.assertIn("the batch issue was being opened", self.err)
        opened = self.gh_calls("issue", "create")[0]
        self.assertIn(f"titled `{opened[opened.index('--title') + 1]}`", self.err, "the stop must name the exact title")
        self.assertEqual(len(self.gh_calls("issue", "create")), creates, "the resume opened a second issue")
        self.assertEqual(self.gh_calls("issue", "edit"), [])

    # --- A7: the per-repo default ------------------------------------------------------------------

    def test_a7_policy_key_is_strict(self):
        for value, ok in (("direct", True), ("local", True), ("group", False), (1, False), (None, False)):
            d = self.tmp / f"policy-{value}"
            d.mkdir()
            (d / ".merge-cleanup.json").write_text(json.dumps({"default_landing_plan": value}))
            if ok:
                self.assertEqual(merge_cleanup.resolve_merge_policy(d)["default_landing_plan"], value)
            else:
                with self.assertRaises(ValueError):
                    merge_cleanup.resolve_merge_policy(d)
        self.assertNotIn("default_landing_plan", merge_cleanup.resolve_merge_policy(self.primary))

    def test_a7_default_local_routes_and_explicit_direct_wins(self):
        self.set_seed({".merge-cleanup.json": json.dumps({"preserve_commit_history": True,
                                                          "default_landing_plan": "local"}) + "\n"})
        p1 = self.branch("feat/a", 1, lambda r: (r / "a.txt").write_text("a\n"))
        p2 = self.branch("feat/b", 2, lambda r: (r / "b.txt").write_text("b\n"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = self.run_main(extra=["--prs", f"1@{p1},2@{p2}", "--landing-reason", "default route"])
        self.assertEqual(rc, 4, self.err)
        self.assertEqual(self.gh_calls("pr", "merge"), [])
        mc = self.load()["prs"]["1"]["mergeCommit"]
        self.assertEqual(self.at_origin("rev-parse", f"{mc}^2"), p1)
        p3 = self.branch("feat/c", 3, lambda r: (r / "c.txt").write_text("c\n"))
        p4 = self.branch("feat/d", 4, lambda r: (r / "d.txt").write_text("d\n"))
        # The direct path's merge-settings probe is not modelled by the stub; it is not under test here.
        with contextlib.redirect_stdout(io.StringIO()), mock.patch.object(merge_cleanup, "check_merge_capability"):
            self.run_main(extra=["--prs", f"3@{p3},4@{p4}", "--landing-plan", "direct", "--landing-reason", "x"])
        self.assertTrue(self.gh_calls("pr", "merge", "3"), self.err)

    # --- A8: refusals before any clone ---------------------------------------------------------------

    def refused_before_clone(self, needle, extra=(), env=None):
        p1, p2 = self.ledger_prs()
        with mock.patch.dict(os.environ, env or {}):
            rc = self.land([(1, p1), (2, p2)], extra=extra)
        self.assertEqual(rc, 2, self.err)
        self.assertIn(needle, self.err)
        self.assertEqual((self.count("clone"), self.count("push")), (0, 0))
        return [(1, p1), (2, p2)]

    def test_a8_squash_project_refused_even_with_strategy_merge(self):
        self.set_seed({".merge-cleanup.json": json.dumps({"preserve_commit_history": False}) + "\n"})
        pins = self.refused_before_clone("must be preserve_commit_history")
        self.net_calls.clear()
        rc = self.land(pins, extra=["--strategy", "merge"])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("must be preserve_commit_history", self.err)
        self.assertEqual(self.count("clone"), 0)

    def test_a8_main_branch_refused(self):
        self.refused_before_clone("the integration branch is 'main'", extra=["--integration-branch", "main"])

    def test_a8_hosted_reconcile_refused(self):
        self.refused_before_clone("MERGE_CLEANUP_USE_HOSTED=1", env={"MERGE_CLEANUP_USE_HOSTED": "1"})

    def test_a8_primary_without_a_gate_file_refused(self):
        (self.primary / "githooks" / "install.sh").unlink()
        self.refused_before_clone("the primary has no githooks/install.sh")

    def test_a8_fork_refused(self):
        with mock.patch.object(merge_cleanup, "_origin_slug", lambda primary: "someone/xyz-forge"):
            self.refused_before_clone("the primary's origin is someone/xyz-forge")

    def test_a8_origin_slug_accepts_ssh_and_https(self):
        for url in ("git@github.com:HiQS-Labs/XYZ-forge.git", "https://github.com/HiQS-Labs/XYZ-forge"):
            r = self.clone(f"slug-{len(os.listdir(self.tmp))}")
            _git(r, "remote", "set-url", "origin", url)
            self.assertEqual(self.real_slug(r), "hiqs-labs/xyz-forge", url)

    # --- A9: the folded Jog check --------------------------------------------------------------------

    def test_a9_member_adding_its_own_jog_row_stops_before_the_suite(self):
        base = self.origin_dev()
        p1 = self.branch("feat/gh300-a", 1, lambda r: (park(r, 200, "pr one"), (r / "jog-300").write_text("row\n")))
        p2 = self.branch("feat/b", 2, lambda r: park(r, 201, "pr two"))
        reader = lambda clone: {300} if (Path(clone) / "jog-300").exists() else set()
        with mock.patch.object(merge_cleanup, "jog_open_issues", reader):
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("#1 (GH-300) map to open Jog rows", self.err)
        self.assertEqual(self.suite_runs(), [])
        self.assert_nothing_pushed(base)

    def test_a9_unreadable_jog_rows_stop(self):
        base = self.origin_dev()
        p1, p2 = self.ledger_prs()
        with mock.patch.object(merge_cleanup, "jog_open_issues", mock.Mock(side_effect=ValueError("bad dump"))):
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("cannot read the Jog rows (bad dump)", self.err)
        self.assert_nothing_pushed(base)


    # --- final QA r1: vetoes after the suite, the batch binding, the handoff order -----------------

    def veto_during_suite(self, inject, needle):
        base = self.origin_dev()
        p1, p2 = self.ledger_prs()
        real = merge_cleanup.run_local_full_gate
        def gate(clone, cand):
            why = real(clone, cand)
            inject()
            return why
        with mock.patch.object(merge_cleanup, "run_local_full_gate", gate):
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn(needle, self.err)
        self.assertEqual(len(self.suite_runs()), 1)
        self.assert_nothing_pushed(base)

    def test_r1_changes_requested_during_the_suite_vetoes_the_push(self):
        flag = {"on": False}
        real = merge_cleanup.changes_requested
        def changes(info):
            return (flag["on"] and info.get("number") == 2) or real(info)
        with mock.patch.object(merge_cleanup, "changes_requested", changes):
            self.veto_during_suite(lambda: flag.update(on=True), "#2 has a standing CHANGES_REQUESTED review")

    def require_review(self, n):
        self.load()
        self.st["prs"][str(n)]["reviewDecision"] = "REVIEW_REQUIRED"
        self.save()

    def test_review_required_during_the_suite_vetoes_the_push(self):
        self.veto_during_suite(lambda: self.require_review(2), "#2 still requires review")

    def test_review_required_at_selection_stops_before_the_suite(self):
        base = self.origin_dev()
        p1, p2 = self.ledger_prs()
        self.require_review(2)
        self.assertEqual(self.land([(1, p1), (2, p2)]), 2, self.err)
        self.assertIn("#2 still requires review", self.err)
        self.assertEqual(self.suite_runs(), [])
        self.assert_nothing_pushed(base)

    def test_a_competing_local_landing_is_refused_and_the_receipt_survives(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        real = merge_cleanup.run_local_full_gate
        competing = []
        def gate(clone, cand):
            why = real(clone, cand)
            if not competing:
                competing.append(None)
                clones = self.count("clone")
                competing[0] = (self.land(pins), self.count("clone") - clones, self.err)
            return why
        self.st["confirm_withheld"] = True
        self.save()
        with mock.patch.object(merge_cleanup, "run_local_full_gate", gate):
            rc = self.land(pins)
        inner_rc, inner_clones, inner_err = competing[0]
        self.assertEqual((inner_rc, inner_clones), (2, 0), inner_err)
        self.assertIn("another local landing", inner_err)
        self.assertEqual(rc, 3, self.err)
        self.assertEqual(json.loads(self.receipt_path().read_text())["state"], "pushed")

    def test_r1_failing_check_during_the_suite_vetoes_the_push(self):
        def inject():
            self.load()
            self.st["checks"] = {"2": [{"name": "ci", "bucket": "fail"}]}
            self.save()
        self.veto_during_suite(inject, "#2 checks")

    def test_r1_new_closing_keyword_during_the_suite_vetoes_the_push(self):
        def inject():
            self.load()
            self.st["prs"]["2"]["body"] = "Closes #77"
            self.save()
        self.veto_during_suite(inject, "#2: ")

    def batch_path(self):
        return Path(json.loads(self.receipt_path().read_text())["batch"])

    def test_r1_finished_receipt_is_bound_to_its_batch(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        self.assertEqual(self.land(pins), 4, self.err)
        path = self.batch_path()
        intact = path.read_text()
        partial = json.loads(intact)
        del partial["outcomes"]["2"]
        partial["landed_order"] = [1]
        for body in ("{}", json.dumps(partial)):
            path.write_text(body)
            self.net_calls.clear()
            self.assertEqual(self.land(pins), 3, self.err)
            self.assertIn("does not match the landing receipt", self.err)
            self.assertEqual((self.count("clone"), self.count("push")), (0, 0))
        path.write_text(intact)
        self.assertEqual(self.land(pins), 4, self.err)

    def test_r1_failed_issue_creation_stops_before_the_writer(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        def create(rec, gh, cwd, slug, **kw):
            rec["issue_error"] = "issue create failed: stub"
            merge_cleanup.batch_record.save(rec)
        with mock.patch.object(merge_cleanup.batch_record, "create", create):
            self.assertEqual(self.land(pins), 3, self.err)
        self.assertIn("the batch issue was not opened (issue create failed: stub)", self.err)
        self.assertEqual((self.count("push"), self.writer_calls), (1, []))
        self.assertNotEqual(json.loads(self.receipt_path().read_text())["state"], "reconciled")
        self.assertEqual(self.land(pins), 3, self.err)  # intent recorded: the operator decides, never a guess
        self.assertIn("the batch issue was being opened", self.err)
        self.assertEqual(self.gh_calls("issue", "create"), [])

    def test_r1_failed_issue_update_is_resumed_without_replaying_the_writer(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        def update(rec, gh, cwd):
            rec["issue_error"] = "issue #900 edit failed: stub"
            merge_cleanup.batch_record.save(rec)
        with mock.patch.object(merge_cleanup.batch_record, "update", update):
            self.assertEqual(self.land(pins), 3, self.err)
        self.assertIn("the batch issue was not updated", self.err)
        self.assertEqual(json.loads(self.receipt_path().read_text())["state"], "reconciling")
        tip = self.origin_dev()
        self.net_calls.clear()
        self.assertEqual(self.land(pins), 4, self.err)
        self.assertEqual((len(self.writer_calls), self.count("push"), self.origin_dev()), (1, 0, tip))
        self.assertEqual(json.loads(self.receipt_path().read_text())["state"], "reconciled")
        self.assertTrue(self.gh_calls("issue", "edit"))
        self.assertEqual(len(self.load().get("issues") or {}), 1)

    def test_r1_default_branch_other_than_development_is_not_read(self):
        w = self.clone("main-branch")
        _git(w, "checkout", "-q", "-b", "main")
        _git(w, "rm", "-q", "validate.sh")
        commit_all(w, "main lacks the suite")
        _git(w, "push", "-q", "origin", "main")
        subprocess.run(["git", "--git-dir", str(self.origin), "symbolic-ref", "HEAD", "refs/heads/main"], check=True)
        p1, p2 = self.ledger_prs()
        self.assertEqual(self.land([(1, p1), (2, p2)]), 4, self.err)

    def test_r1_implicit_local_takes_the_same_exclusions(self):
        self.set_seed({".merge-cleanup.json": json.dumps({"preserve_commit_history": True,
                                                          "default_landing_plan": "local"}) + "\n"})
        p1, p2 = self.ledger_prs()
        for flag in ("--standalone", "--allow-unready-primary"):
            with contextlib.redirect_stdout(io.StringIO()):
                rc = self.run_main(extra=["--prs", f"1@{p1},2@{p2}", "--landing-reason", "x", flag])
            self.assertEqual(rc, 2, self.err)
            self.assertIn(f"default_landing_plan is local, which cannot be combined with {flag}", self.err)
            self.assertEqual((self.count("clone"), self.count("push")), (0, 0))

    def test_r1_failed_status_after_the_suite_stops(self):
        base = self.origin_dev()
        p1, p2 = self.ledger_prs()
        real = merge_cleanup.run_git
        def run_git(repo, args, *a, **k):
            if list(args) == ["status", "--porcelain"]:
                return subprocess.CompletedProcess(args, 127, "", "")
            return real(repo, args, *a, **k)
        with mock.patch.object(merge_cleanup, "run_git", run_git):
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 2, self.err)
        self.assertIn("git status failed after the suite (exit 127)", self.err)
        self.assert_nothing_pushed(base)

    def clone_lacks(self, rel):
        _git(self.seed, "pull", "-q", "origin", "development")
        keep = (self.seed / rel).read_text()
        _git(self.seed, "rm", "-q", rel)
        commit_all(self.seed, f"fixture: no {rel}")
        _git(self.seed, "push", "-q", "origin", "development")
        _git(self.primary, "pull", "-q", "origin", "development")
        (self.primary / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.primary / rel).write_text(keep)  # a primary copy the tool fallback could otherwise reach
        p1, p2 = self.ledger_prs()
        self.assertEqual(self.land([(1, p1), (2, p2)]), 3, self.err)
        self.assertIn(f"the landing clone has no {rel}", self.err)
        self.assertEqual((self.count("push"), self.writer_calls), (1, []))

    def test_r1_clone_without_its_writer_stops_before_push_two(self):
        self.clone_lacks("utils/py/wave_reconcile.py")

    def test_r1_clone_without_its_sync_stops_before_push_two(self):
        self.clone_lacks("utils/pdda/pdda.sh")

    # --- final QA r2 -------------------------------------------------------------------------------

    def test_r2_malformed_verdict_is_not_success(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        self.assertEqual(self.land(pins), 4, self.err)
        path = self.batch_path()
        rec = json.loads(path.read_text())
        rec["verdict"] = {"covers": [1, 2]}
        path.write_text(json.dumps(rec))
        self.assertEqual(self.land(pins), 3, self.err)
        self.assertIn("its verdict is not a recorded", self.err)

    def test_r2_batch_with_another_merge_commit_is_not_this_landing(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        self.assertEqual(self.land(pins), 4, self.err)
        path = self.batch_path()
        rec = json.loads(path.read_text())
        rec["outcomes"]["2"]["merge_oid"] = "0" * 40
        path.write_text(json.dumps(rec))
        self.assertEqual(self.land(pins), 3, self.err)
        self.assertIn("#2 lack the recorded merge commit", self.err)

    def test_r2_issue_already_updated_after_a_lost_edit_acknowledgement(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        real = merge_cleanup.batch_record.update
        def update(rec, gh, cwd):
            real(rec, gh, cwd)
            rec["issue_error"] = "issue #900 edit failed: lost acknowledgement"
            merge_cleanup.batch_record.save(rec)
        with mock.patch.object(merge_cleanup.batch_record, "update", update):
            self.assertEqual(self.land(pins), 3, self.err)
        edits = len(self.gh_calls("issue", "edit"))
        self.net_calls.clear()
        self.assertEqual(self.land(pins), 4, self.err)
        self.assertEqual(len(self.gh_calls("issue", "edit")), edits, "the issue already showed this block")
        self.assertEqual((len(self.writer_calls), self.count("push")), (1, 0))

    def test_r2_failed_terminal_save_is_resumed_without_replaying_the_writer(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        real = merge_cleanup._write_local_receipt
        def write(path, receipt):
            return "disk full" if receipt.get("state") == "reconciled" else real(path, receipt)
        with mock.patch.object(merge_cleanup, "_write_local_receipt", write):
            self.assertEqual(self.land(pins), 3, self.err)
        self.assertIn("could not record the finished landing", self.err)
        self.assertEqual(json.loads(self.receipt_path().read_text())["state"], "reconciling")
        self.net_calls.clear()
        self.assertEqual(self.land(pins), 4, self.err)
        self.assertEqual((len(self.writer_calls), self.count("push")), (1, 0))
        self.assertEqual(json.loads(self.receipt_path().read_text())["state"], "reconciled")

    def reconcile_read_fails(self, argv, nth, result, needle):
        """After the writer ran, the `nth` call of `git <argv>` returns `result`; nothing more is pushed."""
        real, seen = subprocess.run, {"n": 0}
        def run(cmd, *a, **k):
            if self.writer_calls and list(cmd) == ["git", *argv]:
                seen["n"] += 1
                if seen["n"] == nth:
                    return subprocess.CompletedProcess(cmd, *result)
            return real(cmd, *a, **k)
        p1, p2 = self.ledger_prs()
        with mock.patch.object(merge_cleanup.subprocess, "run", run):
            rc = self.land([(1, p1), (2, p2)])
        self.assertEqual(rc, 3, self.err)
        self.assertIn(needle, self.err)
        self.assertEqual((len(self.writer_calls), self.count("push")), (1, 1))
        rec = json.loads(self.receipt_path().read_text())
        self.assertEqual((rec["state"], rec["reconcile"]), ("pushed", None), "no reconcile SHA may be saved")

    def test_r2_failed_status_after_the_writer_stops_before_push_two(self):
        self.reconcile_read_fails(["status", "--porcelain", "--untracked-files=all"], 1, (128, "", "fatal"),
                                  "git status failed after the writer")

    def test_r2_dirty_tree_after_the_reconcile_commit_stops_before_push_two(self):
        self.reconcile_read_fails(["status", "--porcelain", "--untracked-files=all"], 2, (0, " M stray.txt\n", ""),
                                  "did not leave a clean tree at a readable HEAD")

    def test_r2_unreadable_head_after_the_reconcile_commit_stops_before_push_two(self):
        self.reconcile_read_fails(["rev-parse", "HEAD"], 1, (128, "", "fatal"),
                                  "did not leave a clean tree at a readable HEAD")

    # --- final QA r3: each batch-binding check on its own ------------------------------------------

    def test_r3_each_malformed_batch_field_stops_on_its_own(self):
        p1, p2 = self.ledger_prs()
        pins = [(1, p1), (2, p2)]
        self.assertEqual(self.land(pins), 4, self.err)
        path = self.batch_path()
        intact = json.loads(path.read_text())
        good = {"value": "clean", "body": "ran the sweep", "at": "2026-12-21T00:00:00Z", "covers": [1, 2]}
        def with_verdict(**kw):
            rec = json.loads(json.dumps(intact))
            rec["verdict"] = dict(good, **kw)
            return rec
        no_reconcile = json.loads(json.dumps(intact))
        no_reconcile["outcomes"]["2"].pop("reconcile")
        cases = [
            ("clean without evidence", with_verdict(body=""), "its verdict is not a recorded"),
            ("findings without a checklist", with_verdict(value="findings", body="something broke"), "its verdict is not a recorded"),
            ("no timestamp", with_verdict(at=""), "its verdict is not a recorded"),
            ("scalar covers", with_verdict(covers=2), "its verdict is not a recorded"),
            ("boolean covers", with_verdict(covers=[True, 2]), "its verdict is not a recorded"),
            ("nested covers", with_verdict(covers=[1, []]), "its verdict is not a recorded"),
            ("member without its reconcile outcome", no_reconcile, "#2 lack the recorded merge commit or reconcile outcome"),
        ]
        for name, rec, needle in cases:
            path.write_text(json.dumps(rec))
            self.assertEqual(self.land(pins), 3, f"{name}: {self.err}")
            self.assertIn(needle, self.err, name)
        path.write_text(json.dumps(with_verdict(covers=[1])))
        self.assertEqual(self.land(pins), 4, "a valid verdict covering #1 only leaves QA pending: " + self.err)
        path.write_text(json.dumps(with_verdict()))
        self.assertEqual(self.land(pins), 0, "a valid covering verdict completes: " + self.err)

if __name__ == "__main__":
    unittest.main()
