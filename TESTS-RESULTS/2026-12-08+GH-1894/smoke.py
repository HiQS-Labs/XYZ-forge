#!/usr/bin/env python3
"""GH-1894 manual smoke (no new registered suite, GH-831): --propose-groups and the opt-in --build.

Usage: smoke.py <harness checkout at the commit under test> <base commit for red/compat controls>
Runs in disposable fixtures under $TMPDIR: a bare origin cloned from the harness (real githooks, validate.sh,
gate_receipt.py, PDDA), refs/pull/N/head refs, a primary and a `gh` stand-in (gh_stub.py) that logs every call.
Writes smoke-output.txt and provenance.jsonl next to this file; exit 0 only when every case passes."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
H = Path(sys.argv[1]).resolve()
BASE = sys.argv[2]
SCRIPT = H / "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py"
STUB = HERE / "gh_stub.py"
T = Path(tempfile.mkdtemp(prefix="gh1894-smoke-"))
OUT = open(HERE / "smoke-output.txt", "w")
PROV = open(HERE / "provenance.jsonl", "w")
RESULTS = []
CLOSER = re.compile(r"\b(?:close[sd]?|fix(?:es|ed)?|resolve[sd]?):?[ \t]+(?:(?P<q>[\w.-]+/[\w.-]+)?#|https://github\.com/"
                    r"(?P<u>[\w.-]+/[\w.-]+)/issues/)(?P<n>[0-9]+)\b", re.I)


def say(msg=""):
    print(msg)
    OUT.write(msg + "\n")
    OUT.flush()


def sh(cmd, cwd=None, env=None, check=True):
    r = subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=env, capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(f"{cmd} failed: {r.stderr[-400:]}")
    return r


def check(case, cond, detail):
    RESULTS.append((case, bool(cond), detail))
    say(f"  [{'PASS' if cond else 'FAIL'}] {case}: {detail}")
    PROV.write(json.dumps({"case": case, "ok": bool(cond), "detail": detail}) + "\n")
    PROV.flush()


class Fixture:
    def __init__(self, name):
        self.root = T / name
        self.root.mkdir()
        self.origin = self.root / "origin.git"
        head = sh(["git", "-C", str(H), "rev-parse", "HEAD"]).stdout.strip()
        sh(["git", "clone", "--quiet", "--bare", str(H), str(self.origin)])
        sh(["git", "-C", str(self.origin), "update-ref", "refs/heads/development", head])
        self.work = self.root / "work"
        sh(["git", "clone", "--quiet", "--branch", "development", str(self.origin), str(self.work)])
        for k, v in (("user.name", "smoke"), ("user.email", "smoke@local"), ("commit.gpgsign", "false")):
            sh(["git", "-C", str(self.work), "config", k, v])
        (self.work / "src").mkdir(exist_ok=True)
        for f in ("a.txt", "b.txt"):
            (self.work / "src" / f).write_text("".join(f"{f} line {i}\n" for i in range(1, 11)))
        sh(["git", "-C", str(self.work), "add", "src"])
        sh(["git", "-C", str(self.work), "commit", "-qm", "smoke seed"])
        sh(["git", "-C", str(self.work), "push", "-q", "origin", "HEAD:refs/heads/development"])
        self.primary = self.clone_primary("primary")
        self.state = self.root / "gh-state.json"
        self.log = self.root / "gh-calls.jsonl"
        self.log.write_text("")
        self.data = {"repo": "HiQS-Labs/XYZ-forge", "origin": str(self.origin), "prs": {}, "closes": {},
                     "mutations": [], "created": [], "list_calls": 0}
        self.save()
        self.k = 0

    def clone_primary(self, name):
        p = self.root / name
        sh(["git", "clone", "--quiet", "--branch", "development", str(self.origin), str(p)])
        return p

    def save(self):
        self.state.write_text(json.dumps(self.data, indent=1))

    def load(self):
        self.data = json.loads(self.state.read_text())
        return self.data

    def base(self):
        return sh(["git", "-C", str(self.origin), "rev-parse", "refs/heads/development"]).stdout.strip()

    def pr(self, n, edits, title=None, body="", draft=False, push_ref=True, closes=()):
        w = self.work
        sh(["git", "-C", str(w), "fetch", "-q", "origin"])
        sh(["git", "-C", str(w), "checkout", "-q", "-B", f"pr-{n}", "origin/development"])
        for path, fn in edits.items():
            f = w / path
            f.parent.mkdir(parents=True, exist_ok=True)
            old = f.read_text() if f.exists() else ""
            f.write_text(fn(old))
            sh(["git", "-C", str(w), "add", path])
        sh(["git", "-C", str(w), "commit", "-qm", f"smoke PR {n}"])
        head = sh(["git", "-C", str(w), "rev-parse", "HEAD"]).stdout.strip()
        sh(["git", "-C", str(w), "push", "-q", "origin", f"HEAD:refs/heads/pr-{n}"])
        if push_ref:
            sh(["git", "-C", str(w), "push", "-q", "origin", f"HEAD:refs/pull/{n}/head"])
        files = sh(["git", "-C", str(w), "diff", "--name-only", "origin/development...HEAD"]).stdout.split()
        self.k += 1
        self.load()
        self.data["prs"][str(n)] = {"title": title or f"smoke PR {n}", "headRefName": f"pr-{n}", "headRefOid": head,
                                    "baseRefName": "development", "isDraft": draft, "labels": [], "mergeable": "MERGEABLE",
                                    "statusCheckRollup": [], "body": body, "files": [{"path": p} for p in files],
                                    "createdAt": f"2026-12-08T00:{self.k:02d}:00Z",
                                    "url": f"https://github.com/HiQS-Labs/XYZ-forge/pull/{n}", "isCrossRepository": False}
        if closes:
            self.data["closes"][str(n)] = list(closes)
        self.save()
        return head

    def head(self, n):
        return self.load()["prs"][str(n)]["headRefOid"]

    def run(self, *args, script=SCRIPT, primary=None, env_extra=None, cmd=None):
        env = {k: v for k, v in os.environ.items() if k not in ("XYZ_ATTEMPT_CONTEXT", "XYZ_SKIP_PREPUSH")}
        env.update(MERGE_CLEANUP_GH_BIN=str(STUB), GH_STUB_STATE=str(self.state), GH_STUB_LOG=str(self.log))
        env.update(env_extra or {})
        cmd = cmd or [sys.executable, str(script), "--primary", str(primary or self.primary), *args]
        before = len(self.calls())
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=3600)
        out = r.stdout + r.stderr
        say(f"$ {' '.join(cmd[1:])}\n  -> exit {r.returncode} in {time.time() - t0:.0f}s")
        for line in out.strip().splitlines()[-25:]:
            say(f"  | {line}")
        return r.returncode, out, self.calls()[before:]

    def calls(self):
        return [json.loads(l) for l in self.log.read_text().splitlines() if l.strip()]

    def refs(self):
        return sh(["git", "-C", str(self.origin), "for-each-ref", "--format=%(refname) %(objectname)"]).stdout

    def ref(self, name):
        r = sh(["git", "-C", str(self.origin), "rev-parse", "-q", "--verify", name], check=False)
        return r.stdout.strip() if r.returncode == 0 else ""

    def policy(self, extra):
        base = {"preserve_commit_history": True,
                "qualification": {"full_suite": "promotion",
                                  "sweep_command": "gh workflow run wave-reconcile.yml --ref development"}}
        base.update(extra)
        (self.primary / ".merge-cleanup.json").write_text(json.dumps(base, indent=2) + "\n")

    def reset(self, **flags):
        self.load()
        self.data.update(mutations=[], list_calls=0, fail_create_once=False, create_failed=False, create_empty=False)
        self.data.update(flags)
        self.save()

    def fold(self, slug, order, pins):
        """Independent recomputation of the deterministic candidate (same identity, date, message, parents)."""
        scratch = self.root / f"fold-{slug}"
        if not scratch.exists():
            sh(["git", "clone", "--quiet", str(self.origin), str(scratch)])
        sh(["git", "-C", str(scratch), "fetch", "-q", "origin", "+refs/pull/*:refs/pull/*", "development"])
        base = sh(["git", "-C", str(scratch), "rev-parse", "origin/development"]).stdout.strip()
        ct = sh(["git", "-C", str(scratch), "show", "-s", "--format=%ct", base]).stdout.strip()
        env = dict(os.environ, GIT_AUTHOR_NAME="merge-cleanup", GIT_AUTHOR_EMAIL="merge-cleanup@local",
                   GIT_COMMITTER_NAME="merge-cleanup", GIT_COMMITTER_EMAIL="merge-cleanup@local",
                   GIT_AUTHOR_DATE=f"@{ct} +0000", GIT_COMMITTER_DATE=f"@{ct} +0000")
        cur = base
        for n in order:
            tree = sh(["git", "-C", str(scratch), "merge-tree", "--write-tree", cur, pins[n]]).stdout.split()[0]
            cur = sh(["git", "-C", str(scratch), "commit-tree", tree, "-p", cur, "-p", pins[n], "-m",
                      f"Merge PR #{n} into group/{slug}"], env=env).stdout.strip()
        return scratch, base, cur


def mutating(calls):
    bad = {"create", "edit", "comment", "merge", "label", "close", "reopen", "review"}
    return [c for c in calls if len(c) > 1 and c[1] in bad]


def build_args(f, nums, slug, reason="smoke group", closes="none", extra=()):
    return ["--prs", ",".join(f"{n}@{f.head(n)}" for n in nums), "--landing-plan", "group", "--landing-reason", reason,
            "--build", "--closes", closes, "--group-name", slug, "--execute", *extra]


def line_insert(at, text):
    def fn(old):
        lines = old.splitlines(keepends=True)
        lines.insert(at, text + "\n")
        return "".join(lines)
    return fn


def replace_line(idx, text):
    def fn(old):
        lines = old.splitlines(keepends=True)
        lines[idx] = text + "\n"
        return "".join(lines)
    return fn


def new_file(text):
    return lambda old: text


def main():
    say(f"GH-1894 smoke — harness {H} @ {sh(['git', '-C', str(H), 'rev-parse', 'HEAD']).stdout.strip()}; base control {BASE}")
    say(f"fixtures under {T}")
    basetree = T / "basetree"
    sh(["git", "clone", "--quiet", "--no-checkout", str(H), str(basetree)])
    sh(["git", "-C", str(basetree), "checkout", "-q", BASE])
    base_script = basetree / "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py"
    empty = T / "empty"
    empty.mkdir()

    # ---------------- proposals fixture ----------------
    say("\n== A/A2/B/K/I: proposals fixture")
    p = Fixture("proposals")
    led = lambda at, tag: {"releases.sql": line_insert(at, f"-- smoke {tag}"), "CHANGELOG.md": line_insert(at, f"<!-- smoke {tag} -->")}
    p.pr(101, {"src/a.txt": replace_line(1, "a X"), **led(20, "X")})
    p.pr(102, {"src/a.txt": replace_line(7, "a Y"), "src/b.txt": replace_line(2, "b Y"), **led(40, "Y")})
    p.pr(103, {"src/b.txt": replace_line(2, "b Z"), **led(60, "Z")})
    p.pr(104, led(80, "W"))
    p.pr(106, {"docs/smoke-draft.md": new_file("draft\n")}, draft=True)
    p.pr(105, {"docs/smoke-v.md": new_file("v\n"), **led(100, "V")}, body="Depends on #106")
    refs0, status0 = p.refs(), sh(["git", "-C", str(p.primary), "status", "--porcelain"]).stdout
    tick0 = sorted(str(x.relative_to(p.primary)) for x in (p.primary / ".tick").rglob("*")) if (p.primary / ".tick").exists() else []
    rc, out, calls = p.run("--propose-groups")
    check("A exit", rc == 0, f"exit {rc}")
    check("A group", re.search(r"Group 1: #101 @ \w+, #102 @ \w+ — folds clean", out) and "Group 2" not in out,
          "exactly one group {#101, #102} in that order")
    check("A held", re.search(r"Held: #103 — conflicts with #102 \(src/b\.txt\)", out), "#103 held with src/b.txt")
    check("A direct", re.search(r"Direct \(no coupling, land on their own\): #104$", out, re.M),
          "#104 direct (ledger files alone do not couple)")
    check("A build cmd", "--landing-plan group" in out and "--build" in out and f"101@{p.head(101)}" in out,
          "group lists the pinned build command")
    check("A2 waiting", re.search(r"Waiting: #105 — hard-depends on #106 \(not eligible: is a draft\)", out),
          "#105 waits on draft #106, never grouped")
    refs1, status1 = p.refs(), sh(["git", "-C", str(p.primary), "status", "--porcelain"]).stdout
    tick1 = sorted(str(x.relative_to(p.primary)) for x in (p.primary / ".tick").rglob("*")) if (p.primary / ".tick").exists() else []
    check("B refs", refs0 == refs1, "origin refs unchanged")
    check("B primary", status0 == status1 and tick0 == tick1, f"primary status and .tick unchanged ({len(tick1)} entries)")
    check("B calls", calls and not mutating(calls) and all(c[:2] in (["pr", "list"], ["pr", "view"]) or c[:1] == ["--version"] for c in calls),
          f"{len(calls)} gh calls, all reads: {sorted({' '.join(c[:2]) for c in calls})}")
    rc, out, _ = p.run("--propose-groups", script=base_script)
    check("A red control", rc == 2 and "unrecognized arguments: --propose-groups" in out, f"base script exit {rc}")
    # K
    rc_new, out_new, _ = p.run("--show-merge-policy")
    rc_old, out_old, _ = p.run("--show-merge-policy", script=base_script)
    check("K show policy", rc_new == rc_old == 0 and out_new == out_old, "same JSON as the base script")
    rc, out, calls = p.run("--propose-groups", "--show-merge-policy")
    check("K propose+policy", rc == 2 and not calls and "--propose-groups is read-only" in out, f"exit {rc}, {len(calls)} gh calls")
    rc, out, calls = p.run(*build_args(p, [101, 102], "k"), "--show-merge-policy")
    check("K build+policy", rc == 2 and not calls and "--build is its own mode" in out, f"exit {rc}, {len(calls)} gh calls")
    # I: compatibility of the existing paths
    norm = lambda s: re.sub(r"(/[\w.+-]+)*/(merge-cleanup-|gh1894-smoke-|merge-batch-)[\w-]+", "<tmp>",
                            re.sub(r"\d{8}T\d{6}Z|\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z|\b\d+(\.\d+)?s\b", "<t>", s))
    pa, pb = p.clone_primary("primary-i-new"), p.clone_primary("primary-i-old")
    _, o_new, _ = p.run("--prs", "101,104", "--root", str(empty), primary=pa)
    _, o_old, _ = p.run("--prs", "101,104", "--root", str(empty), primary=pb, script=base_script)
    check("I two-PR dry run", norm(o_new).replace(pa.name, "<P>") == norm(o_old).replace(pb.name, "<P>"),
          "same output as the base script (normalised)")
    pins3 = ",".join(f"{n}@{p.head(n)}" for n in (101, 102, 104))
    grp = ["--prs", pins3, "--landing-plan", "group", "--landing-reason", "smoke compat", "--closes", "none",
           "--execute", "--root", str(empty)]
    pa, pb = p.clone_primary("primary-g-new"), p.clone_primary("primary-g-old")
    rn, o_new, _ = p.run(*grp, primary=pa)
    ro, o_old, _ = p.run(*grp, primary=pb, script=base_script)
    check("I group checklist", rn == ro and norm(o_new).replace(pa.name, "<P>") == norm(o_old).replace(pb.name, "<P>"),
          f"exit {rn}/{ro}; same output as the base script (normalised)")
    # A4: a hard-dependency cycle is never grouped
    p.pr(108, {"src/a.txt": replace_line(4, "a C1")}, body="Depends on #109")
    p.pr(109, {"src/a.txt": replace_line(5, "a C2")}, body="Depends on #108")
    rc, out, _ = p.run("--propose-groups")
    check("A4 cycle", rc == 0 and "#108 is in a hard-dependency cycle" in out and "#109 is in a hard-dependency cycle" in out
          and not re.search(r"Group \d+:.*#10[89]", out), "cycle members listed not eligible, never grouped")
    # A3 last: a missing pull ref makes the forecast incomplete
    p.pr(107, {"docs/smoke-missing.md": new_file("m\n")}, push_ref=False)
    rc, out, _ = p.run("--propose-groups")
    check("A3 incomplete", rc == 0 and "Groups: none" in out and "Incomplete, no groups proposed" in out and "#107" in out,
          "no groups, incomplete reason names #107")

    # ---------------- build fixture ----------------
    say("\n== C/C2/C3/D/E/F/G/H/J: build fixture")
    f = Fixture("build")
    doc = lambda name, text: {f"docs/{name}": new_file(text)}
    f.pr(201, doc("smoke-a.md", "# Smoke A\n\nalpha\n"))
    f.pr(202, doc("smoke-b.md", "# Smoke B\n\nbeta\n"))
    f.pr(203, doc("smoke-c.md", "# Smoke C\n\ngamma\n"), title="Fixes #777")
    f.pr(204, {"ROADMAP.md": new_file("# Roadmap\n\n- [ ] smoke task checkbox (PDDA blocks task checkboxes in ROADMAP)\n")})
    f.pr(205, doc("smoke-a.md", "# Smoke A prime\n\nconflicting alpha\n"))
    f.pr(206, doc("smoke-d.md", "# Smoke D\n\ndelta\n"), closes=[42])
    f.pr(211, doc("smoke-e.md", "# Smoke E\n"))
    f.pr(212, doc("smoke-f.md", "# Smoke F\n"), body="Depends on #211")
    f.pr(213, doc("smoke-g.md", "# Smoke G\n"))
    f.pr(214, doc("smoke-f2.md", "# Smoke F2\n"))
    f.pr(221, doc("smoke-h.md", "# Smoke H\n"), body="Depends on #222")
    f.pr(222, doc("smoke-i.md", "# Smoke I\n"))
    f.pr(223, doc("smoke-j.md", "# Smoke J\n"), body="Depends on #224")
    f.pr(224, doc("smoke-k.md", "# Smoke K\n"))
    f.pr(215, doc("smoke-l.md", "# Smoke L\n"), body="Depends on #216")
    f.pr(216, doc("smoke-m.md", "# Smoke M\n"), body="Depends on #215")
    f.pr(225, doc("smoke-n.md", "# Smoke N\n"))
    f.pr(226, doc("smoke-o.md", "# Smoke O\n"))
    receipts = lambda: sorted(x.name for x in (f.primary / ".tick").rglob("group-*.json")) if (f.primary / ".tick").exists() else []
    batches = lambda: sorted(x.name for x in (f.primary / ".tick").rglob("batch-*")) if (f.primary / ".tick").exists() else []
    creates = lambda calls: [c for c in calls if c[:2] == ["pr", "create"]]

    # C: no opt-in, and a string "true"
    f.policy({})
    refs0 = f.refs()
    rc, out, calls = f.run(*build_args(f, [201, 202], "c"))
    check("C no opt-in", rc == 2 and "group_build" in out and not creates(calls) and f.refs() == refs0 and not batches(),
          f"exit {rc}; names group_build; no ref, no pr create, no batch")
    f.policy({"group_build": "true"})
    rc, out, calls = f.run(*build_args(f, [201, 202], "c"))
    check("C string true", rc == 2 and "group_build must be a JSON boolean" in out and not calls, f"exit {rc}")
    f.policy({"group_build": True})
    # C2: dispatch refusals before any clone
    for label, args in (("one PR", build_args(f, [201], "c2")),
                        ("with --resume", build_args(f, [201, 202], "c2", extra=("--resume",))),
                        ("no --landing-plan", [a for a in build_args(f, [201, 202], "c2") if a not in ("--landing-plan", "group")])):
        rc, out, calls = f.run(*args)
        check(f"C2 {label}", rc == 2 and not calls and f.refs() == refs0 and ("--build is its own mode" in out or "--build needs" in out), f"exit {rc}, {len(calls)} gh calls")
    # C3: omitted prerequisite, and one that appears at the live re-read
    f.reset()
    rc, out, calls = f.run(*build_args(f, [212, 213], "c3"))
    check("C3 prerequisite", rc == 2 and "#212 hard-depends on #211" in out and "Retained clone" not in out
          and f.refs() == refs0, f"exit {rc}; refused before any clone")
    f.reset(mutations=[{"after_list": 1, "pr": 214, "set": {"body": "Depends on #211"}}])
    rc, out, calls = f.run(*build_args(f, [213, 214], "c3v"))
    check("C3 live", rc == 2 and "live veto" in out and "#214 hard-depends on #211" in out and not f.ref("refs/heads/group/c3v")
          and not creates(calls), f"exit {rc}; no ref, no pr create")
    # C4: a hard-dependency cycle refuses before any clone
    f.reset()
    rc, out, calls = f.run(*build_args(f, [215, 216], "c4"))
    check("C4 cycle", rc == 2 and "dependency cycle" in out and "Retained clone" not in out and not f.ref("refs/heads/group/c4"),
          f"exit {rc}; refused before any clone")
    # E: moved head at the live re-read
    f.reset(mutations=[{"after_list": 1, "pr": 202, "set": {"headRefOid": f.head(213)}}])
    rc, out, calls = f.run(*build_args(f, [201, 202], "e"))
    check("E moved head", rc == 2 and "live veto" in out and "#202 head moved" in out and not f.ref("refs/heads/group/e") and not creates(calls), f"exit {rc}; no ref, no pr create")
    # F: conflicting member
    f.reset()
    rc, out, calls = f.run(*build_args(f, [201, 205], "f"))
    check("F conflict", rc == 2 and "conflicts in the fold on docs/smoke-a.md" in out and not f.ref("refs/heads/group/f")
          and not creates(calls), f"exit {rc}")
    # J: closers
    rc, out, calls = f.run(*build_args(f, [201, 203], "j0", reason="Resolves #888"))
    check("J reason closer", rc == 2 and "closing keyword" in out and not calls, f"exit {rc}, refused before any call")
    # D: the build
    f.reset()
    rc, out, calls = f.run(*build_args(f, [201, 202], "d"))
    sha = f.ref("refs/heads/group/d")
    scratch, base, cand = f.fold("d", [201, 202], {201: f.head(201), 202: f.head(202)})
    sh(["git", "-C", str(scratch), "fetch", "-q", "origin", "group/d"])
    tree = lambda r: sh(["git", "-C", str(scratch), "rev-parse", f"{r}^{{tree}}"]).stdout.strip()
    anc = all(sh(["git", "-C", str(scratch), "merge-base", "--is-ancestor", f.head(n), sha], check=False).returncode == 0 for n in (201, 202))
    made = creates(calls)
    check("D exit", rc == 0 and sha and f"at {sha}" in out, f"exit {rc}; group/d at {sha[:10]}")
    check("D tree", sha and tree(sha) == tree(cand) and tree(sha) != tree(base) and sha == cand,
          "tree equals the independent fold, differs from base; SHA equals the recomputed candidate")
    check("D ancestry", anc, "every pin is an ancestor")
    check("D one PR", len(made) == 1 and "--base" in made[0] and made[0][made[0].index("--base") + 1] == "development"
          and made[0][made[0].index("--head") + 1] == "group/d", "exactly one pr create, base development, head group/d")
    body = f.load()["created"][-1]["body"]
    check("D body", all(f"#{n} at `{f.head(n)}`" in body for n in (201, 202)) and "Frozen base" in body,
          "body names every member with its pinned head")
    after = calls[calls.index(made[0]) + 1:] if made else []
    check("D read-back", any(c[:2] == ["pr", "list"] and "--head" in c for c in after), "PR read back by pr list --head")
    check("D gate ran", "pre-push" in out and ("documentation gate GREEN" in out or "gate GREEN" in out),
          "the real pre-push hook ran and passed")
    # D-red: gate refusal with XYZ_SKIP_PREPUSH inherited
    rc, out, calls = f.run(*build_args(f, [201, 204], "dred"), env_extra={"XYZ_SKIP_PREPUSH": "1"})
    check("D-red", rc == 2 and not f.ref("refs/heads/group/dred") and not creates(calls) and "RED" in out
          and "SKIPPED by XYZ_SKIP_PREPUSH" not in out, f"exit {rc}; hook ran (not skipped) and refused; no ref, no PR")
    m = re.search(r"Retained clone: (\S+)", out)
    if m:
        env = {k: v for k, v in os.environ.items() if k not in ("XYZ_ATTEMPT_CONTEXT", "XYZ_SKIP_PREPUSH")}
        r = subprocess.run(["git", "-C", m.group(1), "push", "origin", "HEAD:refs/heads/group/admission-control"],
                           capture_output=True, text=True, env=env)
        check("D admission control", r.returncode != 0 and "no attempt reservation" in (r.stderr + r.stdout)
              and not f.ref("refs/heads/group/admission-control"), f"push without XYZ_ATTEMPT_CONTEXT exit {r.returncode}")
    else:
        check("D admission control", False, "no retained clone named")
    # G: collision with an unrelated branch
    sh(["git", "-C", str(f.origin), "update-ref", "refs/heads/group/g", f.base()])
    n_create = len(creates(f.calls()))
    rc, out, calls = f.run(*build_args(f, [201, 202], "g"))
    check("G collision", rc == 3 and "without this tool's publication receipt" in out and f.ref("refs/heads/group/g") == f.base()
          and len(creates(f.calls())) == n_create, f"exit {rc}; ref unchanged; no pr create")
    # G2: the exact deterministic candidate on origin, but no receipt
    scratch, _, cand = f.fold("g2", [201, 204], {201: f.head(201), 204: f.head(204)})
    sh(["git", "-C", str(f.origin), "fetch", "-q", str(scratch), f"{cand}:refs/heads/group/g2"])
    rc, out, calls = f.run(*build_args(f, [201, 204], "g2"))
    check("G2 receiptless match", rc == 3 and "without this tool's publication receipt" in out and not creates(calls)
          and "delivered" not in out, f"exit {rc}; no pr create, no delivery")
    # H: partial (pr create fails once), then recovery after base/title/dependency changes
    f.reset(fail_create_once=True)
    rc, out, calls = f.run(*build_args(f, [221, 222], "h"))
    hsha = f.ref("refs/heads/group/h")
    rec = re.search(r"Recovery command: (.+)", out)
    check("H partial", rc == 3 and hsha and "group/h" in out and hsha in out and rec and receipts().count("group-h.json") == 1,
          f"exit {rc}; branch at {hsha[:10]}, recovery command printed, receipt written")
    subjects = sh(["git", "-C", str(f.origin), "log", "--first-parent", "--format=%s", "-2", hsha]).stdout.split("\n") if hsha else []
    order_ok = subjects[:2] == ["Merge PR #221 into group/h", "Merge PR #222 into group/h"]
    check("H order", order_ok, "fold followed the dependency (#222 before #221)")
    w = f.work
    sh(["git", "-C", str(w), "checkout", "-q", "-B", "advance", "origin/development"])
    (w / "docs" / "smoke-advance.md").write_text("advance\n")
    sh(["git", "-C", str(w), "add", "docs/smoke-advance.md"])
    sh(["git", "-C", str(w), "commit", "-qm", "advance development"])
    sh(["git", "-C", str(w), "push", "-q", "origin", "HEAD:refs/heads/development"])
    d = f.load()
    d["prs"]["221"]["title"] = "smoke PR 221 (retitled)"
    d["prs"]["221"]["body"] = ""
    f.data = d
    f.save()
    if rec:
        import shlex
        argv = shlex.split(rec.group(1))
        rc, out, calls = f.run(cmd=[sys.executable, str(SCRIPT), *argv[1:]])
        check("H recovery", rc == 0 and f.ref("refs/heads/group/h") == hsha and len(creates(calls)) == 1
              and "skipping the push" in out, f"exit {rc}; same SHA, push skipped, one pr create")
        # H5: the reused PR's text now closes an issue nobody confirmed -> exit 3, not delivered
        d = f.load()
        for c in d["created"]:
            if c["headRefName"] == "group/h":
                c["body"] += "\nCloses #999\n"
        f.data = d
        f.save()
        rc, out, calls = f.run(cmd=[sys.executable, str(SCRIPT), *argv[1:]])
        check("H5 reused PR closers", rc == 3 and "carries closing directives" in out and "hiqs-labs/xyz-forge#999" in out
              and not creates(calls) and "delivered" not in out, f"exit {rc}; edited PR body refused")
    # H2: reversed dependency at recovery
    f.reset(fail_create_once=True)
    rc, out, calls = f.run(*build_args(f, [223, 224], "h2"))
    rec = re.search(r"Recovery command: (.+)", out)
    check("H2 partial", rc == 3 and rec, f"exit {rc}")
    d = f.load()
    d["prs"]["223"]["body"] = ""
    d["prs"]["224"]["body"] = "Depends on #223"
    f.data = d
    f.save()
    if rec:
        import shlex
        n_create = len(creates(f.calls()))
        rc, out, calls = f.run(cmd=[sys.executable, str(SCRIPT), *shlex.split(rec.group(1))[1:]])
        check("H2 reversed", rc == 3 and "#224 now hard-depends on #223" in out and len(creates(f.calls())) == n_create,
              f"exit {rc}; names the prerequisite; pr create count unchanged")
    # H4: a member becomes held before recovery: exit 3 naming the published ref, never "not published"
    f.reset(fail_create_once=True)
    rc, out, calls = f.run(*build_args(f, [225, 226], "h4"))
    h4 = f.ref("refs/heads/group/h4")
    check("H4 partial", rc == 3 and h4, f"exit {rc}; group/h4 at {h4[:10]}")
    d = f.load()
    d["prs"]["225"]["labels"] = [{"name": "hold"}]
    f.data = d
    f.save()
    n_create = len(creates(f.calls()))
    rc, out, calls = f.run(*build_args(f, [225, 226], "h4"))
    check("H4 held at recovery", rc == 3 and h4 and f"refs/heads/group/h4 is at {h4}" in out and "carries a hold" in out
          and len(creates(f.calls())) == n_create, f"exit {rc}; names the published ref; no pr create")
    # H3: the push is rejected while a separate writer installs the identical candidate
    f.reset()
    scratch, _, cand = f.fold("h3", [201, 202], {201: f.head(201), 202: f.head(202)})
    sh(["git", "-C", str(f.origin), "fetch", "-q", str(scratch), f"{cand}:refs/hold/h3"])
    hook = f.origin / "hooks" / "pre-receive"
    hook.write_text("#!/bin/sh\nwhile read old new ref; do\n  if [ \"$ref\" = refs/heads/group/h3 ]; then\n"
                    f"    env -u GIT_QUARANTINE_PATH -u GIT_OBJECT_DIRECTORY -u GIT_ALTERNATE_OBJECT_DIRECTORIES git update-ref refs/heads/group/h3 {cand}\n"
                    "    echo 'fixture: rejected while another writer installed the same candidate' >&2; exit 1\n  fi\ndone\nexit 0\n")
    hook.chmod(0o755)
    rc, out, calls = f.run(*build_args(f, [201, 202], "h3"))
    check("H3 matching ref", rc == 3 and "matching ref without a successful gated push" in out and "group-h3.json" not in receipts()
          and not creates(calls), f"exit {rc}; no receipt, no pr create")
    hook.unlink()
    # H3b: pr create succeeds with empty output
    f.reset(create_empty=True)
    rc, out, calls = f.run(*build_args(f, [201, 202], "h3b"))
    check("H3b empty create output", rc == 0 and len(creates(calls)) == 1, f"exit {rc}; one PR found by read-back")
    # H3c: the ref cannot be read back after the push
    f.reset()
    moved = f.root / "origin.moved"
    post = f.origin / "hooks" / "post-receive"
    post.write_text(f"#!/bin/sh\nwhile read old new ref; do\n  [ \"$ref\" = refs/heads/group/h3c ] && mv '{f.origin}' '{moved}'\ndone\nexit 0\n")
    post.chmod(0o755)
    rc, out, calls = f.run(*build_args(f, [201, 202], "h3c"))
    if moved.exists():
        moved.rename(f.origin)
    (f.origin / "hooks" / "post-receive").unlink(missing_ok=True)
    check("H3c unreadable", rc == 3 and "publication unknown" in out and not creates(calls) and "group-h3c.json" not in receipts(), f"exit {rc}")
    # J: body closers on delivered builds
    f.reset()
    rc, out, calls = f.run(*build_args(f, [201, 203], "j"))
    body = f.load()["created"][-1]["body"] if rc == 0 else ""
    check("J none", rc == 0 and body and not CLOSER.findall(f.data["created"][-1]["title"] + "\n" + body),
          f"exit {rc}; zero closing directives (member titled 'Fixes #777')")
    rc, out, calls = f.run(*build_args(f, [201, 206], "j42", closes="42"))
    body = f.load()["created"][-1]["body"] if rc == 0 else ""
    found = {f"{(m['q'] or m['u'] or 'x').lower()}#{m['n']}" for m in CLOSER.finditer(body)}
    check("J 42", rc == 0 and found == {"hiqs-labs/xyz-forge#42"}, f"exit {rc}; directives {sorted(found)}")

    fails = [c for c, ok, _ in RESULTS if not ok]
    say(f"\nSUMMARY: {len(RESULTS) - len(fails)}/{len(RESULTS)} passed" + (f"; FAILED: {', '.join(fails)}" if fails else ""))
    if not fails:
        shutil.rmtree(T, ignore_errors=True)
    else:
        say(f"fixtures retained at {T}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
