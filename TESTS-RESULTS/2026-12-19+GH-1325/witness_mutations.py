#!/usr/bin/env python3
"""GH-1325 deliberate-break receipts for the QA fix-delta (manual, kept out of the suites, GH-831).

usage: witness_mutations.py <disposable-full-clone-root> <new-empty-scratch-dir> <provenance.jsonl-to-append>
(env WIT_CODE: the checkout whose code and witnesses are copied and mutated, default the clone root)

For each mutation: copy utils/py (or the merge-cleanup scripts) to a scratch directory, break ONE behaviour in the copy,
run the existing manual witness against the copy (WIT_UTILS / WIT_SCRIPTS), and require that exactly the named witnesses
turn RED: any other red witness (an outage, a rate limit) fails the run (GH-1979). The clone itself is never edited. Unmutated, every witness is green (see promotion-witnesses.log / defer-witnesses.log).
"""
import json
import os
import re
import shutil
import time
from concurrent.futures import ThreadPoolExecutor
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

SRC, W, PROV = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3])
CODE = Path(os.environ["WIT_CODE"]).resolve() if os.environ.get("WIT_CODE") else SRC
HERE = CODE / "TESTS-RESULTS/2026-12-19+GH-1325"
W.mkdir(parents=True)
REV = subprocess.run(["git", "-C", str(SRC), "rev-parse", "--short=9", "HEAD"], capture_output=True, text=True).stdout.strip()
results = []

P = ("part_a", "utils/py", "wave_reconcile.py")
B = ("part_b", "skills/2-daily/merge-cleanup/scripts", "batch_record.py")
SK = ("part_b", "skills/2-daily/merge-cleanup/scripts", "../SKILL.md")  # the Step 6 text, copied beside the scripts dir
# Every Part A mutation below changes behaviour the witnesses exercise through --dry-run, a faked gh, or read-only gh
# calls: a mutated copy can never dispatch a workflow, create a PR, merge or push.
MUTATIONS = [
    ("M1", "QA S4: verifier checks only the FIRST receipt entry", P,
     'for e in entries:\n        if e.get("gate")', 'for e in entries[:1]:\n        if e.get("gate")', {"P09"}),
    ("M2", "QA S4: the empty-selection refusal removed", P,
     '    if not entries:\n        return fails + [f"no committed receipt for run {run_id} at {snap[:10]}"], None\n', "", {"P02", "Q18"}),  # P02 also asserts the empty-selection line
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
    # ---- CodeRabbit fix round (each turns its named new witness red)
    ("M7", "CR: the final head check skipped (READY printed from the pre-create snapshot)", P,
     "    snap = promotion_snapshot(root, number)\n", "    snap = snap\n", {"Q23"}),
    ("M8", "CR: gh commands no longer bound to origin's repository (--repo dropped)", P,
     'return ["gh", *args, "--repo", _promo_target()]', 'return ["gh", *args]', {"P20", "P21", "P36b", "Q10", "Q19"}),  # P21 reads the same argv; P36b's gh then meets a raw GH_HOST
    ("M9", "CR: a conflicting GH_REPO no longer refused", P,
     "if env and env.lower() != repo.lower():", "if False:", {"P27", "P27b", "Q24"}),
    ("M10", "CR: --verify-promotion --dry-run fetches and verifies again", P,
     "if args.dry_run:  # fetching writes refs; a dry run only says what it would do", "if False:", {"P26"}),
    ("M11", "CR: the tracking ref resolved by its short name (a tag can shadow it)", P,
     '"refs/remotes/origin/development^{commit}"], root)', '"origin/development^{commit}"], root)', {"P29"}),
    ("M12", "CR: non-positive ids no longer refused", P,
     "if value is not None and value < 1:", "if False:", {"P30", "P32", "P33"}),
    ("M13", "CR: a run id of 0 no longer counts as a mode (truthiness, not presence)", P,
     "if sum(promotion_modes) > 1 or", "if sum(map(bool, promotion_modes[1:])) + bool(args.verify_promotion) > 1 or", {"P31"}),
    ("M14", "CR: --offline allowed with a promotion mode", P,
     "if any(promotion_modes) and args.offline is not None:", "if False:", {"P34"}),
    ("M15", "CR: a dispatch URL naming another repository accepted", P,
     "if match.group(1).lower() != _PROMO_REPO.lower():", "if False:", {"Q08"}),
    ("M16", "CR: a gh run watch failure no longer an exit 2 with the run id", P,
     'str(run_id)]), cwd=root).returncode != 0:', 'str(run_id)]), cwd=root).returncode < 0:', {"Q11"}),
    ("M17", "CR: fork PRs no longer filtered from the existing-PR lookup", P,
     '           if not p.get("isCrossRepository")]', "           ]", {"Q21"}),
    ("M18", "CR: the temporary PR body no longer removed when gh pr create times out", P,
     'with tempfile.TemporaryDirectory(prefix="promotion-pr-") as tmp:', 'with __import__("contextlib").nullcontext(tempfile.mkdtemp(prefix="promotion-pr-")) as tmp:', {"Q22"}),
    ("M19", "CR: the printed merge command no longer pins the full verified SHA", P,
     "--match-head-commit {snap}\")", "--match-head-commit {snap[:10]}\")", {"Q13"}),
    ("M20", "CR: the composer no longer compares its landing set with the ledger's", B,
     'if sorted(si.get("landed") or []) != sorted(landed(rec)):', "if False:", {"D20"}),
    ("M21", "CR: conflict sites rendered as `path` (#PR) again", B,
     "return \"; \".join(f\"#{k}: {', '.join('`%s`' % f for f in v)}\" for k, v in sorted(mapping.items())) or \"none\"",
     "return \"; \".join(f\"`{k}` ({', '.join(v)})\" for k, v in sorted(mapping.items())) or \"none\"", {"D21"}),
    ("M22", "CR: SKILL.md Step 6 no longer says the deferral evidence file has no verdict: first line", SK,
     "write only the focused checks you ran, plus the review's result in plain words, to the file with **no\n     `verdict:` first line**",
     "write only the focused checks you ran, plus the review's result in plain words, to the file with **a\n     `verdict:` first line**", {"D22"}),
    # ---- CodeRabbit fix round 2 (each turns its named new witness red)
    ("M23", "CR2: the github.com host dropped from the repository gh and the printed commands are bound to (a hostless --repo follows GH_HOST)", P,
     'return f"github.com/{_PROMO_REPO}"', "return _PROMO_REPO", {"P20", "P21", "P36b", "Q09", "Q10", "Q13", "Q19"}),  # every reader of the bound name
    ("M24", "CR2: a GH_HOST that is not github.com no longer refused", P,
     'if host and host.lower().rstrip("/") != "github.com":', "if False:", {"P36", "Q25"}),
    ("M25", "CR2: SKILL.md Step 6 offers --defer-to-promotion without the deferred-full-gate condition", SK,
     ", only for a deferred full gate: the batch's Sweep inputs print\n"
     "     **Full sweep deferred to the promotion dispatch** (promotion policy), and no covering hosted `clean` is\n"
     "     planned and the review found nothing to\n"
     "     fix: write only the focused checks",
     ", when no covering hosted `clean` is planned and the review found nothing to\n     fix: write only the focused checks", {"D23"}),
]
def run_one(index, spec):
    ac, title, (part, rel, fname), old, new, expect = spec
    time.sleep(index * 7)  # stagger: every Part A run starts with a `git fetch` in the shared clone
    d = W / ac
    if part == "part_a":
        copy = d / Path(rel).name
        shutil.copytree(CODE / rel, copy, ignore=shutil.ignore_patterns("__pycache__"))
        f = copy / fname
    else:
        copy = d / "scripts"
        shutil.copytree(CODE / rel, copy, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(CODE / rel / ".." / "SKILL.md", d / "SKILL.md")
        f = (copy / fname).resolve()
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
    return ac, title, fname, cmd, expect, red, r.returncode


only = set(os.environ.get("WIT_ONLY", "").split())  # optional: rerun just these ids
SELECTED = [m for m in MUTATIONS if not only or m[0] in only]
with ThreadPoolExecutor(max_workers=int(os.environ.get("WIT_WORKERS", "6"))) as pool:
    outcomes = list(pool.map(lambda iv: run_one(*iv), enumerate(SELECTED)))
for ac, title, fname, cmd, expect, red, rc in outcomes:
    ok = red == expect and rc == 1
    print(f"MUTATION {ac}: {'RED AS EXPECTED' if ok else 'NOT PROVEN'} - {title}; expected {sorted(expect)}, red {sorted(red)}")
    results.append(ok)
    with open(PROV, "a") as fh:
        fh.write(json.dumps({"ac": ac, "title": f"deliberate break: {title}; the named witness turns red", "command": Path(cmd[1]).name + f" with a mutated copy ({fname})",
                             "exit_code": rc, "passed": ok, "output_snippet": f"expected red {sorted(expect)}; red {sorted(red)}",
                             "notes": "mutation applied to a scratch COPY only; unmutated witnesses are all green", "revision": REV,
                             "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}) + "\n")
print(f"\nSUMMARY: {sum(results)}/{len(results)} mutations turned exactly the named witnesses red")
sys.exit(0 if all(results) else 1)
