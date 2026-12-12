#!/usr/bin/env python3
"""GH-1714 evidence, A1 to A6, one script. Read-only toward GitHub (A1, A2 and A3's live bundle read it) and toward
the task clone's tree. Small text receipts (login and machine paths redacted) go to the evidence folder; bundles,
captures and scripted fixtures stay in scratch."""
import copy, hashlib, json, os, re, runpy, shlex, shutil, subprocess, sys
from pathlib import Path

T, W, BASE, OUT = (Path(x) for x in sys.argv[1:5])
TESTED = sys.argv[5]
R = T / "skills/1-hourly/kickstart/scripts/build_queue.py"
E19 = T / "TESTS-RESULTS/2026-11-19+GH-1527/inputs"
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
OWNER = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True).stdout.strip()
HOME = os.path.expanduser("~")
EM = "\u2014"
REC_TITLES = {
    1609: f"Flywheel arc daily ledger {EM} 2026-11-26 {EM} Prove admission", 1610: f"Flywheel arc daily ledger {EM} 2026-11-27 {EM} Prove continuation",
    1611: f"Flywheel arc daily ledger {EM} 2026-11-28 {EM} Prove checkpoint recovery", 1616: "High-value automation fix candidates",
    1634: "Merge sequence 2026-11-26: #1629, #1632, #1628",
    1657: f"Flywheel arc {EM} engineering batch {EM} #1653, #1646, #1656, #1664 before the live runs",
    1658: f"Flywheel arc {EM} Run A {EM} accounting, admission, resume and landing (OL-13/10/15/16/17)",
    1659: f"Flywheel arc {EM} Run B {EM} raw-goal-to-delivery qualification with measured supervision (OL-18/19)",
    1695: f"Flywheel arc {EM} Day 6 {EM} Run C: OL-13 / OL-16 / OL-17 live qualification on XYZ-forge"}
RECORDS = sorted(REC_TITLES)
WORK_TITLES = [f"Flywheel arc {EM} add a checkpoint recovery command", f"Flywheel arc {EM} fix the checkpoint journal replay after rebase",
               "Merge sequence 2026-11-26: fix merge ordering", "jog: implement the shortlisted fix candidates",
               "conveyor: deduplicate stale fix candidates", "jog: sync the daily ledger after landing"]
L, V = [], {}
def say(s=""): print(s); L.append(s)
def red(s): return s.replace(OWNER, "<owner>").replace(str(T), "<clone>").replace(str(W), "<scratch>").replace(HOME, "<home>")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, env=ENV)
    return r.returncode, r.stdout + r.stderr
def wipe(p):
    if p.is_dir(): shutil.rmtree(p)
    elif p.exists(): p.unlink()
def fresh(p): wipe(p); p.mkdir(parents=True); return p
def nums(text, prefix):
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("## "): on = line.startswith(prefix); continue
        if on: out += [int(x) for x in re.findall(r"#(\d+)", line)]
    return out
def needs(text):     # the leading number of each parked bullet only; titles can quote other issue numbers
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("## "): on = line.startswith("## Needs the operator"); continue
        m = re.match(r"- (?:PR )?#(\d+) ", line) if on else None
        if m: out.append(int(m.group(1)))
    return out
def not_queued(text): return nums(text, "## Not queued")
def reason_of(text, n):
    for line in text.splitlines():
        m = re.match(r"- (?:PR )?#(\d+) .*?: ((?:unclassified|operator decision|held|owned by).*?)$", line)
        if m and int(m.group(1)) == n: return m.group(2).strip()
    return ""
def line_for(text, n): return next((l for l in text.splitlines() if re.match(rf"(?:- |\d+\. )(?:PR )?#{n} ", l)), "")
def rest(text, moved):     # the whole output minus the moved bullets and the one Not-queued listing line
    out, skip = [], False
    for line in text.splitlines():
        if line.startswith("## "): skip = line.startswith("## Not queued")
        m = re.match(r"- (?:PR )?#(\d+)", line)
        if skip or (m and int(m.group(1)) in moved): continue
        out.append(line)
    return out
def replay_cmd(cap): return shlex.split(json.loads((cap / "replay.json").read_text())["replay_command"])
def both(cap, tag):
    cmd = replay_cmd(cap)
    rb, ob = run(["python3", BASE, *cmd[2:], "--out", W / f"{tag}-base.md"], cwd=T)
    rc, oc = run([*cmd, "--out", W / f"{tag}-cand.md"], cwd=T)
    rd = lambda p: p.read_text() if p.exists() else ""
    return rb, rc, rd(W / f"{tag}-base.md"), rd(W / f"{tag}-cand.md"), ob, oc
def iss(n, title, body="", state="OPEN"):
    return {"number": n, "title": title, "labels": [], "body": body, "createdAt": "2026-11-18T00:00:00Z", "comments": [], "state": state}
def bundle(name, extra):
    d = fresh(W / f"b-{name}")
    for f in ("pr_minder.json", "pr_meta.json"): shutil.copy(E19 / f, d / f)
    (d / "issues.json").write_text(json.dumps(json.loads((E19 / "issues.json").read_text()) + extra))
    (d / "replay.json").write_text(json.dumps({"replay_command": " ".join(shlex.quote(c) for c in [
        "python3", str(R), "--as-of", "2026-11-19", "--since-days", "14", "--owner", OWNER, "--repo-slug", "HiQS-Labs/XYZ-forge",
        "--other-session", "1400,1418", "--needs-operator", "1435,1427", "--prs-json", str(d / "pr_minder.json"),
        "--pr-meta-json", str(d / "pr_meta.json"), "--issues-json", str(d / "issues.json")])}))
    return d
def pr(n):
    return {"pr": n, "title": f"fix: thing {n}", "draft": False, "held": None, "has_owned_comment": False, "owned_comment_maybe": False,
            "own_commits": [], "own_commits_truncated": False, "diff_size": "1 file, +1/-0", "unknown": False, "since": "2026-11-29T00:00:00+00:00",
            "age": 0.5, "conflicting": False, "failing": [], "behind": False, "inherited_hold": None, "drift": None, "own_rung": "A", "rung": "A", "plan": ""}
def meta(n): return {"number": n, "author": {"login": "o"}, "title": f"fix: thing {n}", "body": "Closes #903", "mergeable": "MERGEABLE"}
def scripted(name, issues, pr_rows, metas, views, during_issue_fetch=None, cap_mode=None, cap_path=None):
    """A live run with its reads stubbed in-process. during_issue_fetch() runs while the issue list is fetched."""
    ns = runpy.run_path(str(R), run_name="not_main")
    g = ns["main"].__globals__
    calls = iter(views)
    def run_json(argv, cwd):
        j = " ".join(argv)
        if "pr_minder.py" in j: return copy.deepcopy(pr_rows)
        if argv[:3] == ["gh", "pr", "list"]: return copy.deepcopy(metas)
        if argv[:3] == ["gh", "issue", "list"]:
            if during_issue_fetch: during_issue_fetch()
            return copy.deepcopy(issues)
        raise SystemExit("unexpected live read: " + j)
    g["run_json"] = run_json
    g["_gh_view_issue"] = lambda num, root: next(calls)
    cap, out = cap_path or (W / f"fx-{name}-cap"), W / f"fx-{name}-live.md"
    wipe(cap); out.unlink(missing_ok=True)
    if cap_mode:
        cap.mkdir(parents=True); cap.chmod(cap_mode)
    sys.argv = ["build_queue.py", "--repo-root", str(T), "--owner", "o", "--repo-slug", "x/y", "--as-of", "2026-11-29",
                "--daily-goals", "900", "--out", str(out), "--save-inputs", str(cap)]
    try:
        rc = ns["main"]() or 0
    except SystemExit as e:
        rc = e.code if isinstance(e.code, int) else 1
    return rc, (out.read_text() if out.exists() else ""), cap
def replay_from(cap, out):
    rc, o = run([*replay_cmd(cap), "--out", out], cwd=T)
    return rc, (out.read_text() if out.exists() else ""), o
def run_text(cmd, out):
    if out.exists(): out.unlink()
    rc, o = run([*cmd, "--out", out], cwd=T)
    return rc, (out.read_text() if out.exists() else ""), o
def copy_capture(src, name):
    d = fresh(W / f"fx-{name}"); shutil.copytree(src, d, dirs_exist_ok=True)
    return d, [c.replace(str(src), str(d)) for c in replay_cmd(src)]
def refused_replay(rc, text, o, what): return rc != 0 and text == "" and what in o
OUT.mkdir(parents=True, exist_ok=True)

# ---------- A1 ----------
say(f"GH-1714 evidence. Tested revision {TESTED}. The login and machine paths are redacted; captures stay in scratch.")
say("\nA1  base router against candidate on the frozen 2026-11-19 inputs, committed arguments")
args = ["--repo-root", T, "--as-of", "2026-11-19", "--owner", OWNER, "--repo-slug", "HiQS-Labs/XYZ-forge", "--other-session", "1400,1418",
        "--needs-operator", "1435,1427", "--prs-json", E19 / "pr_minder.json", "--pr-meta-json", E19 / "pr_meta.json", "--issues-json", E19 / "issues.json"]
rb, ob = run(["python3", BASE, *args, "--out", W / "a1-base.md"], cwd=T)
rc, oc = run(["python3", R, *args, "--out", W / "a1-candidate.md"], cwd=T)
same = rb == rc == 0 and (W / "a1-base.md").read_bytes() == (W / "a1-candidate.md").read_bytes()
nb, nc = runpy.run_path(str(BASE), run_name="not_main"), runpy.run_path(str(R), run_name="not_main")
hist = [i["title"] for i in json.loads((E19 / "issues.json").read_text())]
mb, mc = [t for t in hist if nb["OUT_OF_SCOPE"].search(t)], [t for t in hist if nc["OUT_OF_SCOPE"].search(t)]
hr, _ = run(["cmp", "-s", W / "a1-base.md", T / "TESTS-RESULTS/2026-11-19+GH-1527/queue-replay-1.md"])
V["A1 nothing else moved"] = "pass" if same and mb == mc else "FAIL"
say(f"    base rc={rb}, candidate rc={rc}; cmp: {'IDENTICAL' if same else 'DIFFERENT'}; sha256 prefix of each output: {sha(W / 'a1-base.md')[:16]} {sha(W / 'a1-candidate.md')[:16]}")
say(f"    Not-queued matches among the 53 historical titles: base {len(mb)}, candidate {len(mc)}, same titles: {mb == mc}")
say(f"    base against the committed 2026-11-19 replay: cmp rc={hr} (1 = differs; that file is historical evidence only)")
say(f"    A1 verdict: {V['A1 nothing else moved']}")

# ---------- A2 ----------
say("\nA2  live runs with --save-inputs, then a replay from each capture")
def repo_state():
    g = lambda *a: subprocess.run(["git", "-C", str(T), *a], capture_output=True, text=True).stdout
    fh = T / ".git/FETCH_HEAD"
    return g("rev-parse", "HEAD").strip(), len(g("status", "--porcelain").splitlines()), hashlib.sha256(g("for-each-ref").encode()).hexdigest()[:16], fh.stat().st_mtime_ns if fh.exists() else None
before = repo_state()
caps = {}
for name, extra in (("unscoped", []), ("scoped", ["--daily-goals", "1695"])):
    cap, live = W / f"cap-{name}", W / f"live-{name}.md"
    wipe(cap); live.unlink(missing_ok=True)
    rc, o = run(["python3", R, "--repo-root", T, *extra, "--out", live, "--save-inputs", cap], cwd=T)
    if rc != 0:
        say(f"    {name}: live rc={rc}: {o.strip()[-200:]}"); caps[name] = None; continue
    files = sorted(f.name for f in cap.iterdir())
    rc2, rep, o2 = replay_from(cap, W / f"replay-{name}.md")
    ident = rc2 == 0 and bool(rep) and rep == live.read_text()
    lk = json.loads((cap / "lookups.json").read_text()) if (cap / "lookups.json").exists() else []
    caps[name] = (cap, files, ident)
    say(f"    {name}: live rc={rc}; capture files {len(files)}: {', '.join(files)}; replay rc={rc2}; cmp: {'IDENTICAL' if ident else 'DIFFERENT'}")
    if lk: say(f"    {name}: lookup log, in call order: " + ", ".join(f"{e['step']} #{e['number']} -> {'row' if e['row'] else 'FAILED'}" for e in lk))
after = repo_state()
EXP = {"unscoped": ["issues.json", "pr_meta.json", "pr_minder.json", "replay.json"],
       "scoped": ["daily_goals.json", "issues.json", "lookups.json", "pr_meta.json", "pr_minder.json", "replay.json"]}
exact = all(caps.get(n) and caps[n][2] and caps[n][1] == EXP[n] for n in EXP)
say(f"    each capture replays byte-identically and holds exactly its expected files: {exact}")
V["A2 the capture replays"] = "pass" if exact and before == after else "FAIL"
say(f"    repository untouched (HEAD, status, refs, FETCH_HEAD): {before == after}")
say(f"    A2 verdict: {V['A2 the capture replays']}")

# ---------- A3 ----------
say("\nA3  which issue IDs move, base router against candidate")
def titles_in(cap): return {i["number"]: i["title"] for i in json.loads((cap / "issues.json").read_text())}
def moves(cap, tag, expected):
    rb, rc, tb, tc, ob, oc = both(cap, tag)
    left, gained = sorted(set(needs(tb)) - set(needs(tc))), sorted(set(not_queued(tc)) - set(not_queued(tb)))
    prior_ok = all(reason_of(tb, n).startswith("unclassified") for n in left)
    same_rest = rest(tb, left) == rest(tc, left)
    altered = re.sub(r"(?m)^\d+\. .*$", "1. altered queue entry", tc, count=1)   # the checker's own red control
    detect = rest(tb, left) != rest(altered, left)
    kept_queue = set(not_queued(tc)) == set(not_queued(tb)) | set(expected)
    ok = rb == rc == 0 and left == gained == sorted(expected) and prior_ok and same_rest and detect and kept_queue
    tt = titles_in(cap)
    say(f"    {tag}: moved {len(left)}: " + ", ".join(f"#{n}" for n in left))
    for n in left: say(f"      #{n} {tt.get(n, '')}")
    say(f"    {tag}: each moved line was 'unclassified' before: {prior_ok}; entered Not-queued: {gained == left}; the rest of both outputs identical, "
        f"one altered queue line is detected by the same comparison: {detect}; no existing Not-queued ID lost: {kept_queue}; verdict: {'pass' if ok else 'FAIL'}")
    return ok
cap = caps["unscoped"][0]
NEW = re.compile(r"^flywheel arc (?:daily ledger \u2014 \d{4}-\d{2}-\d{2} \u2014 |\u2014 (?:engineering batch \u2014 |run [a-z] \u2014 |day \d+ \u2014 run [a-z]: ))"
                   r"|^merge sequence \d{4}-\d{2}-\d{2}:\s+#\d+(?:,\s+#\d+)*$|^high-value automation fix candidates$", re.I)
expected = sorted(n for n, t in titles_in(cap).items() if NEW.search(t))   # every record-shaped title in the live bundle
say(f"    record-shaped titles in the live bundle: {len(expected)}; the nine of the plan are all present: {set(RECORDS) <= set(expected)}")
V["A3 live bundle"] = "pass" if set(RECORDS) <= set(expected) and moves(cap, "live-bundle", expected) else "FAIL"
V["A3 synthetic bundle"] = "pass" if moves(bundle("records", [iss(n, t) for n, t in REC_TITLES.items()]), "synthetic-bundle", RECORDS) else "FAIL"
say(f"    A3 verdict: live {V['A3 live bundle']}; synthetic {V['A3 synthetic bundle']}")

# ---------- A4 ----------
say("\nA4  red controls")
d = bundle("work", [iss(9500 + i, t) for i, t in enumerate(WORK_TITLES)])
rb, rc, tb, tc, ob, oc = both(d, "a4-work")
ids = list(range(9500, 9500 + len(WORK_TITLES)))
V["A4 work titles stay parked"] = "pass" if all(reason_of(tc, n).startswith("unclassified") for n in ids) and not set(ids) & set(not_queued(tc)) else "FAIL"
say(f"    six work titles: parked unclassified: {sum(reason_of(tc, n).startswith('unclassified') for n in ids)} of 6; filed Not queued: {sorted(set(ids) & set(not_queued(tc))) or 'none'}; verdict: {V['A4 work titles stay parked']}")
ledger = REC_TITLES[1609]
rb, rc, tb, tc, ob, oc = both(bundle("hold", [iss(9511, ledger, "HELD: review"), iss(9512, ledger)]), "a4-hold")
V["A4 hold beats the record rule"] = "pass" if reason_of(tc, 9511).startswith("held") and 9512 in not_queued(tc) and 9511 not in not_queued(tc) else "FAIL"
say(f"    the same ledger title twice: with a hold, #9511 is parked, reason '{reason_of(tc, 9511)}'; without, #9512 is in Not queued: {9512 in not_queued(tc)}; verdict: {V['A4 hold beats the record rule']}")
mut = dict(REC_TITLES); mut[1657] = WORK_TITLES[0]
rb, rc, tb, tc, ob, oc = both(bundle("mutation", [iss(n, t) for n, t in mut.items()]), "a4-mutation")
left = sorted(set(needs(tb)) - set(needs(tc)))
V["A4 mutation"] = "pass" if left == [n for n in RECORDS if n != 1657] and reason_of(tc, 1657).startswith("unclassified") else "FAIL"
say(f"    one record title changed into a work title: {len(left)} move (the other eight); that one stays parked unclassified: {reason_of(tc, 1657).startswith('unclassified')}; verdict: {V['A4 mutation']}")
refusals = {}
def refused(name, args, pre=None):
    target = W / f"ref-{name}"
    wipe(target)
    if pre: pre(target)
    snap = lambda: sorted(str(x.relative_to(target)) for x in target.rglob("*")) if target.exists() else None
    b = snap()
    rc, o = run(["python3", R, "--repo-root", T, *args], cwd=T)
    refusals[name] = rc != 0 and snap() == b and not (W / f"ref-{name}-out.md").exists()
    if not refusals[name]: print(f"      [debug {name}: rc={rc} before={b} after={snap()} out={(W / f'ref-{name}-out.md').exists()} tail={o.strip()[-160:]!r}]")
    return o.strip().splitlines()[-1][:120] if o.strip() else ""
say("    capture refusals, each before any fetch or write (message; refused and wrote nothing):")
say("      with a replay flag:  " + refused("replay-flag", ["--save-inputs", W / "ref-replay-flag", "--issues-json", caps["scoped"][0] / "issues.json"]) + f" [{refusals['replay-flag']}]")
say("      non-empty folder:    " + refused("nonempty", ["--save-inputs", W / "ref-nonempty"], pre=lambda p: (p.mkdir(parents=True), (p / "x").write_text("x"))) + f" [{refusals['nonempty']}]")
say("      --out is the folder: " + refused("out-is-folder", ["--out", W / "ref-out-is-folder", "--save-inputs", W / "ref-out-is-folder"]) + f" [{refusals['out-is-folder']}]")
say("      --out inside it:     " + refused("out-inside", ["--out", W / "ref-out-inside/q.md", "--save-inputs", W / "ref-out-inside"]) + f" [{refusals['out-inside']}]")
say("      --lookups-json live: " + refused("lookups-live", ["--lookups-json", caps["scoped"][0] / "lookups.json", "--out", W / "ref-lookups-live-out.md"]) + f" [{refusals['lookups-live']}]")
say("      stale .partial:      " + refused("stale-partial", ["--save-inputs", W / "ref-stale", "--out", W / "ref-stale-out.md"], pre=lambda p: (shutil.rmtree(p.with_name("ref-stale.partial"), ignore_errors=True), p.with_name("ref-stale.partial").mkdir(parents=True))) + f" [{refusals['stale-partial']}]")
V["A4 capture refusals"] = "pass" if all(refusals.values()) else "FAIL"
cs = caps["scoped"][0]
mc = fresh(W / "fx-missing"); shutil.copytree(cs, mc, dirs_exist_ok=True)
lk = json.loads((mc / "lookups.json").read_text()); last = lk.pop(); (mc / "lookups.json").write_text(json.dumps(lk))
rc, o = run([*[c.replace(str(cs), str(mc)) for c in replay_cmd(cs)], "--out", W / "fx-missing-out.md"], cwd=T)
text = (W / "fx-missing-out.md").read_text() if (W / "fx-missing-out.md").exists() else ""
V["A4 capture completeness"] = "pass" if refused_replay(rc, text, o, f"out of step at {last['step']} #{last['number']}") else "FAIL"
say(f"    one lookup removed from the scoped capture's log ({last['step']} #{last['number']}): replay rc={rc}, no queue written, the message names that step and number: {V['A4 capture completeness'] == 'pass'}; verdict: {V['A4 capture completeness']}")
say("    scripted runs (live reads stubbed in-process; each replay is the real command line):")
rc, live1, c1 = scripted("mixed", [iss(900, "Daily goals", "- [ ] #901\n- [ ] #902\n- [ ] #904\n"), iss(901, "Fix the flux capacitor")], [pr(902), pr(904)], [meta(902), meta(904)], [None, iss(903, "Cap the refactor")])
rc2, rep1, o = replay_from(c1, W / "fx-mixed-replay.md")
dd, cmd = copy_capture(c1, "mixed-onerow"); (dd / "lookups.json").write_text(json.dumps([e for e in json.loads((c1 / "lookups.json").read_text()) if e["row"]]))
rc3, onerow, o3 = run_text(cmd, W / "fx-mixed-onerow-out.md")
dr, cmd = copy_capture(c1, "mixed-reversed"); (dr / "lookups.json").write_text(json.dumps(json.loads((c1 / "lookups.json").read_text())[::-1]))
rc4, rev, o4 = run_text(cmd, W / "fx-mixed-reversed-out.md")
clean = [n for n in (902, 904) if "CLEAN" in line_for(onerow, n) and "parked #903" not in line_for(onerow, n)]
V["A4 mixed lookups"] = "pass" if rc == 0 and live1.count("parked #903") == 2 and rc2 == 0 and rep1 == live1 and rc3 == 0 and bool(onerow) and onerow != live1 and clean == [902, 904] else "FAIL"
V["A4 a reversed log is refused"] = "pass" if refused_replay(rc4, rev, o4, "lookup log") else "FAIL"
say(f"      mixed lookups (a failed lookup, then a success for the same target): live keeps {live1.count('parked #903')} pull requests parked; replay with the log: rc={rc2}, identical: {rep1 == live1}")
say(f"      with one row per number: rc={rc3}, both pull requests print CLEAN: {clean == [902, 904]}; the two entries reversed: rc={rc4}, no queue written, refused: {V['A4 a reversed log is refused'] == 'pass'}; verdicts: {V['A4 mixed lookups']}, {V['A4 a reversed log is refused']}")
rc, live2, c2 = scripted("state", [iss(900, "Daily goals", "- [ ] #901\n- [ ] #903\n")], [pr(901)], [meta(901)], [iss(903, "Cap the refactor", "", "CLOSED"), iss(903, "Cap the refactor", "HELD: review")])
rc2, rep2, o = replay_from(c2, W / "fx-state-replay.md")
od, cmd = copy_capture(c2, "state-onerow"); rows = json.loads((od / "issues.json").read_text()); rows.append(iss(903, "Cap the refactor", "HELD: review")); (od / "issues.json").write_text(json.dumps(rows))
del cmd[cmd.index("--lookups-json"):cmd.index("--lookups-json") + 2]
rc3, onerow2, o3 = run_text(cmd, W / "fx-state-onerow-out.md")
dr, cmd = copy_capture(c2, "state-swapped"); (dr / "lookups.json").write_text(json.dumps(json.loads((c2 / "lookups.json").read_text())[::-1]))
rc4, rev2, o4 = run_text(cmd, W / "fx-state-swapped-out.md")
V["A4 changed state between lookups"] = "pass" if rc == 0 and rc2 == 0 and rep2 == live2 and line_for(live2, 903) == "" and rc3 == 0 and bool(onerow2) and onerow2 != live2 and "held" in line_for(onerow2, 903) else "FAIL"
V["A4 a step-swapped log is refused"] = "pass" if refused_replay(rc4, rev2, o4, "lookup log") else "FAIL"
say(f"      changed state (selection sees CLOSED, safety sees OPEN and held): live has no issue line for #903: {line_for(live2, 903) == ''}; replay with the log: rc={rc2}, identical: {rep2 == live2}")
say(f"      with one row per number: rc={rc3}, #903 gains a held issue line: {'held' in line_for(onerow2, 903)}; the two entries swapped across steps: rc={rc4}, no queue written, refused: {V['A4 a step-swapped log is refused'] == 'pass'}; verdicts: {V['A4 changed state between lookups']}, {V['A4 a step-swapped log is refused']}")
def drop_sentinel(): (W / "fx-late-cap").mkdir(parents=True, exist_ok=True); (W / "fx-late-cap" / "pr_minder.json").write_text('["earlier capture"]')
rc, out_text, cl = scripted("late", [iss(900, "Daily goals", "- [ ] #901\n")], [pr(901)], [meta(901)], [iss(903, "Cap the refactor")], during_issue_fetch=drop_sentinel)
kept = (cl / "pr_minder.json").exists() and (cl / "pr_minder.json").read_text() == '["earlier capture"]'
V["A4 a capture folder that appears mid-run is kept"] = "pass" if rc != 0 and kept and sorted(p.name for p in cl.iterdir()) == ["pr_minder.json"] and out_text == "" else "FAIL"
say(f"      a folder that appears after the preflight: run rc={rc}, no queue written: {out_text == ''}, the first file is kept byte for byte and alone: {kept and sorted(p.name for p in cl.iterdir()) == ['pr_minder.json']}; verdict: {V['A4 a capture folder that appears mid-run is kept']}")

def modes(cap):
    return oct(cap.stat().st_mode & 0o777), sorted({oct(q.stat().st_mode & 0o777) for q in cap.iterdir()})
_, _, c_new = scripted("perm-new", [iss(900, "Daily goals", "- [ ] #901\n")], [pr(901)], [meta(901)], [iss(903, "Cap the refactor")])
_, _, c_700 = scripted("perm-700", [iss(900, "Daily goals", "- [ ] #901\n")], [pr(901)], [meta(901)], [iss(903, "Cap the refactor")], cap_mode=0o700)
allmodes = {**{f"live {n}": modes(c[0]) for n, c in caps.items() if c}, "scripted, new destination": modes(c_new), "scripted, existing 0700 destination": modes(c_700)}
V["A4 the capture is owner-only"] = "pass" if all(d == "0o700" and fs == ["0o600"] for d, fs in allmodes.values()) else "FAIL"
say(f"      capture permissions under umask {oct(os.umask(0o022))}: " + "; ".join(f"{k}: folder {d}, files {fs}" for k, (d, fs) in allmodes.items()) + f"; verdict: {V['A4 the capture is owner-only']}")

parent = W / "fx-acl-parent"; wipe(parent); parent.mkdir(parents=True)
ACE = "everyone allow read,search,readattr,readextattr,readsecurity,file_inherit,directory_inherit"
subprocess.run(["/bin/chmod", "+a", ACE, str(parent)], check=True)
(parent / "uncleared").mkdir()
def acl_entries(paths):
    out = subprocess.run(["/bin/ls", "-lde", *[str(q) for q in paths]], capture_output=True, text=True).stdout
    return [l.strip() for l in out.splitlines() if " allow " in l]
rc, out_text, ca = scripted("acl", [iss(900, "Daily goals", "- [ ] #901\n")], [pr(901)], [meta(901)], [iss(903, "Cap the refactor")], cap_path=parent / "capture")
left = acl_entries([ca, ca / "issues.json"])
shown = len(acl_entries([parent / "uncleared"]))
ok_acl = rc == 0 and not left and shown > 0 and modes(ca) == ("0o700", ["0o600"])
V["A4 inherited access entries are cleared"] = "pass" if ok_acl else "FAIL"
say(f"      a parent that passes an everyone-read entry to its children: an uncleared child shows {shown} such entry; the capture folder and its file show {len(left)}; run rc={rc}; modes {modes(ca)}; verdict: {V['A4 inherited access entries are cleared']}")

# ---------- A6 ----------
say("\nA6  smoke")
rec = W / "run-record.md"
rec.write_text(f"RUN-RECORD-VERSION: 1\nLANDING_CLONE: {T}\n\n" + (W / "live-scoped.md").read_text())
rcv, ov = run(["python3", T / "skills/1-hourly/kickstart/scripts/run_record.py", "validate", rec, "--require-landing-clone"], cwd=T)
old = subprocess.run(["git", "-C", str(T), "show", "b82a45bd5:skills/1-hourly/kickstart/SKILL.md"], capture_output=True, text=True).stdout
new = (T / "skills/1-hourly/kickstart/SKILL.md").read_text()
resume = [l for l in old.splitlines() if "never rebuild" in l]
V["A6 smoke"] = "pass" if rcv == 0 and bool(resume) and all(l in new for l in resume) else "FAIL"
say(f"    the scoped version-1 run record built from the captured queue: run_record.py validate --require-landing-clone rc={rcv}; the documented resume line is unchanged: {bool(resume) and all(l in new for l in resume)}; verdict: {V['A6 smoke']}")
say("\nVERDICTS")
for k, v in V.items(): say(f"    {v:5}  {k}")
(OUT / "a1-a6.txt").write_text(red("\n".join(L)) + "\n")
(OUT / "capture-hashes.json").write_text(red(json.dumps({"note": "sha256 prefixes of the live captures, which stay in scratch: they hold issue and PR bodies and comments",
    "tested_revision": TESTED, **{n: {f.name: sha(f)[:16] for f in sorted(c[0].iterdir())} for n, c in caps.items() if c}}, indent=1)) + "\n")
(OUT / "provenance.jsonl").write_text("".join(json.dumps({"kind": "manual_check", "id": k, "issue": 1714, "base_sha": "b82a45bd5", "tested_rev": TESTED,
    "platform": "macOS darwin; zsh; gh and git outside the sandbox", "command": "python3 gh1714_evidence.py <clone> <scratch> <base router> <evidence folder> <tested revision>",
    "result": v, "log": "a1-a6.txt"}) + "\n" for k, v in V.items()))
