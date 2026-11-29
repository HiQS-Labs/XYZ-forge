#!/usr/bin/env python3
"""GH-1714 evidence, A1 to A4 and the A6 resume check. Read-only toward GitHub and the task clone's tree.
Writes small text receipts (owner login redacted) into the evidence folder; raw captures stay in scratch."""
import copy, hashlib, json, os, re, runpy, shlex, shutil, subprocess, sys
from pathlib import Path

T, W, BASE, OUT = (Path(x) for x in sys.argv[1:5])
R = T / "skills/1-hourly/kickstart/scripts/build_queue.py"
E19 = T / "TESTS-RESULTS/2026-11-19+GH-1527/inputs"
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
OWNER = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True).stdout.strip()
RECORDS = [1609, 1610, 1611, 1616, 1634, 1657, 1658, 1659, 1695]
lines = []
def say(s=""):
    print(s); lines.append(s)
def red(s): return s.replace(OWNER, "<owner>")
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, env=ENV)
    return r.returncode, r.stdout + r.stderr
def section(text, prefix):
    out, on = [], False
    for line in text.splitlines():
        if line.startswith("## "):
            on = line.startswith(prefix); continue
        if on:
            m = re.match(r"- (?:PR )?#(\d+)", line)
            if m: out.append(int(m.group(1)))
    return out
def not_queued(text):
    on, nums = False, []
    for line in text.splitlines():
        if line.startswith("## "):
            on = line.startswith("## Not queued"); continue
        if on: nums += [int(x) for x in re.findall(r"#(\d+)", line)]
    return nums
def titles(bundle_issues):
    return {i["number"]: i["title"] for i in bundle_issues}
def fresh(p):
    if p.exists(): shutil.rmtree(p)
    return p
def capture_hashes(cap):
    return {f.name: sha(f)[:16] for f in sorted(cap.iterdir())}
OUT.mkdir(parents=True, exist_ok=True)
for n in ("a1", "a2", "a3", "a4", "a6"):
    (OUT / f"{n}.txt").unlink(missing_ok=True)

# ---------- A1 ----------
say("A1  base router against candidate on the frozen 2026-11-19 inputs, committed arguments")
args = ["--repo-root", T, "--as-of", "2026-11-19", "--owner", OWNER, "--repo-slug", "HiQS-Labs/XYZ-forge",
        "--other-session", "1400,1418", "--needs-operator", "1435,1427", "--prs-json", E19 / "pr_minder.json",
        "--pr-meta-json", E19 / "pr_meta.json", "--issues-json", E19 / "issues.json"]
rc_b, _ = run(["python3", BASE, *args, "--out", W / "a1-base.md"], cwd=T)
rc_c, _ = run(["python3", R, *args, "--out", W / "a1-candidate.md"], cwd=T)
same = (W / "a1-base.md").read_bytes() == (W / "a1-candidate.md").read_bytes()
hist_rc, _ = run(["cmp", "-s", W / "a1-base.md", T / "TESTS-RESULTS/2026-11-19+GH-1527/queue-replay-1.md"])
nb = runpy.run_path(str(BASE), run_name="not_main"); nc = runpy.run_path(str(R), run_name="not_main")
hist_titles = [i["title"] for i in json.loads((E19 / "issues.json").read_text())]
m_b = [t for t in hist_titles if nb["OUT_OF_SCOPE"].search(t)]; m_c = [t for t in hist_titles if nc["OUT_OF_SCOPE"].search(t)]
say(f"    base rc={rc_b} candidate rc={rc_c}; cmp: {'IDENTICAL' if same else 'DIFFERENT'}; {(W / 'a1-candidate.md').read_text().count(chr(10))} lines")
say(f"    base against the committed historical replay: cmp rc={hist_rc} (1 = differs, as the reviewers found; historical evidence only)")
say(f"    OUT_OF_SCOPE on the 53 historical titles: base {len(m_b)}, candidate {len(m_c)}, same titles: {m_b == m_c}")
say(f"    sha256 base-out {sha(W / 'a1-base.md')[:16]}  candidate-out {sha(W / 'a1-candidate.md')[:16]}")
a1 = "pass" if same and rc_b == 0 and rc_c == 0 and m_b == m_c else "FAIL"
say(f"    A1 verdict: {a1}"); 
# ---------- A2: live runs with capture, then replay ----------
def repo_state():
    g = lambda *a: subprocess.run(["git", "-C", str(T), *a], capture_output=True, text=True).stdout
    fh = T / ".git/FETCH_HEAD"
    return (g("rev-parse", "HEAD").strip(), len(g("status", "--porcelain").splitlines()),
            hashlib.sha256(g("for-each-ref").encode()).hexdigest()[:16], fh.stat().st_mtime_ns if fh.exists() else None)
say("\nA2  live runs with --save-inputs, then a replay from each capture")
before = repo_state()
results = {}
for name, extra in (("unscoped", []), ("scoped", ["--daily-goals", "1695"])):
    cap, live = fresh(W / f"cap-{name}"), W / f"live-{name}.md"
    rc, outp = run(["python3", R, "--repo-root", T, *extra, "--out", live, "--save-inputs", cap], cwd=T)
    if rc != 0:
        say(f"    {name}: live rc={rc}: {outp.strip()[-200:]}"); continue
    files = sorted(f.name for f in cap.iterdir())
    cmd = shlex.split(json.loads((cap / "replay.json").read_text())["replay_command"])
    replayed = W / f"replay-{name}.md"
    rc2, out2 = run([*cmd, "--out", replayed], cwd=T)
    ident = rc2 == 0 and replayed.read_bytes() == live.read_bytes()
    results[name] = (cap, live, cmd, files, ident, rc2, out2)
    say(f"    {name}: live rc={rc}; capture files {len(files)}: {', '.join(files)}")
    say(f"    {name}: replay rc={rc2}; cmp: {'IDENTICAL' if ident else 'DIFFERENT'} {'' if rc2 == 0 else out2.strip()[-160:]}")
    if (cap / "lookups.json").exists():
        lk = json.loads((cap / "lookups.json").read_text())
        say(f"    {name}: lookup log {len(lk)} entries: " + ", ".join(f"{e['step']}#{e['number']}->{'row' if e['row'] else 'FAILED'}" for e in lk))
after = repo_state()
say(f"    repository untouched: {'yes' if before == after else 'NO: ' + str((before, after))}")
a2 = "pass" if len(results) == 2 and all(v[4] for v in results.values()) and before == after else "FAIL"
for name, v in results.items():
    say(f"    {name} capture sha256 prefixes: {capture_hashes(v[0])}")
say(f"    A2 verdict: {a2}"); 
# ---------- A3: which issues move ----------
say("\nA3  base router against candidate: which issue IDs move, by section")
synth = fresh(W / "synth-records")
synth.mkdir(parents=True, exist_ok=True)
for f in ("pr_minder.json", "pr_meta.json", "issues.json"): shutil.copy(E19 / f, synth / f)
issues = json.loads((synth / "issues.json").read_text())
rec_titles = {1609: "Flywheel arc daily ledger — 2026-11-26 — Prove admission", 1610: "Flywheel arc daily ledger — 2026-11-27 — Prove continuation",
              1611: "Flywheel arc daily ledger — 2026-11-28 — Prove checkpoint recovery", 1616: "High-value automation fix candidates",
              1634: "Merge sequence 2026-11-26: #1629, #1632, #1628", 1657: "Flywheel arc — engineering batch — #1653, #1646, #1656, #1664 before the live runs",
              1658: "Flywheel arc — Run A — accounting, admission, resume and landing (OL-13/10/15/16/17)",
              1659: "Flywheel arc — Run B — raw-goal-to-delivery qualification with measured supervision (OL-18/19)",
              1695: "Flywheel arc — Day 6 — Run C: OL-13 / OL-16 / OL-17 live qualification on XYZ-forge"}
for n, t in rec_titles.items():
    issues.append({"number": n, "title": t, "labels": [], "body": "", "createdAt": "2026-11-18T00:00:00Z", "comments": []})
(synth / "issues.json").write_text(json.dumps(issues))
(synth / "replay.json").write_text(json.dumps({"replay_command": "python3 " + str(R) + " --as-of 2026-11-29 --since-days 14 --owner " + OWNER + " --repo-slug HiQS-Labs/XYZ-forge --other-session  --needs-operator  --prs-json " + str(synth / "pr_minder.json") + " --pr-meta-json " + str(synth / "pr_meta.json") + " --issues-json " + str(synth / "issues.json")}))
# the frozen inputs are dated 2026-11-19; the synthetic bundle is replayed as of that morning
cmd = json.loads((synth / "replay.json").read_text())["replay_command"].replace("--as-of 2026-11-29", "--as-of 2026-11-19")
(synth / "replay.json").write_text(json.dumps({"replay_command": cmd}))
ok_synth = moved(synth, "synthetic")
say(f"    A3 verdict: live bundle {'pass' if ok_live else 'FAIL'}; synthetic nine-row bundle {'pass' if ok_synth else 'FAIL'}")
(OUT / "a1-a3.txt").write_text(red("\n".join(lines)) + "\n")
