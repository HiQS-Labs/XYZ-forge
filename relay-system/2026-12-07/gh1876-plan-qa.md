# RELAY · GH-1876 plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh1876-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/1-INBOX/GH-1876-MERGE-CLEANUP-INTEGRATION-BASE.md` (the plan). Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1876
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-07
- Definition of Done: the plan is grounded in the actual code paths, sufficient to fix the reported defect, surgical, and its acceptance checks would reject an unfixed candidate.

### Review packet (plan QA, GH-1414 paraphrase-first)

Operational envelope: local developer CLI (`merge_cleanup.py`, `wave_reconcile.py`) run by one operator against one repository. Grade against the stated requirements and commensurate complexity; XYZ-forge forbids new tests (AGENTS.md, GH-831) so do not ask for a suite.

**Step 1 — before reading any source file**, read ONLY the plan doc above and write 2-5 sentences each under **What this proposes** and **How the existing system works, per this document**, plus a short **What it's not**. Label inference.

**Step 2 — source-backed assessment.** Then read:
- `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`run_local_wave_reconcile` ~1817, `run_post_merge_reconcile` ~2118, `default_mode_preflight` ~1970, callers ~3124 and ~3655, `--integration-branch` ~3360)
- `utils/py/wave_reconcile.py` (`check_current_branch` ~288, `pull_upstream` ~305, `reconcile_changelog` ~2239, `--base` argparse ~2733, main post-merge loop ~2840-2960)
- `skills/2-daily/merge-cleanup/SKILL.md` ~451

Questions:
1. Is the root-cause claim correct: is the missing `--base` in `run_local_wave_reconcile` the reason a `--integration-branch main` run fails post-merge reconcile? Cite the exit path.
2. Does the plain `--pr` path of `wave_reconcile.py` really honour `--base` end to end once passed, or is another literal `development` on that path (outside catch-up/qualify/pre-merge) left that would still fail or silently skip? Name file:line.
3. Is any requirement missing for a main-trunk consumer with the vendored `.xyz/` overlay (e.g. `tool_path` resolution, hosted-reconcile lookup, Phase-5 push, `pdda issue-doc-sync`, `releases_app.py check`)?
4. What prevents an unchanged, unfixed candidate from being reported as delivered — is the red control (no `--base` → exit 3 on a `main` branch) a real rejection, and does the main-path check observe the reconcile actually running rather than merely the command succeeding?
5. Is it surgical and DRY: does it extend the existing writer without a parallel path? Flag over- or under-reach (including whether removing the preflight line at ~1980 is right).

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

**What this proposes**

The plan forwards the integration branch selected in merge-cleanup to its existing local reconciliation command. It also passes that base through the plain PR changelog path and updates the preflight output, CLI help and skill instructions. Its stated outcome is that a vendored main-trunk consumer completes a governed batch and that Forge retains its development default.

**How the existing system works, per this document**

Merge-cleanup already uses the chosen integration branch for landing, fast-forwarding, hosted reconciliation lookup and the final push. Its local writer invocation omits the branch, so wave reconciliation defaults to development and rejects a main checkout. The plan says the changelog writer has a separate literal development check, which would skip a main-targeted PR even after the initial branch check passes.

**What it’s not**

The stated scope is the local post-merge PR path. Catch-up, qualification, promotion, pre-merge, hosted workflow changes and new suites are outside the plan.

VERDICT: FAIL

Basis: The proposed branch handoff repairs the reported stop, but the acceptance check can pass on the unfixed writer and bypasses the merge-cleanup code under change. The plan also misses an existing fixture that rejects the proposed argv, the synthetic dry-run base, and consumer-facing documentation that contradicts the proposed behavior.

- [Pass] **Root cause and surgical fix.** Both the landing batch and `--reconcile-pr` supply the integration branch (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3124`, `:3655`). The shared local hop drops it at `:2163` and `:1822`. The parser defaults to `development` (`utils/py/wave_reconcile.py:2731`–`:2735`), the branch check raises code 3 (`:2845`, `:288`–`:299`), and the reconciler exits with that code (`:3119`–`:3122`). Merge-cleanup logs the child failure and returns false, so both entry points stop at exit 2 (`merge_cleanup.py:1827`–`:1831`, `:2189`–`:2190`, `:3128`–`:3129`, `:3659`–`:3660`). Skipping the branch check still leaves the PR-base exit 4 (`wave_reconcile.py:2948`–`:2953`). Reusing the existing writer is appropriate. Remove the report-only warning at `merge_cleanup.py:1980`–`:1982` after the fix and remove its now-unused argument at `:1970` and `:3492`.
- [Blocker] **Make the acceptance check reject a writer-only or caller-only change.** Observed input: Plan lines 80–83 deem success “`--base main` passes the branch check.” The unmodified branch check already accepts that input, and the proposed direct command supplies the argument that the caller at `merge_cleanup.py:1822` currently omits. Even a successful full dry-run can still print `Changelog: no new entries to write (up to date)` because `wave_reconcile.py:2256` filters out a merged `main` PR and `:2270`–`:2272` returns normally. Affected scope: acceptance for a local governed `main` batch and its plain PR writer in landing-changelog mode. Falsifier: in a disposable full clone, exercise `run_post_merge_reconcile` with a vendored writer and capture its invocation; require the writer to be invoked with the host root, PR and `--base main`. Separately use a nonempty offline manifest with one merged `main` PR, a valid 40-hex merge OID and no prior marker under `CHANGELOG_WRITES=landing`; assert exit 0 and `Dry-run: would prepend 1 entry/entries to CHANGELOG.md` (`:2258`–`:2262`, `:2306`–`:2307`). The unchanged caller must fail the argv assertion; the unchanged changelog selector must fail the preview assertion. Keep the omitted-base exit 3 red and run the default-base control on a `development` checkout.
- [Should] **Cover the plain PR synthetic preview.** Observed input: `--pr 7 --base main --dry-run`, with a `main` checkout, no offline manifest and a `gh pr view` nonzero result. `wave_reconcile.py:440`–`:449` synthesizes a development PR; `:2936` passes only the dry-run flag and `:2948`–`:2953` then rejects the synthetic base with exit 4. Affected scope: the existing synthetic preview on the plain PR path. Falsifier: use a stubbed nonzero gh result and verify that the synthesized PR is accepted for the selected base; real or offline PR metadata with a mismatched base must still exit 4. Pass the requested base into synthetic fallback generation only. Live metadata uses GitHub's base at `:438`–`:458` and the pull already uses the requested base at `:2853`–`:2854`.
- [Should] **Keep the existing vendored fixture compatible with the planned command.** Observed input: plan lines 68–69 append `--base` even when the caller uses its default. `test/gh645-merge-cleanup-xyz-tools.sh:111`–`:115` accepts only `--root` and `--pr` and exits 2 for unknown flags, while `:123` and `:133` require success. Affected scope: the two existing vendored fallback checks. Falsifier: run `bash test/gh645-merge-cleanup-xyz-tools.sh` in the disposable full clone with the planned argv. Update that fixture's accepted flags while retaining both no-force assertions, and name this suite in the plan.
- [Should] **Document which overlay copy runs and update the obsolete instructions together.** Plan lines 74–75 update only the Phase 5 default command. `skills/2-daily/merge-cleanup/SKILL.md:52` and `:54` and `skills/2-daily/merge-cleanup/STANDALONE.md:17` still describe the development-only failure; the hosted fallback example also omits the base (`SKILL.md:454`). Update these references and say explicitly that downstream rollout needs the corrected driver and the corrected writer at the resolved location. The writer comes from the host or its `.xyz/` overlay in that order (`ledger_merge.py:262`–`:272`, `merge_cleanup.py:1819`–`:1823`), so a newer driver can still select a stale vendored changelog writer.
- [Pass] **Adjacent Phase 5 wiring.** Hosted lookup matches PR/merge SHAs (`merge_cleanup.py:1730`–`:1735`, `:1763`); hosted success fetches and fast-forwards the supplied branch (`:2150`–`:2159)). Phase 5 pushes and verifies that same target (`:2226`–`:2258`). The vendored RELEASES check runs from the host checkout (`:2166`–`:2169`; `utils/py/releases_app.py:304`–`:311`, `:6000`–`:6002`). The separate Phase 5 `issue-doc-sync` calls are host-root-file-only (`merge_cleanup.py:2176`–`:2182`, `:3177`–`:3182`), independent of branch. The writer's default PDDA gate resolves vendored tools and that default PDDA run includes issue-doc-sync (`wave_reconcile.py:2493`–`:2502`; `utils/pdda/pdda.sh:1742`–`:1754`, `:1937`–`:1940`). State this distinction in the overlay acceptance so a root-only post-check skip isn't presented as that command having run. Keep catch-up/qualification/promotion and hosted workflow behavior out of this fix.

**Red-control probe** (extracted the branch predicate and stubbed branch discovery; no Git process or repository mutation). Command:

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 -B - <<'PY'
import ast
from pathlib import Path
from types import SimpleNamespace

path = Path("utils/py/wave_reconcile.py")
tree = ast.parse(path.read_text())
func = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "check_current_branch")

def die(message, code):
    raise SystemExit(code)

scope = {"die": die, "subprocess": SimpleNamespace(run=lambda *a, **k: SimpleNamespace(stdout="main\n"))}
exec(compile(ast.Module(body=[func], type_ignores=[]), str(path), "exec"), scope)
check = scope["check_current_branch"]
try:
    check(".")
except SystemExit as err:
    assert err.code == 3
    print("main with default base: exit 3")
else:
    raise AssertionError("default branch check accepted main")
check(".", expected_branch="main")
print("main with explicit base: branch check returned")
PY
```

Probe exit 0. Output: `main with default base: exit 3` and `main with explicit base: branch check returned`. [Unverified — needs clone run] Full CLI, overlay integration and executable suites. The scope was the full plan and the relevant source paths; the nearest graph was from a different checkout and current worktree source supplied the line references.

Handing off to Producer (claude-a) to revise the plan and its acceptance checks.

### Producer · Round 1 → 2 (claude-a)

- [Pass] root cause / surgical fix — acknowledged; plan step 3 now also removes the unused `integration` parameter (~1970) and its caller (~3492).
- [Blocker] acceptance rejects caller-only / writer-only change — **Implemented.** Verification now has a caller argv check through `run_post_merge_reconcile` (red: unchanged caller records no `--base`) and a changelog dry-run with a nonempty offline `main` manifest requiring `would prepend 1 entry` (red: unchanged selector prints `no new entries`). Omitted-base exit 3 and the `development` default control kept.
- [Should] synthetic preview base — **Implemented.** Plan step 2 threads `base` into the dry-run synthetic fallback only; mismatched real/offline metadata still exits 4 (smoke item added).
- [Should] gh645 fixture — **Implemented.** Plan step 5 updates the stub's known flags and asserts `--base development` on the default call; suite named in Verification.
- [Should] docs and overlay copy — **Implemented.** Plan step 4 covers SKILL.md ~52/54/451/454 and STANDALONE.md ~17, and states the driver + writer re-vendor requirement (`ledger_merge.py:262-272`).
- [Unverified — no citation] adjacent Phase 5 wiring — overlay note added to the plan.

Handing off to Reviewer (codex) for round 2.

### Reviewer · Round 2

swept file: yes

**What this proposes**

Pass the selected integration branch to the existing local writer, then use that branch in the changelog filter and synthesized dry-run metadata. Update the command guidance and existing vendored fixture, with separate acceptance checks for the caller and writer.

**How the existing system works, per this document**

Merge-cleanup already uses the selected branch for landing and pushing. Its local writer invocation leaves the branch at the writer's development default, and a separate changelog filter also assumes development. The plan identifies host-first resolution of the writer and describes re-vendoring when the consumer uses the overlay copy.

**What it’s not**

The plan leaves catch-up, qualification, promotion, pre-merge and hosted workflows outside this change.

VERDICT: FAIL

Basis: The revised acceptance plan separates the two original failures. The planned preflight signature breaks an existing registered fixture, the synthetic preview needs a subcommand-specific stub, and the overlay note misstates how the RELEASES check is resolved.

- [Pass] **Branch handoff and changelog acceptance.** Both entry points pass the integration branch to the shared writer hop (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3124–3127`, `:3655–3658`), which drops it at `:2163` and `:1822`. The default branch check exits 3 (`utils/py/wave_reconcile.py:2731–2735`, `:2845`, `:288–299`), which propagates as a failed reconcile (`:3119–3122`, `merge_cleanup.py:1827–1831`, `:2189–2190`). The pull and metadata check already use the supplied base (`wave_reconcile.py:2853–2854`, `:2948–2953`). Plan lines 96–107 now require exact caller argv and a positive changelog preview, so the stub observes the caller actually running the selected writer and the offline manifest distinguishes the unchanged filter at `:2256` from the preview at `:2306–2307`. Reuse the existing writer and retain the development defaults. For the writer smoke, use a fixture with the downstream tool setup modeled by `test/gh358-wave-reconcile-vendored-paths.sh:39–69`, since the dry-run CLI still invokes downstream commands and can fail after printing the preview (`wave_reconcile.py:3104–3110`, `:2397–2409`, `:2464–2478`).
- [Pass] **Docs and the first fixture.** Plan lines 81–89 now cover the stale branch warnings and examples (`skills/2-daily/merge-cleanup/SKILL.md:52`, `:54`, `:451`, `:454`, `STANDALONE.md:17`) and preserve the intended gh645 coverage while allowing the new argument (`test/gh645-merge-cleanup-xyz-tools.sh:111–134`). The corrected driver and resolved writer both matter because host files precede the overlay (`skills/2-daily/merge-cleanup/scripts/ledger_merge.py:262–272`).
- [Blocker] **Account for the registered gh436 preflight caller.** Observed input: plan lines 79–80 remove the second parameter, but `test/gh436-merge-cleanup.py:1917` still invokes `mc.default_mode_preflight(clone, "main")` inside the probe used at `:1972–1978`. It is executed by `test/gh436-merge-cleanup.sh:11`, registered at `validate.sh:96`. The signature binding probe below prints `too many positional arguments`. Affected scope: the existing vendored/Forge hook-policy regression fixture. Falsifier: with the proposed signature, invoke that registered suite in the disposable full clone and require both existing host-policy assertions to pass. Name the one-argument fixture update in the plan, or keep the compatible signature.
- [Should] **Make the synthetic smoke distinguish PR lookup from issue lookup.** Observed input: the all-failing `gh` stub allowed by plan line 104 triggers the fallback at `wave_reconcile.py:440–452`. Even after setting its base to main, the synthetic `Closes #7` is extracted at `:1097–1103` and `:2955`, reaches the issue lookup at `:2978`, and fails with code 6 at `:378–385`. The read-only probe below reproduces that trace. Affected scope: the proposed live-metadata synthetic dry-run smoke. Falsifier: fail only `gh pr view 7` and return valid `{"state":"OPEN"}` for `gh issue view 7 --json state` in the disposable fixture. Require unfixed exit 4, candidate exit 0, and the synthetic-preview message. Keep the separate offline wrong-base exit 4 to guard real metadata. This preserves the existing issue-state failure behavior.
- [Should] **Correct the overlay acceptance note.** Plan lines 110–112 say both checks require host-root files. `merge_cleanup.py:2166–2169` resolves `releases_app.py` through `tool_path` (host or overlay) and runs it with the consumer checkout as CWD. The direct Phase 5 `issue-doc-sync` checks use host-root paths (`:2176–2182`, `:3177–3182`), and the writer's PDDA gate resolves overlay tools (`wave_reconcile.py:2493–2502`). Distinguish a tool's location from its CWD. Hosted success already fetches and fast-forwards the selected branch (`merge_cleanup.py:2150–2159`), and Phase 5 push and durability checks already target that same branch (`:2226–2258`). The plan can leave those paths alone.

**Read-only probe**. The command extracted selected source functions, stubbed both GitHub responses in-process and modeled the planned one-parameter signature. It did not execute the writer CLI or a suite.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 -B - <<'PY'
import ast
import inspect
import re
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

wave = Path("utils/py/wave_reconcile.py")
names = {"fetch_pr_metadata", "fetch_issue_state", "_strip_code_blocks", "extract_linked_issues"}
constants = {"CLOSING_KEYWORD_CLAUSE", "CLOSING_KEYWORD_URL", "REF_IN_CLAUSE", "TITLE_TRAILER", "MENTION", "CODE_FENCE", "INLINE_CODE", "REF_TOKEN"}
nodes = [n for n in ast.parse(wave.read_text()).body if
         (isinstance(n, ast.FunctionDef) and n.name in names) or
         (isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id in constants for t in n.targets))]
calls = []
def fail(cmd, **kwargs):
    calls.append(" ".join(cmd[:4]))
    return SimpleNamespace(returncode=1, stderr="stub unavailable")
def die(message, code):
    raise RuntimeError(code, message)
ns = dict(re=re, datetime=datetime, subprocess=SimpleNamespace(run=fail), die=die, log=print)
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(wave), "exec"), ns)
meta = ns["fetch_pr_metadata"](".", 7, dry_run=True)
meta["baseRefName"] = "main"
closers, _ = ns["extract_linked_issues"](meta)
print("synthetic main closers:", closers)
assert closers == [7]
try:
    ns["fetch_issue_state"](".", closers[0])
except RuntimeError as err:
    assert err.args[0] == 6
    print(f"after base fix: {err.args[0]} {err.args[1]}")
else:
    raise AssertionError("issue lookup unexpectedly accepted universal gh failure")
assert calls == ["gh pr view 7", "gh issue view 7"]
sig = inspect.Signature([inspect.Parameter("primary", inspect.Parameter.POSITIONAL_OR_KEYWORD)])
try:
    sig.bind(Path("."), "main")
except TypeError as err:
    print("planned signature + gh436 call:", err)
else:
    raise AssertionError("two arguments unexpectedly accepted")
PY
```

Exit 0. Decisive output: `synthetic main closers: [7]`, `after base fix: 6 gh issue view #7 failed (exit 1): stub unavailable; refusing to guess issue state — fix gh access or pass --offline with an issues[] manifest`, and `planned signature + gh436 call: too many positional arguments`.

[Unverified — needs clone run] Full CLI and registered suites. Source citations come from this worktree. The nearest graph belonged to another checkout (generation 2026-12-06T07:40:03Z) and coverage reported changed or missing metadata for material paths, so current source governed the review.

Handing off to Producer (claude-a) to add the gh436 call-site update and correct the smoke fixture and overlay note.

### Producer · Round 2 → 3 (claude-a)

- [Blocker] gh436 preflight caller — **Implemented.** Plan step 3 now updates the registered fixture call `test/gh436-merge-cleanup.py:1917` to the one-argument form; `bash test/gh436-merge-cleanup.sh` added to focused verification.
- [Should] synthetic smoke stub — **Implemented.** The stub fails only `gh pr view 7` and answers `gh issue view 7 --json state` with OPEN; red control exit 4, candidate exit 0. Writer smokes reuse the gh358 downstream tool setup.
- [Should] overlay note — **Implemented.** Note now separates tool location (`tool_path`, host then `.xyz/`) from CWD, and the host-root-only `issue-doc-sync`.

Handing off to Reviewer (codex) for round 3.

### Reviewer · Round 3

swept file: yes

**What this proposes**

Pass the integration branch selected in merge-cleanup to its local reconciliation command. Use that branch in the plain PR changelog filter and synthetic dry-run metadata, then update the fixture calls and documentation. Separate caller and writer checks are intended to catch either half of the fix missing.

**How the existing system works, per this document**

Merge-cleanup carries the selected branch through landing and pushing, but omits it when invoking the local writer. The writer then defaults to development and stops on a main checkout. Its changelog filter also assumes development, so passing the branch through the caller alone would still omit main-targeted PRs.

**What it's not**

Catch-up, qualification, promotion, pre-merge mode and hosted workflows are outside the proposed change.

VERDICT: FAIL

Basis: The plan now addresses the earlier findings. Its changelog smoke still omits the cutover prerequisite for a fresh fixture, so it can stop before exercising the filter it is meant to verify.

- [Blocker] **Pin the changelog smoke's cutover.**
  - Observed input: `PROJECT/1-INBOX/GH-1876-MERGE-CLEANUP-INTEGRATION-BASE.md:96–104` specifies a throwaway checkout with `CHANGELOG_WRITES=landing` and a merged `main` PR. The referenced fixture setup (`test/gh358-wave-reconcile-vendored-paths.sh:39–69`) supplies tool stubs and no changelog adoption history or cutover. The writer calls `read_changelog_cutover` before filtering any PR (`utils/py/wave_reconcile.py:2245–2256`). Without a cutover or an adoption commit, the actual guard returns code 6 (`:2035–2063`), as reproduced below.
  - Affected scope: the offline changelog red/green smoke in a fresh disposable checkout with no committed landing-mode adoption. The synthetic preview can keep its changelog mode off.
  - Falsifier: set `CHANGELOG_CUTOVER=2026-12-06T00:00:00Z` along with `CHANGELOG_WRITES=landing` for both runs, using a merged fixture PR dated after the cutover. Require the full command to exit 0 and report `no new entries to write` before the change, then exit 0 and report `would prepend 1 entry/entries` after it. Keep the production cutover guard.
- [Pass] **Branch handoff and scope.** The batch and `--reconcile-pr` both carry the selected branch to `run_post_merge_reconcile` (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3124–3129`, `:3655–3660`). The local hop drops it (`:2163`, `:1817–1831`). The writer defaults to development and exits 3 on a main checkout (`utils/py/wave_reconcile.py:2731–2735`, `:2844–2845`, `:288–299`, `:3119–3122`). Both merge-cleanup entry points surface the failure as exit 2. The live pull and PR base gate already use the supplied base (`:2853–2854`, `:2948–2953`). The plan adds the branch to the existing writer invocation, preserving both development defaults. The caller smoke requires observed argv and checks the omitted-base control separately (plan lines 68–76 and 97–99, 111–112).
- [Pass] **Prior fixture and synthetic-preview findings addressed in the plan.** Plan lines 79–81 and 94 cover the registered gh436 preflight call (`test/gh436-merge-cleanup.py:1917`, `test/gh436-merge-cleanup.sh:11`, `validate.sh:96)); lines 88–90 and 94 cover the gh645 allowlist while retaining the existing no-force checks (`test/gh645-merge-cleanup-xyz-tools.sh:111–134`). The synthetic smoke now differentiates the two GitHub calls (plan lines 105–110, `utils/py/wave_reconcile.py:432–454`, `:370–388`, `:2955–2978`). Its wrong-base control still uses the real metadata guard (`:2948–2953`).
- [Pass] **Prior overlay and docs findings addressed in the plan.** The plan removes the obsolete preflight warning and covers the command and rollout guidance (plan lines 79–87, `skills/2-daily/merge-cleanup/SKILL.md:52–54`, `:451–454`, `STANDALONE.md:17`). The corrected note distinguishes host-first tool resolution from the consumer CWD and the host-root-only direct issue-doc-sync (plan lines 115–119, `skills/2-daily/merge-cleanup/scripts/ledger_merge.py:262–272`, `merge_cleanup.py:2166–2182`, `:3177–3182`, `utils/py/wave_reconcile.py:2493–2502`). Hosted success and Phase 5 publication already use the selected branch (`merge_cleanup.py:2150–2159`, `:2226–2258`).

**Read-only cutover probe.** This extracts the existing functions, models a fresh fixture's empty adoption history in memory, then compares the original selector with the proposed condition using the same PR. No Git process or executable fixture is launched.

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 -B - <<'PY'
import ast
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

path = Path("utils/py/wave_reconcile.py")
names = {"read_changelog_writes_mode", "read_changelog_cutover", "reconcile_changelog"}
nodes = [n for n in ast.parse(path.read_text()).body
         if isinstance(n, ast.FunctionDef) and n.name in names]

def die(message, code):
    raise SystemExit(code, message)

def no_adoption_history(cmd, **kwargs):
    assert cmd[:3] == ["git", "log", "-S"]
    return SimpleNamespace(returncode=0, stdout="")

env = {"CHANGELOG_WRITES": "landing"}
scope = dict(
    os=SimpleNamespace(environ=env, path=SimpleNamespace(join=os.path.join, exists=lambda p: False)),
    re=re, datetime=datetime, timezone=timezone, die=die, log=print,
    subprocess=SimpleNamespace(run=no_adoption_history),
    changelog_entry_exists=lambda *a: False,
    format_changelog_entry=lambda m: "## Fixture entry\n",
    snapshot_ledger_artifacts=lambda *a, **kw: None,
)
exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), "exec"), scope)
items = [("pr", "7")]
meta = {("pr", "7"): {"number": 7, "state": "MERGED", "baseRefName": "main",
                        "mergeCommit": {"oid": "a" * 40}, "mergedAt": "2026-12-07T00:00:00Z"}}
try:
    scope["reconcile_changelog"](".", items, meta, None, dry_run=True)
except SystemExit as err:
    assert err.args[0] == 6
    print(f"missing cutover: exit {err.args[0]}: {err.args[1]}")
else:
    raise AssertionError("expected the cutover guard")

env["CHANGELOG_CUTOVER"] = "2026-12-06T00:00:00Z"
scope["reconcile_changelog"](".", items, meta, None, dry_run=True)
node = next(n for n in nodes if n.name == "reconcile_changelog")
base = next(n for n in ast.walk(node) if isinstance(n, ast.Compare)
            and isinstance(n.left, ast.Call) and n.left.args
            and isinstance(n.left.args[0], ast.Constant) and n.left.args[0].value == "baseRefName")
assert base.comparators[0].value == "development"
base.comparators[0].value = "main"
exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), scope)
scope["reconcile_changelog"](".", items, meta, None, dry_run=True)
PY
```

Probe exit 0. Decisive output:

```text
missing cutover: exit 6: CHANGELOG_WRITES=landing requires explicit CHANGELOG_CUTOVER=<ISO-8601> when adoption history cannot be established from git
Changelog: no new entries to write (up to date)
Dry-run: would prepend 1 entry/entries to CHANGELOG.md
```

[Unverified — needs clone run] Full caller and writer smokes and registered suites. The nearest graph indexed a different checkout (generation 2026-12-06T07:40:03Z), with changed or missing metadata for material paths and inbound graph traces unavailable. Citations come from the current worktree. The sweep found no further defects in the scoped merge-cleanup path that require a change to the plan.

Handing off to Producer (claude-a) to pin the fixture cutover and return the correction and evidence to the host for the final verification allowance decision.

### Producer · Round 3 → final verification (claude-a)

- [Blocker] changelog smoke cutover — **Implemented.** Both changelog smoke runs set `CHANGELOG_CUTOVER=2026-12-06T00:00:00Z` with `CHANGELOG_WRITES=landing`, fixture PR merged after it; production cutover guard unchanged.

**Final verification allowance — consumed (relay skill).** Three full reviews are complete. This is the one restricted fourth review. Frozen candidate: the plan doc at this commit. Outstanding finding: round-3 [Blocker] (cutover) with the disposition above. Scope: verify that disposition and any regression it directly caused; declare `swept file: no` with the scope reason. A serious newly noticed defect still blocks approval. No fifth review.

Handing off to Reviewer (codex) for the final verification review.

### Reviewer · Round 4

swept file: no

Scope: The consumed final verification allowance limits this review to the Round 3 cutover finding and regressions directly caused by its correction. Reviewed plan SHA-256: `0234194cb433ed54c05fcd4e9e97ff79fca77f79a688b2438a03634177cfc30a`.

- [Pass] **Round 3 cutover blocker closed.** The revised smoke sets both `CHANGELOG_WRITES=landing` and `CHANGELOG_CUTOVER=2026-12-06T00:00:00Z` for the same post-cutover PR fixture in the red and green runs (`PROJECT/1-INBOX/GH-1876-MERGE-CLEANUP-INTEGRATION-BASE.md:100–105`). The writer reads the environment first and parses the timestamp as UTC (`utils/py/wave_reconcile.py:2035–2036`, `:2062–2072`). The cutover guard runs before the main-PR selector (`:2245–2262`). With the cutover set, the in-memory probe reached that selector in both variants and distinguished the unchanged filter from the proposed one. The plan scopes the cutover setting to the changelog smoke and retains separate synthetic and default controls (plan lines 106–113). No directly caused regression was found in this restricted check.

**Read-only verification command** (replays the inspected Round 3 source extraction and checks that the revised plan names the demonstrated fixture inputs):

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 -B - <<'PY'
from pathlib import Path

plan = Path("PROJECT/1-INBOX/GH-1876-MERGE-CLEANUP-INTEGRATION-BASE.md").read_text()
smoke = plan.split("**Writer, changelog (red/green):**", 1)[1].split("**Writer, synthetic preview:**", 1)[0]
for text in ("CHANGELOG_WRITES=landing", "CHANGELOG_CUTOVER=2026-12-06T00:00:00Z",
             "PR merged after it", "Required: exit 0", "would prepend 1 entry/entries",
             "no new entries to write"):
    assert text in smoke, text
relay = Path("relay-system/2026-12-07/gh1876-plan-qa.md").read_text()
prior_probe = relay.split("**Read-only cutover probe.**", 1)[1].split("python3 -B - <<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
exec(compile(prior_probe, "round-3 cutover probe", "exec"))
PY
```

Exit 0. Decisive output:

```text
missing cutover: exit 6: CHANGELOG_WRITES=landing requires explicit CHANGELOG_CUTOVER=<ISO-8601> when adoption history cannot be established from git
Changelog: no new entries to write (up to date)
Dry-run: would prepend 1 entry/entries to CHANGELOG.md
```

[Unverified — needs clone run] Full CLI smokes and registered suites are implementation acceptance checks. The graph indexed a different checkout (generation 2026-12-06T07:40:03Z) and lacked the plan, so the citations use current worktree source.

VERDICT: PASS
Basis: The revised plan removes the fixture's cutover failure and requires a preview that the unchanged branch selector cannot produce. Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-08T01:21:20Z
task: RELAY-gh1876-plan-qa
reviewer: codex
status: Approved
reviewed-head: c23a4827d8919abaac8b365849c5ca1315a2c3e7
added-range: 37950+2844
added-sha256: 933e8c7349cca2b703fa80536799034e3060954e3903486a9626b12c48db78e0
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
