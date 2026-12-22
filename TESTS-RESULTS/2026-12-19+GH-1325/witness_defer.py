#!/usr/bin/env python3
"""GH-1325 manual witness for `merge_cleanup.py --record-sweep FILE --batch ID --defer-to-promotion` (kept out of the suites, GH-831).

usage: witness_defer.py <disposable-full-clone-root> <provenance.jsonl-to-append>

Builds a throwaway primary and drives the REAL CLI against batch records written by the real producers
(batch_record.new / set_outcome / finalize_sweep_inputs). No GitHub call is made: the records have no issue, so
batch_record.update() only saves. Each red control changes ONE input and must store nothing.
"""
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
PROV = Path(sys.argv[2])
SCRIPTS = Path(os.environ["WIT_SCRIPTS"]) if os.environ.get("WIT_SCRIPTS") else REPO / "skills/2-daily/merge-cleanup/scripts"  # a mutated copy, for witness_mutations.py
sys.path.insert(0, str(SCRIPTS))
import batch_record  # noqa: E402

CLI = [sys.executable, str(SCRIPTS / "merge_cleanup.py")]
tmp = Path(tempfile.mkdtemp(prefix="wit1325b-"))
primary = tmp / "primary"
subprocess.run(["git", "init", "-q", str(primary)], check=True)
ORIGIN = "https://github.com/HiQS-Labs/XYZ-forge.git"
subprocess.run(["git", "-C", str(primary), "remote", "add", "origin", ORIGIN], check=True)
REV = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short=9", "HEAD"], capture_output=True, text=True).stdout.strip()
DISPATCH = "gh workflow run wave-reconcile.yml --ref development"
results = []


def record(ac, title, command, rc, passed, snippet, notes=""):
    results.append(bool(passed))
    print(f"WITNESS {ac}: {'PASS' if passed else 'FAIL'} - {title}")
    with open(PROV, "a") as fh:
        fh.write(json.dumps({"ac": ac, "title": title, "command": command, "exit_code": rc, "passed": bool(passed),
                             "output_snippet": snippet[:240], "notes": notes, "revision": REV,
                             "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}) + "\n")


def make(full_suite, small_gate=False, landings=2, shared=True):
    """A fresh QA-pending batch from the real producers; `small_gate` forces the Small classification (deferred false)."""
    for p in primary.glob("**/batch-*.json"):
        p.unlink()
    files = [[{"path": "releases.db"}], [{"path": "releases.db" if shared else "CHANGELOG.md"}, {"path": "validate.sh"}]]
    rec = batch_record.new(primary, ORIGIN, "development",
                           [{"number": 1320 + i, "title": f"pr{i}", "files": files[i % 2]} for i in range(landings)])
    for i in range(landings):
        batch_record.set_outcome(rec, 1320 + i, status="merged", merge_oid=chr(ord("a") + i) * 40, reconcile="ok")
    q = {"full_suite": full_suite, "sweep_command": DISPATCH} if full_suite else None
    batch_record.finalize_sweep_inputs(rec, primary, ORIGIN, q)
    if full_suite == "promotion" and small_gate:  # only the classifier sets it: force the Small-gate case
        rec["sweep_inputs"].update(deferred=False, gate="validate.sh --sequential --subsystem small")
        rec["_sweep_touched"] = True
        batch_record.save(rec)
    return Path(rec["path"]).stem, rec


def stored(stem):
    p = next(primary.glob(f"**/{stem}.json"))
    return json.loads(p.read_text()).get("verdict")


# GH-1797: a pinned Jog primary refuses writes from any other --primary. The pin lives in global git config, so the
# throwaway primary runs with an empty HOME and no global config: it is unpinned, as in a fresh install.
(tmp / "home").mkdir(exist_ok=True)
ENV = dict(os.environ, HOME=str(tmp / "home"), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", PYTHONDONTWRITEBYTECODE="1")


def cli(*args):
    r = subprocess.run(CLI + ["--primary", str(primary), *args], capture_output=True, text=True, env=ENV)
    return r.returncode, (r.stdout + r.stderr).strip()


good = tmp / "evidence.md"
good.write_text("- bash test/gh436-merge-cleanup.sh: Ran 300 tests, OK\n- wave_reconcile.py --pr 1321 --dry-run: ok\n")
empty, blank = tmp / "empty.md", tmp / "blank.md"
empty.write_text("")
blank.write_text("  \n\t\n")
hand = tmp / "hand.md"
hand.write_text("verdict: clean\n\nran the suite by hand\n")
lie = tmp / "lie.md"
lie.write_text("verdict: deferred\n\nthis is a whole verdict, not focused-check results\n")


def case(ac, title, stem, args, want_rc, must=(), want_verdict=None):
    rc, out = cli("--batch", stem, *args) if stem else cli(*args)
    v = stored(stem) if stem else None
    ok = rc == want_rc and all(m in out for m in must)
    ok = ok and (v is None if want_verdict is None else (v or {}).get("value") == want_verdict)
    print(f"$ merge_cleanup.py --primary <primary> {'--batch <id> ' if stem else ''}{' '.join(args)}\n  exit={rc} (want {want_rc}) stored={(v or {}).get('value')}\n  | " + out[-300:].replace("\n", "\n  | "))
    record(ac, title, f"merge_cleanup.py --primary <primary> {'--batch <id> ' if stem else ''}{' '.join(args)}", rc, ok, out.splitlines()[-1] if out else "(no output)")
    return out, v


stem, _ = make("promotion")
out, v = case("D01", "positive: promotion policy, full gate deferred, real evidence records a composed terminal deferred verdict",
              stem, ["--record-sweep", str(good), "--defer-to-promotion"], 0, ["verdict deferred recorded for #1320, #1321"], "deferred")
body = (v or {}).get("body", "")
record("D02", "the composed verdict carries the policy reason, dispatch command, range, gate, shared files, conflict sites and the caller's evidence verbatim",
       "stored verdict body", 0,
       all(s in body for s in ["qualification.full_suite is `promotion`", DISPATCH, "aaaaaaaa", "Gate:", "`releases.db` (#1320, #1321)",
                               "Repaired conflict sites: none", "Ran 300 tests, OK", "not verified by this tool"]),
       body.replace("\n", " | ")[:240])
rc_all, out_all = cli("--batch", stem, "--record-sweep", str(good), "--defer-to-promotion")
record("D03", "red: the same batch again is refused (not QA pending); nothing is replaced", "second record on the same batch", rc_all,
       rc_all == 2 and "not QA pending" in out_all, out_all.splitlines()[-1] if out_all else "")

stem, _ = make("per_batch")
case("D04", "red: per_batch policy refuses and stores nothing", stem, ["--record-sweep", str(good), "--defer-to-promotion"], 2, ["full gate is not deferred"])
stem, _ = make("promotion", small_gate=True)
case("D05", "red: promotion policy but the Small gate (full gate not deferred) refuses and stores nothing", stem,
     ["--record-sweep", str(good), "--defer-to-promotion"], 2, ["deferred=False"])
stem, _ = make(None)
case("D06", "red: no qualification declared refuses and stores nothing", stem, ["--record-sweep", str(good), "--defer-to-promotion"], 2, ["undeclared"])
stem, _ = make("promotion")
case("D07", "red: empty evidence refuses and stores nothing", stem, ["--record-sweep", str(empty), "--defer-to-promotion"], 2, ["no content"])
case("D08", "red: whitespace-only evidence refuses and stores nothing", stem, ["--record-sweep", str(blank), "--defer-to-promotion"], 2, ["no content"])
case("D09", "red: an evidence file that is itself a verdict refuses and stores nothing", stem, ["--record-sweep", str(lie), "--defer-to-promotion"], 2, ["is a verdict"])
case("D10", "red: missing evidence file refuses and stores nothing", stem, ["--record-sweep", str(tmp / "absent.md"), "--defer-to-promotion"], 2, ["cannot read"])
rc, out = cli("--record-sweep", str(good), "--defer-to-promotion")
record("D11", "red: without --batch it records nothing, lists QA-pending ids and exits 2 (GH-1780 inherited)", "--record-sweep F --defer-to-promotion (no --batch)", rc,
       rc == 2 and "needs --batch" in out and stem in out and stored(stem) is None, out.splitlines()[-1] if out else "")
rc, out = cli("--batch", "batch-nope", "--record-sweep", str(good), "--defer-to-promotion")
record("D12", "red: a --batch naming no batch records nothing (GH-1780 inherited)", "--batch batch-nope", rc, rc == 2 and "no merge batch" in out and stored(stem) is None, out.splitlines()[-1])
rc, out = cli("--defer-to-promotion")
record("D13", "red: --defer-to-promotion without --record-sweep is a usage error", "--defer-to-promotion alone", rc, rc == 2 and "only used with --record-sweep" in out, out.splitlines()[-1])
rc, out = cli("--build", "--defer-to-promotion", "--record-sweep", str(good), "--batch", stem)
record("D14", "red: it does not combine with another mode that already refuses --record-sweep (--build)", "--build --record-sweep --defer-to-promotion", rc,
       rc == 2 and stored(stem) is None, out.splitlines()[-1])

stem, _ = make("promotion")
case("D15", "unchanged: --record-sweep FILE without the option still records a hand-written verdict", stem, ["--record-sweep", str(hand)], 0, ["verdict clean recorded"], "clean")
stem, rec = make("promotion", landings=2)
case("D16", "positive for the partial-coverage check: record the composed verdict on a 2-landing batch", stem, ["--record-sweep", str(good), "--defer-to-promotion"], 0, [], "deferred")
rec = json.loads(next(primary.glob(f"**/{stem}.json")).read_text())
before = batch_record.qa_pending(rec)
rec["planned"].append(batch_record._row(3, {"number": 1322, "title": "late", "files": []}))
rec["outcomes"]["1322"] = {"status": "unattempted"}
batch_record.set_outcome(rec, 1322, status="merged", merge_oid="c" * 40, reconcile="ok")
record("D17", "a later landing makes the composed verdict partial again (QA pending after #1322)", "batch_record.qa_pending", 0,
       before is False and batch_record.qa_pending(rec) is True, f"pending before={before} after={batch_record.qa_pending(rec)}")

stem, rec = make("promotion")
text = batch_record.script_block(rec)
record("D19", "the generated batch text keeps a batch awaiting a covering hosted clean pending and names the terminal writer (rendered text)",
       "batch_record.script_block on a promotion-deferred QA-pending batch", 0,
       "stays pending" in text and "--defer-to-promotion" in text and "until the dispatch's receipt exists" not in text,
       next((ln for ln in text.splitlines() if "deferred to the promotion dispatch" in ln), "(line missing)"))

# CodeRabbit round: the composer and the ledger must commit against the same landing set (a resumed batch).
stem, rec = make("promotion", landings=2)
rec["planned"].append(batch_record._row(3, {"number": 1322, "title": "late", "files": []}))
rec["outcomes"]["1322"] = {"status": "unattempted"}
batch_record.set_outcome(rec, 1322, status="merged", merge_oid="c" * 40, reconcile="ok")  # a third landing; sweep inputs not refreshed
rc, out = cli("--batch", stem, "--record-sweep", str(good), "--defer-to-promotion")
refused = rc == 2 and "Refresh the batch" in out and stored(stem) is None
batch_record.finalize_sweep_inputs(rec, primary, ORIGIN, {"full_suite": "promotion", "sweep_command": DISPATCH})
rc2, out2 = cli("--batch", stem, "--record-sweep", str(good), "--defer-to-promotion")
v = stored(stem) or {}
record("D20", "red: a resumed batch whose sweep inputs describe only the first two landings refuses a deferred verdict (nothing stored); after the refresh it records and covers all three",
       "--record-sweep F --defer-to-promotion on a 3-landing batch with 2-landing sweep inputs, then after finalize_sweep_inputs", rc,
       refused and rc2 == 0 and v.get("covers") == [1320, 1321, 1322], f"before: {out.splitlines()[-1][:120]} | after rc={rc2} covers={v.get('covers')}")
# conflict sites render as the batch text prints them: `#PR: `path``, apart from the shared-files format
stem, rec = make("promotion")
rec["sweep_inputs"]["conflict_sites"] = {"1320": ["releases.sql", "CHANGELOG.md"]}
ok_, body_ = batch_record.deferred_verdict_text(rec, "- focused: ok\n")
line = next((ln for ln in body_.splitlines() if ln.startswith("- Repaired conflict sites")), "(missing)")
record("D21", "the composed verdict names repaired conflict sites as `#PR: `path`` (as the batch text prints them), distinct from the shared-files format",
       "batch_record.deferred_verdict_text with conflict_sites {1320: [...]}", 0,
       ok_ and "#1320: `releases.sql`, `CHANGELOG.md`" in line and "`releases.db` (#1320, #1321)" in body_, line)
# the documented command in merge-cleanup Step 6 is the one this witness drives (a verdict:-first file is the OTHER path)
skill = (SCRIPTS.parent / "SKILL.md").read_text()
at = skill.find("**On exit 4** (landed, QA pending)")
step6 = skill[at:at + 2400] if at >= 0 else ""
record("D22", "SKILL.md Step 6 documents the --defer-to-promotion evidence file as having NO `verdict:` first line, and the verdict:-first compact file for plain --record-sweep",
       "read skills/2-daily/merge-cleanup/SKILL.md, Step 6 (exit 4) text", 0,
       at >= 0 and "**no\n     `verdict:` first line**" in step6 and "--record-sweep <file> --batch <id> --defer-to-promotion" in step6
       and "starts with `verdict: clean|findings|deferred`" in step6 and "(no `--defer-to-promotion`)" in step6,
       next((ln.strip() for ln in step6.splitlines() if "--defer-to-promotion" in ln), "(no line)")[:200])
# CodeRabbit round 2: terminal deferral is only for a batch whose Sweep inputs print the deferred full gate; a passed
# Small sweep is a `verdict: clean` file for plain --record-sweep (the composer refuses a Small-gate batch, D05)
at = skill.find("**Terminal deferral (GH-1325)**")
bullet = skill[at:skill.find("- **Otherwise**", at)] if at >= 0 else ""
other = skill[skill.find("- **Otherwise**", at):skill.find("(no `--defer-to-promotion`)", at)] if at >= 0 else ""
record("D23", "SKILL.md Step 6 offers --defer-to-promotion only for a batch whose Sweep inputs print 'Full sweep deferred to the promotion dispatch' (a deferred full gate), never a Small gate, and routes a passed Small sweep to a `verdict: clean` file with plain --record-sweep",
       "read skills/2-daily/merge-cleanup/SKILL.md, Step 6 terminal-deferral and otherwise bullets", 0,
       at >= 0 and "Full sweep deferred to the promotion dispatch" in bullet
       and bullet.index("Full sweep deferred to the promotion dispatch") < bullet.index("--defer-to-promotion")
       and "Small gate" in bullet and "never use it there" in bullet
       and "Small gate" in other and "`verdict: clean`" in other and "--batch <id>`" in other,
       next((ln.strip() for ln in bullet.splitlines() if "Full sweep" in ln), "(no line)")[:200])

print(f"\nSUMMARY: {sum(results)}/{len(results)} witnesses passed")
sys.exit(0 if all(results) else 1)
