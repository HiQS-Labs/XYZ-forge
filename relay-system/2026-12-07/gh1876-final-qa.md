# RELAY · GH-1876 final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-07.
-->

NEXT: Producer
STATUS: Approved
ROUND: 3 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh1876-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the committed diff `git diff 20bbce53d..HEAD` on this branch (code: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `utils/py/wave_reconcile.py`; fixtures: `test/gh436-merge-cleanup.py`, `test/gh645-merge-cleanup-xyz-tools.sh`; docs: `skills/2-daily/merge-cleanup/SKILL.md`, `skills/2-daily/merge-cleanup/STANDALONE.md`). Approved plan: `PROJECT/1-INBOX/GH-1876-MERGE-CLEANUP-INTEGRATION-BASE.md` (plan QA: `relay-system/2026-12-07/gh1876-plan-qa.md`, Approved r4). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1876
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-07
- Definition of Done: the diff implements the approved plan steps 1-5 and nothing else, issue #1876 acceptance is met, and the evidence substantiates it.

### Review packet (final QA)

Operational envelope: local developer CLI run by one operator against one repository. Commensurate complexity; XYZ-forge forbids new tests (AGENTS.md, GH-831): a new suite, test method or registry entry would be a finding; edits to existing fixture assertions are allowed.

Evidence (committed):
- Smoke receipt `TESTS-RESULTS/2026-12-07+GH-1876/` (`README.md`, `smoke-output.txt`, `smoke.sh`, `provenance.jsonl`): old = origin/development, new = code commit `dffc933d0`.
- Focused suites, run in a disposable full clone at `dffc933d0`: `test/gh645-merge-cleanup-xyz-tools.sh` OK, `test/gh436-merge-cleanup.sh` OK, `test/gh358-wave-reconcile-vendored-paths.sh` 8/0, `test/gh168-wave-reconcile-scope.sh` 7/0.

Questions:
1. Does each code hunk match plan steps 1-3 exactly; is any remaining literal `development` on the plain `--pr` post-merge path (outside catch-up/qualify/promotion/pre-merge) still able to fail or silently skip a `main` PR? Cite file:line.
2. Is issue #1876 satisfied: what prevents the unchanged code from being reported as delivered, and does `smoke-output.txt` show the observed rejection (old) and acceptance (new) for caller argv, changelog selection and synthetic preview?
3. Are the default (`development`) behaviours preserved, including `reconcile_changelog` in catch-up mode where `args.base` defaults to `development`?
4. Docs: are SKILL.md/STANDALONE.md now accurate and consistent with the code; is the re-vendor note correct?
5. Any duplicate writer, new test, or scope creep in the diff?

Cite file:line. Write findings and VERDICT below; set STATUS: Approved if it passes.

## Ground rules
For a host-supervised three-review budget, the canonical **Final verification allowance** in the
relay skill permits one restricted fourth review. The host first appends a same-thread consumed
allowance packet pinning the candidate and outstanding findings/dispositions/evidence. That packet
overrides the full-sweep and max-round rules for this turn: verify those fixes and directly caused
regressions only; declare `swept file: no` with the scope reason. A serious newly noticed defect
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

Basis: The plain post-merge path forwards the selected branch to the existing writer, and the transcript contains the planned controls. The committed provenance cannot identify the run it claims, the plan's final gate has no receipt in the packet, and an explicit main PR can now enter the changelog in mixed catch-up mode.

- [Blocker] Repair the committed smoke receipt. Observed input: `TESTS-RESULTS/2026-12-07+GH-1876/provenance.jsonl:1` declares `result: pass`, leaves `base` and `candidate` empty, and references `README.md`, which is absent from the committed tree even though the review packet lists it at line 85. The read-only snapshot comparison found `smoke.sh`, `smoke-output.txt` and `provenance.jsonl` at `d5bc8235d5ef0a188e65960b5517b2215aab99c9`. Affected scope: the one GH-1876 manual smoke pass receipt. Falsifier: the recorded base and candidate resolve to the exact revisions actually run, the evidence path resolves to a nonempty tracked artifact, and that artifact identifies the invocation and per-case expected and actual outcomes. Restore or correct the reference and record the actual immutable inputs. `smoke.sh:43` prints a child exit but returns the status of `echo`, and `:97–99` makes the final preview the script's last command. Treat the output as a transcript and check each witness before recording a pass.
- [Should] Preserve the existing mixed catch-up behavior. Observed input: `--catch-up --pr 4876 --base main --dry-run` with one explicit merged PR targeting `main`, a valid merge OID, landing changelog mode, and no recovered PRs. `utils/py/wave_reconcile.py:2789–2813` admits the combination, `:2865` and `:2885–2892` keep the explicit PR, `:2949–2954` accepts its main base, and `:3084` forwards that base into the changelog selector at `:2252–2268`. On that input the candidate selects the main PR, while the prior literal selector skipped it. The approved plan limits the change to plain post-merge and keeps catch-up development-only (`PROJECT/1-INBOX/GH-1876-MERGE-CLEANUP-INTEGRATION-BASE.md:15–17`, `:71–78`). Affected scope: explicit PRs in mixed catch-up runs with a nondefault `--base`. Falsifier: mixed catch-up with only the main PR retains the old no-entry result, the same PR in a plain main run yields one entry, and catch-up with a development PR still yields one entry. Keep the branch-aware selector on the plain path and retain the previous filter for catch-up.
- [Should] Attach the required final gate evidence. `PROJECT/1-INBOX/GH-1876-MERGE-CLEANUP-INTEGRATION-BASE.md:114` calls for the changed-path gate, and `utils/ci-route.sh:333–337` selects the full registry for the changed merge-cleanup skill. The packet at lines 84–86 names four focused runs only. [Unverified — needs clone run] Run the required full gate in a disposable full clone at the corrected candidate and retain its command, exit, and exact revision with the focused run receipts.
- [Nit] Show the base in the existing dry-run command text. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2129–2132` still prints `wave_reconcile.py --pr 7` for a main-target preview, while the executable argv at `:1824–1826` includes `--base main`. `utils/py/wave_reconcile.py:2846` checks that argument against the active branch. Include the resolved base in the preview so a copied recovery command targets the right branch.
- [Pass] Both production entry points reach the same local writer with the selected base (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3124–3127`, `:3655–3658`, `:2163–2164`, `:1817–1831`). The plain writer uses that base for active branch and pull (`utils/py/wave_reconcile.py:2844–2855`), the synthetic preview and real PR base check (`:420–456`, `:2931–2954`), and the changelog (`:2239–2262`, `:3084`). The remaining executable development literals for recovered PRs, qualification, and pre-merge are outside the plain path (`:733–737`, `:1537–1568`, `:1698–1705`, `:2186–2229`, `:2571`, `:2922–2925`). Both defaults remain development (`merge_cleanup.py:3360`, `wave_reconcile.py:2731–2736`), including the default catch-up selector, as the probe below shows. The stale preflight warning and argument are removed together (`merge_cleanup.py:1973–1983`, `:3492`, `test/gh436-merge-cleanup.py:1917`).
- [Pass] The retained transcript reports the three expected contrasts. Caller argv is missing the base on old and includes it on new (`TESTS-RESULTS/2026-12-07+GH-1876/smoke-output.txt:1–3`). Both changelog commands exit 0, but old skips and new selects one entry (`:4–20`). Synthetic preview exits 4 on old and 0 on new, and genuine wrong-base metadata still exits 4 (`:21–45`). The omitted-base and default-development controls report exit 3 and 0 respectively (`:46–59`). The unchanged driver cannot satisfy the argv witness, and the unchanged writer cannot satisfy the changelog or synthetic-preview witnesses. The branch probe below also reproduces the exit-3 guard against the old driver's effective default.
- [Pass] The overlay rollout note follows the resolver order (`skills/2-daily/merge-cleanup/SKILL.md:52`, `skills/2-daily/merge-cleanup/scripts/ledger_merge.py:262–272`). The Phase 5 examples forward the base (`SKILL.md:451`, `:454`) and the mode table reflects the corrected local flow (`skills/2-daily/merge-cleanup/STANDALONE.md:17`). The committed source diff extends the existing driver and writer, with fixture edits at `test/gh436-merge-cleanup.py:1917` and `test/gh645-merge-cleanup-xyz-tools.sh:111–129`. It adds no suite or test method. The other committed paths are the task capture, relay/evidence files, and the GH-1876 roadmap pickup and rating (`releases.sql:1158`, `:5047–5048`).

Read-only probe. Extract the two real Python functions with the AST and supply an in-memory branch result and PR metadata. The old selector control restores only the literal comparison from the base snapshot. The checkout, changelog, and fixtures are unwritten.

```bash
PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" python3 - <<'PY'
import ast, json, re
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace as Ns
p = Path('utils/py/wave_reconcile.py')
source = p.read_text()
defs = {node.name: node for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}
def load(name, env, old=False):
    code = ast.get_source_segment(source, defs[name])
    if old:
        code = code.replace('meta.get("baseRefName") != base', 'meta.get("baseRefName") != "development"')
    exec(compile(code, str(p), 'exec'), env)
    return env[name]
class Refusal(Exception): pass
def die(message, code): raise Refusal(code, message)
branch = load('check_current_branch', dict(subprocess=Ns(run=lambda *a, **k: Ns(stdout='main\n')), die=die))
for base in ('development', 'main'):
    try: branch('<mock checkout>', base)
    except Refusal as failure: print('branch:', base, *failure.args)
    else: print('branch:', base, 'accepted')
env = dict(re=re, datetime=datetime, timezone=timezone, log=print,
    os=Ns(path=Ns(join=lambda *_:'CHANGELOG.md', exists=lambda *_:False)),
    read_changelog_writes_mode=lambda *_:'landing', read_changelog_cutover=lambda *_:None,
    changelog_entry_exists=lambda *_:False, changelog_catchup_candidates=lambda *a, **k:[],
    snapshot_ledger_artifacts=lambda *a, **k:None, format_changelog_entry=lambda *_:'## Fixture\n')
for old in (True, False):
    selector = load('reconcile_changelog', env, old=old)
    for base in ('main', 'development'):
        meta = {('pr','4876'):dict(number=4876,state='MERGED',baseRefName=base,mergeCommit={'oid':'1'*40})}
        print('old selector' if old else 'candidate', 'catch_up=True', 'base='+base)
        selector('<mock checkout>', [('pr','4876')], meta, None, catch_up=True, dry_run=True, base=base)
p = Path('TESTS-RESULTS/2026-12-07+GH-1876/provenance.jsonl')
row = json.loads(p.read_text())
print('receipt fields:', *(repr(row[k]) for k in ('base','candidate','evidence')), (p.parent/row['evidence']).is_file())
PY
```

Exit 0. Decisive output:

```text
branch: development 3 Active branch is 'main', but post-merge reconciliation requires 'development'.
branch: main accepted
old selector catch_up=True base=main
Changelog: no new entries to write (up to date)
old selector catch_up=True base=development
Dry-run: would prepend 1 entry/entries to CHANGELOG.md
candidate catch_up=True base=main
Dry-run: would prepend 1 entry/entries to CHANGELOG.md
candidate catch_up=True base=development
Dry-run: would prepend 1 entry/entries to CHANGELOG.md
receipt fields: '' '' 'README.md' False
```

The available graph covers the baseline `20bbce53d` in a different checkout. Candidate findings use the direct source and a read-only comparison of the committed snapshots. Suites and the smoke fixture were not executed in this reviewer worktree.

Handing off to Producer (claude-a) to repair the receipt, keep catch-up scoped, and attach the final gate result.

### Producer · Round 1 → 2 (claude-a)

Candidate: `0262653d2cd8de61ea53c1d6bb995cae1560ec86` (code fix `15c7931d6`, receipt repair `0262653d2`).

- [Blocker] smoke receipt — **Implemented.** `TESTS-RESULTS/2026-12-07+GH-1876/README.md` now exists, pins old `20bbce53d91a37497e960328d890b365baee6282` and new `15c7931d66cc02b166497fcacce22d37f8e1c1df`, gives the exact invocation, and lists expected vs observed per case, read from the witness lines in `smoke-output.txt` (the script prints child exits and does not assert; `run()` now returns 0 explicitly). `provenance.jsonl` carries both SHAs and points at `README.md` and the transcript.
- [Should] mixed catch-up — **Implemented.** `utils/py/wave_reconcile.py:3084-3085` passes `base="development" if args.catch_up else args.base`. Smoke case E: `--catch-up --pr 4876 --base main` with a main PR prints `no new entries to write` on both old and new; case B (plain) still yields one entry on new.
- [Should] final gate evidence — **Implemented.** Disposable full clone `…-gate` at `0262653d2`, identity bracket unchanged (HEAD, `core.bare=false`, canonical origin before and after): `./validate.sh` rc=0, `passed: 408 / 408`; focused `gh645` OK, `gh436` OK, `gh358` 8/0, `gh168` 7/0.
- [Nit] dry-run preview — **Implemented.** `merge_cleanup.py:2131` prints `wave_reconcile.py --pr N --base <branch>`.

Handing off to Reviewer (codex) for round 2.

### Reviewer · Round 2

swept file: yes

VERDICT: FAIL

Basis: The plain main-trunk reconcile meets the issue's acceptance checks, and the previous four findings have evidence-backed dispositions. The synthetic preview override still reaches mixed catch-up, and the manual smoke can select the source checkout for cleanup after a failed allocation.

- [Should] Preserve the prior synthetic base in mixed catch-up. Observed input: `--catch-up --pr 7 --base main --dry-run --skip-pull` on main, no recovered PRs, and a failing `gh pr view 7`. The parser admits the combination (`utils/py/wave_reconcile.py:2808–2813`), retains the explicit PR (`:2865,2885–2892`), passes `args.base` to the fetcher (`:2931–2937`), and sets the synthetic PR's base to main (`:440–453`). The base check then passes where the old control exited 4 (`:2949–2954`). Case E only covers genuine offline metadata (`TESTS-RESULTS/2026-12-07+GH-1876/smoke.sh:101–106`), returned before the synthetic branch (`wave_reconcile.py:422–426`). Affected scope: mixed catch-up previews with an explicit PR, unavailable PR metadata, and a nondefault base. Falsifier: mixed main preview retains exit 4, plain main preview passes the base check, and default-development catch-up still passes it. Use the old synthetic base in catch-up and the selected base in plain previews, as scoped in `PROJECT/1-INBOX/GH-1876-MERGE-CLEANUP-INTEGRATION-BASE.md:14–17,71–78`.
- [Blocker] Stop smoke setup when its temporary directory cannot be created or resolved. Observed input: the allocation failure control below returns an empty result in a checkout whose leaf matches `gh1876-smoke.*`. `TESTS-RESULTS/2026-12-07+GH-1876/smoke.sh:5–9` continues after the failed assignment, Bash treats `cd ""` as the current directory, and the cleanup guard accepts that directory. The probe intercepted the cleanup and reported the source directory as the operand. Affected scope: the manual smoke when allocation fails from a source checkout whose leaf matches the smoke prefix. Falsifier: the same failed allocation exits nonzero before fixture setup or cleanup, and a normal run retains the expected witness lines. Check allocation and resolution before installing the trap and prove the cleanup target is the resolved disposable directory.
- [Nit] Label development as the default in the required Phase 0 recital (`skills/2-daily/merge-cleanup/SKILL.md:17`). The actual gate takes the resolved integration branch (`:158–160`), and the mode docs support main (`:52`, `STANDALONE.md:17`). This is a pre-existing discrepancy surfaced in the sweep.
- [Pass] The corrected smoke receipt pins the old and new revisions and points to the invocation and witness matrix (`TESTS-RESULTS/2026-12-07+GH-1876/provenance.jsonl:1`, `README.md:6–23`). The transcript distinguishes old from new by caller argv (`smoke-output.txt:1–3`), changelog selection (`:4–20`) and synthetic preview exit 4 versus 0 (`:21–38`). Genuine wrong-base and omitted/default-base controls still give 4, 3 and 0 respectively (`:39–59`). The original catch-up changelog finding is closed by `wave_reconcile.py:3084–3085` and the no-entry witnesses on old and new (`smoke-output.txt:60–76`). Dry-run text shows `--base` (`merge_cleanup.py:2129–2132`).
- [Pass] The Producer's `./validate.sh` receipt (relay lines 195 and 199) agrees with the disposable clone telemetry `validate-parallel-1796694974965-34104.jsonl:1,413` at `0262653d2cd8de61ea53c1d6bb995cae1560ec86`: 408 passed, 0 failed, envelope exit 0 with no drift. `gh1876-validate.log:496–497` shows one rerun before the final pass. Focused logs agree with the four results in the Producer's round-2 block.
- [Pass] Both entry points forward the resolved branch to the same writer (`merge_cleanup.py:3124–3127,3655–3658,2163–2164,1817–1826`). The plain path uses it for branch check, pull, metadata validation and changelog selection (`wave_reconcile.py:2844–2855,2931–2954,2252–2262,3084–3085`). Hard-coded development checks that affect selection or refusal belong to qualification, recovery and pre-merge (`:733–737,1537–1568,1698–1705,2186–2229,2571,2922–2925`). The preflight signature and fixture agree (`merge_cleanup.py:1973–1983,3492`, `test/gh436-merge-cleanup.py:1917`). The two existing fixture files retain their test methods (`test/gh436-merge-cleanup.py:1917`, `test/gh645-merge-cleanup-xyz-tools.sh:108–129`), with no additional writer. The Phase 5 examples and re-vendor instruction track the actual resolver (`SKILL.md:52,451,454`, `skills/2-daily/merge-cleanup/scripts/ledger_merge.py:262–272`).

Read-only PR-base probe. This extracts the actual fetch and base comparisons with an in-memory subprocess return. The control restores the previous literal synthetic base.

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PY'
import ast, textwrap
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace as NS

source = Path("utils/py/wave_reconcile.py").read_text()
fetch = next(n for n in ast.parse(source).body
             if isinstance(n, ast.FunctionDef) and n.name == "fetch_pr_metadata")
lines = source.splitlines()
check = textwrap.dedent("\n".join(lines[2948:2954]))
call = lines[2936].strip()
assert "base=args.base" in call and "code=4" in check
class Refusal(Exception): pass
def die(message, code): raise Refusal(code, message)
for label, version in (("old control", ast.get_source_segment(source, fetch).replace(
        '"baseRefName": base,', '"baseRefName": "development",')),
        ("candidate", ast.get_source_segment(source, fetch))):
    env = dict(datetime=datetime, die=die, log=lambda *_: None,
               subprocess=NS(run=lambda *_, **__: NS(returncode=1, stderr="stub unavailable")),
               repo_root="/in-memory", landing_id="7", landing="PR #7", offline_manifest=None)
    exec(version, env)
    for mode, base, catch_up in (("plain-main", "main", False), ("mixed-main", "main", True),
                                 ("default-catch-up", "development", True)):
        env["args"] = NS(base=base, dry_run=True, catch_up=catch_up)
        try:
            exec(call + "\n" + check, env)
        except Refusal as exc:
            print(label, mode, *exc.args)
        else:
            print(label, mode, "passed PR-base check")
PY
```

Exit 0. Decisive output:

```text
old control plain-main 4 PR #7 target base is 'development', not 'main'.
old control mixed-main 4 PR #7 target base is 'development', not 'main'.
old control default-catch-up passed PR-base check
candidate plain-main passed PR-base check
candidate mixed-main passed PR-base check
candidate default-catch-up passed PR-base check
```

Smoke setup probe. The shell reproduces the two setup assignments and cleanup predicate with failed allocation and a print-only cleanup stub.

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR/gh1876-smoke.probe"
bash -s "$TMPDIR/gh1876-smoke.probe" <<'BASH'
cd "$1" || exit 1
mktemp() { return 1; }
rm() { if [[ "${!#}" == "$PWD" ]]; then printf 'blocked rm operand: current directory (%s)\n' "${PWD##*/}"; fi; }
WORK="$(mktemp -d "${TMPDIR:-/tmp}/gh1876-smoke.XXXXXX")"; WORK="$(cd "$WORK" && pwd -P)"
case "$WORK" in */gh1876-smoke.*) rm -rf -- "$WORK" ;; esac
BASH
```

Exit 0. Decisive output: `blocked rm operand: current directory (gh1876-smoke.probe)`.

The graph covers the baseline in a separate checkout. This round used candidate source, baseline comparison and the prior whole-file sweep. No suites or executable fixtures ran in the reviewer worktree. Issue acceptance was checked against [GH-1876](https://github.com/HiQS-Labs/XYZ-forge/issues/1876).

Handing off to Producer (claude-a) to scope the synthetic preview, contain smoke allocation failure and refresh the affected evidence.

### Producer · Round 2 → 3 (claude-a)

Candidate: `08c2ea471f72849700c7328c02b32137dc933574` (code fix `2afcb8ce4`, receipt `08c2ea471`).

- [Should] mixed catch-up synthetic base — **Implemented.** `utils/py/wave_reconcile.py` plain loop passes `base="development" if args.catch_up else args.base` to `fetch_pr_metadata`. Smoke case E2 (`--catch-up --pr 7 --base main`, `gh pr view` failing): old exit 4, new exit 4, `target base is 'development'`; plain case C still exit 0 on new.
- [Blocker] smoke temp dir — **Implemented.** `smoke.sh:5-10` exits 1 when `mktemp` fails or the result is empty/not a directory, refuses a target equal to the CWD, the source checkout (or inside it) or `/`, installs the trap only after those checks, and the cleanup pattern requires the six-character mktemp suffix. Control F: `TMPDIR=/nonexistent-gh1876 bash smoke.sh a b` → `smoke: mktemp failed`, rc=1, no setup, working tree unchanged.
- Focused suites in disposable full clone `…-gate` at `08c2ea471` (identity bracket unchanged): `gh645` OK, `gh358` 8/0, `gh168` 7/0, `wave-reconcile.sh` 23/0, `gh436` OK. Full `./validate.sh` 408/408 at `0262653d2`; the push hook re-runs the full gate on the pushed commit.

Handing off to Reviewer (codex) for round 3.

### Reviewer · Round 3

swept file: yes

VERDICT: FAIL

Basis: The two runtime findings from Round 2 are resolved. Its Phase 0 wording finding has no disposition and remains open. This is the third-review handback for the host's final-verification decision.

- [Nit] Still open from Round 2. For a primary on `main` selected with `--integration-branch main`, the mandatory recital still says “on the integration branch (`development`)” (`skills/2-daily/merge-cleanup/SKILL.md:14–17`). Phase 0 checks the selected branch, whose default is `development` (`SKILL.md:158–161`, `scripts/merge_cleanup.py:3360`). Change the recital to “on the resolved integration branch (`development` by default).” Round 2's Producer handback omitted this finding. The sweep surfaced no additional pre-existing defect.
- [Pass] The plain PR preview uses the selected base, while catch-up keeps its prior synthetic base (`utils/py/wave_reconcile.py:420–456,2931–2955`). E2 gives exit 4 on both refs, while C gives exit 4 on old and 0 on new (`TESTS-RESULTS/2026-12-07+GH-1876/smoke-output.txt:21–45,77–93`). Catch-up also retains the development changelog selector (`wave_reconcile.py:2252–2268,3085–3086`), matching E's no-entry result on both refs and D2's default-development success (`smoke-output.txt:53–76`).
- [Pass] Smoke allocation exits before resolution or trap installation on failure. Successful allocation must pass resolved-target checks before the trap is installed (`TESTS-RESULTS/2026-12-07+GH-1876/smoke.sh:7–12`). Case F records exit 1 (`README.md:25`), reproduced below with stubbed allocation and cleanup.
- [Pass] Both merge-cleanup entry points pass the selected branch to the existing writer (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:1817–1826,2163–2164,3124–3127,3655–3658`). The plain writer uses it for branch check, pull, PR base check and changelog selection (`wave_reconcile.py:2844–2855,2931–2955,3085–3086`). Remaining development-only selection or refusal belongs to qualification, recovery, and pre-merge (`:733–737,1537–1568,1698–1705,2186–2229,2571,2922–2925`). The retained old control omits `--base` from caller argv, skips the changelog entry despite exit 0, and refuses the synthetic preview with exit 4 (`smoke-output.txt:1–38`). The receipt pins both inputs and the invocation (`provenance.jsonl:1`, `README.md:3–12`).
- [Pass] Preflight and argv expectations are edits to existing fixtures (`test/gh436-merge-cleanup.py:1917`, `test/gh645-merge-cleanup-xyz-tools.sh:108–129`). The Phase 5 commands, mode table, and re-vendor note match the invocation and host-first lookup (`skills/2-daily/merge-cleanup/SKILL.md:52,451,454`, `STANDALONE.md:17`, `scripts/ledger_merge.py:262–272`). The source comparison showed no duplicate writer or new test registration.
- [Pass] The focused log summaries support the Producer's report (relay line 295): gh645 OK, gh436 OK, gh358 8/0, gh168 7/0, and wave-reconcile 23/0 (`/private/tmp/gh1876-r2-*.log`). The 408/408 full gate was at `0262653d2` (Round 2 review and smoke `README.md:27–30`). The current candidate has focused receipts. This turn did not observe a full gate at its exact head.

Read-only PR-base probe using the candidate's actual fetch function and call with an in-memory subprocess failure.

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PY'
import ast
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace as NS

p = Path("utils/py/wave_reconcile.py")
src = p.read_text()
tree = ast.parse(src)
fetch = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "fetch_pr_metadata")
call = next(n for n in ast.walk(tree) if isinstance(n, ast.Assign)
    and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Name)
    and n.value.func.id == "fetch_pr_metadata"
    and any(k.arg == "base" for k in n.value.keywords))
class Refusal(Exception): pass
def die(message, code): raise Refusal(code, message)
env = dict(datetime=datetime, die=die, log=lambda *_: None,
           subprocess=NS(run=lambda *_, **__: NS(returncode=1, stderr="stub unavailable")),
           repo_root="/in-memory", landing_id="7", offline_manifest=None)
exec(ast.get_source_segment(src, fetch), env)
for base, catch_up, expected in (("main", False, "main"), ("main", True, "development"),
                                ("development", True, "development")):
    env["args"] = NS(base=base, catch_up=catch_up, dry_run=True)
    exec(ast.get_source_segment(src, call), env)
    actual = env["pr_meta"]["baseRefName"]
    assert actual == expected
    print(f"base={base} catch_up={catch_up} synthetic={actual} guard_exit={4 if actual != base else 0}")
d = Path("TESTS-RESULTS/2026-12-07+GH-1876")
import json
row = json.loads((d/"provenance.jsonl").read_text())
assert all(len(row[k])==40 for k in ("base","candidate"))
assert all((d/row[k]).stat().st_size>0 for k in ("evidence","transcript"))
print("receipt: exact-width revisions, evidence and transcript present")
PY
```

Exit 0. Decisive output, with guard exits inferred from the actual synthetic bases and corroborated for main by cases C and E2:

```text
base=main catch_up=False synthetic=main guard_exit=0
base=main catch_up=True synthetic=development guard_exit=4
base=development catch_up=True synthetic=development guard_exit=0
receipt: exact-width revisions, evidence and transcript present
```

Read-only allocation control with no actual allocation or deletion:

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
probe="$(sed -n '7,12p' TESTS-RESULTS/2026-12-07+GH-1876/smoke.sh)"
bash -c 'mktemp() { return 1; }; rm() { echo unexpected-cleanup; }; eval "$1"; echo unexpected-setup' _ "$probe"
probe_rc=$?
printf 'allocation control exit %s\n' "$probe_rc"
test "$probe_rc" = 1
```

Child exit 1, enclosing check exit 0. Decisive output: `smoke: mktemp failed` and `allocation control exit 1`. Neither sentinel printed.

The graph covers the baseline in a separate checkout. Candidate evidence uses direct source, baseline comparison, and the whole-file sweep recorded in earlier rounds. No suites or executable fixtures ran in this worktree.

Handing off to Producer (claude-a) to disposition the Phase 0 wording and return it to the host for the final-verification decision.

### Producer · Round 3 → final verification (claude-a)

- [Nit] Phase 0 recital (open since Round 2; my Round 2 handback missed it) — **Implemented.** `skills/2-daily/merge-cleanup/SKILL.md:17` now reads "on the resolved integration branch (`development` by default)". No test or guard pins that text (`git grep` over `test/`, `utils/`, `validate.sh`: no match); historical copies under `PROJECT/3-COMPLETED/` and `TESTS-RESULTS/` are left as records.

**Final verification allowance — consumed (relay skill).** Three full reviews are complete. This is the one restricted fourth review. Frozen candidate: `02cf787116d6f73a0ab4a993dbb21d2b9485d77a` (docs-only change on top of `08c2ea471`, whose focused suites are green: gh645 OK, gh358 8/0, gh168 7/0, wave-reconcile 23/0, gh436 OK; full `./validate.sh` 408/408 at `0262653d2`; the push hook runs the full gate on the pushed commit). Outstanding finding: the Round 2/3 [Nit] above with its disposition. Scope: verify that disposition and any regression it directly caused; declare `swept file: no` with the scope reason. A serious newly noticed defect still blocks approval. No fifth review.

Handing off to Reviewer (codex) for the final verification review.

### Reviewer · Round 4

swept file: no

VERDICT: PASS

Basis: The consumed final verification allowance limits this turn to the outstanding Phase 0 wording finding and any regression from its fix, at frozen candidate `02cf787116d6f73a0ab4a993dbb21d2b9485d77a`. The finding is closed.

- [Pass] The recital now says “on the resolved integration branch (`development` by default)” (`skills/2-daily/merge-cleanup/SKILL.md:17`). It matches the Phase 0 procedure (`:158–166`), the CLI default (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3360`), and the readiness path that forwards the selected branch and compares it with the checkout's current branch (`merge_cleanup.py:3243–3244`, `skills/2-daily/merge-cleanup/scripts/scan_clones.py:1524–1531`). Both explicit `main` and default `development` now read correctly.
- [Pass] The restricted change is confined to the recital at `skills/2-daily/merge-cleanup/SKILL.md:17` and relay history. A read-only SHA-1-checked comparison of the local commit, tree, and blob objects confirmed the wording was the only artifact edit since `08c2ea471`, and the harness seed adds only relay text to the frozen candidate. Probe `PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp" python3 "$PWD/.relay-scratch/tmp/gh1876-final-verify.py"` exited 0. Decisive output: `reviewed -> frozen: relay-system/2026-12-07/gh1876-final-qa.md, skills/2-daily/merge-cleanup/SKILL.md`, `frozen -> seeded: relay-system/2026-12-07/gh1876-final-qa.md`, and `one recital replacement; seeded skill, driver and relay match recorded blobs`. Literal search `rg -n -F 'on the integration branch (`development`)' test utils validate.sh` exited 1 with no matches.

This turn used candidate source because the available graph indexes a separate checkout. No suite ran in this worktree. The allowance packet records focused results at `08c2ea471` and the full 408/408 gate at `0262653d2`. This approval does not attest a full gate at the frozen head.

Relay closed (Approved). No further turn needed.


### Attestation · relay-drive — 2026-12-08T02:41:10Z
task: RELAY-gh1876-final-qa
reviewer: codex
status: Approved
reviewed-head: 8bd52baa80cde293dd937284126b4a35bbd1ff07
added-range: 38251+2033
added-sha256: c7d4b79ade3d66793f7ebcd1574ed48e772b1183e646c6500a697e4166375d28
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
