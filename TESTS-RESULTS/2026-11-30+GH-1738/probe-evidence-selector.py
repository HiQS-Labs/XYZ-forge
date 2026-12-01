"""GH-1738 in-process probe (manual check, not a suite): runs the shipped main() with synthetic read results.
Run from the task clone: PYTHONDONTWRITEBYTECODE=1 python3 -I TESTS-RESULTS/2026-11-30+GH-1738/probe-evidence-selector.py
Origin of both cases: Codex final QA round 3 (relay-system/2026-11-30/gh1738-final-qa.md)."""
import contextlib, io, json, runpy, sys

m = runpy.run_path("skills/3-weekly/stale-issues/scripts/stale_issues.py")
sha = "a" * 40
prs = [dict(number=n, title="Work", body="Refs #12", headRefName="work", mergeCommit={"oid": sha}) for n in range(50, 61)]
prs[-1]["body"] = "Fixes #12"          # PR 60 is the only closing-keyword PR; eleven PRs mention the issue
targets = []


def read(cmd, cwd=None):
    key = tuple(cmd[1:3])
    if cmd[0] == "git":
        return {"remote": "git@github.com:o/r.git", "log": sha + " baseline", "rev-parse": sha}[cmd[3]]
    if "-R" in cmd:
        targets.append(cmd[-1])
    return json.dumps({("repo", "view"): dict(nameWithOwner="o/r", defaultBranchRef={"name": "main"}, url="https://github.com/o/r"),
                       ("issue", "view"): dict(number=12, title="Ship", body="Show status", state="OPEN", labels=[], comments=[]),
                       ("pr", "list"): prs if "merged" in cmd else []}[key])


m["main"].__globals__["run"] = read
sys.argv = ["stale_issues.py", "--repo", "github.com/o/r", "--repo-root", "/target", "--base", "main", "--only", "12"]


def scan():
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
        m["main"]()
    return json.loads(out.getvalue())


d = scan(); before = d["issues"][0]
prs[-1]["body"] += ". Keep #12 open until deploy."       # the closing PR is edited after review
after = scan()["issues"][0]
n_pr = len([e for e in before["evidence"] if e["kind"] == "pr"])
print(f"eleven-PR fixture: bucket={before['bucket']} closes_kw={before['closes_kw']} pr_entries={n_pr}")
print("edit to the closing PR (60) changes the evidence:", before["evidence"] != after["evidence"])
print("JSON repo:", d["repo"], "| every -R target:", sorted(set(targets)))
