#!/usr/bin/env python3
"""express.py — /express hotfix and documentation fast lane driver (GH-267/GH-1080).

One motion, per the design on #267 (v2): fix -> releases DB -> PDDA docs ->
land on the integration branch -> reconcile. This driver is the mechanized form of SOP.md
§4's express-to-development carve-out: the ONLY sanctioned agent path to a
direct integration-branch landing without a human review loop, because the express
qualification checks and an existing registered verifier are asserted up front.
Code hotfixes require behavior coverage; --docs-only selects the existing PDDA
docs suite for ordinary documentation text and images. It does NOT run the full pre-push gate (validate.sh) — that bypass is the
lane's design (GH-267/GH-516) — and every landing leaves a TESTS-RESULTS receipt
saying exactly that (`gate: express-suite`, GH-592).

Landing shape: the qualified commit is pushed directly to the integration branch
(GH-1144: --base, else origin/HEAD, else GitHub's default; `development` in XYZ Forge). The
operator's /express invocation IS the landing authorization; the registered
suite (Step 7), fast-forward update, commit reachability check, and gated
commit-based reconciliation replace the former immediately-merged ghost PR. The
full pre-push gate is bypassed on every express push (XYZ_SKIP_PREPUSH=1).

Exit codes: 0 ok; 3 express-refused (guardrail); 4 environment/dependency.
Every non-preview refusal and every fired run appends a telemetry record under .tick/express/
(runtime state, untracked; mirrored to ~/.config/xyz/events/) so standup can report
the weekly express count. NOT .tick/events/ — that directory is tick's coordination
log, folded by task, and a record without a `task` crashed every projecting verb in
the clone (GH-694).
"""

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import datetime
import sqlite3
from pathlib import Path

EXIT_OK = 0
EXIT_REFUSED = 3
EXIT_ENV = 4

# SOP §4 carve-out names exactly these. Anything else belongs on the normal
# fresh-clone PR lane. Keep in sync with AGENTS.md GH-308 (12 frozen twins).
FROZEN_TWINS = [
    "relay-automation/agy-turn.sh",
    "relay-automation/aider-turn.sh",
    "relay-automation/claude-turn.sh",
    "relay-automation/codex-turn.sh",
    "relay-automation/pi-turn.sh",
    "relay-automation/poll.sh",
    "relay-automation/relay-loop.sh",
    "relay-automation/relay-drive.sh",
    "relay-automation/consult.sh",
    "relay-automation/marathon-drive.sh",
    "relay-automation/swarm-preflight.sh",
    "utils/marathon-plan.sh",
]
# AGENTS.md: "Changes to .tick/events/, src/project.js, relay containment, or
# event/verb shape are usually broader than they look. Treat them as at least
# Costly until proven otherwise." Express never lands Costly work.
KERNEL_SURFACES = [".tick/", "src/project.js", "relay-automation/hooks/", "githooks/"]
# Shared (non-twin) Bash runtime the whole relay surface depends on — refused
# under its own rule name so a reader never sees "frozen twin" for a file the
# repo explicitly says is not one (AGENTS.md, QA finding 4).
SHARED_RUNTIME = "relay-automation/relay-turn-lib.sh"
# The lane's OWN paperwork — the only doc exemptions. A blanket .md exemption
# (the first draft, per deepseek QA F5) would let a gateless merge rewrite
# governance and skills unbounded (PR #270 review finding 5), so this list is
# exactly what the flow itself generates.
# Ledger artifacts: driver-written during the ledger/ship phases and expected
# at landing requalification. An operator hand-edit is refused — verbs only.
DRIVER_LEDGER = ("releases.db", "releases.sql")
# Every adopted projection refreshed by a releases write. Presence is the
# releases app's opt-in signal, so only files already adopted by this checkout
# are accepted as driver output.
RELEASES_PROJECTIONS = (
    "RELEASES-PREVIEW.html",
    "LEADERBOARD.html",
    "LEADERBOARD.md",
)
DRIVER_GENERATED = RELEASES_PROJECTIONS
DEFAULT_MAX_FILES = 4
DEFAULT_MAX_INSERTIONS = 150
DOCS_SUITE = "test/pdda-repo-contract.sh"
# The integration branch express lands on (GH-1144). XYZ Forge's is `development`; main()
# replaces this once per run with resolve_base(). Library callers (the recovery recipe's
# write_receipt) keep this default unless they pass a base explicitly.
BASE = "development"
# GH-1169: True when this driver runs from a vendored host's .xyz/ (set once in main()). The host
# docs lane then uses the host's own PDDA install, forced to full mode as in XYZ Forge.
VENDORED = False
HOST_DOCS_SUITE = "utils/pdda/pdda.sh run"
HOST_DOCS_ENV = {"PDDA_MODE": "full", "PDDA_ACTIVITY_LOG": "/dev/null"}
BRANCH_NAME = re.compile(r"^[A-Za-z0-9._/-]+$")
DOCS_IMAGES = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg")


def is_skill_path(path):
    p = Path(path)
    return len(p.parts) >= 2 and p.parts[0] == "skills" and p.name == "SKILL.md"


def skill_full_route(root, path):
    """GH-1649: does the repo's own route classifier send this path to the full gate?

    One classifier, not two: `utils/ci-route.sh` decides which documents a runtime suite reads
    (merge-cleanup's SKILL.md, everything under relay-xyz/ and relay-automation/). Returns True/False
    on its verdict, None when there is no classifier to ask (a vendored host, or a synthetic
    fixture), and raises RuntimeError when the classifier is present but gives no single verdict."""
    route = os.path.join(root, "utils", "ci-route.sh")
    if VENDORED or not os.path.isfile(route):
        return None
    try:
        res = subprocess.run(["bash", route, "pull_request"], input=path + "\n", cwd=root,
                             capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise RuntimeError("utils/ci-route.sh could not classify %s: %s" % (path, exc))
    verdicts = re.findall(r"^full_required=(true|false)$", res.stdout, re.M)
    if res.returncode != 0 or len(verdicts) != 1:
        raise RuntimeError("utils/ci-route.sh gave no single full_required verdict for %s (rc=%s)" %
                           (path, res.returncode))
    return verdicts[0] == "true"


def _relay_attest():
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import relay_attest
    return relay_attest


def changelog_on_branch(root):
    """GH-1530: only CHANGELOG_WRITES=branch lets a branch (and so express) write CHANGELOG.md;
    the mode resolves via wave_reconcile (env, then .pdda-mode, default off) — one parser."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import wave_reconcile
    return wave_reconcile.read_changelog_writes_mode(root) == "branch"


def find_valid_skill_attestation(root, skill_paths):
    """Find and validate an Approved relay-drive/attest@1 record covering the skill changes.

    Requirements:
    1. An attestation record exists in <git-common-dir>/relay-attest/*.json.
    2. record, error = relay_attest.load(...) returns a non-null record.
    3. record["status"] == "Approved".
    4. ok, reason = relay_attest.candidate_ok(record, head_sha, root) returns ok is True.
    5. Each skill path has no uncommitted working-tree modifications vs HEAD.
    """
    ra = _relay_attest()
    try:
        attest_dir = os.path.join(ra.git_common_dir(root), "relay-attest")
    except Exception as exc:
        return None, "cannot resolve relay-attest directory: %s" % exc

    if not os.path.isdir(attest_dir):
        return None, "no relay-attest directory at %s (run /relay-xyz review first)" % attest_dir

    records = [os.path.join(attest_dir, f) for f in os.listdir(attest_dir) if f.endswith(".json")]
    if not records:
        return None, "no attestation records found in %s (run /relay-xyz review first)" % attest_dir

    head_res = git(root, "rev-parse", "HEAD", check=False)
    if head_res.returncode != 0:
        return None, "cannot resolve HEAD commit: %s" % head_res.stderr.strip()
    head_sha = head_res.stdout.strip()

    records.sort(key=lambda p: os.path.getmtime(p), reverse=True)

    rejection_reasons = []
    for r_path in records:
        try:
            with open(r_path, "r", encoding="utf-8") as rf:
                raw_data = json.load(rf)
        except Exception as e:
            rejection_reasons.append("%s unreadable (%s)" % (os.path.basename(r_path), e))
            continue

        if not isinstance(raw_data, dict):
            rejection_reasons.append("%s not a JSON object" % os.path.basename(r_path))
            continue

        task_id = raw_data.get("task")
        relay_file = raw_data.get("relay_file")
        if not task_id:
            rejection_reasons.append("%s missing task" % os.path.basename(r_path))
            continue

        record, err = ra.load(task_id, expected_reviewer=None, relay_file=relay_file,
                              target_repo=root, path=r_path, any_reviewer=True)
        if not record:
            rejection_reasons.append("%s invalid: %s" % (os.path.basename(r_path), err))
            continue

        if record.get("status") != "Approved":
            rejection_reasons.append("%s status is %s (must be Approved)" %
                                     (os.path.basename(r_path), record.get("status")))
            continue

        ok, reason = ra.candidate_ok(record, head_sha, root)
        if not ok:
            rejection_reasons.append("%s candidate check failed for HEAD %s: %s" %
                                     (os.path.basename(r_path), head_sha[:12], reason))
            continue

        dirty_skills = []
        for sp in skill_paths:
            diff_res = git(root, "diff", "--quiet", "HEAD", "--", sp, check=False)
            if diff_res.returncode != 0:
                dirty_skills.append("%s has uncommitted working-tree diff vs HEAD %s" % (sp, head_sha[:12]))
                continue
            status_res = git(root, "status", "--porcelain=v1", "-uall", "--", sp, check=False).stdout.strip()
            if status_res:
                dirty_skills.append("%s is dirty in working tree vs HEAD %s" % (sp, head_sha[:12]))
                continue

        if dirty_skills:
            return None, "; ".join(dirty_skills)

        return record, None

    return None, "; ".join(rejection_reasons) or "no matching attestation record for HEAD %s" % head_sha[:12]


def is_documentation_update(root, path):
    """Ordinary prose/assets, not executable policy or text-shaped runtime inputs."""
    p = Path(path)
    ordinary = (path in ("README.md", "CHANGELOG.md")
                or path.startswith(("docs/", "PROJECT/1-INBOX/", "PROJECT/2-WORKING/",
                                    "PROJECT/3-COMPLETED/", "PROJECT/4-MISC/", "relay-system/"))
                or (path.startswith("assets/") and p.suffix.lower() in DOCS_IMAGES)
                or is_skill_path(path))
    if not ordinary or p.suffix.lower() not in (".md", ".txt", ".rst") + DOCS_IMAGES:
        return False
    if p.name in ("AGENTS.md", "CLAUDE.md") or p.name.endswith(".generated.md"):
        return False
    full = Path(root, path)
    # Check the old mode too: deleting/renaming an executable is still a code change.
    old_mode = git(root, "ls-tree", "origin/" + BASE, "--", path).stdout.split(" ", 1)[0]
    if old_mode in ("100755", "120000", "160000"):
        return False
    return not full.is_symlink() and (not full.exists() or (full.is_file() and not full.stat().st_mode & 0o111))


def resolve_base(root, repo, explicit=None):
    """The run's integration branch: --base, else origin/HEAD, else GitHub's recorded
    default branch. A candidate counts only if origin/<candidate> exists. None means
    unresolved — never guess from which refs happen to exist (GH-1144)."""
    candidates = [explicit] if explicit else []
    if not explicit:
        head = git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD", check=False)
        if head.returncode == 0 and head.stdout.strip().startswith("origin/"):
            candidates.append(head.stdout.strip()[len("origin/"):])
        else:
            try:
                r = gh(["repo", "view", repo, "--json", "defaultBranchRef", "--jq", ".defaultBranchRef.name"], check=False)
            except OSError:  # no gh on PATH: unresolved, never a traceback
                r = None
            if r is not None and r.returncode == 0:
                candidates.append(r.stdout.strip())
    for name in candidates:
        if name and BRANCH_NAME.match(name) and ".." not in name and \
                git(root, "rev-parse", "--verify", "--quiet", "refs/remotes/origin/" + name, check=False).returncode == 0:
            return name
    return None


def _harness_paths():
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import harness_paths
    return harness_paths


def harness_tool(root, rel):
    """A harness tool for this run: the vendored .xyz/ copy in a host (never a same-named host
    file, GH-1169), else the repository's own copy (canonical layout, unchanged)."""
    if VENDORED:
        home = _harness_paths().harness_home(anchor_file=os.path.abspath(__file__))
        if os.path.isfile(os.path.join(home, rel)):
            return os.path.join(home, rel)
    return os.path.join(root, rel)


def suite_file(suite):
    """The file a suite spelling runs: the host PDDA script for HOST_DOCS_SUITE, else the suite path."""
    return "utils/pdda/pdda.sh" if suite == HOST_DOCS_SUITE else suite


def suite_argv(root, suite):
    if suite == HOST_DOCS_SUITE:
        return ["bash", os.path.join(root, "utils", "pdda", "pdda.sh"), "run"]
    return ["bash", os.path.join(root, suite)]


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def die(msg, code=EXIT_ENV):
    sys.stderr.write(msg.rstrip() + "\n")
    sys.exit(code)


def refuse(root, rule, reason, issue=None, dry_run=False):
    if not dry_run:
        write_tick(root, "express-refused", issue=issue, rule=rule, reason=reason)
    sys.stderr.write("express-refused: rule=%s — %s\n" % (rule, reason))
    sys.exit(EXIT_REFUSED)


def write_tick(root, verb, **fields):
    # GH-694: a sibling of tick's log, never inside it. `readAllEvents` parses every *.jsonl under
    # .tick/events/ with no schema check and `project.js` folds by `task`; the bare analytics record
    # once written there left `tick info`/`release`/`relay-drive.sh` dead in the clone
    # (`localeCompare of undefined`). The record now carries the tick 0.2.0 envelope for parity with
    # the central mirror below (#702), and `project.js` skips non-`task.*` types as defense in depth —
    # but it is analytics, not coordination, so it never lands in .tick/events/ (#699).
    events = os.path.join(root, ".tick", "express")
    now_dt = datetime.datetime.now(datetime.timezone.utc)
    ts = now_dt.strftime("%Y-%m-%dT%H-%M-%S.%f")[:-3] + "Z"
    now_str = now_dt.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
    target = "gh-%s" % fields.get("issue") if fields.get("issue") else "lane"
    filename = "%s-%s-%s.jsonl" % (ts, verb, target)
    ev_type = "express." + verb.replace("express-", "")
    task_id = "GH-%s" % fields.get("issue") if fields.get("issue") else "lane"
    rec = dict(
        schema_version="0.2.0",
        ts=now_str,
        type=ev_type,
        task=task_id,
        agent="express",
        at=now_str,
        actor="express",
        verb=verb,
    )
    rec.update({k: v for k, v in fields.items() if v is not None})
    payload = json.dumps(rec) + "\n"
    try:
        os.makedirs(events, exist_ok=True)
        path = os.path.join(events, filename)
        tmp_path = path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write(payload)
        os.replace(tmp_path, path)
    except OSError as exc:  # telemetry must never block the lane, only complain
        sys.stderr.write("express: tick write failed (%s)\n" % exc)

    # Mirror to central telemetry store (GH-516)
    try:
        central = os.path.expanduser("~/.config/xyz/events")
        os.makedirs(central, exist_ok=True)
        cpath = os.path.join(central, filename)
        ctmp = cpath + ".tmp"
        with open(ctmp, "w", encoding="utf-8") as f:
            f.write(payload)
        os.replace(ctmp, cpath)
    except OSError:
        pass



def git(root, *args, check=True, env=None):
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    r = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True, env=merged_env)
    if check and r.returncode != 0:
        die("git %s failed: %s" % (" ".join(args[:2]), r.stderr.strip()))
    return r



def gh(args, check=True):
    r = subprocess.run(["gh"] + list(args), capture_output=True, text=True)
    if check and r.returncode != 0:
        die("gh %s failed: %s" % (args[0], r.stderr.strip()))
    return r


def releases_app(root):
    app = harness_tool(root, os.path.join("utils", "py", "releases_app.py"))
    if not os.path.isfile(app):
        die("releases_app.py not found under %s — express requires a canonical-repo layout" % root)
    return app


def run_releases(root, *args, check=True):
    r = subprocess.run([sys.executable, releases_app(root)] + list(args),
                       cwd=root, capture_output=True, text=True)
    if check and r.returncode != 0:
        die("releases %s failed: %s" % (args[0], (r.stderr or r.stdout).strip()))
    return r


# ── provenance receipt (GH-592) ───────────────────────────────────────────
# The one producer of express evidence. The receipt's `commit` is the identity
# `wave_reconcile.py --gate` reads (check_provenance_receipts matches it against
# the landing's mergeCommit.oid); `gate` states what actually ran — the
# registered suite, never the full pre-push gate. Errors are fatal: a receipt
# that silently failed to write would be the GH-425 shape again.

RECEIPT_CASE = "express-landing"
RECEIPT_GATE = "express-suite"


def normalize_suite(suite):
    """One spelling for the registered suite everywhere it is compared: landing,
    receipt `command`, and resume's expectation (GH-592 I4)."""
    suite = suite.strip()
    if suite == HOST_DOCS_SUITE:
        return suite
    if not suite.startswith("test/"):
        suite = "test/" + suite
    return suite


def receipt_command(suite):
    return "bash %s" % normalize_suite(suite)


def valid_express_receipt(rec, sha, issue, suite):
    """The one predicate for dedup AND resume: identity + success + the exact suite."""
    return (isinstance(rec, dict)
            and "pr" not in rec and "pr_number" not in rec  # express evidence is commit-identified only
            and rec.get("commit") == sha
            and rec.get("issue") == issue
            and rec.get("case") == RECEIPT_CASE
            and rec.get("gate") == RECEIPT_GATE
            and type(rec.get("rc")) is int and rec.get("rc") == 0
            and rec.get("result") == "pass"
            and rec.get("command") == receipt_command(suite))


def _receipt_lines_match(text, sha, issue, suite):
    for line in text.splitlines():
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if valid_express_receipt(rec, sha, issue, suite):
            return True
    return False


def find_receipt(root, sha, issue, suite):
    """Repo-relative path of the first working-tree receipt satisfying
    valid_express_receipt, scanning every TESTS-RESULTS/**/provenance.jsonl by
    content (not path) so a date boundary never yields a duplicate. Symlinked
    files are not evidence (the real matcher skips them too). None if absent.
    Used for dedup at write time; resume uses find_committed_receipt."""
    results = os.path.join(root, "TESTS-RESULTS")
    if not os.path.isdir(results):
        return None
    for dirpath, dirs, files in os.walk(results):
        dirs.sort()
        if "provenance.jsonl" not in files:
            continue
        path = os.path.join(dirpath, "provenance.jsonl")
        if os.path.islink(path) or not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except OSError:
            continue
        if _receipt_lines_match(text, sha, issue, suite):
            return os.path.relpath(path, root)
    return None


def find_committed_receipt(root, sha, issue, suite):
    """Like find_receipt but reads ONLY what HEAD tracks (`git ls-files` +
    `git show HEAD:<path>`), so an ignored, untracked, or symlinked file can never
    stand in for committed evidence (GH-592 I1)."""
    ls = git(root, "ls-files", "-z", "--", "TESTS-RESULTS", check=False).stdout
    for rel in sorted(p for p in ls.split("\0") if p.endswith("/provenance.jsonl")):
        mode = git(root, "ls-files", "-s", "--", rel, check=False).stdout.split(" ", 1)[0]
        if mode == "120000":  # symlink blob
            continue
        shown = git(root, "show", "HEAD:%s" % rel, check=False)
        if shown.returncode != 0:
            continue
        if _receipt_lines_match(shown.stdout, sha, issue, suite):
            return rel
    return None


def write_receipt(root, sha, issue, suite, rc, base=None):
    """Append the landing's receipt and return its repo-relative path. `rc` is the
    real exit status of the suite run in THIS process — never inferred. Idempotent
    on a valid existing record for the same sha/issue/suite. Write errors raise."""
    existing = find_receipt(root, sha, issue, suite) if rc == 0 else None
    if existing:
        return existing
    rel_dir = os.path.join("TESTS-RESULTS", "%s+GH-%d-express" % (
        datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d"), issue))
    rel = os.path.join(rel_dir, "provenance.jsonl")
    rec = {
        "timestamp": now_iso(), "commit": sha, "issue": issue, "case": RECEIPT_CASE,
        "gate": RECEIPT_GATE, "command": receipt_command(suite), "rc": rc,
        "result": "pass" if rc == 0 else "fail",
        "environment": "express driver, direct %s push" % (base or BASE),
    }
    os.makedirs(os.path.join(root, rel_dir), exist_ok=True)
    full = os.path.join(root, rel)
    if os.path.islink(full):
        die("refusing to write a receipt through a symlink: %s" % rel)
    with open(full, "a+", encoding="utf-8") as f:
        f.seek(0, os.SEEK_END)
        if f.tell() > 0:
            f.seek(f.tell() - 1)
            if f.read(1) != "\n":  # an interrupted or unterminated prior line must not swallow ours
                f.write("\n")
        f.write(json.dumps(rec) + "\n")
    return rel


RECOVERY_RECIPE = (
    "no COMMITTED valid express receipt bound to commit %s for issue #%d and suite %s. Resume writes no "
    "evidence. Recover in a FRESH disposable full clone with the script in skills/2-daily/express/SKILL.md "
    "(section 'Recovery recipe'): it checks out %s, requires a clean baseline via git diff-index/ls-files "
    "(each inspection fails closed), snapshots HEAD + porcelain + remotes + local-config hash to a log "
    "OUTSIDE the tree, runs `%s` recording rc immediately, re-snapshots, and VOIDs on any difference. "
    "Only then, from clean %s: python3 -c 'import sys; sys.path.insert(0,\"%s\"); import express; "
    "print(express.write_receipt(\".\", \"%s\", %d, \"%s\", <rc>, base=\"%s\"))'; commit receipt + recovery-run.log under "
    "TESTS-RESULTS/*+GH-%d-express/, run `bash githooks/install.sh --check` immediately before pushing (the recipe "
    "installs the hook first in this fresh clone; never --no-verify; a vendored host omits both githooks lines), "
    "push to %s, re-run resume --base %s."
)


def recovery_recipe(sha, issue, suite):
    # GH-1169: a vendored host runs its PDDA gate in full mode, and its driver lives under .xyz/.
    run = (" ".join("%s=%s" % kv for kv in HOST_DOCS_ENV.items()) + " bash " + suite) if suite == HOST_DOCS_SUITE \
        else "bash %s" % suite
    py = ".xyz/utils/py" if VENDORED else "utils/py"
    return RECOVERY_RECIPE % (sha[:12], issue, suite, sha, run, BASE, py, sha, issue, suite, BASE, issue, BASE, BASE)


def gate_check(root):
    installer = os.path.join(root, "githooks", "install.sh")
    if not os.path.isfile(installer):
        if VENDORED:
            # GH-1169: a vendored host has no Forge gate stub. Accept its own pre-push hook (the
            # effective path honours core.hooksPath), or say plainly that it has none; express's
            # own landing push bypasses pre-push by lane design either way.
            hook = git(root, "rev-parse", "--git-path", "hooks/pre-push", check=False).stdout.strip()
            hook = hook if os.path.isabs(hook) else os.path.join(root, hook)
            if hook and os.path.isfile(hook) and os.access(hook, os.X_OK):
                return True, "host pre-push hook %s" % hook
            return True, ("none — this host has no pre-push hook (the landing push bypasses pre-push "
                          "by lane design)")
        return False, "githooks/install.sh is missing"
    r = subprocess.run(["bash", installer, "--check"], cwd=root,
                       capture_output=True, text=True)
    return r.returncode == 0, (r.stderr or r.stdout).strip()


# ── change-set plumbing ──────────────────────────────────────────────────────

def change_paths(root):
    """Every path the fix touches vs origin/<base>: pre-committed branch diff
    plus uncommitted tracked changes and untracked files."""
    paths = set()
    dev_rev = git(root, "rev-parse", "origin/" + BASE, check=False)
    if dev_rev.returncode == 0:
        d = git(root, "diff", "--no-renames", "--name-only", "origin/%s..HEAD" % BASE, check=False).stdout
        for line in d.splitlines():
            line = line.strip().strip('"')
            if line:
                paths.add(line)
    porcelain = git(root, "status", "--no-renames", "--porcelain=v1", "-uall", check=False).stdout
    for line in porcelain.splitlines():
        if not line.strip():
            continue
        p = line[3:].strip().strip('"')
        if " -> " in p:  # rename: take the destination
            p = p.split(" -> ")[1]
        paths.add(p)
    return sorted(paths)


def path_fingerprint(path):
    """Content identity for a qualified path, including untracked trees.

    The suite is arbitrary code. Comparing status paths alone cannot detect it
    rewriting an already-qualified file, so landing snapshots bytes and shape
    immediately before and after the suite runs.
    """
    if not os.path.lexists(path):
        return "missing"
    if os.path.islink(path):
        return "link:" + os.readlink(path)
    if os.path.isfile(path):
        digest = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        return "file:%o:%s" % (os.stat(path).st_mode, digest.hexdigest())
    if os.path.isdir(path):
        digest = hashlib.sha256()
        for name in sorted(os.listdir(path)):
            child = os.path.join(path, name)
            digest.update(name.encode("utf-8", "surrogateescape"))
            digest.update(b"\0")
            digest.update(path_fingerprint(child).encode("utf-8", "surrogateescape"))
            digest.update(b"\0")
        return "dir:" + digest.hexdigest()
    st = os.lstat(path)
    return "other:%d:%d" % (st.st_mode, st.st_size)


def snapshot_paths(root, paths):
    return {p: path_fingerprint(os.path.join(root, p)) for p in paths}


def driver_projection_paths(root):
    paths = set(DRIVER_LEDGER)
    paths.update(p for p in RELEASES_PROJECTIONS if os.path.lexists(os.path.join(root, p)))
    return paths


def core_paths(root, issue, paths):
    return [p for p in paths if not is_doc_path(root, issue, p)]


def is_doc_path(root, issue, p):
    """Only express-owned paperwork for this issue is outside size bounds."""
    if (p == "CHANGELOG.md" and changelog_on_branch(root)) or p == capture_doc_path(root, issue):
        return True
    if p.startswith("relay-system/") and p.endswith(".md"):
        # Match dated review transcripts (relay-system/YYYY-MM-DD/*.md), not root docs
        rel = p[len("relay-system/"):]
        return "/" in rel and not rel.startswith("/")
    return False


def insertions(root, issue, paths, expect_driver=frozenset(), docs_only=False):
    total = 0
    numstat = git(root, "diff", "origin/" + BASE, "--numstat", check=False).stdout
    tracked = {}
    for line in numstat.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0] != "-":
            tracked[parts[2]] = int(parts[0])
    for p in paths:
        if is_doc_path(root, issue, p) or p in expect_driver:
            continue
        if docs_only and Path(p).suffix.lower() in DOCS_IMAGES:
            continue  # image assets count as files, not arbitrary binary newline counts
        if p in tracked:
            total += tracked[p]
        elif os.path.isfile(os.path.join(root, p)):  # untracked new file
            with open(os.path.join(root, p), encoding="utf-8", errors="replace") as f:
                total += sum(1 for _ in f)
    return total


# ── step 0–3: check ──────────────────────────────────────────────────────────

def cmd_check(args, expect_driver=frozenset()):
    root = args.root

    if not os.path.isdir(os.path.join(root, ".git")):
        die("not a git repo: %s" % root)

    branch = git(root, "branch", "--show-current").stdout.strip()
    if branch in ("development", "main", BASE, ""):
        refuse(root, "task-branch",
               "express runs from a task branch cut off origin/%s (SOP §4), "
               "not from %r" % (BASE, branch or "(detached)"), issue=args.issue)

    origin_dev = git(root, "rev-parse", "origin/" + BASE, check=False)
    if origin_dev.returncode != 0:
        refuse(root, "task-clone", "origin/%s not found — clone from the GitHub remote" % BASE, issue=args.issue)
    is_ancestor = git(root, "merge-base", "--is-ancestor", "origin/" + BASE, "HEAD", check=False)
    if is_ancestor.returncode != 0:
        refuse(root, "task-clone",
               "task branch is not based on origin/%s — rebase onto origin/%s" % (BASE, BASE),
               issue=args.issue)
    commit_count_res = git(root, "rev-list", "--count", "origin/%s..HEAD" % BASE, check=False)
    commit_count = int(commit_count_res.stdout.strip() or "0") if commit_count_res.returncode == 0 else 0
    if commit_count > 2:
        refuse(root, "too-many-commits",
               "the task branch carries %d commits ahead of origin/%s (> 2 allowed); "
               "express lands small hotfixes with <= 2 local commits — route to normal PR lane" % (commit_count, BASE),
               issue=args.issue)

    # Gate wiring is proven, not assumed (PR #270 review finding 3): hooks do
    # not travel with a clone. Express itself bypasses the hook on its own pushes
    # (XYZ_SKIP_PREPUSH=1, lane design); this check keeps the clone's ordinary
    # pushes gated so the lane cannot be used from an ungated clone.
    wired, detail = gate_check(root)
    gate_detail = detail if VENDORED and not os.path.isfile(os.path.join(root, "githooks", "install.sh")) else "canonical pre-push stub"
    if not wired:
        refuse(root, "gate-unwired",
               "`bash githooks/install.sh --check` did not prove the canonical gate stub; "
               "run `bash githooks/install.sh` first (GH-549: wiring is per clone): %s" % detail,
               issue=args.issue)

    paths = change_paths(root)
    if not paths:
        refuse(root, "empty", "no changes present — nothing to express", issue=args.issue)

    for p in paths:
        if p in DRIVER_LEDGER and p not in expect_driver:
            refuse(root, "ledger-hand-edit",
                   "%s is a releases-ledger artifact — never hand-edited (verbs only); only "
                   "the driver's own ledger phase may carry it" % p, issue=args.issue)
        if p in DRIVER_GENERATED and p not in expect_driver:
            refuse(root, "driver-output-hand-edit",
                   "%s is generated by releases/roadmap verbs; only the driver's own "
                   "projection refresh may carry it" % p, issue=args.issue)

    core = [p for p in paths if not is_doc_path(root, args.issue, p) and p not in expect_driver]
    docs_only = getattr(args, "docs_only", False)
    attest_rec = None
    if docs_only:
        # Paperwork is exempt from size bounds, not from docs eligibility.
        generated = set(expect_driver) & driver_projection_paths(root)
        for p in paths:
            if p in generated:
                continue
            if not is_documentation_update(root, p):
                refuse(root, "docs-only", "%s is not an ordinary documentation text/image update; "
                       "use the normal PR or code hotfix lane" % p, issue=args.issue)
            if is_skill_path(p):
                try:
                    full = skill_full_route(root, p)
                except RuntimeError as exc:
                    refuse(root, "docs-only", "%s — refusing rather than guessing (fail closed)" % exc,
                           issue=args.issue)
                if full:
                    refuse(root, "docs-only",
                           "%s routes to the full gate (utils/ci-route.sh), so the docs suite cannot "
                           "verify it; use the code hotfix lane with the registered suite that covers "
                           "it (merge-cleanup: --suite test/gh436-merge-cleanup.sh) or the normal PR "
                           "lane" % p, issue=args.issue)

    # GH-1649: a SKILL.md is agent instructions, reviewed the same way in every lane (GH-1348 asked
    # this of --docs-only alone, which left the code hotfix lane landing skill edits unreviewed).
    skill_paths = [p for p in core if is_skill_path(p)]
    if skill_paths:
        attest_rec, attest_err = find_valid_skill_attestation(root, skill_paths)
        if not attest_rec:
            refuse(root, "skill-unattested",
                   "skill file(s) [%s] require an Approved relay attestation receipt in "
                   ".git/relay-attest/ in every express lane (run /relay-xyz QA first): %s" %
                   (", ".join(skill_paths), attest_err),
                   issue=args.issue)

    # Step 2 — hard refusals. Frozen twins, kernel surfaces, containment.
    for p in core:
        if p in FROZEN_TWINS:
            refuse(root, "frozen-twin",
                   "%s is a frozen Bash twin (GH-308) — the trailer flow "
                   "needs human judgment, not an express lane" % p, issue=args.issue)
        if p == SHARED_RUNTIME:
            refuse(root, "shared-runtime",
                   "%s is the shared Bash runtime dependency (not a twin, AGENTS.md) — "
                   "too load-bearing for an express lane" % p, issue=args.issue)
        if p.endswith(".sh") and (p.startswith("utils/") or p.startswith("relay-automation/")):
            refuse(root, "no-new-bash",
                   "%s — new/edited .sh under utils/ or relay-automation/ is rejected by the "
                   "GH-551 guard; express will not carry it" % p, issue=args.issue)
        for surface in KERNEL_SURFACES:
            if p == surface or p.startswith(surface):
                refuse(root, "kernel-surface",
                       "%s is a coordination-kernel / containment surface (AGENTS: at least "
                       "Costly) — express lands risk-bounded work only" % p, issue=args.issue)
        if p.startswith("scratch/") or p.startswith("temp/") or p.endswith((".bak", ".orig", ".rej")):
            refuse(root, "scratch", "%s is scratch/editor output — commit-worthy paths only" % p, issue=args.issue)

    # Step 1 — bounds. Only this issue's capture doc (and CHANGELOG under CHANGELOG_WRITES=branch) never count.
    if len(core) > args.max_files:
        refuse(root, "too-many-files",
               "%d core files > bound %d — route to the normal PR lane" % (len(core), args.max_files),
               issue=args.issue)
    ins = insertions(root, args.issue, paths, expect_driver, docs_only=docs_only)
    if ins > args.max_insertions:
        refuse(root, "too-large",
               "%d insertions > bound %d — route to the normal PR lane" % (ins, args.max_insertions),
               issue=args.issue)
    # PROJECT files count against both bounds, but paperwork is not a product
    # subsystem for the independent single-subsystem rule.
    non_test = [p for p in core if not p.startswith(("test/", "PROJECT/"))]
    tops = {p.split("/")[0] for p in non_test}
    if len(tops) > 1 and not docs_only:
        allow_multi = getattr(args, "allow_multi_subsystem", False)
        micro_diff = (len(core) <= 2 and ins <= 30)
        if not allow_multi and not micro_diff:
            refuse(root, "multi-subsystem",
                   "core paths span %s — express is single-subsystem by contract "
                   "(pass --allow-multi-subsystem or keep <= 30 insertions across <= 2 files)" % ", ".join(sorted(tops)),
                   issue=args.issue)

    # Step 3 — the issue must exist and be OPEN (closed => maybe already landed).
    iv = gh(["issue", "view", str(args.issue), "-R", args.repo, "--json", "state,title"], check=False)
    if iv.returncode != 0:
        refuse(root, "issue-missing", "gh cannot resolve issue #%s in %s" % (args.issue, args.repo), issue=args.issue)
    meta = json.loads(iv.stdout)
    if meta.get("state") != "OPEN":
        refuse(root, "issue-closed",
               "issue #%s is %s — the work may already be landed; run the preflight "
               "already-landed probes before re-doing it" % (args.issue, meta.get("state")), issue=args.issue)

    # Step 4 — the fix names the existing suite that covers it, registered in validate.sh (GH-831:
    # no new suites; a fix no existing suite covers goes through /start-task instead).
    suite = normalize_suite(args.suite)
    # Only the docs lane maps the host PDDA command to its script; outside it the spelling is not
    # a suite file and refuses suite-missing (GH-1169 plan QA: no docs bypass by spelling).
    if not os.path.isfile(os.path.join(root, suite_file(suite) if docs_only else suite)):
        refuse(root, "suite-missing", "%s does not exist — name the existing suite that covers the fix (GH-831: no new suites)" % suite, issue=args.issue)
    host_docs = docs_only and VENDORED and suite == HOST_DOCS_SUITE  # bound to the lane, not the spelling
    validate = os.path.join(root, "validate.sh")
    if not host_docs and not os.path.isfile(validate):
        refuse(root, "suite-unregistered",
               "no validate.sh TESTS registry in this repo — code hotfixes need a registered suite (GH-1169)",
               issue=args.issue)
    vbody = ""
    if not host_docs:
        with open(validate, encoding="utf-8", errors="replace") as f:
            vbody = f.read()
    if not host_docs and ('"%s"' % os.path.basename(suite)) not in vbody:
        refuse(root, "suite-unregistered",
               "%s is not registered in validate.sh TESTS — an unregistered suite never runs in the gate" % suite,
               issue=args.issue)

    print("express-check%s: PASS" % (" [dry-run]" if getattr(args, "dry_run", False) else ""))
    print("  issue   : #%s %s" % (args.issue, meta.get("title", "")))
    print("  files   : %d core, %d insertions (bounds %d/%d)" % (len(core), ins, args.max_files, args.max_insertions))
    print("  suite   : %s (%s)" % (suite, "host PDDA gate, PDDA_MODE=full; no runtime coverage claim" if host_docs
                                    else "registered docs gate; no runtime coverage claim" if docs_only else "registered"))
    if attest_rec is not None:
        print("  attest  : Approved (%s by %s, reviewed %s)" %
              (attest_rec["task"], attest_rec["reviewer"], attest_rec["reviewed_head"][:12]))
    if VENDORED:  # canonical output stays exactly as before GH-1169
        print("  gate    : %s" % gate_detail)
    print("  changes : %s" % ", ".join(paths))
    return dict(issue=args.issue, title=meta.get("title", ""), paths=paths, suite=suite,
                insertions=ins, branch=branch)


# ── step 5: docs born complete ───────────────────────────────────────────────

def slugify(title):
    s = re.sub(r"[^A-Za-z0-9]+", "-", title).strip("-").upper()
    return s[:60]


def cmd_docs(args):
    root = args.root
    # GH-592 I8: the scaffold names the suite (Status table, acceptance line, CHANGELOG
    # bullet); validate it before ANY write so a missing --suite cannot leave a half-born doc.
    if not (args.suite or "").strip():
        die("express-docs: --suite is required (the existing registered suite that covers the fix, e.g. "
            "test/<existing-suite>.sh) — nothing was written")
    docs_only = getattr(args, "docs_only", False)
    qualification = ("Documentation update qualified for /express; docs gate {suite}; no runtime coverage claim"
                     if docs_only else "Fix qualified for /express; existing suite {suite} covers it")
    acceptance = ("Documentation gate {suite} verifies doc hygiene, not runtime behavior; manual content/link/rendering evidence belongs in the operator summary"
                  if docs_only else "Existing suite {suite} covers the fix and is its landing gate; no new suite (GH-831)")
    iv = gh(["issue", "view", str(args.issue), "-R", args.repo, "--json", "state,title,url"])
    meta = json.loads(iv.stdout)

    slug = args.slug or slugify(meta["title"])
    doc = os.path.join(root, "PROJECT", "2-WORKING", "GH-%d-%s.md" % (args.issue, slug))
    write_changelog = changelog_on_branch(root)  # GH-1530
    cl_note = " (+ CHANGELOG entry)" if write_changelog else ""
    if getattr(args, "dry_run", False):
        print("express-docs [dry-run]: would write capture doc %s%s" % (os.path.relpath(doc, root), cl_note))
        return dict(doc=os.path.relpath(doc, root))
    if os.path.isfile(doc):
        refuse(root, "doc-exists", "%s already exists — express does not overwrite capture docs" % doc, issue=args.issue)
    os.makedirs(os.path.dirname(doc), exist_ok=True)

    today = datetime.date.today().isoformat()
    body = """---
title: "GH-{n}: {t}"
status: Active
created: {d}
updated: {d}
owner: operator (via /express)
gh_issue: {n}
source: {src}
doc_type: {doc_type}
complexity: 2
risk: 2
effort: 2
ratings_provisional: true
goal: >
  Express {kind} (GH-267 lane): {t}
---

# GH-{n} — {t}

## Status

| What was just completed | What's next |
|---|---|
| {qualification} (green asserted at landing, Step 7; receipt in TESTS-RESULTS/) | Reconcile promotes this doc when issue #{n} closes |

## Acceptance Criteria

- [x] {acceptance}. (Step 7 refuses to land unless it is green; the TESTS-RESULTS receipt records the run — express-suite, not the full pre-push gate).
- [x] Bounded diff (express qualification passed).

## Merge evidence

- (recorded at landing by the /express driver)

## PRS proposal

- pri 70: express hotfix critical path priority
- sev 60: express lane bounded fix severity
- appeal 50: express lane neutral appeal default
- effort 85: express lane cheap single-suite effort

## Lessons Learned (For Future Agents)

- Landed via the /express fast lane (GH-267): the fix, its suite and this doc moved as
  one motion (plus the CHANGELOG entry when CHANGELOG_WRITES=branch); consult the .tick express-fired event for the
  run's receipts. Operator-supplied summary: {sm}
""".format(n=args.issue, t=meta["title"], d=today, src=meta["url"], suite=args.suite, sm=args.summary or "(none)",
           kind="documentation update" if docs_only else "hotfix", doc_type="documentation" if docs_only else "bugfix",
           qualification=qualification.format(suite=args.suite), acceptance=acceptance.format(suite=args.suite))
    with open(doc, "w", encoding="utf-8") as f:
        f.write(body)

    # CHANGELOG — newest-first under a fresh dated Unreleased section; only under
    # CHANGELOG_WRITES=branch (off/landing: express does not append; the post-landing synthesis skips direct commit landings, GH-1487).
    if not write_changelog:
        print("express-docs: born complete -> %s" % os.path.relpath(doc, root))
        return dict(doc=os.path.relpath(doc, root))
    cl = os.path.join(root, "CHANGELOG.md")
    bullet = ("- **GH-%d: %s.** (express %s, GH-267 lane; "
              "existing suite %s as the landing gate.)\n" % (args.issue, meta["title"],
              "documentation update" if docs_only else "hotfix", normalize_suite(args.suite)))
    entry = "## [Unreleased] - %s\n\n### Fixed\n%s\n" % (today, bullet)
    with open(cl, encoding="utf-8", errors="replace") as f:
        cbody = f.read()
    m = re.search(r"^## \[", cbody, re.M)
    if m and today in cbody[m.start():m.start() + 40]:
        # Today's section exists: append under its Fixed list, or create the
        # Fixed list if the section lacks one — the entry is never silently
        # dropped (QA finding 3).
        hdr_nl = cbody.index("\n", m.start()) + 1
        nxt = re.search(r"^## \[", cbody[hdr_nl:], re.M)
        section_end = hdr_nl + nxt.start() if nxt else len(cbody)
        fx = re.search(r"^### Fixed[^\n]*\n", cbody[hdr_nl:section_end], re.M)
        if fx:
            insert_at = hdr_nl + fx.end()
        else:
            insert_at = hdr_nl
            bullet = "\n### Fixed\n" + bullet
        cbody = cbody[:insert_at] + bullet + cbody[insert_at:]
    elif m:
        cbody = cbody[:m.start()] + entry + cbody[m.start():]
    else:
        cbody += "\n" + entry
    with open(cl, "w", encoding="utf-8") as f:
        f.write(cbody)

    print("express-docs: born complete -> %s%s" % (os.path.relpath(doc, root), cl_note))
    return dict(doc=os.path.relpath(doc, root))


# ── step 6: ledger ───────────────────────────────────────────────────────────

def qualified_roadmap_row(root, repo, number, dry_run=False):
    """GH-646: number alone never selects another repository's task."""
    from releases_app import resolve_roadmap_identity, _origin_repo_identity
    try:
        conn = sqlite3.connect(Path(root, "releases.db").resolve().as_uri() + "?mode=ro", uri=True)
    except sqlite3.Error as exc:
        refuse(root, "roadmap-identity", "existing ledger unavailable: %s" % exc,
               issue=number, dry_run=dry_run)
    conn.row_factory = sqlite3.Row
    try:
        repos = {r["id"]: r["slug"] for r in conn.execute("SELECT id,slug FROM repos")}
        matches = []
        for row in conn.execute("SELECT * FROM roadmap_items WHERE gh_number = ?", (number,)):
            identity = resolve_roadmap_identity(row, repos, _origin_repo_identity(root))
            if identity["identity_valid"] and identity["repo"] == repo:
                matches.append(dict(row))
        if len(matches) > 1:
            refuse(root, "roadmap-identity", "multiple owned roadmap rows for exact issue", issue=number, dry_run=dry_run)
        return matches[0] if matches else None
    except sqlite3.Error as exc:
        refuse(root, "roadmap-identity", "ledger identity source unsupported: %s" % exc,
               issue=number, dry_run=dry_run)
    finally:
        conn.close()


def cmd_ledger(args):
    root = args.root
    iv = gh(["issue", "view", str(args.issue), "-R", args.repo, "--json", "state,title,url,createdAt,body"])
    meta = json.loads(iv.stdout)

    if getattr(args, "dry_run", False):
        print("express-ledger [dry-run]: would park roadmap row and dial in manifest for GH-%d" % args.issue)
        return dict(release=args.release or "(active)")

    db = os.path.join(root, "releases.db")
    if not os.path.isfile(db):
        die("no releases.db under %s — express requires the releases ledger" % root)

    # Task 3 & Task 11: Create row at pickup with real rating
    from releases_app import parse_prs_proposal, _RATED_RE
    rated_token = getattr(args, "rated", None)
    if rated_token:
        token = "(rated %s)" % rated_token
        m = _RATED_RE.search(token)
        if not m:
            refuse(root, "rating-shape", "malformed --rated %s" % rated_token, issue=args.issue)
        vals = [int(g) for g in m.groups()]
        if vals == [50, 50, 50, 50] or all(v <= 5 for v in vals):
            refuse(root, "rating-placeholder", "express refuses placeholder rating %s (Task 11)" % rated_token, issue=args.issue)

    row = qualified_roadmap_row(root, args.repo, args.issue)

    if row is None:
        doc = args.doc_path
        if not doc:
            cands = sorted(
                p for p in os.listdir(os.path.join(root, "PROJECT", "2-WORKING"))
                if p.startswith("GH-%d-" % args.issue)) if os.path.isdir(os.path.join(root, "PROJECT", "2-WORKING")) else []
            if not cands:
                refuse(root, "no-doc", "run `express docs` first (or pass --doc-path)", issue=args.issue)
            doc = "PROJECT/2-WORKING/" + cands[0]
        if not rated_token:
            issue_body = meta.get("body") or ""
            doc_body = ""
            doc_file = os.path.join(root, doc)
            if os.path.isfile(doc_file):
                with open(doc_file, encoding="utf-8", errors="replace") as f:
                    doc_body = f.read()
            prs = parse_prs_proposal(issue_body) or parse_prs_proposal(doc_body)
            if prs:
                rated_token = "%d/%d/%d/%d" % (prs["pri"], prs["sev"], prs["appeal"], prs["effort"])
            else:
                refuse(root, "rating-unrated",
                       "no valid PRS proposal in issue #%d or %s; pass --rated P/S/A/E" % (args.issue, doc),
                       issue=args.issue)

        run_releases(root, "roadmap", "pickup",
                     "--issue-num", str(args.issue),
                     "--doc-path", doc,
                     "--rated", rated_token,
                     "--title", meta["title"],
                     "--issue-url", meta["url"])
        print("express-ledger: parked roadmap row for GH-%d -> %s (rated %s)" % (args.issue, doc, rated_token))
    else:
        print("express-ledger: roadmap row already parked (%s)" % row["global_id"])

    # dial-in into the named release (default: the active one from `releases next`)
    rel = args.release
    if not rel:
        nxt = run_releases(root, "next").stdout
        m = re.search(r"gid=(rel-[0-9A-Z]+)", nxt)
        if not m:
            refuse(root, "no-active-release", "`releases next` names no release gid: %s" % nxt.strip(), issue=args.issue)
        rel = m.group(1)
    run_releases(root, "manifest", "dial-in", meta["url"], "--gid", rel,
                 "--reason", "express %s (GH-267 lane)" % datetime.date.today().isoformat())
    print("express-ledger: dialed into %s" % rel)
    return dict(release=rel)


# ── steps 7–11: land + reconcile ─────────────────────────────────────────────

def args_repo():
    return os.environ.get("EXPRESS_REPO", "HiQS-Labs/XYZ-forge")


def cmd_land(args):
    root = args.root
    qualify_root_repository(args, "roadmap-identity")
    # `run` sets `_expect_driver` in-process; a bare `land` invocation never has
    # it (fresh argparse Namespace) and must recompute the same allowlist itself
    # so the documented four-step flow isn't refused for what its own earlier
    # `docs`/`ledger` steps wrote (GH-278 review finding — see expect_driver_paths).
    supplied = getattr(args, "_expect_driver", None)
    expect = set(supplied) if supplied is not None else expect_driver_paths(root, args.issue)
    state = cmd_check(args, expect_driver=expect)  # re-qualify at landing time
    row = qualified_roadmap_row(root, args.repo, args.issue, dry_run=getattr(args, "dry_run", False))
    if row is None:
        # Admission preview refusals are read-only, including telemetry. Older
        # pre-admission diagnostics retain their existing behavior.
        refuse(root, "roadmap-identity", "no exact owned issue row; run express ledger first", issue=args.issue,
               dry_run=getattr(args, "dry_run", False))
    admission = ["roadmap", "update", "--gid", row["global_id"], "--accepted-start"]
    if getattr(args, "dry_run", False):
        admission.append("--dry-run")
    run_releases(root, *admission)
    state = cmd_check(args, expect_driver=expect)  # include only existing driver ledger projections
    suite = state["suite"]
    before_paths = set(state["paths"])
    before_content = snapshot_paths(root, before_paths)

    # Step 7 — the fix's own suite must be green right now.
    if getattr(args, "dry_run", False):
        print("express-land [dry-run]: would run suite %s" % suite)
    else:
        env = dict(os.environ, **HOST_DOCS_ENV) if suite == HOST_DOCS_SUITE else None
        r = subprocess.run(suite_argv(root, suite), cwd=root, env=env)
        if r.returncode != 0:
            refuse(root, "suite-red", "%s exited %d — no red suite rides the express lane" % (suite, r.returncode),
                   issue=args.issue)
        state["suite_rc"] = r.returncode  # the real result; closeout's receipt records exactly this

        wired, detail = gate_check(root)
        if not wired:
            refuse(root, "gate-unwired",
                   "the suite changed or disabled the canonical pre-push gate: %s" % detail,
                   issue=args.issue)

    # TOCTOU close (PR #270 review finding 4): the suite just ran arbitrary
    # code — re-snapshot and require the tree to still be exactly the qualified
    # diff plus the driver's own projections, then stage ONLY those paths.
    after = set(change_paths(root))
    drift = sorted(before_paths ^ after)
    content_drift = sorted(p for p in before_paths & after
                           if before_content[p] != path_fingerprint(os.path.join(root, p)))
    drift.extend(p for p in content_drift if p not in drift)
    if drift:
        refuse(root, "tree-drift",
               "qualified paths or content changed after the suite ran (%s) — express stages "
               "exactly the bytes it qualified, nothing the suite generated" % ", ".join(drift),
               issue=args.issue)

    if getattr(args, "dry_run", False):
        print("express-land [dry-run]: PASS — would commit %s, push to origin/%s, close issue #%d, and reconcile"
              % (", ".join(sorted(after)), BASE, args.issue))
        return dict(sha="dry-run", release=args.release or "(active)")

    # Step 8 — commit the one-motion change set (explicit pathspecs, never -A).
    git(root, "add", "--", *sorted(after))
    msg = ("%s(GH-%d): %s [express]\n\nExpress lane (GH-267): update + suite + born-complete doc "
           "(+ CHANGELOG when CHANGELOG_WRITES=branch) in one motion.\n\nCloses #%d\n" %
           ("docs" if getattr(args, "docs_only", False) else "fix", args.issue, state["title"], args.issue))
    git(root, "commit", "-m", msg)
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    # Step 7 ran the registered suite; the FULL pre-push gate is bypassed by lane design
    # (GH-267/GH-516) — not a duplicate. The receipt written in closeout says so.
    git(root, "push", "origin", "HEAD:" + BASE, env={"XYZ_SKIP_PREPUSH": "1"})

    # ── post-push closeout — from the clean, current base branch (finding 2) ──
    try:
        # The task branch is done; ship/reconcile state must never ride it, and
        # wave_reconcile requires a clean base-branch tree.
        git(root, "checkout", "-q", BASE)
        git(root, "pull", "--ff-only", "origin", BASE)
        dirty = git(root, "status", "--porcelain=v1", check=False).stdout.strip()
        if dirty:
            die("%s is not clean after pull — refusing closeout over: %s" %
                (BASE, dirty.replace("\n", "; ")))
        reached = git(root, "merge-base", "--is-ancestor", sha, "origin/" + BASE, check=False)
        if reached.returncode != 0:
            die("direct-pushed commit %s is not reachable from origin/%s" % (sha, BASE))
        closeout(root, args, sha, suite, state)
    except BaseException as exc:  # every post-push failure leaves a receipt
        if isinstance(exc, SystemExit):
            reason = "SystemExit(%s)" % exc.code
        else:
            reason = "%s: %s" % (type(exc).__name__, exc)
        write_tick(root, "express-reconcile-failed", issue=args.issue, commit=sha,
                   sha=sha, reason=reason[:300])
        sys.stderr.write("express-reconcile-failed: %s\n" % reason)
        if isinstance(exc, (SystemExit, KeyboardInterrupt)):
            raise
        sys.exit(EXIT_ENV)


def active_release(root):
    nxt = run_releases(root, "next").stdout
    mrel = re.search(r"gid=(rel-[0-9A-Z]+)", nxt)
    return mrel.group(1) if mrel else None


def closeout(root, args, sha, suite, state):
    """Steps 9–11 from the resolved base: ship, close, reconcile, PERSIST — fail closed.

    A downgraded failure here would leave a closed issue with an active doc and
    a remote manifest still dialed_in — the GH-205 trap with extra steps — so
    every fault exits non-zero with an express-reconcile-failed tick instead."""
    # Step 9a (GH-592) — the receipt. Written only now: after the clean-base-branch and
    # reachability checks (so no cleanliness guard ever sees it untracked) and from the
    # same process that ran Step 7, so `rc` is the suite's real exit status.
    receipt = write_receipt(root, sha, args.issue, suite, state.get("suite_rc", 0))
    # Step 9 — ship with evidence (post-push, so sha + receipts exist).
    rel = args.release or active_release(root)
    if rel:
        iv = gh(["issue", "view", str(args.issue), "-R", args.repo, "--json", "url"])
        url = json.loads(iv.stdout)["url"]
        run_releases(root, "manifest", "ship", url, "--gid", rel,
                     "--evidence", "%s; registered suite %s green (express-suite, not the full gate); "
                     "receipt %s; direct %s push (express)" % (sha, suite, receipt, BASE))

    # Step 10 — the default-branch commit says "Closes #N"; verify closure and
    # close explicitly if GitHub has not processed it.
    iv = gh(["issue", "view", str(args.issue), "-R", args.repo, "--json", "state"], check=False)
    if iv.returncode == 0 and json.loads(iv.stdout)["state"] != "CLOSED":
        gh(["issue", "close", str(args.issue), "-R", args.repo,
            "--comment", "Express update landed directly on %s: %s (suite %s green)" % (BASE, sha, suite)])

    # wave_reconcile refuses a dirty tree. Persist the ship transaction first,
    # then reconcile from the clean committed base-branch state.
    persist_closeout(root,
                     "chore(releases): express ship GH-%d (commit %s)" %
                     (args.issue, sha[:12]), extra_paths=(receipt,))

    # Step 11 — reconcile the direct landing by commit identity, under --gate: the
    # reconciler must find the receipt just persisted (--gate proves attribution,
    # not test success). Failure is fatal — never a stderr footnote.
    reconcile_gated(root, sha)

    persist_closeout(root,
                     "chore(pdda): express reconcile GH-%d (commit %s)" %
                     (args.issue, sha[:12]))

    write_tick(root, "express-fired", issue=args.issue, sha=sha,
               suite=suite, release=rel, files=len(state["paths"]), insertions=state["insertions"])
    print("express-land: commit %s pushed to %s, issue #%d closed, mfi shipped against %s, reconcile persisted"
          % (sha[:12], BASE, args.issue, rel or "(none)"))
    # GH-690: the task clone outlives this run; point at the sanctioned retirement tool
    print("clone retirement: this task clone can be retired via /merge-cleanup (merge-cleanup skill) once its landings are verified")
    return dict(sha=sha, release=rel)


def reconcile_gated(root, sha):
    """wave_reconcile --commit <sha> --base <base> --gate from the clean base branch; print its
    stdout so the gate outcome is visible in the landing output."""
    wr = harness_tool(root, os.path.join("utils", "py", "wave_reconcile.py"))
    if not os.path.isfile(wr):
        die("wave_reconcile.py missing under %s — cannot reconcile commit %s" % (root, sha))
    cmd = [sys.executable, wr, "--commit", sha, "--root", root, "--base", BASE, "--gate"]
    r = subprocess.run(cmd, cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        err = r.stderr or r.stdout
        die("reconcile FAILED for commit %s after the ship transaction was persisted. "
            "Fix and run `wave_reconcile.py --commit %s --base %s --gate` on %s:\n%s" %
            (sha, sha, BASE, BASE, err[-500:]))
    if r.stdout.strip():
        sys.stdout.write(r.stdout if r.stdout.endswith("\n") else r.stdout + "\n")


CLOSEOUT_ALLOWLIST_PREFIXES = (
    "PROJECT/2-WORKING/",
    "PROJECT/3-COMPLETED/",
    "PROJECT/4-MISC/",
    ".tick/",
)
CLOSEOUT_ALLOWLIST_FILES = {
    "releases.db",
    "releases.sql",
    "RELEASES-PREVIEW.html",
    "LEADERBOARD.html",
    "LEADERBOARD.md",
    "CHANGELOG.md",
}


def is_allowed_closeout_path(p):
    if p in CLOSEOUT_ALLOWLIST_FILES:
        return True
    for prefix in CLOSEOUT_ALLOWLIST_PREFIXES:
        if p.startswith(prefix):
            return True
    return False


def require_gate_wired(root, what):
    """GH-1576: refuse (die) unless `bash githooks/install.sh --check` proves the canonical stub.
    Express pushes with XYZ_SKIP_PREPUSH=1 by lane design, so this is the wiring proof for its pushes."""
    wired, detail = gate_check(root)
    if not wired:
        die("refusing %s: `bash githooks/install.sh --check` did not prove the canonical gate stub; "
            "run `bash githooks/install.sh` first (GH-1576): %s" % (what, detail))


def persist_closeout(root, message, extra_paths=()):
    """Persist one cleanly delimited closeout transaction. `extra_paths` grants
    exactly the named files (the landing's receipt) for this one transaction;
    every other path outside the allowlist — including anything else under
    TESTS-RESULTS/ — is still refused (GH-592)."""
    paths = change_paths(root)
    if not paths:
        return False
    extra = set(extra_paths)
    disallowed = [p for p in paths if not (is_allowed_closeout_path(p) or p in extra)]
    if disallowed:
        die("refusing closeout persistence over unexpected dirty path(s): %s" % ", ".join(disallowed))
    # GH-1576: checked twice. The early check refuses BEFORE anything is committed, so a clone that
    # is unwired at this point leaves the closeout dirty and uncommitted, and `resume` (which
    # publishes exactly this retained transaction, see resume_pending_closeout) recovers it after
    # `bash githooks/install.sh`. The check immediately before the push is the one that guarantees
    # the push itself never goes out from an unwired clone.
    require_gate_wired(root, "closeout persistence")
    git(root, "add", "--", *paths)
    git(root, "commit", "-m", message)
    require_gate_wired(root, "closeout push")
    git(root, "push", "origin", BASE, env={"XYZ_SKIP_PREPUSH": "1"})
    return True


def capture_doc_path(root, issue):
    wd = os.path.join(root, "PROJECT", "2-WORKING")
    if os.path.isdir(wd):
        cands = sorted(p for p in os.listdir(wd) if p.startswith("GH-%d-" % issue))
        if cands:
            return "PROJECT/2-WORKING/" + cands[0]
    return None


def expect_driver_paths(root, issue):
    """Driver-written outputs express may already have produced for this issue:
    the capture doc (if born), the lane's CHANGELOG entry (CHANGELOG_WRITES=branch only), and any adopted
    releases/roadmap projections. `run` computes this in-process before calling
    `cmd_land`; a standalone `land` invocation (SKILL.md's documented four-step
    form: check / docs / ledger / land, each its own process) has no other way
    to learn what an earlier standalone `docs`/`ledger` step wrote, so `cmd_land`
    falls back to recomputing the same set itself (GH-278 review finding)."""
    paths = driver_projection_paths(root)
    if changelog_on_branch(root):
        paths.add("CHANGELOG.md")
    doc = capture_doc_path(root, issue)
    if doc:
        paths.add(doc)
    return paths


def commit_closes_issue(body, issue):
    """Check if commit message contains a closing reference for the exact issue number."""
    # Pattern 1: closing keyword followed by #issue or GH-issue with word boundaries
    p1 = rf"\b(?:closes?|closed|fix(?:es|ed)?|resolves?|resolved)[ \t]*:?[ \t]+(?:#|GH-){issue}\b"
    if re.search(p1, body, re.IGNORECASE):
        return True
    # Pattern 2: title trailer (#issue) or (GH-issue) with word boundaries
    p2 = rf"\([ \t]*(?:#|GH-){issue}\b[ \t]*\)"
    if re.search(p2, body, re.IGNORECASE):
        return True
    return False


def resolve_landing_commit(root, issue, explicit_sha=None):
    """Resolve and validate the exact landing commit for an issue on origin/<base>."""
    if explicit_sha:
        res = git(root, "rev-parse", "--verify", "%s^{commit}" % explicit_sha, check=False)
        if res.returncode != 0:
            die("Commit %s cannot be resolved locally" % explicit_sha)
        sha = res.stdout.strip()
        reached = git(root, "merge-base", "--is-ancestor", sha, "origin/" + BASE, check=False)
        if reached.returncode != 0:
            die("Commit %s is not reachable from origin/%s (unpushed or local-only commit)" % (sha[:12], BASE))
        body = git(root, "log", "-1", "--format=%B", sha, check=False).stdout
        if not commit_closes_issue(body, issue):
            die("Commit %s does not close issue #%d (missing closing reference in commit message)" % (sha[:12], issue))
        return sha

    # Auto-resolution from origin/<base>
    log_res = git(root, "log", "origin/" + BASE, "-n", "50", "--format=%H%x00%B%x00", check=False)
    if log_res.returncode != 0 or not log_res.stdout.strip():
        die("Could not read commit log from origin/%s" % BASE)

    entries = log_res.stdout.split("\x00\n")
    candidates = []
    ship_commit_sha_for_issue = None

    for entry in entries:
        if not entry.strip():
            continue
        parts = entry.split("\x00", 1)
        if len(parts) != 2:
            continue
        c_sha, c_body = parts[0].strip(), parts[1].strip()

        if commit_closes_issue(c_body, issue):
            candidates.append(c_sha)

        # Check for post-landing ship commit for this issue:
        # chore(releases): express ship GH-999 (commit 1234567890ab)
        m_ship = re.search(rf"^chore\(releases\):\s*express\s+ship\s+GH-{issue}\b.*\(commit\s+([0-9a-fA-F]+)\)",
                           c_body, re.MULTILINE)
        if m_ship and not ship_commit_sha_for_issue:
            ship_commit_sha_for_issue = m_ship.group(1)

    if candidates:
        landing_sha = candidates[0]
        print("express-resume: resolved landing commit %s for GH-%d" % (landing_sha[:12], issue))
        return landing_sha

    if ship_commit_sha_for_issue:
        res = git(root, "rev-parse", "--verify", "%s^{commit}" % ship_commit_sha_for_issue, check=False)
        if res.returncode == 0:
            s_sha = res.stdout.strip()
            reached = git(root, "merge-base", "--is-ancestor", s_sha, "origin/" + BASE, check=False)
            if reached.returncode == 0:
                s_body = git(root, "log", "-1", "--format=%B", s_sha, check=False).stdout
                if commit_closes_issue(s_body, issue):
                    print("express-resume: resolved landing commit %s cited in ship commit for GH-%d" %
                          (s_sha[:12], issue))
                    return s_sha

    die("Could not automatically resolve landing commit for GH-%d. Pass --sha <SHA> explicitly." % issue)


def check_manifest_state(root, issue_url, rel):
    """Safely query manifest state for an issue in a release without assuming schema existence."""
    db = os.path.join(root, "releases.db")
    if not os.path.isfile(db):
        return None
    try:
        conn = sqlite3.connect(Path(db).resolve().as_uri() + "?mode=ro", uri=True)
        try:
            cur = conn.cursor()
            tables = {row[0] for row in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {"manifest_items", "issue_refs", "releases"}.issubset(tables):
                return None
            row = cur.execute("""SELECT mi.state FROM manifest_items mi
                                 JOIN issue_refs ir ON ir.id = mi.issue_ref_id
                                 JOIN releases r ON r.id = mi.release_id
                                 WHERE r.global_id = ? AND ir.url = ?
                                 ORDER BY mi.id DESC LIMIT 1""",
                              (rel, issue_url)).fetchone()
            return row[0] if row else None
        finally:
            conn.close()
    except Exception:
        return None


def qualify_root_repository(args, code="resume-identity"):
    """A separately owned ledger row cannot authorize landing another repo's code."""
    dry = getattr(args, "dry_run", False)
    try:
        repo_env = os.environ.copy()
        repo_env.pop("GH_REPO", None)  # an override is not proof of this landing root
        actual = subprocess.run(["gh", "repo", "view", "--json", "nameWithOwner"],
                                cwd=args.root, env=repo_env, capture_output=True, text=True, timeout=10)
        metadata = json.loads(actual.stdout) if actual.returncode == 0 else None
        if not isinstance(metadata, dict) or metadata.get("nameWithOwner") != args.repo:
            raise ValueError("requested repository differs from the landing root repository")
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        refuse(args.root, code, str(exc), issue=args.issue, dry_run=dry)


def qualify_resume_identity(args):
    """Legacy SHA/number receipts need independent repository and native proof."""
    from releases_app import read_native_issue
    dry = getattr(args, "dry_run", False)
    qualify_root_repository(args)
    try:
        row = qualified_roadmap_row(args.root, args.repo, args.issue, dry_run=dry)
        if row is None:
            raise ValueError("no exact owned roadmap issue row")
        read_native_issue(args.repo, args.issue, row["issue_url"])
        return row
    except (ValueError, OSError, sqlite3.Error, subprocess.TimeoutExpired) as exc:
        refuse(args.root, "resume-identity", str(exc), issue=args.issue, dry_run=dry)


def pending_closeout_receipt(root, issue, sha, suite, branch):
    """GH-1576 (F4): read-only. The repo-relative receipt path when the dirty tree is exactly this
    issue's retained, uncommitted ship closeout, else None. Nothing is staged, committed or pushed.

    `persist_closeout` refuses an unwired clone BEFORE committing, which leaves the closeout the
    driver already produced (ledger ship, projections, this commit's receipt) dirty on the base
    branch. After `bash githooks/install.sh` the documented recovery is this same `resume`. The state
    qualifies only when the branch is the base branch, this issue's valid receipt for this commit and
    suite is among the dirty paths (`find_receipt`), and every other dirty path is on the closeout
    allowlist; anything else keeps resume's clean-tree refusal."""
    if branch != BASE:
        return None
    receipt = find_receipt(root, sha, issue, suite)
    if not receipt:
        return None
    paths = change_paths(root)
    if receipt not in paths or any(p != receipt and not is_allowed_closeout_path(p) for p in paths):
        return None
    return receipt


def publish_pending_closeout(root, issue, sha, receipt):
    """GH-1576 (F4): publish the retained closeout found by `pending_closeout_receipt`. Called by
    `cmd_resume` only AFTER identity qualification and the --dry-run return, so a preview or a
    request for another repository never reaches `persist_closeout`. Publication is the original
    closeout's own `persist_closeout` (both wiring checks, allowlist, push); the receipt is not
    regenerated and the suite is not rerun. Returns the porcelain that is still dirty ('' = clean)."""
    persist_closeout(root, "chore(releases): express ship GH-%d (commit %s)" % (issue, sha[:12]),
                     extra_paths=(receipt,))
    print("express-resume: published the retained closeout for commit %s (receipt %s)" % (sha[:12], receipt))
    return git(root, "status", "--porcelain=v1", check=False).stdout.strip()


def cmd_resume(args):
    """Recover/resume an interrupted express run: ensure issue is closed, complete reconciliation,
    and persist/push remaining artifacts."""
    root = args.root
    issue = args.issue

    # 1. Check working tree cleanliness before doing ANY operations (regardless of branch)
    cur_branch = git(root, "branch", "--show-current", check=False).stdout.strip()
    dirty = git(root, "status", "--porcelain=v1", check=False).stdout.strip()
    sha = suite = pending = None
    if dirty:
        # GH-1576 (F4): the one dirty tree resume accepts is this issue's own closeout transaction,
        # left uncommitted when the wiring check refused it. Only recognised here (read-only);
        # it is published below, after identity qualification and the --dry-run return.
        sha = resolve_landing_commit(root, issue, args.sha)
        suite = normalize_suite(args.suite)
        pending = pending_closeout_receipt(root, issue, sha, suite, cur_branch)
        if not pending:
            die("working tree is not clean on %s — stash or discard before resuming: %s" %
                (cur_branch, dirty.replace("\n", "; ")))

    # 2. Resolve and validate the landing commit identity and reachability
    sha = sha or resolve_landing_commit(root, issue, args.sha)
    suite = suite or normalize_suite(args.suite)

    # Before preview, checkout, close, ship or reconcile: a number-only receipt
    # cannot transfer landing authority to another repository. No new start.
    owned_row = qualify_resume_identity(args)

    if getattr(args, "dry_run", False):
        if pending:
            print("express-resume [dry-run]: would publish the retained closeout (receipt %s)" % pending)
        print("express-resume [dry-run]: would ensure issue #%d closed, reconcile commit %s, and persist/push" % (issue, sha[:12]))
        return dict(issue=issue, sha=sha)

    # GH-1576 (F4): the retained closeout is published only now, past qualification and the preview.
    if pending:
        left = publish_pending_closeout(root, issue, sha, pending)
        if left:
            die("working tree is not clean on %s after publishing the retained closeout: %s" %
                (cur_branch, left.replace("\n", "; ")))

    # 3. Switch to a clean base-branch checkout if on another branch
    if cur_branch != BASE:
        git(root, "checkout", "-q", BASE)
        git(root, "pull", "--ff-only", "origin", BASE)
        dirty_after = git(root, "status", "--porcelain=v1", check=False).stdout.strip()
        if dirty_after:
            die("%s is not clean after pull — refusing resume over: %s" %
                (BASE, dirty_after.replace("\n", "; ")))

    # 4b (GH-592). Evidence gate BEFORE issue close / ship: resume never writes or
    # infers a receipt. A COMMITTED receipt (read from HEAD, never the working
    # tree) satisfying valid_express_receipt must already exist; otherwise refuse
    # with the recovery recipe. An uncommitted receipt is ordinary dirt — the
    # cleanliness guards above already refused it and the operator commits it.
    receipt = find_committed_receipt(root, sha, issue, suite)
    if not receipt:
        die("express-resume: " + recovery_recipe(sha, issue, suite))
    print("express-resume: committed receipt %s attributes commit %s" % (receipt, sha[:12]))

    # 4. Check and close issue if still open
    iv = gh(["issue", "view", str(issue), "-R", args.repo, "--json", "state"], check=False)
    if iv.returncode == 0 and json.loads(iv.stdout).get("state") != "CLOSED":
        gh(["issue", "close", str(issue), "-R", args.repo,
            "--comment", "Express update landed directly on %s: %s (resumed closeout)" % (BASE, sha)])
        print("express-resume: closed issue #%d" % issue)

    # 5. Ship manifest item if still dialed_in
    rel = args.release or active_release(root)
    if rel:
        mstate = check_manifest_state(root, owned_row["issue_url"], rel)
        if mstate == "dialed_in":
            run_releases(root, "manifest", "ship", owned_row["issue_url"], "--gid", rel,
                         "--evidence", "%s; direct %s push (express resume)" % (sha, BASE))
            persist_closeout(root, "chore(releases): express ship GH-%d (commit %s)" % (issue, sha[:12]))
            print("express-resume: shipped manifest item for issue #%d against %s" % (issue, rel))
        elif mstate == "shipped":
            print("express-resume: manifest item already shipped for issue #%d against %s" % (issue, rel))

    # 6. Reconcile — gated on the receipt above (GH-592)
    reconcile_gated(root, sha)

    persisted = persist_closeout(root, "chore(pdda): express reconcile GH-%d (commit %s)" % (issue, sha[:12]))
    if persisted:
        print("express-resume: reconciliation committed and pushed for commit %s" % sha[:12])
    else:
        print("express-resume: reconciliation already clean for commit %s" % sha[:12])

    write_tick(root, "express-resumed", issue=issue, commit=sha)
    return dict(issue=issue, sha=sha)


def cmd_run(args):
    root = args.root
    qualify_root_repository(args, "roadmap-identity")
    cmd_check(args)  # first qualification: the operator's diff, nothing else
    cmd_docs(args)
    cmd_ledger(args)
    if getattr(args, "dry_run", False):
        args._expect_driver = set()
    else:
        doc = capture_doc_path(root, args.issue)
        if not doc:
            refuse(root, "no-doc", "express docs did not produce a capture doc", issue=args.issue)
        # Landing requalification must accept exactly what the driver itself wrote
        # (finding 1) — never a blanket exemption.
        args._expect_driver = expect_driver_paths(root, args.issue)
    cmd_land(args)


def main():
    ap = argparse.ArgumentParser(prog="express.py", description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=os.getcwd())
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p, issue_required=True):
        p.add_argument("--repo", default=args_repo())
        p.add_argument("--issue", type=int, required=issue_required)
        p.add_argument("--suite")
        p.add_argument("--docs-only", action="store_true",
                       help="ordinary documentation text/images; use the existing PDDA docs suite, not runtime coverage")
        p.add_argument("--max-files", type=int, default=DEFAULT_MAX_FILES)
        p.add_argument("--max-insertions", type=int, default=DEFAULT_MAX_INSERTIONS)
        p.add_argument("--allow-multi-subsystem", action="store_true", default=False,
                       help="permit core changes across multiple top-level directories")
        p.add_argument("--dry-run", action="store_true", default=False,
                       help="preview operations without modifying files or git state")
        p.add_argument("--base", help="integration branch to land on (default: origin/HEAD, else GitHub's default branch)")

    p = sub.add_parser("check", help="steps 0-3: tree, bounds, forbidden surfaces, issue, suite")
    common(p)
    p.set_defaults(fn=cmd_check)

    p = sub.add_parser("docs", help="step 5: born-complete capture doc (+ CHANGELOG entry only when CHANGELOG_WRITES=branch)")
    common(p)
    p.add_argument("--slug")
    p.add_argument("--summary")
    p.set_defaults(fn=cmd_docs)

    p = sub.add_parser("ledger", help="step 6: roadmap add (if absent) + manifest dial-in")
    common(p)
    p.add_argument("--release")
    p.add_argument("--doc-path")
    p.add_argument("--rated")
    p.set_defaults(fn=cmd_ledger)

    p = sub.add_parser("land", help="steps 7-11: suite, direct push to the base branch, ship, close, reconcile")
    common(p)
    p.add_argument("--release")
    p.set_defaults(fn=cmd_land)

    p = sub.add_parser("resume", help="recover/resume an interrupted express landing and complete reconciliation")
    p.add_argument("--issue", type=int, required=True, help="GH issue number")
    p.add_argument("--sha", help="commit SHA landed on the base branch (resolved from git log if omitted)")
    p.add_argument("--docs-only", action="store_true", help="resume the documentation lane with its fixed docs suite")
    p.add_argument("--suite",
                   help="the existing registered suite the landing ran (GH-592: resume validates the "
                        "committed receipt against it; it never runs a suite or writes evidence)")
    p.add_argument("--repo", default=args_repo())
    p.add_argument("--release", help="target release GID (defaults to active release)")
    p.add_argument("--dry-run", action="store_true", default=False, help="preview operations without modifying files or git state")
    p.add_argument("--base", help="integration branch the landing went to (default: origin/HEAD, else GitHub's default branch)")
    p.set_defaults(fn=cmd_resume)

    p = sub.add_parser("run", help="the whole motion in order")
    common(p)
    p.add_argument("--release")
    p.add_argument("--doc-path")
    p.add_argument("--slug")
    p.add_argument("--summary")
    p.add_argument("--rated")
    p.set_defaults(fn=cmd_run)

    args = ap.parse_args()
    global VENDORED
    VENDORED = _harness_paths().is_vendored(os.path.abspath(__file__))
    if getattr(args, "docs_only", False):
        docs_suite = HOST_DOCS_SUITE if VENDORED else DOCS_SUITE
        if args.suite and normalize_suite(args.suite) != docs_suite:
            ap.error("--docs-only uses %s; do not substitute a runtime suite" % docs_suite)
        args.suite = docs_suite
    if getattr(args, "suite", None) is None and args.cmd in ("check", "land", "run", "resume"):
        ap.error("--suite is required for %s (a hotfix without its regression suite is a claim, not a fix)" % args.cmd)
    global BASE
    resolved = resolve_base(args.root, args.repo, args.base)
    if resolved is None:
        refuse(args.root, "base-unresolved",
               "cannot resolve the integration branch: pass --base, or set origin/HEAD "
               "(git remote set-head origin --auto); %s" % (
                   "origin/%s does not exist" % args.base if args.base else
                   "no origin/HEAD and no usable GitHub default branch"),
               issue=getattr(args, "issue", None))
    BASE = resolved
    args.fn(args)


if __name__ == "__main__":
    main()
