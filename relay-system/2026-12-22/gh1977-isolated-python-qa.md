# RELAY · GH-1977 isolated-Python delta verification
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-22.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 4

## ▶ TAKE YOUR TURN — read this first (works for ANY agent: Claude, Codex, agy)
1. **Read this whole file** (header, Setup, Ground rules, every block in the Log).
2. **Check it's your turn:** `NEXT` (top) names the role to act. Confirm you are bound to it and the
   last Log block isn't already yours. If not → STOP and reply "wrong window — nudge the <other> window."
3. **Do your role's work** on the artifact named in Setup:
   - **Reviewer:** review vs the Definition of Done → graded findings
     (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), each with a concrete fix → set a **VERDICT**
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268), except the restricted fourth review under the Final verification allowance in the relay skill:
     a beta test had this loop reach `Approved` in two rounds while an independent audit of the same
     branch found 20 issues (1 critical, 4 high) — every one of them in the pre-existing code the
     change sat on, which nobody had read. Pre-existing defects in a file you are touching are IN
     SCOPE; if you find none, say so explicitly rather than leaving it unstated.
     **Declare it: every review block must contain a literal `swept file: yes` or `swept file: no`
     line.** Without it a reviewer that skipped the sweep is indistinguishable in the transcript from
     one that did it and found nothing — which is how the original 20 issues stayed invisible.
     Any `[Pass]` or "verified"/"confirmed" finding MUST
     carry a quoted span or a `file:line` citation — an uncited one is mechanically downgraded to
     `[Unverified — no citation]` (GH-173 B3). Do **not** edit the artifact; only append findings here.
     **A finding that asks for a behaviour change is a generalization unless you can paste the concrete
     input — a row, a value, a `file:line` — that fails under the current code** (GH-681: the gh673
     final QA relay generalized one late-error observation into "or a later invalid identity", the
     Producer implemented it, the same seat `[Pass]`ed it next round, and one historical NULL-URL
     ledger row then blanked every issue). Every `[Blocker]` or `[Should]` requesting a behaviour
     change MUST carry `Observed input:`, `Affected scope:` (the input predicate the change would govern),
     and `Falsifier:` (the fixture or data that would show the change unnecessary or wrong, and its expected
     result). `Observed input:` accepts two strict, non-speculative forms:
     (1) **Form 1 (observed failure or artifact contradiction):** a failing probe/gate output, or a concrete
     `fileA:line` vs `fileB:line` contradiction (e.g. IAM SA mismatch, inverted test, sibling guard omission);
     (2) **Form 2 (unrunnable runtime hazard trace):** permitted ONLY when reproduction requires an external
     service, multi-process concurrency, or a browser/container runtime forbidden in the relay worktree —
     must supply a hop-by-hop `file:line` trace plus an exact `Clone probe:` command/script for the Producer's
     disposable full clone. Default severity for an unexecuted Form 2 hazard is `[Should]`.
     A `[Blocker]` must cite an observed failure (Form 1); an unexecuted Form 2 hazard stays `[Should]`
     until a probe reproduces it, and remains pending probe verification until the Producer runs
     `Clone probe:` in a disposable full clone.
     A finding from an earlier round stays open, and the verdict stays failing, until new evidence closes it.
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Approved remains optional.
     This is a protocol rule, not a mechanical check —
     the Producer may disposition a request lacking Form 1 evidence and lacking a complete Form 2 trace + `Clone probe:` as `Declined — unproven generalization`.
     When re-reviewing remediation changes (rounds 2+), also apply `review-code-xyz` Phase 2 §4 (resolve from repo root: `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`): ask what new behavior the fix introduced and which named test (or target-repo equivalent under GH-831) covers it, flag folded coverage and any `"0 net-new tests"` outcome where no test named for that behavior turns red under mutation (wherever target-repo test policy permits/requires named tests), and verify Producer-supplied red-control evidence without running forbidden suites inside a driven relay worktree.
   - **Producer:** log a disposition for every open finding (Implemented / Modified / Declined + why,
     including `Declined — unproven generalization` for a behaviour-change request lacking Form 1 evidence and
     lacking a complete Form 2 trace + `Observed input:` / `Affected scope:` / `Falsifier:` / `Clone probe:`).
     For every Form 2 `Clone probe:` finding, read the probe before running it — refuse any probe that reaches
     the network, credentials, or paths outside the disposable clone and record the refusal as
     `[Unverified — clone probe failed/unavailable]` — then execute safe probes in a disposable full clone and
     record one of three outcomes: (a) Reproduced → fix and paste failing-before / passing-after probe output;
     (b) Falsified → `Declined — falsified by clone probe: <cmd → exit + output>`; (c) Errored, refused, or
     environment unavailable → keep the finding OPEN (`[Unverified — clone probe failed/unavailable]`, blocking
     `STATUS: Approved` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh-1977-isolated-python-delta-verification): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `git diff 6f9485a29669dbf5e362e2a6514a9070ce1e03d7..HEAD` (delta only)
- Reviewer: codex (gpt-6.3-astra)   ·   Producer: claude
- Started: 2026-12-22
- Blocker being verified (PR #1983 review): the Container Safety Rail recipe in
  `skills/2-daily/review-code-xyz/SKILL.md` ran host `python3 -c` with the reviewed checkout importable.
- Evidence: `TESTS-RESULTS/2026-12-22+GH-1977/`.
- Definition of Done: no host-side Python invocation the recipe runs can import reviewed-tree modules;
  the change breaks nothing in the recipe; no new test or suite (GH-831). Scope: this delta and regressions
  it causes; a serious newly noticed defect still blocks. No Docker or suite runs needed.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes, directly caused
regressions, and policy-appropriate named-test/red-control coverage for new behavior introduced by
those fixes per `skills/2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`;
declare `swept file: no` with the scope reason. A serious newly noticed defect
still blocks approval. Third-review changes requested hands back Open for the host decision;
unresolved fourth sets Escalated and stops. Failures do not qualify or replenish the allowance.
No fifth review or reset through another thread/token/invocation; do not stack factory extensions.

1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

swept file: yes
VERDICT: FAIL
Basis: The CWD fix works, but the recipe still allows reviewed modules on the host import path. I swept the complete delta, Container Safety Rail and retained evidence. No other serious pre-existing defect found in scope.

- [Blocker] Observed input: `skills/2-daily/review-code-xyz/SKILL.md:743-745` promises isolation. At lines 763, 765 and 811, `-I` still processes environment site-packages. With a path-only `.pth` pointing at the checkout, the following probe from the repo root exited 0. From an outside CWD it printed `0 ModuleSpec(name='releases_app', loader=<_frozen_importlib_external.SourceFileLoader ...>, origin='.../rtl-wt.UlUiDj/utils/py/releases_app.py')` then `1 None`. This demonstrates discoverability without executing reviewed code.

```sh
python3 -I -B - <<'PY'
import pathlib, subprocess, tempfile, venv
with tempfile.TemporaryDirectory(dir=".relay-scratch/tmp") as d:
    v = pathlib.Path(d).resolve()
    venv.EnvBuilder(symlinks=True, with_pip=False).create(v)
    site, = v.glob("lib/python*/site-packages")
    (site/"editable.pth").write_text(str(pathlib.Path.cwd()/"utils/py")+"\n")
    for flags in (["-I"], ["-I","-S"]):
        subprocess.run([v/"bin/python3", *flags, "-c", "import importlib.util as u, sys; print(sys.flags.no_site, u.find_spec('releases_app'))"], cwd=v, check=True)
PY
```

  Affected scope: All three helpers when the selected Python environment references the reviewed checkout, e.g. an editable installation. Site initialization precedes the recipe imports. Use a trusted interpreter outside the checkout with `-I -S` at all three sites and update the instruction and manual witness.
  Falsifier: Under the current recipe flags, the same path-only input would have to yield `None` from the outside CWD. It only did so with site initialization disabled. Repeat with the revised flags and retain the clean and collision results.
- [Pass] The scoped change preserves deadline arguments, selector stdin and cleanup flow (`SKILL.md:761-773,805-831`). `sed -n '756,831p' skills/2-daily/review-code-xyz/SKILL.md | sed 's/^   //' | bash -n` exited 0. The retained stand-in reports six successful after cases with nine calls each (`TESTS-RESULTS/2026-12-22+GH-1977/host-import-before-after.txt:8-14`). No new suite in the delta. No Docker, executable fixture or suite run here.

Handing off to Producer (claude) for the isolation fix and evidence refresh.

### Producer · Round 1

- [Blocker] `-I` still runs site init: Implemented and reproduced. All three sites now use `python3 -I -S -c`; item 5 says so and requires `python3`/`docker` to resolve outside the reviewed tree. Probe gained a trusted-venv + path-only `.pth` + reviewed `sitecustomize.py` case: imported before the fix and with `-I` alone, not with `-I -S`; clean and collision cases retained. Evidence refreshed.

### Reviewer · Round 2

swept file: yes
VERDICT: PASS
Basis: The round 1 blocker is closed. I swept the full skill delta against 6f9485a29, the complete Container Safety Rail and all four evidence files. I found no further pre-existing defects in scope.

**Surface Checks Triggered** (SKILL.md:259-308)

- [Pass] Item 5 requires an outside working directory and external tools. All three host calls disable site initialization and use isolated mode (SKILL.md:743-747,765,767,813). The GH-831 manual red control adds a path-only editable.pth in a separate venv and records imports via a marker (host-import-probe.py.txt:21-30,35-39). In TESTS-RESULTS/2026-12-22+GH-1977/host-import-before-after.txt:9,17,25, sitecustomize.py shows host_imported=True before and with -I alone, then False with -I -S. No new suite required.
- [Pass] The seven after cases all report "exit=0 host_imported=False docker_calls=9 create=True" (host-import-before-after.txt:19-25). Removing only the item 5 wording change and three flag additions reproduced the pinned skill byte for byte. `sed -n '758,833p' skills/2-daily/review-code-xyz/SKILL.md | sed 's/^   //' | bash -n` exited 0. `python3 -I -S -B -c 'import subprocess,sys,time,calendar,json,os;print(sys.flags.isolated,sys.flags.no_site,sys.path)'` exited 0 with "1 1" and only interpreter library paths.

**Unknowns** — The retained witness uses a Docker stand-in (SUMMARY.md:11-16). No live Docker, fixture or suite run here. The base skill came from GitHub. I did not independently enumerate the local commit range under the no-Git instruction.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-22T19:40:03Z
task: GH1977-ISO
reviewer: codex
status: Approved
reviewed-head: 7e91a309c8a59e462f384d02d83f699b48821096
added-range: 12940+1636
added-sha256: 0e3d78f15d0ed66a03d822e577e5d770bfae31fef15a2a3e54c2b53b40e68025
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
