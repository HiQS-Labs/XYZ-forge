#!/usr/bin/env python3
"""GH-1325 deliberate-break receipts for the QA fix-delta (manual, kept out of the suites, GH-831).

usage: witness_mutations.py <disposable-full-clone-root> <new-empty-scratch-dir> <provenance.jsonl-to-append>

For each mutation: copy utils/py (or the merge-cleanup scripts) to a scratch directory, break ONE behaviour in the copy,
run the existing manual witness against the copy (WIT_UTILS / WIT_SCRIPTS), and require that the named witnesses turn
RED. The clone itself is never edited. Unmutated, every witness is green (see promotion-witnesses.log / defer-witnesses.log).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SRC, W, PROV = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3])
HERE = SRC / "TESTS-RESULTS/2026-12-19+GH-1325"
W.mkdir(parents=True)
REV = subprocess.run(["git", "-C", str(SRC), "rev-parse", "--short=9", "HEAD"], capture_output=True, text=True).stdout.strip()
results = []

P = ("part_a", "utils/py", "wave_reconcile.py")
MUTATIONS = [
    ("M1", "QA S4: verifier checks only the FIRST receipt entry", P,
     'for e in entries:\n        if e.get("gate")', 'for e in entries[:1]:\n        if e.get("gate")', {"P09"}),
    ("M2", "QA S4: the empty-selection refusal removed", P,
     '    if not entries:\n        return fails + [f"no committed receipt for run {run_id} at {snap[:10]}"], None\n', "", {"Q18"}),
    ("M3", "QA S2: the PR source check removed (any branch or fork accepted)", P,
     'if meta["headRefName"] != "development" or meta["isCrossRepository"]:', "if False:", {"Q16", "Q17"}),
    ("M4", "QA S5: plain `git fetch origin development main` (no explicit destinations)", P,
     '["git", "fetch", "origin", "+refs/heads/development:refs/remotes/origin/development",\n                            "+refs/heads/main:refs/remotes/origin/main"]',
     '["git", "fetch", "origin", "development", "main"]', {"P25"}),
    ("M5", "QA S1: endpoint (net) diff instead of every commit's paths",
     P, '["git", "log", "--no-renames", "--name-only", "--format=", "-m", "-z", f"{tested}..{snap}"]',
     '["git", "diff", "--name-only", "--no-renames", "-z", f"{tested}..{snap}"]', {"P22"}),
    ("M6", "QA S3: the generated batch text restored to 'record deferred until the receipt exists'",
     ("part_b", "skills/2-daily/merge-cleanup/scripts", "batch_record.py"),
     '''if no covering "
                         "hosted `clean` is planned, close the batch with the terminal `deferred` verdict "
                         "(`--record-sweep FILE --batch ID --defer-to-promotion`); a batch awaiting a covering hosted "
                         "`clean` stays pending and takes it, naming the hosted run, with `--record-sweep` alone")''',
     '''record "
                         "`verdict: deferred` with that reason until the dispatch's receipt exists, or `clean` "
                         "naming the hosted run")''', {"D19"}),
]
for ac, title, (part, rel, fname), old, new, expect in MUTATIONS:
    d = W / ac
    copy = d / Path(rel).name if part == "part_a" else d / "scripts"
    shutil.copytree(SRC / rel, copy, ignore=shutil.ignore_patterns("__pycache__"))
    f = copy / fname
    text = f.read_text()
    assert text.count(old) == 1, f"{ac}: mutation anchor not found exactly once in {fname}"
    f.write_text(text.replace(old, new))
    tmp_prov = d / "prov.jsonl"
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", GH_REPO="HiQS-Labs/XYZ-forge")
    if part == "part_a":
        env["WIT_UTILS"] = str(copy)
        cmd = [sys.executable, str(HERE / "witness_promotion.py"), str(SRC), str(d / "work"), str(tmp_prov)]
    else:
        env.update(WIT_SCRIPTS=str(copy), HOME=str(d), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
        cmd = [sys.executable, str(HERE / "witness_defer.py"), str(SRC), str(tmp_prov)]
    r = subprocess.run(cmd, capture_output=True, text=True, env=env)
    red = {m.group(1) for m in re.finditer(r"^WITNESS (\S+): FAIL", r.stdout, re.M)}
    ok = expect <= red and r.returncode == 1
    print(f"MUTATION {ac}: {'RED AS EXPECTED' if ok else 'NOT RED'} - {title}; expected {sorted(expect)}, red {sorted(red)}")
    results.append(ok)
    with open(PROV, "a") as fh:
        fh.write(json.dumps({"ac": ac, "title": f"deliberate break: {title}; the named witness turns red", "command": " ".join(cmd[1:2]) + f" with a mutated copy ({fname})",
                             "exit_code": r.returncode, "passed": ok, "output_snippet": f"expected red {sorted(expect)}; red {sorted(red)}",
                             "notes": "mutation applied to a scratch COPY only; unmutated witnesses are all green", "revision": REV,
                             "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}) + "\n")
print(f"\nSUMMARY: {sum(results)}/{len(results)} mutations turned the named witness red")
sys.exit(0 if all(results) else 1)
