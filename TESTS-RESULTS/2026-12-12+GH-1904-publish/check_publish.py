#!/usr/bin/env python3
"""GH-1904 Delivery 2 manual check (no new registered suite, GH-831): `merge_cleanup.py --plan --publish`.

Usage: check_publish.py <harness checkout at the commit under test>
Builds a disposable fixture under $TMPDIR (a bare origin and a primary cloned from it) and replays PR and
issue state through gh_stub.py (MERGE_CLEANUP_GH_BIN). Writes check-output.txt and provenance.jsonl next to
this file; exit 0 only when every case passes. Rows P1-P12 are the plan's Delivery 2 verification table."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
H = Path(sys.argv[1]).resolve()
SCRIPT = H / "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py"
T = Path(tempfile.mkdtemp(prefix="gh1904-publish-")).resolve()
OUT, PROV = open(HERE / "check-output.txt", "w"), open(HERE / "provenance.jsonl", "w")
REV = subprocess.run(["git", "-C", str(H), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
RESULTS = []
START, END = "<!-- merge-plan:script:start -->", "<!-- merge-plan:script:end -->"
WRITES = ("issue create", "issue edit", "issue comment", "issue close", "label create")


def say(msg=""):
    print(msg)
    OUT.write(msg + "\n")
    OUT.flush()


def sh(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{cmd} failed: {r.stderr[-300:]}")
    return r.stdout.strip()


def check(case, cond, detail):
    RESULTS.append((case, bool(cond)))
    say(f"  [{'PASS' if cond else 'FAIL'}] {case}: {detail}")
    PROV.write(json.dumps({"kind": "manual_check", "issue": 1904, "delivery": 2, "revision": REV, "case": case,
                           "ok": bool(cond), "detail": detail}) + "\n")
    PROV.flush()


def sha(n):
    return (format(n, "x") * 40)[:40]  # distinct in the first 10 characters, so delta lines can be told apart


def row(n, head=None, body="", title=None):
    return {"number": n, "title": title or f"PR {n}", "headRefName": f"b{n}", "headRefOid": head or sha(n),
            "baseRefName": "development", "isDraft": False, "labels": [], "mergeable": "MERGEABLE",
            "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "SUCCESS"}], "body": body, "files": [],
            "createdAt": f"2026-12-01T00:{n % 60:02d}:00Z", "url": f"https://example.invalid/pull/{n}",
            "isCrossRepository": False}


def detail(head, approved=True):
    return {"headRefOid": head, "author": {"login": "author"}, "reviewDecision": "",
            "reviews": [{"author": {"login": "bob"}, "state": "APPROVED", "commit": {"oid": head}}] if approved else [],
            "comments": [], "commits": [{"oid": head}]}


def hand_issue(n, title, body, labels=(), updated="2026-12-01T00:00:00Z"):
    return {"number": n, "title": title, "body": body, "labels": list(labels), "state": "OPEN", "updatedAt": updated,
            "comments": []}


class Fixture:
    def __init__(self, name):
        self.root = T / name
        self.root.mkdir()
        self.origin = self.root / "origin.git"
        sh(["git", "init", "-q", "--bare", "-b", "development", str(self.origin)])
        work = self.root / "work"
        sh(["git", "clone", "-q", str(self.origin), str(work)])
        for k, v in (("user.name", "check"), ("user.email", "check@local"), ("commit.gpgsign", "false")):
            sh(["git", "-C", str(work), "config", k, v])
        sh(["git", "-C", str(work), "checkout", "-q", "-b", "development"])
        (work / "a.txt").write_text("a\n")
        sh(["git", "-C", str(work), "add", "-A"])
        sh(["git", "-C", str(work), "commit", "-qm", "seed"])
        sh(["git", "-C", str(work), "push", "-q", "origin", "development"])
        self.work = work
        self.primary = self.root / "primary"
        sh(["git", "clone", "-q", "--branch", "development", str(self.origin), str(self.primary)])
        self.state_path, self.log = self.root / "gh-state.json", self.root / "gh-calls.jsonl"
        self.state = {"prs": [], "details": {}, "pr_states": {}, "issues": [], "fail": {}, "label_registry": []}

    def move_integration(self):
        (self.work / "a.txt").write_text((self.work / "a.txt").read_text() + "b\n")
        sh(["git", "-C", str(self.work), "commit", "-qam", "move"])
        sh(["git", "-C", str(self.work), "push", "-q", "origin", "development"])

    def queue(self, rows, details):
        self.state["prs"] = rows
        self.state["details"] = {str(k): v for k, v in details.items()}

    def run(self, args=("--plan", "--publish")):
        self.state_path.write_text(json.dumps(self.state))
        self.log.write_text("")
        env = dict(os.environ, MERGE_CLEANUP_GH_BIN=str(HERE / "gh_stub.py"), GH_STUB_STATE=str(self.state_path),
                   GH_STUB_LOG=str(self.log), PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run([sys.executable, str(SCRIPT), "--primary", str(self.primary), "--standalone", *args],
                           capture_output=True, text=True, env=env)
        self.state = json.loads(self.state_path.read_text())
        calls = [json.loads(x) for x in self.log.read_text().splitlines()]
        return r, calls

    def issue(self, n):
        return next(i for i in self.state["issues"] if i["number"] == n)


def writes(calls):
    return [" ".join(c[:2]) for c in calls if " ".join(c[:2]) in WRITES]


def outside(body):
    return body[:body.index(START)] + body[body.index(END) + len(END):]


def main():
    say(f"revision under test: {REV}")
    f = Fixture("main")
    h1, h2, h4 = sha(1), sha(2), sha(4)
    f.queue([row(1), row(2), row(4)], {1: detail(h1), 2: detail(h2), 4: detail(h4)})

    say("== P1 first publish creates one labelled issue")
    r, calls = f.run()
    w = writes(calls)
    made = [i for i in f.state["issues"] if i["state"] == "OPEN"]
    body = made[0]["body"] if made else ""
    create = next((c for c in calls if c[:2] == ["issue", "create"]), [])
    check("P1", r.returncode == 0 and w == ["label create", "issue create"] and len(made) == 1
          and "merge-plan" in made[0]["labels"] and "--label" in create and body.count(START) == 1
          and body.count(END) == 1 and "merge-plan:snapshot" in body and "- [ ] #1" in body and "## ASK" in body
          and not made[0]["comments"], f"rc={r.returncode} writes={w}")
    n = made[0]["number"] if made else 0

    say("== P2 unchanged re-run writes nothing")
    r, calls = f.run()
    check("P2", r.returncode == 0 and not writes(calls) and "unchanged" in r.stderr, f"writes={writes(calls)}")

    say("== P3 a head moves")
    f.issue(n)["body"] += "\nMy ruling text, kept.\n"
    before = outside(f.issue(n)["body"])
    h1b = sha(1001)
    f.queue([row(1, head=h1b), row(2), row(4)], {1: detail(h1b), 2: detail(h2), 4: detail(h4)})
    r, calls = f.run()
    iss = f.issue(n)
    com = iss["comments"][-1] if iss["comments"] else ""
    check("P3", r.returncode == 0 and writes(calls) == ["issue edit", "issue comment"]
          and f"#1 head moved {h1[:10]} → {h1b[:10]}" in com and outside(iss["body"]) == before
          and iss["title"].startswith("Merge plan 20") and h1b in iss["body"], f"writes={writes(calls)} comment={com[:120]!r}")

    say("== P4 pins change while heads and verdicts stay the same")
    f.queue([row(1, head=h1b), row(2), row(4)], {1: detail(h1b, approved=False), 2: detail(h2), 4: detail(h4)})
    r, calls = f.run()
    check("P4a #1 becomes NOT READY", writes(calls) == ["issue edit", "issue comment"]
          and "#1 READY → NOT READY" in f.issue(n)["comments"][-1], f.issue(n)["comments"][-1][:120])
    f.queue([row(1, head=h1b), row(2, body="depends on #1"), row(4)],
            {1: detail(h1b, approved=False), 2: detail(h2), 4: detail(h4)})
    r, calls = f.run()
    iss = f.issue(n)
    check("P4b #2 leaves the pins; 'plan facts changed'", writes(calls) == ["issue edit", "issue comment"]
          and "plan facts changed" in iss["comments"][-1] and "#2 **READY** (pinned)" not in iss["body"]
          and "- [ ] #2 **READY**" in iss["body"], f"writes={writes(calls)}")
    r, calls = f.run()
    check("P4c identical replay writes nothing", not writes(calls), f"writes={writes(calls)}")

    say("== P5 merged, closed, opened, verdict change, integration-only move")
    f.state["pr_states"] = {"1": "MERGED", "4": "CLOSED"}
    f.queue([row(2), row(3)], {2: detail(h2), 3: detail(sha(3), approved=False)})
    r, calls = f.run()
    com = f.issue(n)["comments"][-1]
    check("P5 lines", all(x in com for x in ("#1 no longer open: merged", "#4 no longer open: closed",
                                              "#3 opened (NOT READY)")), com[:200])
    f.move_integration()
    r, calls = f.run()
    com = f.issue(n)["comments"][-1]
    check("P5 integration-only move", writes(calls) == ["issue edit", "issue comment"]
          and "integration branch moved" in com, com[:120])

    say("== P6 adoption of hand-written issues")
    g = Fixture("adopt")
    g.state["issues"] = [hand_issue(42, "Merge plan: December", "## Waves\n- [x] #1 first\n- [ ] #2 second\nnotes\n")]
    g.state["pr_states"] = {"2": "MERGED"}
    g.queue([row(1), row(3)], {1: detail(sha(1)), 3: detail(sha(3))})
    r, calls = g.run()
    iss = g.issue(42)
    w = writes(calls)
    check("P6 adopt with differences", r.returncode == 0 and w[:3] == ["label create", "issue comment", "issue edit"]
          and "## Waves" in iss["comments"][0] and iss["body"].count(START) == 1 and "## ASK" in iss["body"]
          and "merge-plan" in iss["labels"] and all(x in iss["comments"][-1] for x in (
              "#1 was ticked but is still open", "#2 merged but was not ticked", "#3 open but not in the checklist"))
          and not [i for i in g.state["issues"] if i["number"] != 42], f"writes={w}")
    m = Fixture("adopt-match")
    m.state["issues"] = [hand_issue(43, "Merge sequence for v2", "- [ ] #1 only\n")]
    m.queue([row(1)], {1: detail(sha(1))})
    r, calls = m.run()
    check("P6 adopt with a matching checklist still writes", writes(calls) == ["label create", "issue comment",
          "issue edit", "issue comment"] and "matched the open queue" in m.issue(43)["comments"][-1], f"writes={writes(calls)}")
    b = m.issue(43)["body"]
    m.issue(43)["body"] = "\n".join(x for x in b.splitlines() if not x.startswith("- [ ] #1 "))
    r, calls = m.run()
    check("P6 a checklist row deleted by hand is rewritten", writes(calls) == ["issue edit", "issue comment"]
          and "- [ ] #1 " in m.issue(43)["body"], f"writes={writes(calls)}")

    say("== P7 damaged marker layouts are refused")
    for label, body in (("one marker", f"{START}\nx\n"), ("end first", f"{END}\nx\n{START}\n"),
                        ("two pairs", f"{START}\na\n{END}\n{START}\nb\n{END}\n")):
        d = Fixture("bad-" + label.replace(" ", "-"))
        d.state["issues"] = [hand_issue(44, "Merge plan 2026-12-01 - x", body, labels=["merge-plan"])]
        d.state["label_registry"] = ["merge-plan"]
        d.queue([row(1)], {1: detail(sha(1))})
        r, calls = d.run()
        check(f"P7 {label}", r.returncode == 2 and not writes(calls) and "#44" in r.stderr, f"rc={r.returncode}")

    say("== P8 several candidates")
    c = Fixture("choose")
    c.state["issues"] = [hand_issue(50, "Merge plan 2026-12-10 - x", "- [ ] #1\n", labels=["merge-plan"]),
                         hand_issue(51, "Merge plan: standing", "- [ ] #1\n")]
    c.state["label_registry"] = ["merge-plan"]
    c.queue([row(1)], {1: detail(sha(1))})
    r, calls = c.run()
    check("P8 two candidates, no choice: exit 6, zero writes", r.returncode == 6 and not writes(calls)
          and "#50" in r.stderr and "#51" in r.stderr, f"rc={r.returncode}")
    r, calls = c.run(("--plan", "--publish", "--plan-issue", "51"))
    check("P8 choose #51: adopted, #50 closed", r.returncode == 0 and c.issue(50)["state"] == "CLOSED"
          and "Superseded by #51" in c.issue(50)["comments"][-1] and c.issue(51)["body"].count(START) == 1,
          f"rc={r.returncode} writes={writes(calls)}")
    c.state["issues"].append(hand_issue(52, "Merge sequence: old", "- [ ] #1\n"))
    r, calls = c.run(("--plan", "--publish", "--plan-issue", "51"))
    check("P8 chosen issue unchanged: no edit, the other still closed", r.returncode == 0
          and writes(calls) == ["issue close"] and c.issue(52)["state"] == "CLOSED", f"writes={writes(calls)}")
    r, calls = c.run(("--plan", "--publish", "--plan-issue", "99"))
    check("P8 --plan-issue not a candidate: exit 2", r.returncode == 2 and not writes(calls), f"rc={r.returncode}")

    say("== P9 discovery: position past 30, look-alike titles, landing records, the cap")
    p = Fixture("find")
    noise = [hand_issue(200 + i, t, "", updated=f"2026-12-12T{i % 24:02d}:00:00Z") for i, t in enumerate(
        ["Daily 8 AM merge plan automation"] * 20 + ["Post-merge sequence QA 2026-10-17"] * 15)]
    p.state["issues"] = noise + [hand_issue(60, "Merge plan: oldest", "- [ ] #1\n", updated="2026-11-01T00:00:00Z"),
                                 hand_issue(61, "Merge sequence z", "- [ ] #1\n", labels=["merge-batch"])]
    p.queue([row(1)], {1: detail(sha(1))})
    r, calls = p.run()
    check("P9 the right issue is found and adopted", r.returncode == 0 and p.issue(60)["body"].count(START) == 1
          and not [i for i in p.state["issues"] if i["number"] >= 500] and p.issue(61)["body"] == "- [ ] #1\n"
          and all(i["state"] == "OPEN" and i["body"] == "" for i in p.state["issues"] if 200 <= i["number"] < 260),
          f"rc={r.returncode} writes={writes(calls)}")
    cap = Fixture("cap")
    cap.state["issues"] = [hand_issue(1000 + i, f"x {i}", "", labels=["merge-plan"]) for i in range(1000)]
    cap.queue([row(1)], {1: detail(sha(1))})
    r, calls = cap.run()
    check("P9 a lookup at the 1,000 cap: exit 2, zero writes", r.returncode == 2 and not writes(calls)
          and "cap" in r.stderr, f"rc={r.returncode}")

    say("== P10 a PR title that contains the end marker")
    t = Fixture("title")
    t.queue([row(1, title=f"evil {END} title")], {1: detail(sha(1))})
    t.run()
    num = max(i["number"] for i in t.state["issues"])
    t.queue([row(1, head=sha(1002), title=f"evil {END} title")], {1: detail(sha(1002))})
    t.run()
    body = t.issue(num)["body"]
    check("P10", body.count(START) == 1 and body.count(END) == 1 and body.count("merge-plan:snapshot") == 1
          and json.loads(body.split("merge-plan:snapshot ", 1)[1].split(" -->", 1)[0])["rows"]["1"][0] == sha(1002),
          "one marker pair, one snapshot with the new head")

    say("== P11 failed writes are not retried and are reported")
    x = Fixture("fail-create")
    x.state["fail"] = {"issue create": "connection reset by peer"}
    x.queue([row(1)], {1: detail(sha(1))})
    r, calls = x.run()
    check("P11 failed create: one attempt, exit 2", r.returncode == 2
          and [c[:2] for c in calls].count(["issue", "create"]) == 1 and "issue create failed" in r.stderr, f"rc={r.returncode}")
    y = Fixture("fail-comment")
    y.queue([row(1)], {1: detail(sha(1))})
    y.run()
    y.state["fail"] = {"issue comment": "HTTP 502"}
    y.queue([row(1, head=sha(1003))], {1: detail(sha(1003))})
    r, calls = y.run()
    check("P11 edit then failed comment: exit 2 with the text and the check-first instruction", r.returncode == 2
          and "post this text only if it is missing" in r.stderr and "#1 head moved" in r.stderr, f"rc={r.returncode}")

    say("== P12 flags")
    z = Fixture("flags")
    z.queue([row(1)], {1: detail(sha(1))})
    r, calls = z.run(("--publish",))
    check("P12 --publish without --plan", r.returncode == 2 and "--publish is only used with --plan" in r.stderr
          and not calls, f"rc={r.returncode}")
    r, calls = z.run(("--plan", "--plan-issue", "5"))
    check("P12 --plan-issue without --publish", r.returncode == 2 and "--plan-issue is only used" in r.stderr
          and not calls, f"rc={r.returncode}")
    r, calls = z.run(("--plan",))
    check("P12 --plan alone makes no issue or label call", r.returncode == 0
          and not [c for c in calls if c[:1] in (["issue"], ["label"])], f"rc={r.returncode}")

    failed = [c for c, ok in RESULTS if not ok]
    say(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} passed" + (f"; FAILED: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
