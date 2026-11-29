#!/usr/bin/env python3
"""GH-1714 evidence, A3 to A6. Read-only toward GitHub (it makes no GitHub calls) and toward the task clone's tree.
Small text receipts (owner login redacted) go to the evidence folder; bundles and captures stay in scratch."""
import copy, hashlib, json, os, re, runpy, shlex, shutil, subprocess, sys
from pathlib import Path

T, W, BASE, OUT = (Path(x) for x in sys.argv[1:5])
R = T / "skills/1-hourly/kickstart/scripts/build_queue.py"
E19 = T / "TESTS-RESULTS/2026-11-19+GH-1527/inputs"
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
OWNER = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True).stdout.strip()
EM = "\u2014"
REC_TITLES = {
    1609: f"Flywheel arc daily ledger {EM} 2026-11-26 {EM} Prove admission", 1610: f"Flywheel arc daily ledger {EM} 2026-11-27 {EM} Prove continuation",
    1611: f"Flywheel arc daily ledger {EM} 2026-11-28 {EM} Prove checkpoint recovery", 1616: "High-value automation fix candidates",
    1634: "Merge sequence 2026-11-26: #1629, #1632, #1628",
    1657: f"Flywheel arc {EM} engineering batch {EM} #1653, #1646, #1656, #1664 before the live runs",
    1658: f"Flywheel arc {EM} Run A {EM} accounting, admission, resume and landing (OL-13/10/15/16/17)",
    1659: f"Flywheel arc {EM} Run B {EM} raw-goal-to-delivery qualification with measured supervision (OL-18/19)",
    1695: f"Flywheel arc {EM} Day 6 {EM} Run C: OL-13 / OL-16 / OL-17 live qualification on XYZ-forge"}
WORK_TITLES = [f"Flywheel arc {EM} add a checkpoint recovery command", f"Flywheel arc {EM} fix the checkpoint journal replay after rebase",
               "Merge sequence 2026-11-26: fix merge ordering", "jog: implement the shortlisted fix candidates",
               "conveyor: deduplicate stale fix candidates", "jog: sync the daily ledger after landing"]
L = []
def say(s=""): print(s); L.append(s)
def red(s): return s.replace(OWNER, "<owner>").replace(str(T), "<clone>").replace(str(W), "<scratch>").replace(os.path.expanduser("~"), "<home>")
def run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, env=ENV)
    return r.returncode, r.stdout + r.stderr
def section(text, prefix):
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("## "): on = line.startswith(prefix); continue
        if on:
            m = re.match(r"- (?:PR )?#(\d+)", line)
            if m: out.append(int(m.group(1)))
    return out
def not_queued(text):
    on, nums = False, []
    for line in text.splitlines():
        if line.startswith("## "): on = line.startswith("## Not queued"); continue
        if on: nums += [int(x) for x in re.findall(r"#(\d+)", line)]
    return nums
def reasons(text):
    out, on = {}, False
    for line in text.splitlines():
        if line.startswith("## "): on = line.startswith("## Needs the operator"); continue
        if on:
            m = re.match(r"- (?:PR )?#(\d+) .*?: ((?:unclassified|operator decision|held|owned by).*?)$", line)
            if m: out[int(m.group(1))] = m.group(2).strip()
    return out
def titles(rows): return {i["number"]: i["title"] for i in rows}
def fresh(p):
    if p.exists(): shutil.rmtree(p)
    p.mkdir(parents=True, exist_ok=True)
    return p
def replay_cmd(cap): return shlex.split(json.loads((cap / "replay.json").read_text())["replay_command"])
def both(cap, tag):
    cmd = replay_cmd(cap)
    rb, ob = run(["python3", BASE, *cmd[2:], "--out", W / f"{tag}-base.md"], cwd=T)
    rc, oc = run([*cmd, "--out", W / f"{tag}-cand.md"], cwd=T)
    rd = lambda p: p.read_text() if p.exists() else ""
    if rb or rc: say(f"    ({tag}: base rc={rb} {ob.strip()[-160:]} | candidate rc={rc} {oc.strip()[-160:]})")
    return rb, rc, rd(W / f"{tag}-base.md"), rd(W / f"{tag}-cand.md"), ob, oc
def iss(n, title, body="", state="OPEN"):
    return {"number": n, "title": title, "labels": [], "body": body, "createdAt": "2026-11-18T00:00:00Z", "comments": [], "state": state}
def bundle(name, extra):
    d = fresh(W / f"b-{name}")
    for f in ("pr_minder.json", "pr_meta.json"): shutil.copy(E19 / f, d / f)
    rows = json.loads((E19 / "issues.json").read_text()) + extra
    (d / "issues.json").write_text(json.dumps(rows))
    (d / "replay.json").write_text(json.dumps({"replay_command": " ".join(shlex.quote(c) for c in [
        "python3", str(R), "--as-of", "2026-11-19", "--since-days", "14", "--owner", OWNER, "--repo-slug", "HiQS-Labs/XYZ-forge",
        "--other-session", "1400,1418", "--needs-operator", "1435,1427", "--prs-json", str(d / "pr_minder.json"),
        "--pr-meta-json", str(d / "pr_meta.json"), "--issues-json", str(d / "issues.json")])}))
    return d
def pr(n):
    return {"pr": n, "title": f"fix: thing {n}", "draft": False, "held": None, "has_owned_comment": False, "owned_comment_maybe": False,
            "own_commits": [], "own_commits_truncated": False, "diff_size": "1 file, +1/-0", "unknown": False, "since": "2026-11-29T00:00:00+00:00",
            "age": 0.5, "conflicting": False, "failing": [], "behind": False, "inherited_hold": None, "drift": None, "own_rung": "A", "rung": "A", "plan": ""}
def meta(n): return {"number": n, "author": "o", "title": f"fix: thing {n}", "body": "Closes #903", "mergeable": "MERGEABLE"}
def scripted(name, issues, pr_rows, metas, views):
    ns = runpy.run_path(str(R), run_name="not_main")
    g = ns["main"].__globals__
    calls = iter(views)
    def run_json(argv, cwd):
        j = " ".join(argv)
        if "pr_minder.py" in j: return copy.deepcopy(pr_rows)
        if argv[:3] == ["gh", "pr", "list"]: return copy.deepcopy(metas)
        if argv[:3] == ["gh", "issue", "list"]: return copy.deepcopy(issues)
        raise SystemExit("unexpected live read: " + j)
    g["run_json"] = run_json
    g["_gh_view_issue"] = lambda num, root: next(calls)
    cap, out = fresh(W / f"fx-{name}-cap"), W / f"fx-{name}-live.md"
    sys.argv = ["build_queue.py", "--repo-root", str(T), "--owner", "o", "--repo-slug", "x/y", "--as-of", "2026-11-29",
                "--daily-goals", "900", "--out", str(out), "--save-inputs", str(cap)]
    rc = ns["main"]()
    return rc, out.read_text(), cap
def replay_from(cap, out, drop_lookups=False):
    cmd = [c for c in replay_cmd(cap)]
    if drop_lookups:
        i = cmd.index("--lookups-json"); del cmd[i:i + 2]
    rc, o = run([*cmd, "--out", out], cwd=T)
    return rc, (out.read_text() if out.exists() else ""), o
def kept_lines(text, moved):
    out, skip = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            skip = line.startswith("## Not queued")   # that one listing line is where the moved IDs appear
        m = re.match(r"- (?:PR )?#(\d+)", line)
        if m and not skip and int(m.group(1)) not in moved:
            out.append(line)
    return out

def moved_report(tag, rb, rc, tb, tc, ob, oc):
    nb_, nc_, qb, qc = section(tb, "## Needs the operator"), section(tc, "## Needs the operator"), not_queued(tb), not_queued(tc)
    left, gained = sorted(set(nb_) - set(nc_)), sorted(set(qc) - set(qb))
    rs, rs2 = reasons(tb), reasons(tc)
    others = kept_lines(tb, left) == kept_lines(tc, left)
    return left, gained, rs, others, rb, rc
OUT.mkdir(parents=True, exist_ok=True)
verdicts = {}

# ---------- A3 ----------
say("A3  base router against candidate on one frozen bundle: which issue IDs move")
cap = W / "cap-unscoped"
left, gained, rs, others, rb, rc = moved_report("live", *both(cap, "a3-live"))
tt = titles(json.loads((cap / "issues.json").read_text()))
nonrec = [n for n in left if n not in REC_TITLES]
verdicts["A3 live bundle"] = "pass" if rb == rc == 0 and left == gained and not nonrec and others and left else "FAIL"
say(f"    live bundle (this morning's capture): moved {len(left)}: " + ", ".join(f"#{n}" for n in left))
for n in left: say(f"      #{n} {tt.get(n, '')}")
say(f"    non-record IDs moved: {nonrec or 'none'}; every other Needs-operator reason and the Queue section unchanged: {others}; verdict: {verdicts['A3 live bundle']}")
d = bundle("records", [iss(n, t) for n, t in REC_TITLES.items()])
left, gained, rs, others, rb, rc = moved_report("synthetic", *both(d, "a3-synth"))
verdicts["A3 synthetic bundle"] = "pass" if rb == rc == 0 and left == gained == sorted(REC_TITLES) and others else "FAIL"
say(f"    synthetic bundle (2026-11-19 inputs plus the nine record rows): moved {len(left)} of 9; same set: {left == gained == sorted(REC_TITLES)}; verdict: {verdicts['A3 synthetic bundle']}")

# ---------- A4 ----------
say("\nA4  red controls")
d = bundle("work", [iss(9500 + i, t) for i, t in enumerate(WORK_TITLES)])
rb, rc, tb, tc, ob, oc = both(d, "a4-work")
ids = list(range(9500, 9500 + len(WORK_TITLES)))
parked = [n for n in ids if reasons(tc).get(n, "").startswith("unclassified")]
inqueue = [n for n in ids if n in not_queued(tc)]
verdicts["A4 work titles stay parked"] = "pass" if rc == 0 and parked == ids and not inqueue else "FAIL"
say(f"    work titles: parked unclassified {len(parked)} of {len(ids)}; filed Not queued: {inqueue or 'none'}; verdict: {verdicts['A4 work titles stay parked']}")
ledger = REC_TITLES[1609]
d = bundle("hold", [iss(9511, ledger, "HELD: review"), iss(9512, ledger)])
rb, rc, tb, tc, ob, oc = both(d, "a4-hold")
r = reasons(tc)
verdicts["A4 hold beats the record rule"] = "pass" if r.get(9511, "").startswith("held") and 9512 in not_queued(tc) and 9511 not in not_queued(tc) else "FAIL"
say(f"    same ledger title twice: with a hold, #{9511} is parked with reason '{r.get(9511)}'; without, #{9512} is in Not queued: {9512 in not_queued(tc)}; verdict: {verdicts['A4 hold beats the record rule']}")
mut = dict(REC_TITLES); mut[1657] = WORK_TITLES[0]
d = bundle("mutation", [iss(n, t) for n, t in mut.items()])
left, gained, rs, others, rb, rc = moved_report("mutation", *both(d, "a4-mutation"))
verdicts["A4 mutation"] = "pass" if left == sorted(n for n in REC_TITLES if n != 1657) and reasons((W / "a4-mutation-cand.md").read_text()).get(1657, "").startswith("unclassified") else "FAIL"
say(f"    one record title changed into a work title: moved {len(left)} (the other eight); that one stays parked unclassified: {verdicts['A4 mutation'] == 'pass'}; verdict: {verdicts['A4 mutation']}")
refusals = {}
def refused(name, args, pre=None):
    target = W / f"ref-{name}"
    if target.exists(): shutil.rmtree(target)
    if pre: pre(target)
    snap = lambda: sorted(str(x) for x in target.rglob("*")) if target.exists() else None
    before = snap()
    rc, o = run(["python3", R, "--repo-root", T, *args], cwd=T)
    refusals[name] = rc != 0 and snap() == before and not (W / f"ref-{name}-out.md").exists()
    return o.strip().splitlines()[-1][:150] if o.strip() else ""
cs = W / "cap-scoped"
say("    capture refusals (each before any fetch or write):")
say("      with a replay flag: " + refused("replay-flag", ["--save-inputs", W / "ref-replay-flag", "--issues-json", cs / "issues.json"]))
say("      non-empty folder:   " + refused("nonempty", ["--save-inputs", W / "ref-nonempty"], pre=lambda p: (p.mkdir(parents=True), (p / "x").write_text("x"))))
say("      --out is the folder: " + refused("out-is-folder", ["--out", W / "ref-out-is-folder", "--save-inputs", W / "ref-out-is-folder"]))
say("      --out inside it:    " + refused("out-inside", ["--out", W / "ref-out-inside/q.md", "--save-inputs", W / "ref-out-inside"]))
say("      --lookups-json in a live run: " + refused("lookups-live", ["--lookups-json", cs / "lookups.json", "--out", W / "ref-lookups-live-out.md"]))
verdicts["A4 capture refusals"] = "pass" if all(refusals.values()) else "FAIL"
say(f"    each refused and wrote nothing: {refusals}; verdict: {verdicts['A4 capture refusals']}")
mc = fresh(W / "fx-missing-cap"); shutil.copytree(cs, mc, dirs_exist_ok=True)
log = json.loads((mc / "lookups.json").read_text()); log.pop(); (mc / "lookups.json").write_text(json.dumps(log))
live_text = (W / "live-scoped.md").read_text()
cmd = [c.replace(str(cs), str(mc)) for c in replay_cmd(mc)]
rc, o = run([*cmd, "--out", W / "fx-missing-out.md"], cwd=T)
same = rc == 0 and (W / "fx-missing-out.md").exists() and (W / "fx-missing-out.md").read_text() == live_text
verdicts["A4 capture completeness"] = "pass" if not same else "FAIL"
say(f"    one lookup removed from the scoped capture's log: replay rc={rc}, identical to the live queue: {same}; {o.strip().splitlines()[-1][:120] if o.strip() else ''}; verdict: {verdicts['A4 capture completeness']}")
say("    scripted runs (live reads stubbed in-process; the replay is the real command line):")
rc, live1, c1 = scripted("mixed", [iss(900, "Daily goals", "- [ ] #901\n- [ ] #902\n- [ ] #904\n"), iss(901, "Fix the flux capacitor")], [pr(902), pr(904)], [meta(902), meta(904)], [None, iss(903, "Cap the refactor")])
rc2, rep1, o = replay_from(c1, W / "fx-mixed-replay.md")
dd = fresh(W / "fx-mixed-dedup"); shutil.copytree(c1, dd, dirs_exist_ok=True)
(dd / "lookups.json").write_text(json.dumps([e for e in json.loads((c1 / "lookups.json").read_text()) if e["row"]]))
cmd = [c.replace(str(c1), str(dd)) for c in replay_cmd(c1)]
rc3, o3 = run([*cmd, "--out", W / "fx-mixed-dedup-out.md"], cwd=T)
dedup_text = (W / "fx-mixed-dedup-out.md").read_text() if (W / "fx-mixed-dedup-out.md").exists() else ""
ok = rc == 0 and rc2 == 0 and rep1 == live1 and live1.count("parked #903") == 2 and dedup_text != live1
verdicts["A4 mixed lookups"] = "pass" if ok else "FAIL"
say(f"      mixed lookups (a failed lookup, then a success for the same target): live keeps {live1.count('parked #903')} pull requests parked; replay identical: {rep1 == live1}; with the log reduced to one row per number it differs: {dedup_text != live1}; verdict: {verdicts['A4 mixed lookups']}")
rc, live2, c2 = scripted("state", [iss(900, "Daily goals", "- [ ] #901\n- [ ] #903\n")], [pr(901)], [meta(901)], [iss(903, "Cap the refactor", "", "CLOSED"), iss(903, "Cap the refactor", "HELD: review")])
rc2, rep2, o = replay_from(c2, W / "fx-state-replay.md")
od = fresh(W / "fx-state-onerow"); shutil.copytree(c2, od, dirs_exist_ok=True)
rows = json.loads((od / "issues.json").read_text()); rows.append(iss(903, "Cap the refactor", "HELD: review")); (od / "issues.json").write_text(json.dumps(rows))
cmd = [c.replace(str(c2), str(od)) for c in replay_cmd(c2)]
rc3, o3 = run([*cmd, "--out", W / "fx-state-onerow-out.md"], cwd=T)
one_text = (W / "fx-state-onerow-out.md").read_text() if (W / "fx-state-onerow-out.md").exists() else ""
ok = rc == 0 and rc2 == 0 and rep2 == live2 and "#903 Issue" not in live2 and one_text != live2
verdicts["A4 changed state between lookups"] = "pass" if ok else "FAIL"
say(f"      changed state (selection sees CLOSED, safety sees OPEN and held): replay identical: {rep2 == live2}; with one row per number it differs: {one_text != live2}; verdict: {verdicts['A4 changed state between lookups']}")

# ---------- A6 ----------
say("\nA6  smoke")
rec = W / "run-record.md"
rec.write_text(f"RUN-RECORD-VERSION: 1\nLANDING_CLONE: {T}\n\n" + (W / "live-scoped.md").read_text())
rcv, ov = run(["python3", T / "skills/1-hourly/kickstart/scripts/run_record.py", "validate", rec], cwd=T)
old = subprocess.run(["git", "-C", str(T), "show", "HEAD:skills/1-hourly/kickstart/SKILL.md"], capture_output=True, text=True).stdout
new = (T / "skills/1-hourly/kickstart/SKILL.md").read_text()
resume = [l for l in old.splitlines() if "never rebuild" in l]
verdicts["A6 smoke"] = "pass" if rcv == 0 and resume and all(l in new for l in resume) else "FAIL"
say(f"    the scoped v1 record built from the captured queue: run_record.py validate rc={rcv}; the documented resume line is unchanged: {bool(resume) and all(l in new for l in resume)}; verdict: {verdicts['A6 smoke']}")
say("\nVERDICTS")
for k, v in verdicts.items(): say(f"    {v:5}  {k}")
(OUT / "a3-a6.txt").write_text(red("\n".join(L)) + "\n")
