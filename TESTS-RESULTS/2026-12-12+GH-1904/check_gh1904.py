#!/usr/bin/env python3
"""GH-1904 manual check (no new registered suite, GH-831): `merge_cleanup.py --plan`.

Usage: check_gh1904.py <harness checkout at the commit under test> <checkout at the base commit>
Replays saved PR JSON through gh_stub.py (MERGE_CLEANUP_GH_BIN) against disposable fixtures under $TMPDIR:
a small bare origin with refs/pull/N/head refs and a primary cloned from it. Writes check-output.txt and
provenance.jsonl next to this file; exit 0 only when every case passes. Rows V1-V14 are the plan's
verification table (PROJECT/2-WORKING/GH-1904-MERGE-PLAN-MODE.md)."""
import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
H, BASE = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
REL = "skills/2-daily/merge-cleanup/scripts"
SCRIPT, BASE_SCRIPT = H / REL / "merge_cleanup.py", BASE / REL / "merge_cleanup.py"
T = Path(tempfile.mkdtemp(prefix="gh1904-check-")).resolve()
OUT, PROV = open(HERE / "check-output.txt", "w"), open(HERE / "provenance.jsonl", "w")
RESULTS = []


def _revision(root):
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--", REL], capture_output=True, text=True).stdout.strip()
    return head + ("+uncommitted-driver-changes" if dirty else "")


REVISION, BASE_REVISION = _revision(H), _revision(BASE)
sys.dont_write_bytecode = True  # this checker imports the driver; it must not leave caches beside it
sys.path.insert(0, str(H / REL))


def say(msg=""):
    print(msg)
    OUT.write(msg + "\n")
    OUT.flush()


def sh(cmd, cwd=None, check=True):
    r = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"{cmd} failed: {r.stderr[-400:]}")
    return r


def check(case, cond, detail):
    RESULTS.append((case, bool(cond)))
    say(f"  [{'PASS' if cond else 'FAIL'}] {case}: {detail}")
    PROV.write(json.dumps({"kind": "manual_check", "issue": 1904, "revision": REVISION, "base": BASE_REVISION, "case": case,
                           "ok": bool(cond), "detail": detail}) + "\n")
    PROV.flush()


def sha(n):
    return format(n, "040x")


def row(n, head=None, base="development", body="", files=(), draft=False, rollup="pass", created=None, branch=None):
    checks = [{"__typename": "CheckRun", "status": "COMPLETED", "conclusion": "SUCCESS"}] if rollup == "pass" else rollup
    return {"number": n, "title": f"PR {n}", "headRefName": branch or f"b{n}", "headRefOid": head or sha(n),
            "baseRefName": base, "isDraft": draft, "labels": [], "mergeable": "MERGEABLE", "statusCheckRollup": checks,
            "body": body, "files": [{"path": f} for f in files], "createdAt": created or f"2026-12-01T00:{n % 60:02d}:00Z",
            "url": f"https://example.invalid/pull/{n}", "isCrossRepository": False}


def detail(n, head=None, reviews=(), comments=(), commits=(), author="author", decision=""):
    head = head or sha(n)
    return {"headRefOid": head, "author": {"login": author}, "reviewDecision": decision,
            "reviews": [{"author": {"login": who}, "state": state, "commit": {"oid": oid}} for who, state, oid in reviews],
            "comments": [{"author": {"login": who}, "body": body, "url": ""} for who, body in comments],
            "commits": [{"oid": c} for c in (list(commits) or [head])]}


def approved(n, by="bob", head=None):
    return detail(n, head=head, reviews=[(by, "APPROVED", head or sha(n))])


class Fixture:
    def __init__(self, name):
        self.root = T / name
        self.root.mkdir()
        self.origin = self.root / "origin.git"
        sh(["git", "init", "-q", "--bare", "-b", "development", str(self.origin)])
        self.work = self.root / "work"
        sh(["git", "clone", "-q", str(self.origin), str(self.work)])
        for k, v in (("user.name", "check"), ("user.email", "check@local"), ("commit.gpgsign", "false")):
            sh(["git", "-C", str(self.work), "config", k, v])
        sh(["git", "-C", str(self.work), "checkout", "-q", "-b", "development"])
        (self.work / "src").mkdir()
        (self.work / "src" / "a.txt").write_text("".join(f"a line {i}\n" for i in range(1, 21)))
        (self.work / ".gitignore").write_text(".tick/\n")
        sh(["git", "-C", str(self.work), "add", "-A"])
        sh(["git", "-C", str(self.work), "commit", "-qm", "seed"])
        sh(["git", "-C", str(self.work), "push", "-q", "origin", "development"])
        self.primary = self.clone("primary")
        self.state, self.log = self.root / "gh-state.json", self.root / "gh-calls.jsonl"

    def clone(self, name):
        p = self.root / name
        sh(["git", "clone", "-q", "--branch", "development", str(self.origin), str(p)])
        return p

    def real_pr(self, n, edits):
        """A real branch off development that rewrites the given 1-based lines of src/a.txt; pushed as pull/N/head."""
        w = self.work
        sh(["git", "-C", str(w), "checkout", "-q", "-B", f"b{n}", "origin/development"])
        lines = (w / "src" / "a.txt").read_text().splitlines(keepends=True)
        for i in edits:
            lines[i - 1] = f"a line {i} changed by {n}\n"
        (w / "src" / "a.txt").write_text("".join(lines))
        sh(["git", "-C", str(w), "commit", "-qam", f"pr {n}"])
        head = sh(["git", "-C", str(w), "rev-parse", "HEAD"]).stdout.strip()
        sh(["git", "-C", str(w), "push", "-q", "origin", f"HEAD:refs/pull/{n}/head", f"HEAD:refs/heads/b{n}"])
        return head

    def run(self, prs, details, args=("--plan", "--plan-format", "json"), script=None, primary=None, fail_list_once=False,
            bytecode_guard=True):
        self.state.write_text(json.dumps({"prs": prs, "details": {str(k): v for k, v in details.items()},
                                          "fail_list_once": fail_list_once}))
        self.log.write_text("")
        env = dict(os.environ, MERGE_CLEANUP_GH_BIN=str(HERE / "gh_stub.py"), GH_STUB_STATE=str(self.state),
                   GH_STUB_LOG=str(self.log))
        env.pop("PYTHONDONTWRITEBYTECODE", None)
        if bytecode_guard:
            env["PYTHONDONTWRITEBYTECODE"] = "1"
        r = subprocess.run([sys.executable, str(script or SCRIPT), "--primary", str(primary or self.primary), *args],
                           capture_output=True, text=True, env=env)
        calls = [json.loads(l) for l in self.log.read_text().splitlines()]
        return r, calls


def rows_of(r):
    try:
        plan = json.loads(r.stdout)
    except ValueError:
        say(f"    no JSON on stdout (rc={r.returncode}); stderr tail: {r.stderr[-600:]}")
        raise
    return plan, {x["pr"]: x for x in plan["rows"]}


def tree_hash(root):
    h = hashlib.sha256()
    for p in sorted(root.rglob("*")):
        if p.is_file() and ".git/objects" not in str(p):
            h.update(str(p.relative_to(root)).encode() + b"\0" + p.read_bytes())
    refs = sh(["git", "-C", str(root), "for-each-ref"]).stdout
    return h.hexdigest() + hashlib.sha256(refs.encode()).hexdigest()


def main():
    f = Fixture("logic")
    old = sha(102001)
    two = [sha(105), sha(105001)]
    A = [row(101), row(102), row(103), row(104), row(105), row(106), row(107), row(108), row(109, draft=True),
         row(110), row(111), row(112), row(113, rollup=[]),
         row(114, rollup=[{"status": "COMPLETED", "conclusion": "FAILURE"}, {"status": "IN_PROGRESS", "conclusion": ""}]),
         row(115, rollup=[{"status": "IN_PROGRESS", "conclusion": ""}]),
         row(116, rollup=[{"status": "COMPLETED", "conclusion": "CANCELLED"}]),
         row(117, rollup=[{"status": "COMPLETED", "conclusion": "WEIRD"}]),
         row(118, rollup=[{"status": "COMPLETED", "conclusion": "SUCCESS"}, {"status": "COMPLETED", "conclusion": "NEUTRAL"},
                          {"status": "COMPLETED", "conclusion": "SKIPPED"}, {"state": "SUCCESS"}]),
         row(119, head="ab" * 20), row(120), row(123),
         row(121, body="depends on #122"), row(122), row(131), row(132), row(133, base="b132"), row(134),
         row(135, head=sha(777)), row(136, head=sha(777))]
    D = {101: approved(101),
         102: detail(102, reviews=[("bob", "APPROVED", old)], commits=[old, sha(102)]),
         103: detail(103, comments=[("alice", f"Review receipt\nHead reviewed: {sha(103)}")]),
         104: detail(104, comments=[("alice", "LGTM on abcdef0; rerun CI before merging.")]),
         105: detail(105, comments=[("alice", f"Fix at {two[0]} addresses the prior BLOCK on {two[1]}.")], commits=[two[1], two[0]]),
         106: detail(106, reviews=[("carol", "CHANGES_REQUESTED", sha(106)), ("bob", "APPROVED", sha(106))]),
         107: detail(107, reviews=[("carol", "CHANGES_REQUESTED", sha(107)), ("carol", "APPROVED", sha(107))]),
         108: detail(108, reviews=[("bob", "APPROVED", sha(108))], comments=[("alice", f"BLOCK (1)\nHead reviewed: {sha(108)}")]),
         109: approved(109), 110: "FAIL", 111: detail(111),
         112: detail(112, head=sha(999), reviews=[("bob", "APPROVED", sha(999))], commits=[sha(134), sha(999)]),
         119: detail(119, head="ab" * 20, reviews=[("bob", "APPROVED", "ab" * 20)],
                     comments=[("carol", "BLOCK (1)\nHead reviewed: " + "AB" * 20)]),  # a SHA with letters, spelled in capitals
         120: detail(120, reviews=[("carol", "CHANGES_REQUESTED", sha(120))]),
         123: detail(123, reviews=[("carol", "CHANGES_REQUESTED", sha(123001))], commits=[sha(123001), sha(123)]),
         134: approved(134), 135: approved(135, head=sha(777)), 136: approved(136, head=sha(777)),
         113: approved(113), 114: approved(114), 115: approved(115), 116: approved(116), 117: approved(117),
         118: approved(118), 121: approved(121), 122: detail(122),
         131: approved(131), 132: detail(132, reviews=[("bob", "APPROVED", sha(132))], commits=[sha(131), sha(132)]),
         133: detail(133, reviews=[("bob", "APPROVED", sha(133))], commits=[sha(101), sha(133)])}  # a stack that carries #101's head
    say("== V1-V8: verdict rules on one replayed queue")
    r, calls = f.run(A, D)
    plan, got = rows_of(r)
    want = {101: ("READY", "approved on the current head by bob"), 102: ("NOT READY", "stale review only, covered " + old[:10]),
            103: ("NEEDS RULING", "receipt on the current head by alice: Review receipt"),
            104: ("NOT READY", "no review or receipt on the current head"),
            105: ("NOT READY", "no review or receipt on the current head"),
            106: ("NOT READY", "changes requested (carol on the current head)"),
            119: ("NEEDS RULING", "receipt on the current head by carol: BLOCK (1)"),
            120: ("NOT READY", "changes requested (carol on the current head)"),
            123: ("NOT READY", "changes requested (carol @ " + sha(123001)[:10] + ")"),
            134: ("READY", "approved on the current head by bob"),
            135: ("NEEDS RULING", "head contained in #136"), 136: ("NEEDS RULING", "head contained in #135"), 107: ("READY", "approved on the current head by carol"),
            108: ("NEEDS RULING", "receipt on the current head by alice: BLOCK (1)"), 109: ("HOLD", "is a draft"),
            110: ("NEEDS RULING", "review data unreadable"), 111: ("NOT READY", "no review or receipt on the current head"),
            112: ("NEEDS RULING", "head moved during the read"), 113: ("NOT READY", "CI absent"),
            114: ("NOT READY", "CI failing"), 115: ("NOT READY", "CI pending"), 116: ("NOT READY", "CI failing"),
            117: ("NOT READY", "CI pending"), 118: ("READY", "approved on the current head by bob"),
            121: ("READY", "approved on the current head by bob"), 122: ("NOT READY", "no review or receipt on the current head"),
            131: ("NEEDS RULING", "head contained in #132"), 132: ("READY", "approved on the current head by bob"),
            133: ("HOLD", "is based on 'b132', not 'development'")}
    check("V1 exit and row count", r.returncode == 0 and len(got) == len(A), f"rc={r.returncode} rows={len(got)}/{len(A)}")
    for n, (state, reason) in sorted(want.items()):
        ok = got[n]["verdict"] == state and got[n]["reasons"] == [reason]
        check(f"V1-V8 #{n}", ok, f"{got[n]['verdict']} {got[n]['reasons']} (want {state} [{reason!r}])")
    pins = [p["pr"] for p in plan["pins"]]
    check("V1 pins", sorted(pins) == [101, 107, 118, 132, 134], f"pins={pins}")
    check("V7 no containment borrowed from an unusable detail", got[134]["verdict"] == "READY" and 134 in pins, f"#134 {got[134]['reasons']}")
    check("V12 incomplete proposal is in the JSON", bool(plan["proposal"] and plan["proposal"].get("incomplete")),
          str((plan["proposal"] or {}).get("incomplete"))[:120])
    check("V4 waiting child", got[121]["waiting"] == "waiting on #122" and 121 not in pins, f"#121 waiting={got[121]['waiting']!r}")
    check("V5 a stacked PR carrying #101's head does not make #101 contained", got[101]["verdict"] == "READY" and 101 in pins,
          f"#101 {got[101]['reasons']}; #133 {got[133]['reasons']}")
    check("V6 draft row with a positive pin in the same run", got[109]["verdict"] == "HOLD" and 101 in pins, f"pins={pins}")
    views = sorted(int(c[2]) for c in calls if c[:2] == ["pr", "view"])
    other = [c for c in calls if c[:2] not in (["pr", "list"], ["pr", "view"]) and c != ["--version"]]
    check("V9 calls are list and view only", views == sorted(got) and not other and any(c[:2] == ["pr", "list"] for c in calls),
          f"{len(views)} views, other={other}")

    say("== flips: one input changed, everything else the same")
    D2 = copy.deepcopy(D)
    D2[102] = detail(102, reviews=[("bob", "APPROVED", sha(102))], commits=[old, sha(102)])
    D2[108] = approved(108)
    D2[119] = approved(119, head="ab" * 20)
    D2[122] = approved(122)
    D2[132] = approved(132)
    A2 = [dict(p, baseRefName="development") if p["number"] == 133 else p for p in A]
    r2, _ = f.run(A2, D2)
    plan2, got2 = rows_of(r2)
    pins2 = [p["pr"] for p in plan2["pins"]]
    check("V2 approval moved to the head", got2[102]["verdict"] == "READY" and 102 in pins2, f"#102 {got2[102]['verdict']}")
    check("V3f receipt removed", got2[108]["verdict"] == "READY" and 108 in pins2, f"#108 {got2[108]['verdict']}")
    check("V3 uppercase receipt removed", got2[119]["verdict"] == "READY" and 119 in pins2, f"#119 {got2[119]['verdict']}")
    check("V4 prerequisite READY", 122 in pins2 and 121 in pins2 and pins2.index(122) < pins2.index(121), f"pins={pins2}")
    check("V5 containment removed", got2[131]["verdict"] == "READY" and 131 in pins2, f"#131 {got2[131]['verdict']} {got2[131]['reasons']}")
    check("V5 same carrier, now based on the integration branch: #101 is contained", got2[101]["verdict"] == "NEEDS RULING"
          and got2[101]["reasons"] == ["head contained in #133"] and 101 not in pins2, f"#101 {got2[101]['verdict']} {got2[101]['reasons']}")
    md, _ = f.run(A, D, args=("--plan",))
    check("Markdown rows carry the full 40-character head", ("| " + sha(103) + " |") in md.stdout and ("| " + "ab" * 20 + " |") in md.stdout,
          "full SHA of #103 and #119 present in the table")

    say("== V4: cycle and the sorter's numeric fallback")
    import merge_cleanup as mc

    def cycle_queue(shared):
        q = [row(7, body="depends on #8", files=["x"], created="2026-12-01T00:00:00Z"), row(8, body="depends on #7"),
             row(10, body="depends on #20"), row(20, files=["x"] if shared else [], created="2026-12-02T00:00:00Z"),
             row(30, body="depends on #10"), row(40)]
        return q, {p["number"]: approved(p["number"]) for p in q}

    for shared, want_pins in ((True, [20, 40]), (False, [20, 10, 30, 40])):
        q, d = cycle_queue(shared)
        rc, _ = f.run(q, d)
        pc, gc = rows_of(rc)
        pinsc = [p["pr"] for p in pc["pins"]]
        seq = mc.effective_sequence(copy.deepcopy(q), set(pinsc), "development")
        order = [int(p["number"]) for p in seq]
        pos = {n: i for i, n in enumerate(order)}
        backward = [(int(p["number"]), int(dd)) for p in seq for dd in p.get("_hard_deps") or [] if int(dd) in pos and pos[int(dd)] > pos[int(p["number"])]]
        check(f"V4 fallback shared={shared} pins", sorted(pinsc) == sorted(want_pins) and order == pinsc and not backward,
              f"pins={pinsc} consumer={order} backward={backward}")
        check(f"V4 fallback shared={shared} cycle members", gc[7]["waiting"] == gc[8]["waiting"] == "in a hard-dependency cycle",
              f"#7 {gc[7]['waiting']!r}")
        if shared:
            check("V4 withheld reasons", gc[10]["waiting"] == "waiting: the sequencer would run it before #20 (HiQS-Labs/XYZ-forge#1905)"
                  and gc[30]["waiting"] == "waiting on #10", f"#10 {gc[10]['waiting']!r}; #30 {gc[30]['waiting']!r}")
        else:
            check("V4 no fallback: order is prerequisite first", pinsc.index(20) < pinsc.index(10) < pinsc.index(30), f"pins={pinsc}")

    say("== V6: zero READY")
    r6, _ = f.run([row(1, draft=True), row(2)], {1: approved(1), 2: detail(2)}, args=("--plan",))
    check("V6 zero READY", r6.returncode == 0 and "no READY PRs: nothing to pin" in r6.stdout and "--prs" not in r6.stdout.split("Group proposals")[0],
          f"rc={r6.returncode}")

    rw, _ = f.run([row(7), row(8, body="depends on #7")], {7: detail(7), 8: approved(8)}, args=("--plan",))
    check("V6 a READY PR that is only waiting is not reported as zero READY",
          "no pins: every READY PR (1) is waiting" in rw.stdout and "no READY PRs" not in rw.stdout and "waiting on #7" in rw.stdout, f"rc={rw.returncode}")

    say("== V1: redacted replay of a real 23-PR queue (the private repository behind the hand plan)")
    saved = json.loads((HERE / "queue-redacted.json").read_text())
    expected = json.loads((HERE / "queue-expected.json").read_text())
    rq, _ = f.run(saved["prs"], saved["details"])
    _, gq = rows_of(rq)
    check("V1 replay row count", len(gq) == len(expected) == 23, f"{len(gq)} rows, {len(expected)} expected")
    for n, (state, needle) in sorted(expected.items(), key=lambda kv: int(kv[0])):
        r_ = gq[int(n)]
        check(f"V1 replay #{n}", r_["verdict"] == state and r_["reasons"] == needle, f"{r_['verdict']} {r_['reasons']} (want {state} {needle})")

    say("== V9: nothing persistent is written")
    tick = f.primary / ".tick" / "merge-cleanup" / "local" / "selection-development.json"
    tick.parent.mkdir(parents=True)
    tick.write_text('{"sentinel": 1}\n')
    before = tree_hash(f.primary)
    r9, calls9 = f.run(A, D, args=("--plan",))
    after = tree_hash(f.primary)
    check("V9 primary unchanged", r9.returncode == 0 and len(r9.stdout) > 500 and before == after and calls9, f"same={before == after} out={len(r9.stdout)}b")
    tick.write_text('{"sentinel": 2}\n')
    check("V9 red control: a same-name byte change is seen", tree_hash(f.primary) != before, "hash differs after rewriting the sentinel")
    tick.write_text('{"sentinel": 1}\n')
    import shutil

    def caches(root):
        return sorted(str(p.relative_to(root)) for d in (root / REL, root / "utils" / "py") for p in d.rglob("__pycache__"))

    for root in (H, BASE):
        for d in (root / REL, root / "utils" / "py"):
            for c in list(d.rglob("__pycache__")):
                shutil.rmtree(c)
    rnb, _ = f.run(A, D, args=("--plan",), bytecode_guard=False)
    check("V9 no bytecode cache beside the driver, with no caller-set guard", rnb.returncode == 0 and len(rnb.stdout) > 500 and not caches(H)
          and tree_hash(f.primary) == before, f"caches={caches(H)}")
    f.run(A, D, args=("--propose-groups",), script=BASE_SCRIPT, bytecode_guard=False)
    check("V9 red control: an unguarded run of the base driver does leave caches", bool(caches(BASE)), f"{len(caches(BASE))} cache dir(s) in the base checkout")

    say("== V10: refusals, early dispatch, discovery cap")
    for extra in (["--execute"], ["--prs", "101"], ["--landing-plan", "direct"], ["--build"], ["--propose-groups"],
                  ["--checkout", str(f.primary)]):
        rr, cc = f.run(A, D, args=("--plan", *extra))
        check(f"V10 --plan {extra[0]}", rr.returncode == 2 and "--plan is read-only" in rr.stderr and not cc, f"rc={rr.returncode} calls={len(cc)}")
    rb, _ = f.run(A, D, args=("--plan", "--execute"), script=BASE_SCRIPT)
    check("V10 control: the base parser does not know --plan", rb.returncode == 2 and "--plan is read-only" not in rb.stderr, f"rc={rb.returncode}")
    (f.primary / ".merge-cleanup.json").write_text("{")
    rm, _ = f.run(A, D, args=("--plan",))
    check("V10 malformed .merge-cleanup.json", rm.returncode == 0 and "Pinned for --execute" in rm.stdout, f"rc={rm.returncode}")
    (f.primary / ".merge-cleanup.json").unlink()
    key = sh([sys.executable, "-c", f"import sys; sys.path.insert(0, {str(H / 'utils/py')!r}); import harness_paths as h; print(h.primary_config_key({str(f.primary)!r}))"]).stdout.strip()
    sh(["git", "-C", str(f.primary), "config", key, str(f.root / "removed-folder")])
    rs, _ = f.run(A, D, args=("--plan",))
    check("V10 stale Jog binding", rs.returncode == 0 and "coordinator repair history unavailable" in rs.stdout and "Pinned for --execute" in rs.stdout, f"rc={rs.returncode}")
    say(f"revision under test: {REVISION}; base control: {BASE_REVISION}")
    sh(["git", "-C", str(f.primary), "config", "--unset", key])
    big = [row(n) for n in range(1, 1001)]
    rc_, cc_ = f.run(big, {}, args=("--plan",))
    check("V10 discovery cap", rc_.returncode == 2 and not rc_.stdout and "Incomplete" in rc_.stderr and not [c for c in cc_ if c[:2] == ["pr", "view"]],
          f"rc={rc_.returncode} stdout={len(rc_.stdout)}b")

    say("== V11: --propose-groups is unchanged; --plan adds the key")
    g = Fixture("groups")
    h201, h202, h203 = g.real_pr(201, [2]), g.real_pr(202, [15]), g.real_pr(203, [8])
    G = [row(201, head=h201, files=["src/a.txt"], created="2026-12-01T00:00:00Z"),
         row(202, head=h202, files=["src/a.txt"], created="2026-12-02T00:00:00Z"),
         row(203, head=h203, body="depends on #204", files=["src/a.txt"], created="2026-12-03T00:00:00Z"),
         row(204, draft=True)]
    GD = {n: approved(n, head=hh) for n, hh in ((201, h201), (202, h202), (203, h203))}
    GD[204] = approved(204)
    rn, _ = g.run(G, GD, args=("--propose-groups",))
    ro, _ = g.run(G, GD, args=("--propose-groups",), script=BASE_SCRIPT)
    check("V11 legacy output byte-identical", rn.returncode == ro.returncode == 0 and rn.stdout == ro.stdout and "Group 1: #201" in rn.stdout
          and "Waiting: #203" in rn.stdout and "key:" not in rn.stdout, f"{len(rn.stdout)}b vs {len(ro.stdout)}b; group and waiting row present")
    rp, _ = g.run(G, GD, args=("--plan",))
    check("V11 plan shows the group with its key", rp.returncode == 0 and "Group 1: #201" in rp.stdout and "  key: pr201-pr202" in rp.stdout,
          "key: pr201-pr202")

    say("== V10b: repair history is read from the pinned coordinator")
    coord = g.clone("coordinator")
    key = sh([sys.executable, "-c", f"import sys; sys.path.insert(0, {str(H / 'utils/py')!r}); import harness_paths as h; print(h.primary_config_key({str(g.primary)!r}))"]).stdout.strip()
    sh(["git", "-C", str(g.primary), "config", key, str(coord)])
    import attempt_record
    rec = attempt_record.record_path(coord, mc.origin_url(g.primary), 201)
    rec.parent.mkdir(parents=True, exist_ok=True)
    rec.write_text("{")
    r_plan, _ = g.run(G, GD, args=("--plan",))
    r_prop, _ = g.run(G, GD, args=("--propose-groups",))
    line = next((l for l in r_prop.stdout.splitlines() if l.startswith("Incomplete")), "")
    check("V10b same incomplete reason in both modes", bool(line) and line in r_plan.stdout and r_plan.returncode == 0,
          f"propose-groups: {line[:150]!r}; present in plan: {line in r_plan.stdout}")
    rec.unlink()
    r_clean, _ = g.run(G, GD, args=("--plan",))
    check("V10b control: without the record the group is back", "Group 1: #201" in r_clean.stdout, "group proposed again")
    sh(["git", "-C", str(g.primary), "config", key, str(g.root / "removed-coordinator")])
    local = attempt_record.record_path(g.primary, mc.origin_url(g.primary), 201)
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_text("{")
    r_gone, _ = g.run(G, GD, args=("--plan",))
    check("V10b unavailable coordinator: the note says local records are read, and they are",
          r_gone.returncode == 0 and "read this checkout's own repair records" in r_gone.stdout
          and "attempt record unreadable" in r_gone.stdout, f"rc={r_gone.returncode}")
    local.unlink()
    sh(["git", "-C", str(g.primary), "config", "--unset", key])

    say("== V12: JSON on stdout, diagnostics on stderr")
    rj, _ = f.run(A, D, fail_list_once=True)
    try:
        pj = json.loads(rj.stdout)
        ok = (len(pj["rows"]) == len(A) and pj["pins"] and pj["sequence"] and "proposal_text" in pj
              and all(k in pj["rows"][0] for k in ("verdict", "reasons", "ci", "facts", "pinned", "waiting")))
    except ValueError as exc:
        pj, ok = None, False
        say(f"    stdout did not parse: {exc}")
    check("V12 whole stdout is one JSON value after a retry", ok and "retry" in rj.stderr and "merge-cleanup:" not in rj.stdout,
          f"rows={len(pj['rows']) if pj else 0}; retry notice on stderr={'retry' in rj.stderr}")
    rg, _ = g.run(G, GD)
    pg = json.loads(rg.stdout)
    check("V12 proposal fields in JSON", pg["proposal"]["groups"][0]["key"] == "pr201-pr202" and pg["proposal"]["groups"][0]["members"] == [201, 202],
          str(pg["proposal"]["groups"][0].get("key")))

    failed = [c for c, ok in RESULTS if not ok]
    say(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} passed" + (f"; FAILED: {failed}" if failed else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
