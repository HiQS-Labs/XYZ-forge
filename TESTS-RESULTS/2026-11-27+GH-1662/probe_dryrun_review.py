#!/usr/bin/env python3
"""GH-1662 manual check (not a suite, GH-831): dry-run forecast rows R1-F1 and R1-F2 from the Codex review
of the post-approval commits (relay-system/2026-11-28/gh1662-fixes-qa.md).

Runs the production `_land_prs_loop` in memory with git, GitHub, clone and cleanup effects stubbed. It
establishes control flow, not GitHub integration. Usage: probe_dryrun_review.py [scripts_dir]
(default skills/2-daily/merge-cleanup/scripts; pass an extracted older tree to see the red result).
Exit 0 when every case behaves as the fixed code should, 1 otherwise.
"""
import ast
import contextlib
import io
import os
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace as NS

scripts = Path(sys.argv[1] if len(sys.argv) > 1 else "skills/2-daily/merge-cleanup/scripts").resolve()
sys.dont_write_bytecode = True
sys.path.insert(0, str(scripts))
import merge_cleanup as m  # noqa: E402

work = Path(tempfile.mkdtemp(prefix="gh1662-probe-"))
m.check_merge_capability = lambda *a: None
m.origin_url = lambda *a: "probe"
m.tempfile = NS(mkdtemp=lambda **kw: str(work))
m._remove_own_scratch = lambda *a, **kw: False
m.standalone_overlay_found = lambda *a: []
m._await_mergeable = lambda n, info, *a: info
m.ledger_merge.extract_conflict_set = lambda *a: (True, {"file.txt"}, "")

src = Path(m.__file__).read_text()
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "_land_prs_loop")
text = ast.get_source_segment(src, fn)
a = text.index("            dry_blocked =")
b = text.index("            # E + GH-623:", a)
text = text[:a] + text[b:]
a = text.index('                if checks == "failing":  # pending is not final:')
b = text.index('            elif checks != "ok":', a)
text = text[:a] + text[b:]
WITHOUT_F7 = text  # the same loop with only the F7 skip/continue additions removed


def run(case, without_f7=False):
    strategy = "squash" if case == "nonmerge" else "merge"
    m.resolve_merge_policy = lambda *a: dict(strategy=strategy, preserve_commit_history=True, source="probe", qualification=None)
    m.gate_unwired_reason = lambda *a: "" if case == "rung_allowed" else "missing installer"
    rung = case in ("rung", "rung_allowed", "nonmerge")
    prs = [dict(number=1, headRefName="parent", baseRefName="main", isCrossRepository=False, _hard_deps=[]),
           dict(number=2, headRefName="child", baseRefName="parent" if rung else "main", isCrossRepository=False, _hard_deps=[1])]
    m.refresh_pr_with_retry = lambda n, *a: dict(prs[n - 1], state="OPEN", headRefOid="a" * 40,
                                                 mergeable="CONFLICTING" if rung and n == 1 else "MERGEABLE")
    m.prepare_landing_clone = lambda info, *a, **kw: dict(clone=work, merge_rc=int(case == "f7" and info["number"] == 2), error="")
    m.checks_state = lambda n, *a: ("failing", "ci") if case == "f7" and n == 1 else ("ok", "green")
    args = NS(integration_branch="main", strategy=None, standalone=True, resume=False)
    out, err = io.StringIO(), io.StringIO()
    fn_ = m._land_prs_loop
    if without_f7:  # snapshot the globals only now, so the stripped loop sees this case's stubs
        ns = dict(vars(m))
        exec(WITHOUT_F7, ns)
        fn_ = ns["_land_prs_loop"]
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = fn_(prs, Path("."), args, True)
    return rc, out.getvalue() + err.getvalue()


ok = True


def check(label, cond, detail):
    global ok
    ok = ok and cond
    print(("PASS " if cond else "FAIL ") + label + " :: " + detail)


for case, parent_refused in (("rung", True), ("nonmerge", True), ("rung_allowed", False)):
    rc, log = run(case)
    child_would_merge = "Would merge PR #2" in log
    child_blocked = "PR #2: would NOT land in this run" in log
    check("R1-F1 %s: child %s" % (case, "not previewed as landing" if parent_refused else "still previewed (conditional kept)"),
          (not child_would_merge and child_blocked) if parent_refused else (child_would_merge and not child_blocked),
          "rc=%d child_would_merge=%s child_blocked=%s" % (rc, child_would_merge, child_blocked))

rc_new, log_new = run("f7")
rc_old, log_old = run("f7", without_f7=True)
check("R1-F2 f7: dry-run rc differs from the loop without the F7 skip (measured limit, now disclosed)",
      rc_new == 0 and rc_old == 3 and "PR #2: HANDOFF" in log_old and "PR #2: HANDOFF" not in log_new,
      "with F7 rc=%d, without F7 rc=%d, dependent handoff reported: with=%s without=%s"
      % (rc_new, rc_old, "PR #2: HANDOFF" in log_new, "PR #2: HANDOFF" in log_old))
print("RESULT", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
