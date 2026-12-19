#!/usr/bin/env python3
"""GH-1325 manual witnesses for the promotion modes of wave_reconcile.py (kept out of the suites, GH-831).

usage: witness_promotion.py <disposable-full-clone-root> <new-empty-scratch-dir> <provenance.jsonl-to-append>

Fixture: a throwaway BARE remote built from the real development/main history, whose `development` ref is moved with
`update-ref`; nothing is ever pushed to GitHub. `gh` is used read-only (run view/list, pr view/list) against the real
repository. Real data: run 49030559739 (promotion #1913), its receipt at TESTED, publishing bot commit PUB.
Part 1 drives the real CLI, one mutated input per control. Part 2 drives the same functions in-process with ONE patched
`gh` answer per control (a reported dispatch head, a run conclusion, a log line, a fake dispatch) and records every
command the code issued, to witness that nothing merges or pushes.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from argparse import Namespace
from datetime import datetime, timezone
from pathlib import Path

SRC, W, PROV = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3])
UTILS = Path(os.environ["WIT_UTILS"]) if os.environ.get("WIT_UTILS") else SRC / "utils/py"  # a mutated copy, for witness_mutations.py
TOOL = UTILS / "wave_reconcile.py"
RUN = "49030559739"
TESTED = "a5371d7ffbb1755020bb390262d53c5fbb8ea60a"
PUB = "cd6d0df3ddba67ce0a5d4250e918ee602b4f132c"
FAILED_RUN = "47003511956"          # a real failed wave-reconcile.yml dispatch run
BOT = "41898282+github-actions[bot]@users.noreply.github.com"
RECEIPT = f"TESTS-RESULTS/2026-12-12+GH-591/wave-{TESTED}/provenance.jsonl"
ENV = dict(os.environ, GH_REPO="HiQS-Labs/XYZ-forge", PYTHONDONTWRITEBYTECODE="1")
results = []


def git(d, *a, check=True, env=None):
    r = subprocess.run(["git", "-C", str(d), *a], capture_output=True, text=True, env=env or ENV)
    if check and r.returncode:
        sys.exit(f"git {' '.join(a)} failed in {d}: {r.stderr.strip()}")
    return r.stdout.strip()


def record(ac, title, command, rc, passed, snippet, notes=""):
    results.append(passed)
    print(f"WITNESS {ac}: {'PASS' if passed else 'FAIL'} - {title}")
    with open(PROV, "a") as fh:
        fh.write(json.dumps({"ac": ac, "title": title, "command": command, "exit_code": rc, "passed": bool(passed),
                             "output_snippet": snippet[:240], "notes": notes, "revision": git(SRC, "rev-parse", "--short=9", "HEAD"),
                             "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}) + "\n")


def cli(root, *args):
    r = subprocess.run([sys.executable, str(TOOL), "--root", str(root), *args], capture_output=True, text=True, env=ENV)
    return r.returncode, (r.stdout + r.stderr).strip()


def witness(ac, title, args, want_rc, must=(), only=None, nfail=None, root=None, notes=""):
    """One CLI run. `must`: regexes that must appear. `only`: every `  FAIL` line must match it (isolation: no OTHER
    predicate rejected the input). `nfail`: exact count of FAIL lines."""
    rc, out = cli(root or W1, *args)
    fails = [ln.strip() for ln in out.splitlines() if ln.strip().startswith("FAIL ")]
    ok = rc == want_rc and all(re.search(m, out) for m in must)
    ok = ok and (only is None or (fails and all(re.search(only, f) for f in fails)))
    ok = ok and (nfail is None or len(fails) == nfail)
    if want_rc != 0:
        ok = ok and "qualifies" not in out.replace("does NOT qualify", "")
    print(f"$ wave_reconcile.py --root <w1> {' '.join(args)}\n  exit={rc} (want {want_rc})\n" + "\n".join("  | " + ln for ln in out.splitlines()[-6:]))
    record(ac, title, f"wave_reconcile.py --root <w1> {' '.join(args)}", rc, ok, (fails[0] if fails else out.splitlines()[-1] if out else "(no output)"), notes)


# ---------------------------------------------------------------- fixture
if W.exists() and any(W.iterdir()):
    sys.exit("scratch dir must be new and empty")
W.mkdir(parents=True, exist_ok=True)
git(SRC, "fetch", "-q", "origin", "development", "main")
TIP = git(SRC, "rev-parse", "refs/remotes/origin/development")
assert git(SRC, "remote", "get-url", "origin").endswith("HiQS-Labs/XYZ-forge.git"), "verify clone origin must be canonical"
G = W / "remote.git"
subprocess.run(["git", "init", "-q", "--bare", str(G)], check=True)
git(G, "fetch", "-q", str(SRC), "refs/remotes/origin/development:refs/heads/development", "refs/remotes/origin/main:refs/heads/main")
git(G, "cat-file", "-e", PUB + "^{commit}")


def set_dev(sha):
    git(G, "update-ref", "refs/heads/development", sha)


W1, W3 = W / "w1", W / "w3"
subprocess.run(["git", "clone", "-q", str(G), str(W1)], check=True)
subprocess.run(["git", "clone", "-q", str(G), str(W3)], check=True)
PARENT = git(W3, "rev-parse", TESTED + "^")


def control(name, author_email, mutate=None, path=None, content=None):
    git(W3, "checkout", "-q", "-b", name, PUB)
    if mutate:
        p = W3 / RECEIPT
        entries = [json.loads(ln) for ln in p.read_text().splitlines() if ln.strip()]
        mutate(entries)
        p.write_text("".join(json.dumps(e) + "\n" for e in entries))
        git(W3, "add", RECEIPT)
    if path:
        (W3 / path).write_text(content)
        git(W3, "add", path)
    git(W3, "-c", "user.name=ctl", "-c", f"user.email={author_email}", "commit", "-q", "--allow-empty", "-m", f"control {name}")
    git(W3, "push", "-q", "origin", f"{name}:refs/heads/{name}")
    return git(W3, "rev-parse", "HEAD")


def set_key(key, value, index=None):
    """Mutate every entry, or only entries[index] (a MIDDLE entry for the mixed control, so a verifier that checks
    only the first entry would pass it and the witness would fail)."""
    def fn(entries):
        for e in entries if index is None else [entries[index]]:
            e[key] = value
    return fn


def control_steps(name, steps):
    """Several bot commits on top of PUB: each step is (path, content) or (path, None) to delete. Used for a bot
    change that a later bot commit reverts (net diff empty, per-commit paths not)."""
    git(W3, "checkout", "-q", "-b", name, PUB)
    for path, content in steps:
        if content is None:
            git(W3, "rm", "-q", "--", path)
        else:
            (W3 / path).parent.mkdir(parents=True, exist_ok=True)
            (W3 / path).write_text(content)
            git(W3, "add", "--", path)
        git(W3, "-c", "user.name=ctl", "-c", f"user.email={BOT}", "commit", "-q", "-m", f"control {name} {path}")
    git(W3, "push", "-q", "origin", f"{name}:refs/heads/{name}")
    return git(W3, "rev-parse", "HEAD")


ORIG_CHANGELOG = subprocess.run(["git", "-C", str(W3), "show", PUB + ":CHANGELOG.md"], capture_output=True, text=True, check=True).stdout
CTL = {
    "gate": control("c-gate", BOT, set_key("gate", "validate.sh --sequential")),
    "result": control("c-result", BOT, set_key("result", "fail")),
    "rc": control("c-rc", BOT, set_key("rc", 1)),
    "tier": control("c-tier", BOT, set_key("tier", "small")),
    "mixed": control("c-mixed", BOT, set_key("gate", "validate.sh --sequential", index=2)),
    "several": control("c-several", BOT, set_key("tested_commit", PARENT, index=0)),
    "nonbot": control("c-nonbot", "human@example.invalid", lambda e: None),
    "undeclared": control("c-undeclared", BOT, path="utils/py/not_declared.py", content="x = 1\n"),
    "revert-undeclared": control_steps("c-revert-undeclared", [("utils/py/not_declared.py", "x = 1\n"), ("utils/py/not_declared.py", None)]),
    "revert-declared": control_steps("c-revert-declared", [("CHANGELOG.md", "# changed\n"), ("CHANGELOG.md", ORIG_CHANGELOG)]),
}
print(f"fixture: PUB={PUB[:9]} TIP={TIP[:9]} controls={ {k: v[:9] for k, v in CTL.items()} }")

# ---------------------------------------------------------------- part 1: the real CLI
set_dev(PUB)
witness("P01", "positive: real run 49030559739 qualifies development at its publishing bot commit", ["--verify-promotion", RUN], 0,
        [rf"ok\s+run {RUN} qualifies {PUB[:10]}"], notes="reads the real run log (no deferred line) and the 5 real receipt entries")
witness("P02", "red: a real FAILED dispatch run with no receipt is refused, naming both checks", ["--verify-promotion", FAILED_RUN], 1,
        ["no committed receipt for run", "conclusion is 'failure'"], notes="also the empty-selection control: no entry matches, so it cannot pass")
witness("P03", "red: a nonexistent run id is a GitHub error (exit 2), never a pass", ["--verify-promotion", "1"], 2, ["gh run view 1 failed"])
witness("P04", "red: PR state, a merged PR is not an open PR into main", ["--verify-promotion", RUN, "--promotion-pr", "1913"], 1,
        ["not an open PR into main"])
for ac, key, rx, nf, title in [
    ("P05", "gate", "receipt gate", None, "wrong gate on every entry"),
    ("P06", "result", "receipt result", None, "failed result on every entry"),
    ("P07", "rc", r"rc 1", None, "nonzero rc with result pass on every entry"),
    ("P08", "tier", r"\(tier\)", None, "tier key on every entry"),
    ("P09", "mixed", "receipt gate", 1, "one bad entry among five valid ones (every entry is checked, not the first)"),
    ("P10", "several", "several tested commits", 1, "entries for one run naming two tested commits"),
    ("P11", "nonbot", "non-bot commits after the tested commit", 1, "a human-authored commit after the tested commit (declared path)"),
    ("P12", "undeclared", "Refusing undeclared", 1, "a bot-authored commit touching an undeclared path"),
    ("P22", "revert-undeclared", "Refusing undeclared", 1, "a bot commit adds an undeclared path and a later bot commit deletes it (net diff empty)"),
]:
    set_dev(CTL[key])
    witness(ac, f"red: {title} refuses at its named check only", ["--verify-promotion", RUN], 1, [rx], only=rx, nfail=nf)
set_dev(CTL["revert-declared"])
witness("P23", "positive control for P22: a bot change to a DECLARED path that a later bot commit reverts still qualifies",
        ["--verify-promotion", RUN], 0, [rf"ok\s+run {RUN} qualifies"])
W4 = W / "w4"
set_dev(PUB)
subprocess.run(["git", "clone", "-q", str(G), str(W4)], check=True)
git(W4, "config", "remote.origin.fetch", "+refs/heads/main:refs/remotes/origin/main")  # origin/development is now excluded
stale = git(W4, "rev-parse", "origin/development")
set_dev(TIP)
rc4, out4 = cli(W4, "--verify-promotion", RUN)
fresh = git(W4, "rev-parse", "origin/development")
record("P25", "red: a clone whose fetch mapping excludes development still verifies the FETCHED tip (stale tracking ref is updated, then refused)",
       f"wave_reconcile.py --root <w4> --verify-promotion {RUN} (remote.origin.fetch restricted to main)", rc4,
       stale == PUB and fresh == TIP and rc4 == 1 and "non-bot commits after the tested commit" in out4, f"before={stale[:9]} after={fresh[:9]} rc={rc4}")
set_dev(TIP)
witness("P13", "red: real current origin/development (human commits follow the tested commit) refuses", ["--verify-promotion", RUN], 1,
        ["non-bot commits after the tested commit"])
# stale local ref: w1 still has origin/development at an older value; verify must fetch past it
set_dev(PUB)
git(W1, "fetch", "-q", "origin", "development")
before = git(W1, "rev-parse", "origin/development")
set_dev(TIP)
rc, out = cli(W1, "--verify-promotion", RUN)
after = git(W1, "rev-parse", "origin/development")
record("P14", "red: a stale local origin/development is fetched past, then refused", f"wave_reconcile.py --root <w1> --verify-promotion {RUN}", rc,
       before == PUB and after == TIP and rc == 1, f"before={before[:9]} after={after[:9]} rc={rc}")
W2 = W / "w2"
subprocess.run(["git", "clone", "-q", str(G), str(W2)], check=True)
git(W2, "remote", "set-url", "origin", str(W / "does-not-exist.git"))
set_dev(PUB)
rc, out = cli(W2, "--verify-promotion", RUN)
record("P15", "red: unreachable origin is exit 2 and never prints a qualifies line", f"wave_reconcile.py --root <w2> --verify-promotion {RUN}", rc,
       rc == 2 and "qualifies" not in out and "git fetch origin development main failed" in out, out.splitlines()[-1] if out else "(no output)")
witness("P16", "recovery: remote back at the publishing commit passes again", ["--verify-promotion", RUN], 0, [rf"ok\s+run {RUN} qualifies"])
for ac, args, rx, title in [
    ("P17", ["--promotion-pr", "5"], "use exactly one of", "--promotion-pr alone is refused"),
    ("P18", ["--verify-promotion", "5", "--dispatch-promotion"], "use exactly one of", "two promotion modes are refused"),
    ("P19", ["--verify-promotion", "5", "--qualify"], "do not combine", "a promotion mode with a qualification mode is refused"),
]:
    witness(ac, title, args, 2, [rx])
witness("P20", "dry-run: dispatch prints its gh commands and runs none", ["--dispatch-promotion", "--dry-run"], 0,
        [r"would run: gh workflow run wave-reconcile\.yml --ref development", r"gh run watch <id> --exit-status"])
witness("P21", "dry-run: open-pr verifies, then names the PR it would create (read-only gh pr list)", ["--open-promotion-pr", RUN, "--dry-run"], 0,
        [r"would (run: gh pr create --base main --head development|reuse open PR)", r"would then re-fetch and verify"])

# ---------------------------------------------------------------- part 2: in-process, one patched answer each
os.environ["GH_REPO"] = ENV["GH_REPO"]  # in-process gh calls: the throwaway remote is not a GitHub remote
sys.path.insert(0, str(UTILS))
import wave_reconcile as wr  # noqa: E402

real_sh, real_json = wr._promo_sh, wr._promo_gh_json
issued = []


def spy_sh(argv, root, timeout=300):
    """Installed as wr._promo_sh for the whole in-process part. Not covered: the receipt reader (`committed_qualifications` calls
    subprocess directly) and `gh run watch` (a direct subprocess call, captured as `watched` and asserted by Q12)."""
    issued.append(list(argv))
    return real_sh(argv, root, timeout)


wr._promo_sh = spy_sh
set_dev(PUB)
wr.promotion_fetch(W1)
SNAP = wr.promotion_snapshot(W1, None)
REAL_LOG = spy_sh(["gh", "run", "view", RUN, "--log"], W1, timeout=900)[1]
record("Q00", "the real run log of 49030559739 has no deferred landing line (log is nonempty)", f"gh run view {RUN} --log", 0,
       len(REAL_LOG) > 1000 and not any(wr.PROMOTION_DEFERRED_LINE.search(ln) for ln in REAL_LOG.splitlines()), f"{len(REAL_LOG)} chars")
def verify(json_patch=None, sh_patch=None):
    wr._promo_gh_json = json_patch or real_json
    wr._promo_sh = sh_patch or spy_sh
    try:
        return wr.promotion_verify(W1, RUN, SNAP)
    finally:
        wr._promo_gh_json, wr._promo_sh = real_json, spy_sh


def run_view_patch(**over):
    def fn(root, args, what):
        out = real_json(root, args, what)
        if args[:2] == ["run", "view"]:
            out = dict(out, **over)
        return out
    return fn


fails, tested = verify(run_view_patch(headSha=PARENT))
record("Q01", "red: the run's reported dispatch head is an ancestor of the tested commit (queued-run case); only the dispatch-head predicate refuses",
       "promotion_verify with gh run view headSha altered", 1, len(fails) == 1 and "dispatch head" in fails[0], "; ".join(fails)[:200],
       "limit: no live queued-run mismatch has been observed; this feeds the same check the violating input")
fails, tested = verify(run_view_patch(conclusion="failure"))
record("Q02", "red: run conclusion not success; only that predicate refuses", "promotion_verify with gh run view conclusion altered", 1,
       len(fails) == 1 and "conclusion is 'failure'" in fails[0], "; ".join(fails)[:200])


def log_patch(argv, root, timeout=300):
    issued.append(list(argv))
    if argv[:3] == ["gh", "run", "view"] and "--log" in argv:
        return 0, REAL_LOG + "\nwave-reconcile: deferred PR #1 — no committed qualification receipt; its own run qualifies it\n", ""
    return real_sh(argv, root, timeout)


fails, tested = verify(sh_patch=log_patch)
record("Q03", "red: a deferred landing line in the run log; only that predicate refuses", "promotion_verify with the run log + one deferred line", 1,
       len(fails) == 1 and "deferred landing line" in fails[0], "; ".join(fails)[:200],
       "limit: no real run log containing the line was available; the real clean log is Q00/P01")
fails, tested = verify()
wr._promo_gh_json = lambda root, args, what: {"conclusion": "success", "headSha": TESTED}
try:
    efails, etested = wr.promotion_verify(W1, "1", SNAP)
finally:
    wr._promo_gh_json = real_json
record("Q18", "red: empty receipt selection with a SUCCESSFUL run; only the no-receipt predicate refuses (isolates P02's second check)",
       "promotion_verify with run 1 reported successful at the tested commit", 1,
       len(efails) == 1 and etested is None and "no committed receipt for run 1" in efails[0], "; ".join(efails)[:200])
record("Q04", "positive control for Q01-Q03: unpatched, the same call passes", "promotion_verify unpatched", 0, not fails and tested == TESTED, f"fails={fails}")


def pr_patch(head, state="OPEN", base="main", ref="development", cross=False):
    def fn(root, args, what):
        if args[:2] == ["pr", "view"]:
            return {"headRefOid": head, "baseRefName": base, "state": state, "headRefName": ref, "isCrossRepository": cross}
        return real_json(root, args, what)
    return fn


wr._promo_gh_json = pr_patch(PUB)
try:
    snap = wr.promotion_snapshot(W1, 77)
    fails, tested = wr.promotion_verify(W1, RUN, snap)
finally:
    wr._promo_gh_json = real_json
record("Q05", "positive: the just-before-merge recheck at an open PR's live head (PR view patched; no open promotion PR exists to read)",
       "promotion_snapshot(pr) + promotion_verify", 0, snap == PUB and not fails, f"snap={snap[:9]} fails={fails}")
wr._promo_gh_json = pr_patch("0" * 40)
try:
    try:
        wr.promotion_snapshot(W1, 77)
        raised = None
    except wr.ReconcileError as exc:
        raised = exc
finally:
    wr._promo_gh_json = real_json
record("Q06", "red: an open PR whose head is not in the fetched history is refused (exit 1)", "promotion_snapshot with an unknown head", 1,
       raised is not None and raised.code == 1, str(raised))
for ac, kw, title in [("Q16", dict(ref="side-branch"), "a PR from another branch at a known qualifying head"),
                      ("Q17", dict(cross=True), "a fork PR whose head branch is named development at a known qualifying head")]:
    wr._promo_gh_json = pr_patch(PUB, **kw)
    try:
        try:
            wr.promotion_snapshot(W1, 77)
            raised = None
        except wr.ReconcileError as exc:
            raised = exc
    finally:
        wr._promo_gh_json = real_json
    record(ac, f"red: {title} is refused (exit 1); only the source predicate differs from the Q05 positive", "promotion_snapshot", 1,
           raised is not None and raised.code == 1 and "not the development branch" in str(raised), str(raised))
wr._promo_gh_json = pr_patch(CTL["nonbot"])
try:
    git(W1, "fetch", "-q", "origin", "c-nonbot")
    snap = wr.promotion_snapshot(W1, 77)
    fails, _ = wr.promotion_verify(W1, RUN, snap)
finally:
    wr._promo_gh_json = real_json
record("Q07", "red: the PR head moved to a human commit after verification; the recheck refuses (redispatch)", "promotion_verify at the moved head", 1,
       any("non-bot" in f for f in fails), "; ".join(fails)[:200])

runs = wr.promotion_list_runs(W1)
ids = [r["databaseId"] for r in runs]
dev_ids = [r["databaseId"] for r in runs if r.get("headBranch") == "development"]
new1 = wr.promotion_new_runs(runs, set(ids) - {dev_ids[0]})
new0 = wr.promotion_new_runs(runs, set(ids))
new2 = wr.promotion_new_runs(runs, set(ids) - set(dev_ids[:2]))
record("Q08", "run selection against the real `gh run list`: none new, one new, two new", "promotion_new_runs on real dispatch history", 0,
       len(ids) > 2 and new0 == [] and new1 == [dev_ids[0]] and len(new2) == 2, f"{len(ids)} real runs; new0={new0} new1={new1} new2={new2}")

calls, watched = [], []


def fake_sh(argv, root, timeout=300):
    calls.append(list(argv))
    issued.append(list(argv))
    if argv[:3] == ["gh", "workflow", "run"]:
        return 0, "", ""
    return real_sh(argv, root, timeout)


def dispatch_case(list_runs, verify_result=([], TESTED)):
    calls.clear(); watched.clear()
    saved = (wr._promo_sh, wr.promotion_list_runs, wr.promotion_verify, wr.time.sleep, wr.subprocess.run)
    wr._promo_sh, wr.promotion_list_runs, wr.promotion_verify = fake_sh, list_runs, lambda *a, **k: verify_result
    wr.time.sleep = lambda s: None
    real_run = subprocess.run
    wr.subprocess.run = lambda argv, **k: (watched.append(list(argv)), Namespace(returncode=0))[1] if argv[:3] == ["gh", "run", "watch"] else real_run(argv, **k)
    try:
        return wr.promotion_dispatch(W1, Namespace(dry_run=False)), None
    except wr.ReconcileError as exc:
        return None, exc
    finally:
        wr._promo_sh, wr.promotion_list_runs, wr.promotion_verify, wr.time.sleep, wr.subprocess.run = saved


def boom(root):
    raise wr.ReconcileError("gh run list failed: simulated", code=2)


rc_, exc = dispatch_case(boom)
record("Q09", "red: no baseline, no dispatch (the run list fails before the dispatch command is ever issued)", "promotion_dispatch with a failing run list", 2,
       exc is not None and not any(c[:3] == ["gh", "workflow", "run"] for c in calls), str(exc))
rc_, exc = dispatch_case(lambda root: [{"databaseId": 1, "headBranch": "development"}])
record("Q10", "red: a dispatch with no new run appearing is refused (exit 2) after dispatching once", "promotion_dispatch, run never appears", 2,
       exc is not None and "no new workflow_dispatch run" in str(exc) and sum(c[:3] == ["gh", "workflow", "run"] for c in calls) == 1, str(exc))
seq = iter([[{"databaseId": 1, "headBranch": "development"}]] + [[{"databaseId": 1, "headBranch": "development"}, {"databaseId": 2, "headBranch": "development"},
                                                                    {"databaseId": 3, "headBranch": "development"}]] * 20)
rc_, exc = dispatch_case(lambda root: next(seq))
record("Q11", "red: two new dispatch runs appearing is ambiguous and refused (exit 2)", "promotion_dispatch, two new runs", 2,
       exc is not None and "several new dispatch runs" in str(exc) and not watched, str(exc))
seq = iter([[{"databaseId": 1, "headBranch": "development"}]] + [[{"databaseId": 1, "headBranch": "development"}, {"databaseId": 2, "headBranch": "development"}]] * 20)
rc_, exc = dispatch_case(lambda root: next(seq))
record("Q12", "positive: exactly one new run is watched by its own id, then verified", "promotion_dispatch, one new run", 0,
       rc_ == 0 and watched == [["gh", "run", "watch", "2", "--exit-status"]], f"watched={watched}",
       "limit: the dispatch itself is faked here; a live dispatch (about an hour of macOS) is not exercised until the next authorized promotion")

created = []
saved = (wr._promo_sh, wr._promo_gh_json)


def open_sh(argv, root, timeout=300):
    issued.append(list(argv))
    if argv[:3] == ["gh", "pr", "create"]:
        created.append(list(argv))
        return 0, "https://github.com/HiQS-Labs/XYZ-forge/pull/9999\n", ""
    return real_sh(argv, root, timeout)


def open_json(root, args, what):
    if args[:2] == ["pr", "list"]:
        return []
    if args[:2] == ["pr", "view"]:
        return {"headRefOid": PUB, "baseRefName": "main", "state": "OPEN", "headRefName": "development", "isCrossRepository": False}
    return real_json(root, args, what)


spy_start = len(issued)
wr._promo_sh, wr._promo_gh_json = open_sh, open_json
try:
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc_ = wr.promotion_open_pr(W1, Namespace(open_promotion_pr=int(RUN), dry_run=False))
finally:
    wr._promo_sh, wr._promo_gh_json = saved
text = buf.getvalue()
forbidden = [c for c in issued[spy_start:] if c[:3] == ["gh", "pr", "merge"] or c[:2] == ["git", "push"] or c[:2] == ["gh", "release"]]
record("Q13", "open-pr (create faked): verifies, creates once, re-verifies at the PR head, prints READY and never merges or pushes",
       "promotion_open_pr with gh pr create faked", 0,
       rc_ == 0 and len(created) == 1 and "READY TO MERGE PR #9999" in text and "not merged" in text and not forbidden,
       text.strip().splitlines()[-1][:200], f"{len(issued) - spy_start} commands issued; none a merge or push")
body = wr.promotion_pr_body(RUN, SNAP, TESTED, [f"- merge {i}" for i in range(60)])
record("Q14", "the PR body names the run, tested commit and verified SHA and truncates 60 merges to 50", "promotion_pr_body", 0,
       RUN in body and TESTED in body and SNAP in body and "- merge 49" in body and "- merge 50" not in body and "and 10 more" in body, body.splitlines()[0])
bad = [c for c in issued if c[:3] == ["gh", "pr", "merge"] or c[:2] == ["git", "push"]]
record("Q15", "no command routed through wr._promo_sh in the in-process part was a merge or a push (scope: not the receipt reader's own git ls-tree/show, and not the `gh run watch` that Q12 checks)", "spy over wr._promo_sh for the whole in-process part", 0,
       bool(issued) and not bad, f"{len(issued)} commands spied; kinds: {sorted({' '.join(c[:2]) for c in issued})}")

print(f"\nSUMMARY: {sum(results)}/{len(results)} witnesses passed")
sys.exit(0 if all(results) else 1)
