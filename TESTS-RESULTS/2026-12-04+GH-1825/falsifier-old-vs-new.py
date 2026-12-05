"""GH-1825 manual falsifier: throwaway fixtures, OLD squash rule vs NEW rule.

Not a suite. Builds disposable repos under a scratch temp dir, applies the rule text of
skills/2-daily/review-merged-xyz/SKILL.md mechanically, prints one line per fixture.
OLD: single-parent tip whose changed files equal the PR's files => squash (range tip^1..tip).
NEW: merge commit; else one-commit PR; else ordered patch-id check of the last N commits against the PR
     commits (rebase); else squash only if the whole git diff -U0 text (minus @@ and index lines) tip^1 tip equal those of
     git diff -U0 merge-base(tip^1,head) head; else UNKNOWN (never an unqualified GO).
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

env = dict(os.environ, GIT_AUTHOR_NAME="F", GIT_AUTHOR_EMAIL="f@example.invalid",
           GIT_COMMITTER_NAME="F", GIT_COMMITTER_EMAIL="f@example.invalid")
fails = []


def mk(root):
    def git(*a, inp=None):
        return subprocess.run(["git", *a], cwd=root, env=env, text=True, input=inp,
                              capture_output=True, check=True).stdout.strip()
    return git


def commit(git, root, msg, file, content):
    (root / file).write_text(content)
    git("add", "--", file)
    git("commit", "-qm", msg)
    return git("rev-parse", "HEAD")


def pid(git, diff_text):
    out = git("patch-id", "--stable", inp=diff_text + "\n")
    return out.split()[0] if out else ""


def commit_ids(git, shas):
    return [pid(git, git("show", "--format=", s)) for s in shas]


def old_rule(git, tip, pr_files):
    if len(git("rev-list", "--parents", "-n1", tip).split()) == 3:
        return "merge-commit range tip^1..tip"
    tip_files = sorted(git("diff", "--name-only", f"{tip}^1", tip).splitlines())
    return "SQUASH range tip^1..tip" if tip_files == sorted(pr_files) else "rebase-check"


def changed(diff_text):
    return [l for l in diff_text.splitlines() if not l.startswith(("@@", "index "))]


def new_rule(git, tip, pr_commits, pr_base, pr_head):
    """Order: merge commit; one-commit PR; ordered rebase patch-id; literal squash; else UNKNOWN."""
    if len(git("rev-list", "--parents", "-n1", tip).split()) == 3:
        return "merge-commit range tip^1..tip"
    n = len(pr_commits)
    if n == 1:
        return "SQUASH range tip^1..tip"
    try:
        landed = git("rev-list", "--reverse", f"{tip}~{n}..{tip}").splitlines()
    except subprocess.CalledProcessError:
        landed = []
    if len(landed) == n and commit_ids(git, landed) == commit_ids(git, pr_commits):
        return f"REBASE range tip~{n}..tip (both patches)"
    if changed(git("diff", "-U0", f"{tip}^1", tip)) == changed(
            git("diff", "-U0", git("merge-base", f"{tip}^1", pr_head), pr_head)):
        return "SQUASH range tip^1..tip"
    return "UNKNOWN (no qualified GO)"


def check(name, got_old, got_new, want_old, want_new):
    ok = got_old.startswith(want_old) and got_new.startswith(want_new)
    print(f"{'PASS' if ok else 'FAIL'}  {name}\n      old: {got_old}\n      new: {got_new}")
    if not ok:
        fails.append(name)


def fixture_rebase(tmp, name, files_same):
    root = Path(tmp) / name
    root.mkdir()
    git = mk(root)
    git("init", "-qb", "development")
    base = commit(git, root, "base", "same.txt", "mode=safe\nvalidation=off\n")
    git("switch", "-qc", "proposed")
    a = commit(git, root, "A", "same.txt", "mode=regression\nvalidation=off\n")
    b = commit(git, root, "B", "same.txt" if files_same else "other.txt",
               "mode=regression\nvalidation=on\n" if files_same else "validation=on\n")
    pr_files = git("diff", "--name-only", base, b).splitlines()
    git("switch", "-q", "development")
    commit(git, root, "advance", "adv.txt", "x\n")
    git("cherry-pick", a, b)
    tip = git("rev-parse", "HEAD")
    return git, tip, [a, b], base, b, pr_files


def main():
    with tempfile.TemporaryDirectory(prefix="gh1825-fixture-") as tmp:
        # 1. THE FALSIFIER: two-commit rebase, both patches touch same.txt
        git, tip, prc, pb, ph, files = fixture_rebase(tmp, "rebase-same-file", True)
        check("two-commit rebase, same file (the #1825 falsifier)",
              old_rule(git, tip, files), new_rule(git, tip, prc, pb, ph),
              "SQUASH", "REBASE")
        one = git("diff", f"{tip}^1", tip)
        both = git("diff", f"{tip}~2", tip)
        assert "+mode=regression" not in one and "+mode=regression" in both
        print("      note: tip^1..tip omits +mode=regression; tip~2..tip carries it")

        # 1b. same shape but the middle patch was dropped/changed: ordered patch-ids differ
        root = Path(tmp) / "rebase-unverifiable"
        root.mkdir()
        g = mk(root)
        g("init", "-qb", "development")
        base = commit(g, root, "base", "same.txt", "mode=safe\nvalidation=off\n")
        g("switch", "-qc", "proposed")
        a = commit(g, root, "A", "same.txt", "mode=regression\nvalidation=off\n")
        b = commit(g, root, "B", "same.txt", "mode=regression\nvalidation=on\n")
        g("switch", "-q", "development")
        commit(g, root, "advance", "adv.txt", "x\n")
        commit(g, root, "A2 (different patch)", "same.txt", "mode=other\nvalidation=off\n")
        tip2 = commit(g, root, "B2", "same.txt", "mode=other\nvalidation=on\n")
        check("two-commit landing whose patch-ids do not match the PR",
              old_rule(g, tip2, ["same.txt"]), new_rule(g, tip2, [a, b], base, b),
              "SQUASH", "UNKNOWN")

        # 2. genuine single-commit squash
        root = Path(tmp) / "squash-one"
        root.mkdir()
        g = mk(root)
        g("init", "-qb", "development")
        base = commit(g, root, "base", "same.txt", "mode=safe\n")
        g("switch", "-qc", "proposed")
        a = commit(g, root, "A", "same.txt", "mode=regression\n")
        g("switch", "-q", "development")
        commit(g, root, "advance", "adv.txt", "x\n")
        g("merge", "--squash", "proposed")
        g("commit", "-qm", "squash")
        tip = g("rev-parse", "HEAD")
        check("genuine single-commit squash (1-commit PR)",
              old_rule(g, tip, ["same.txt"]), new_rule(g, tip, [a], base, a),
              "SQUASH", "SQUASH")

        # 3. genuine multi-commit squash, base moved (offsets differ, patch-id equal)
        root = Path(tmp) / "squash-many"
        root.mkdir()
        g = mk(root)
        g("init", "-qb", "development")
        base = commit(g, root, "base", "same.txt", "l1\nl2\nl3\nl4\nl5\n")
        g("switch", "-qc", "proposed")
        a = commit(g, root, "A", "same.txt", "l1\nL2\nl3\nl4\nl5\n")
        b = commit(g, root, "B", "same.txt", "l1\nL2\nl3\nl4\nL5\n")
        g("switch", "-q", "development")
        commit(g, root, "advance", "same.txt", "top\nl1\nl2\nl3\nl4\nl5\n")
        g("merge", "--squash", "proposed")
        g("commit", "-qm", "squash")
        tip = g("rev-parse", "HEAD")
        check("genuine multi-commit squash, base moved (literal changed lines equal)",
              old_rule(g, tip, ["same.txt"]), new_rule(g, tip, [a, b], base, b),
              "SQUASH", "SQUASH")

        # 4. genuine merge commit
        root = Path(tmp) / "merge-commit"
        root.mkdir()
        g = mk(root)
        g("init", "-qb", "development")
        base = commit(g, root, "base", "same.txt", "mode=safe\n")
        g("switch", "-qc", "proposed")
        a = commit(g, root, "A", "same.txt", "mode=regression\n")
        b = commit(g, root, "B", "same.txt", "mode=regression\nv=on\n")
        g("switch", "-q", "development")
        commit(g, root, "advance", "adv.txt", "x\n")
        g("merge", "--no-ff", "-qm", "merge", "proposed")
        tip = g("rev-parse", "HEAD")
        check("genuine merge commit (two parents)",
              old_rule(g, tip, ["same.txt"]), new_rule(g, tip, [a, b], base, b),
              "merge-commit", "merge-commit")

        # 5. rebase, different files: old text already routes to rebase; new keeps it so
        git, tip, prc, pb, ph, files = fixture_rebase(tmp, "rebase-diff-files", False)
        check("two-commit rebase touching different files (no regression)",
              old_rule(git, tip, files), new_rule(git, tip, prc, pb, ph),
              "rebase-check", "REBASE")

        # 5b. Codex round-1 Should: whitespace-only patch A then B; the last-patch and cumulative
        # -U0 diffs are equal under patch-id (whitespace-blind) but not literally
        root = Path(tmp) / "rebase-whitespace"
        root.mkdir()
        g = mk(root)
        g("init", "-qb", "development")
        base = commit(g, root, "base", "same.py", 'label = "a b"\n')
        g("switch", "-qc", "proposed")
        a = commit(g, root, "A", "same.py", 'label = "ab"\n')
        b = commit(g, root, "B", "same.py", 'label = "cd"\n')
        g("switch", "-q", "development")
        commit(g, root, "advance", "adv.txt", "x\n")
        g("cherry-pick", a, b)
        tip = g("rev-parse", "HEAD")
        check("two-commit rebase whose patch-ids are whitespace-blind equal (Codex Should)",
              old_rule(g, tip, ["same.py"]), new_rule(g, tip, [a, b], base, b),
              "SQUASH", "REBASE")

        # 5c. Codex round-2 Blocker: A is a mode-only change, B a text change; integration changed the
        # context line first so the ordered patch-id of B misses; a +/- only squash check drops the mode
        root = Path(tmp) / "rebase-mode"
        root.mkdir()
        g = mk(root)
        g("init", "-qb", "development")
        base = commit(g, root, "base", "runner.sh", "# deployment=blue\nx=1\ny=2\nvalidation=off\n")
        g("switch", "-qc", "proposed")
        g("update-index", "--chmod=+x", "runner.sh")
        g("commit", "-qm", "A mode")
        a = g("rev-parse", "HEAD")
        b = commit(g, root, "B", "runner.sh", "# deployment=blue\nx=1\ny=2\nvalidation=on\n")
        g("switch", "-q", "development")
        commit(g, root, "advance", "runner.sh", "# deployment=green\nx=1\ny=2\nvalidation=off\n")
        g("cherry-pick", a, b)
        tip = g("rev-parse", "HEAD")
        check("two-commit rebase, mode-only first patch, ordered match misses (Codex Blocker r2)",
              old_rule(g, tip, ["runner.sh"]), new_rule(g, tip, [a, b], base, b),
              "SQUASH", "UNKNOWN")

        # 6. first PR of a batch: recorded start is tip^1 (batch_record.py:530-533)
        git, tip, prc, pb, ph, files = fixture_rebase(tmp, "batch-first", True)
        rec = git("diff", f"{tip}^1", tip)
        print("INFO  batch-first: recorded range starts at tip^1; diff omits "
              f"+mode=regression: {'+mode=regression' not in rec}; new text sends this landing "
              "through the single-PR rule (verified above)")
    print("RESULT:", "FAIL " + ", ".join(fails) if fails else "all fixtures PASS")
    return 1 if fails else 0


sys.exit(main())
