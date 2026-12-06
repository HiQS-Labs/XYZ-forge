"""GH-1825 manual falsifier (round 4): throwaway fixtures, OLD squash rule vs NEW rule.

Not a suite. Builds disposable repos under a scratch temp dir, applies the rule text of
skills/2-daily/review-merged-xyz/SKILL.md mechanically, prints one line per fixture.
OLD: single-parent tip whose changed files equal the PR's files => squash (range tip^1..tip).
NEW: (1) merge commit or one-commit PR => tip^1; (2) multi-commit PR => REBASE tip~N only when the ordered
     `git patch-id --stable` of the last N commits equals the PR commits' AND any pinned pre-landing OID
     equals tip~N (disagrees or unconfirmed => UNKNOWN); (3) anything else, a multi-commit squash included
     => UNKNOWN (qualified GO). There is no diff-text comparison.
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
    return [pid(git, git("show", "--format=", "--binary", s)) for s in shas]


def old_rule(git, tip, pr_files):
    if len(git("rev-list", "--parents", "-n1", tip).split()) == 3:
        return "merge-commit range tip^1..tip"
    tip_files = sorted(git("diff", "--name-only", f"{tip}^1", tip).splitlines())
    return "SQUASH range tip^1..tip" if tip_files == sorted(pr_files) else "rebase-check"


def new_rule(git, tip, pr_commits, pin=None, pin_confirmed=True):
    """merge commit / one-commit PR => ^1; ordered patch-id match (+ pin must equal tip~N) => REBASE; else UNKNOWN."""
    if len(git("rev-list", "--parents", "-n1", tip).split()) == 3:
        return "merge-commit range tip^1..tip"
    n = len(pr_commits)
    if n == 1:
        return "ONE-COMMIT range tip^1..tip"
    try:
        landed = git("rev-list", "--reverse", f"{tip}~{n}..{tip}").splitlines()
        start = git("rev-parse", f"{tip}~{n}")
    except subprocess.CalledProcessError:
        return "UNKNOWN (no qualified GO)"
    if len(landed) != n or commit_ids(git, landed) != commit_ids(git, pr_commits):
        return "UNKNOWN (no qualified GO)"
    if pin is not None and (not pin_confirmed or pin != start):
        return "UNKNOWN (pinned pre-landing disagrees or unconfirmed; no qualified GO)"
    return f"REBASE range tip~{n}..tip (both patches)"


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
              old_rule(git, tip, files), new_rule(git, tip, prc),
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
              old_rule(g, tip2, ["same.txt"]), new_rule(g, tip2, [a, b]),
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
        check("genuine one-commit squash (resolves to tip^1, no UNKNOWN)",
              old_rule(g, tip, ["same.txt"]), new_rule(g, tip, [a]),
              "SQUASH", "ONE-COMMIT")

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
        check("multi-commit squash, base moved (conservatively UNKNOWN: qualified GO)",
              old_rule(g, tip, ["same.txt"]), new_rule(g, tip, [a, b]),
              "SQUASH", "UNKNOWN")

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
              old_rule(g, tip, ["same.txt"]), new_rule(g, tip, [a, b]),
              "merge-commit", "merge-commit")

        # 5. rebase, different files: old text already routes to rebase; new keeps it so
        git, tip, prc, pb, ph, files = fixture_rebase(tmp, "rebase-diff-files", False)
        check("two-commit rebase touching different files (no regression)",
              old_rule(git, tip, files), new_rule(git, tip, prc),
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
        check("two-commit rebase whose patch-ids are whitespace-blind equal (Codex r1 Should)",
              old_rule(g, tip, ["same.py"]), new_rule(g, tip, [a, b]),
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
              old_rule(g, tip, ["runner.sh"]), new_rule(g, tip, [a, b]),
              "SQUASH", "UNKNOWN")

        # 5d. Round-3 Blocker: binary payload; A flips payload byte 1, B payload byte 2 plus a text change; the
        # integration moved the context line before replaying A and B. Ordered ids differ => UNKNOWN, never tip^1
        root = Path(tmp) / "rebase-binary"
        root.mkdir()
        g = mk(root)
        g("init", "-qb", "development")
        (root / "payload.bin").write_bytes(bytes([0x00, 0x61, 0x61]))
        (root / "runner.sh").write_text("# deployment=blue\nx=1\ny=2\nvalidation=off\n")
        g("add", "--", "payload.bin", "runner.sh")
        g("commit", "-qm", "base")
        g("switch", "-qc", "proposed")
        (root / "payload.bin").write_bytes(bytes([0x00, 0x62, 0x61]))
        g("add", "--", "payload.bin")
        g("commit", "-qm", "A binary")
        a = g("rev-parse", "HEAD")
        (root / "payload.bin").write_bytes(bytes([0x00, 0x62, 0x62]))
        (root / "runner.sh").write_text("# deployment=blue\nx=1\ny=2\nvalidation=on\n")
        g("add", "--", "payload.bin", "runner.sh")
        g("commit", "-qm", "B binary and text")
        b = g("rev-parse", "HEAD")
        g("switch", "-q", "development")
        commit(g, root, "advance", "runner.sh", "# deployment=green\nx=1\ny=2\nvalidation=off\n")
        g("cherry-pick", a, b)
        tip = g("rev-parse", "HEAD")
        check("round-3 binary payload variant (UNKNOWN, never tip^1)",
              old_rule(g, tip, ["payload.bin", "runner.sh"]), new_rule(g, tip, [a, b]),
              "SQUASH", "UNKNOWN")

        # 5e. Round-3 Should: integration already applied A as A'; the PR squash S then carries only B. The last
        # two patch ids match [A, B], which spans prior integration history. A pin (A') disagrees => UNKNOWN,
        # attribution never reaches A' (only the real PR commits count); a pin equal to tip~2 confirms a rebase.
        root = Path(tmp) / "rebase-prior-history"
        root.mkdir()
        g = mk(root)
        g("init", "-qb", "development")
        (root / "a.txt").write_text("old\n")
        (root / "b.txt").write_text("old\n")
        g("add", "--", "a.txt", "b.txt")
        g("commit", "-qm", "base")
        g("switch", "-qc", "proposed")
        a = commit(g, root, "A", "a.txt", "new\n")
        b = commit(g, root, "B", "b.txt", "new\n")
        g("switch", "-q", "development")
        a_prime = commit(g, root, "A' (integration applied A itself)", "a.txt", "new\n")
        g("merge", "--squash", "proposed")
        g("commit", "-qm", "S (squash; only B remains)")
        tip = g("rev-parse", "HEAD")
        r = new_rule(g, tip, [a, b], pin=a_prime)
        check("round-3 ordered match spans prior history, pinned pre-landing A' disagrees (UNKNOWN)",
              old_rule(g, tip, ["b.txt"]), r, "SQUASH", "UNKNOWN")
        assert "tip~2" not in r
        assert new_rule(g, tip, [a, b]).startswith("REBASE"), "fixture must match ordered ids without the pin"
        print(f"      note: no range from before A' ({a_prime[:9]}) is attributed; only the real PR commits count")
        r2 = new_rule(g, tip, [a, b], pin=a_prime, pin_confirmed=False)
        check("same, pin itself unconfirmed (UNKNOWN)", "-", r2, "-", "UNKNOWN")

        # 5f. Pin control: a confirmed two-commit rebase whose pinned pre-landing equals tip~2 stays a rebase
        git, tip, prc, pb, ph, files = fixture_rebase(tmp, "rebase-pinned", True)
        check("confirmed two-commit rebase, pin equals tip~2 (REBASE)",
              old_rule(git, tip, files), new_rule(git, tip, prc, pin=git("rev-parse", f"{tip}~2")),
              "SQUASH", "REBASE")

        # 5g. Round-3 Should: rename-similarity squash. A renames old.txt, B edits line 1; integration appended
        # 20 lines before a clean squash; no ordered match. Acceptable and expected: UNKNOWN, qualified GO
        root = Path(tmp) / "squash-rename"
        root.mkdir()
        g = mk(root)
        g("init", "-qb", "development")
        base = commit(g, root, "base", "old.txt", "".join(f"line{i}\n" for i in range(30)))
        g("switch", "-qc", "proposed")
        g("mv", "old.txt", "new.txt")
        g("commit", "-qm", "A rename")
        a = g("rev-parse", "HEAD")
        b = commit(g, root, "B", "new.txt", "LINE0\n" + "".join(f"line{i}\n" for i in range(1, 30)))
        g("switch", "-q", "development")
        commit(g, root, "advance", "old.txt", "".join(f"line{i}\n" for i in range(30)) +
               "".join(f"extra{i}\n" for i in range(20)))
        g("merge", "--squash", "proposed")
        g("commit", "-qm", "squash")
        tip = g("rev-parse", "HEAD")
        check("round-3 rename-similarity squash (UNKNOWN, qualified GO, acceptable)",
              old_rule(g, tip, ["old.txt", "new.txt"]), new_rule(g, tip, [a, b]),
              "", "UNKNOWN")

        # 6. first PR of a batch: recorded start is tip^1 (batch_record.py:530-533); the new text sends it
        # through the single-PR rule, which classifies REBASE tip~2 and so keeps patch A
        git, tip, prc, pb, ph, files = fixture_rebase(tmp, "batch-first", True)
        rec = git("diff", f"{tip}^1", tip)
        cls = git("diff", f"{tip}~2", tip)
        ok = "+mode=regression" not in rec and "+mode=regression" in cls and \
            new_rule(git, tip, prc).startswith("REBASE")
        print(f"{'PASS' if ok else 'FAIL'}  first landing of a batch: recorded tip^1 range omits patch A; classified tip~2 carries it")
        if not ok:
            fails.append("batch-first")
    print("RESULT:", "FAIL " + ", ".join(fails) if fails else "all fixtures PASS")
    return 1 if fails else 0


sys.exit(main())
