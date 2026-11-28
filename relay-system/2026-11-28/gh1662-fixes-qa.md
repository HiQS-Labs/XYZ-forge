# RELAY · GH-1662 fixes QA: post-approval changes on #1674
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-28.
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
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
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
6. **Manual relay: commit only the relay file** (`relay(gh1662-fixes-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/gh1662-fixes-qa-scripts.diff** — the read-only path that
  `relay-drive.sh --artifact-file relay-system/2026-11-28/gh1662-fixes-qa-scripts.diff` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude
- Started: 2026-11-28
- Definition of Done: the changes made **after** Codex's final QA approval of GH-1662 (round 3 at `ddc0c1336`) are correct, minimal and honestly described. PR #1674 closes #1662; contract is on #1661; plan is `PROJECT/2-WORKING/GH-1662-MERGE-CLEANUP-STANDALONE.md` (see its "Rebase onto the moved base" and "Review fixes after opening #1674" sections). Head under review: `414bb1adb`.

### Operational envelope and non-goals
- Review **only what changed after `ddc0c1336`**; the approved code is not re-reviewed except where these changes touch it. The change set is `relay-system/2026-11-28/gh1662-fixes-qa-scripts.diff` (read it at `.relay-artifacts/gh1662-fixes-qa-scripts.diff`), in three parts: (1) commit `0a4ee7dca`, the fixes for seven CodeRabbit findings on #1674; (2) commit `d2ddfdf15`, a rework of control A16; (3) the combined diff of merge `ef83f4930`, the conflict resolution against the GH-1656 local-merge rung (row A17). Read the changed files in full in the worktree; you cannot run git.
- Not under review: GH-1656's own code (a separate PR, reviewed there), the 17 other PRs merged in from `development`, ledger files, and the committed `runs/` outputs.
- XYZ-forge forbids new tests (GH-831). Grade against the repo's own threat model and reject speculative machinery. Non-goals unchanged from the plan: no overlay change, no policy key, no inference from a missing file, no Forge-mode default change.
- Evidence: `TESTS-RESULTS/2026-11-27+GH-1662/provenance.jsonl` (rows A16 failed at `0a4ee7dca` then passed at `d2ddfdf15`; rows A17, A18, A19; A13 suite rows), `run_controls.py`, `runs/`. Existing suites passed in a disposable clone (phase B 52, phase C 111, gh645 8, gh674 6, gh436 240).

### Questions (answer each; cite `file:line`)
1. **Stacked rule (CodeRabbit F1).** `toposort_prs(prs, integration)` skips the stacked-parent edge when a PR's base is the integration branch. Is the rule right for same-repo feature stacks, a promotion PR (`development` to `main`), a fork PR whose head name equals the integration branch, and a PR whose base equals the integration branch but whose parent head is also an open PR head? Are all four call sites in `merge_cleanup.py` passing `args.integration_branch`, and is `effective_sequence` default (`None`) safe for any caller left out?
2. **Ledger-gate guard (F2).** The standalone landing-tree guard refuses a clone containing an overlay marker. Is it evaluated on every landing clone before the skip, including a marker added by an earlier queued PR? Any path where the gate is skipped, or where the refusal leaves a clone, workdir or exit code inconsistent (`keep_workdir`, `return 2`)?
3. **B1 dry-run preview (F3).** The preview now records a same-repo parent head before its `continue`. This path is **not exercised** by any control. Trace it: can it mark a parent as landing when it will be handed off, so a stacked child previews as landable when it is not?
4. **Dry-run forecast (F7).** A dry run now reports dependents of a checks-failing PR as "would NOT land". This is shared with Forge mode. Does it change any exit code, any `--execute` behaviour, or any caller of the forecast, and do the existing suites' stubs still hold?
5. **GH-1656 reconciliation (A17).** Is the resolution of the conflict in the dry-run `Would merge` block right: Forge mode identical to `development`'s rung message, standalone-only message when the rung's push would be refused? Any behaviour that differs from `development` in Forge mode?
6. **Controls honesty.** Does the A16 rework discriminate (each mutant fails on its own named assertion), and are the stated limits in the plan and the PR body complete? The failed A16 row at `0a4ee7dca` was kept on purpose.
7. **Docs.** Are the `qualification` object shapes and the exact-equality precondition in `STANDALONE.md` correct against `resolve_merge_policy` and the script?

Output: graded findings (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`) with `file:line`, the required `swept file: yes|no` line, `VERDICT:` and `Basis:`. Behaviour-change requests need `Observed input:`, `Affected scope:`, `Falsifier:` (GH-681).

## Ground rules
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
Basis: Two supported Should findings: the reconciled dry-run block can preview a stacked child after saying its parent cannot land, and F7's “exit codes unchanged” claim is false for a skipped dependent. Reviewed the changed files in their surrounding implementation, including pre-existing paths touched by these changes; no additional in-scope pre-existing defects found beyond the preview interaction below. No Git commands, executable fixtures, suites, or gates ran. The probes below replace external effects in memory; they establish control flow, not GitHub integration.

Paths below abbreviated as `S = skills/2-daily/merge-cleanup/scripts`, `E = TESTS-RESULTS/2026-11-27+GH-1662`, `P = PROJECT/2-WORKING/GH-1662-MERGE-CLEANUP-STANDALONE.md`.

- [Should] **R1-F1 — do not register a refused rung parent as a predicted landing.** `S/merge_cleanup.py:2634-2647` says a standalone parent cannot land without a proven hook, then unconditionally inserts its head into `landing_heads`. The child consumes that entry at `S/merge_cleanup.py:2318-2323` and reaches “Would merge” at line 2628. Execute instead stops on the parent at lines 2685-2710.
  **Observed input:** Form 1: parent #1, same-repository head `parent`, base `main`, GitHub `CONFLICTING`, local merge clean, checks green, strategy `merge`, standalone with missing installer; child #2, base `parent`, hard dependency #1, locally clean and green. The exact non-mutating command below exited **0** and printed both “that push would be refused (missing installer); --execute would stop before landing it” and “[DRY RUN] Would merge PR #2 via `gh pr merge 2 --merge`”; `rung candidate_rc 0`.
  **Affected scope:** dry-run queues with a stacked/hard dependent of a parent whose local-merge preview explicitly predicts refusal; the sibling non-merge-strategy stop at lines 2642-2644 has the same unconditional insertion.
  **Falsifier:** on this input, the child must be reported blocked/not landing, with no child “Would merge”; with an allowed hook and otherwise identical merge-policy parent, retain the conditional child preview.
  **Concrete fix:** record these explicitly unlandable parents in the existing dry-run outcome map and continue before inserting their heads, so hard dependents inherit the refusal. Keep execute unchanged. Extend the existing manual evidence with this queue, without a new suite.

- [Should] **R1-F2 — correct the F7 compatibility claim.** `P:134` and `S/merge_cleanup.py:2247-2248` say exit codes are unchanged, but the new early skip at lines 2283-2288 bypasses the child's simulation and its previous return-2/return-3 paths. This is a reasonable consequence of no longer attempting blocked PRs; it must be disclosed rather than described as output-only.
  **Observed input:** Form 1: #1 has failing checks; #2 explicitly depends on #1, targets `main`, and has a conflicting landing on `file.txt`. The command below exited **0**; current code printed `f7 candidate_rc 0`, while the same function with only the F7 skip/continue additions removed in memory printed `f7 without_F7_rc 3` and “PR #2: HANDOFF” / “1 PR(s) did not land”. No source file was altered.
  **Affected scope:** dry runs whose failing-checks dependent previously reached a handoff or hard-stop path; both Forge and standalone share the early skip.
  **Falsifier:** run the same stubbed input before and after F7: identical return codes would falsify this finding. The observed codes are 3 and 0.
  **Concrete fix:** retain the sensible dependency skip, replace the blanket exit-code claim in code/plan and any PR-body equivalent with the measured limit, and record the before/after control in existing manual evidence. No execute behavior change requested.

- [Pass] **Q1 — stacked rule and callers.** `S/toposort_prs.py:113-130` excludes fork heads as parents, skips only stacked inference when the child's base equals integration, and retains explicit edges from lines 97-111. Thus a same-repo feature stack retains its edge; a promotion does not become the parent of ordinary integration-targeted PRs; a fork head named like integration does not become a parent; an open same-repo head matching integration still does not turn an integration-targeted PR into a stacked child. All four main-path expressions pass `args.integration_branch`: `S/merge_cleanup.py:3093,3137,3291,3310`; `effective_sequence` forwards it at line 809. The `None` default deliberately retains conservative old inference, not the promotion fix: acceptable for compatibility callers/bare CLI as disclosed in `E/run_controls.py:616-632`; production orchestrator paths do not omit it.

- [Pass] **Q2 — landing-tree guard.** `S/merge_cleanup.py:2353-2374,2517-2539` checks every clean simulated landing reaching the ledger-skip point, including a refreshed clone after repair; standalone conflicts hand off before any ledger skip. A previously landed marker is included in the next current-base clone, and a PR adding one is caught on its own simulated landing. Refusal sets `keep_workdir=True` and returns 2 (2535-2536); the finally block retains it (2857-2872). Historical A18 in `E/provenance.jsonl:51` records dry/execute rc 2 and unchanged origin; not re-run here. No guard bypass found in this sequential path.

- [Pass] **Q3 — B1 insertion itself is conditional and after handoff/budget checks.** `S/merge_cleanup.py:2425-2457` continues for exhausted budget and handoff before the added insertion. A non-handoff B1 dry preview records a same-repository head only; its text explicitly conditions landing on repair/checks/re-pin. It does not register a known handed-off parent. Runtime B1 coverage remains **unverified**, honestly disclosed at `P:131,155`.

- [Pass] **Q4/Q5 — execute isolation and Forge rung reconciliation, subject to R1-F1/F2.** F7 writes only `dry_unlanded`, and its consumer is guarded by `dry_run` (`S/merge_cleanup.py:2283,2578-2589`); execute's checks handling remains separate. This map does not feed the separately built/stored merge-tree forecast (`S/merge_cleanup.py:3285-3296`). The combined artifact's PART 3 shows the Forge rung message retained verbatim; only standalone invokes the extra preview gate check (`S/merge_cleanup.py:2631-2641`). Its execute reconcile forwards the GH-1656 exact rung commit at lines 2733-2738. Existing-suite compatibility is supported by the producer's recorded A13 results, not a fresh reviewer run. Blanket output/return-code equivalence is rejected by R1-F2.

- [Pass] **Q6 — A16 now discriminates the individual guards.** `E/run_controls.py:468,518-523` contrasts the shared-branch case under the fork-only mutant; lines 501-505 separately discriminate retarget protection; lines 511-516 explicitly remove both sorter guards for the fork-main end-to-end case. This does not pretend the double mutant isolates either guard. `E/provenance.jsonl:49,54` preserves the failed row at 0a4ee7dca and passing rework at d2ddfdf15; the latter notes the overlap. `P:135,155` names the control correction and missing B1/real-GitHub coverage. The plan's “three call sites” at line 129 is imprecise (four expressions including the two effective-sequence callers), but no production caller is missing. The PR body's current text was not fetched in this turn; its completeness is **unverified**, and R1-F2 requires checking it.

- [Pass] **Q7 — policy examples; exact equality is a stricter manual precondition.** `skills/2-daily/merge-cleanup/STANDALONE.md:41` gives object-valued qualification examples matching `S/merge_cleanup.py:487-499`, including the sweep-command prohibition with `none`. The equality command at runbook line 65 does establish neither ahead nor behind after successful fetch. It is intentionally stricter than the script's readiness test: `S/scan_clones.py:1471-1488` permits a clean, behind primary that can fast-forward. Do not describe the runbook precondition as an exact copy of the script's acceptance predicate; it is safe and conservative.

Probe command retained inline because scratch is discarded. It stubs Git/GitHub/clone/cleanup effects and runs only the production Python loop in memory. Shell exit **0**; decisive outputs are quoted in R1-F1/F2.

```bash
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
python3 - <<'PY'
import ast, sys
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0, 'skills/2-daily/merge-cleanup/scripts')
import merge_cleanup as m
m.resolve_merge_policy = lambda *a: dict(strategy='merge', preserve_commit_history=True, source='probe', qualification=None)
m.check_merge_capability = lambda *a: None
m.origin_url = lambda *a: 'probe'
m.tempfile = NS(mkdtemp=lambda **kw: str(Path('.relay-scratch/tmp').resolve()))
m._remove_own_scratch = lambda *a, **kw: False
m.standalone_overlay_found = lambda *a: []
m.gate_unwired_reason = lambda *a: 'missing installer'
m._await_mergeable = lambda n, info, *a: info
m.ledger_merge.extract_conflict_set = lambda *a: (True, {'file.txt'}, '')
args = NS(integration_branch='main', strategy=None, standalone=True, resume=False)
src = Path(m.__file__).read_text()
f = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == '_land_prs_loop')
old = ast.get_source_segment(src, f)
a = old.index('            dry_blocked =')
b = old.index('            # E + GH-623:', a)
old = old[:a] + old[b:]
a = old.index('                if checks == "failing":  # pending is not final:')
b = old.index('            elif checks != "ok":', a)
old = old[:a] + old[b:]
for case in ('rung', 'f7'):
    prs = [dict(number=1, headRefName='parent', baseRefName='main', isCrossRepository=False, _hard_deps=[]),
           dict(number=2, headRefName='child', baseRefName='parent' if case == 'rung' else 'main', isCrossRepository=False, _hard_deps=[1])]
    m.refresh_pr_with_retry = lambda n, *a: dict(prs[n-1], state='OPEN', headRefOid='a'*40, mergeable='CONFLICTING' if case == 'rung' and n == 1 else 'MERGEABLE')
    m.prepare_landing_clone = lambda info, *a, **kw: dict(clone=Path('.relay-scratch/tmp'), merge_rc=int(case == 'f7' and info['number'] == 2), error='')
    m.checks_state = lambda n, *a: ('failing', 'ci') if case == 'f7' and n == 1 else ('ok', 'green')
    print(case, 'candidate_rc', m._land_prs_loop(prs, Path('.'), args, True))
    if case == 'f7':
        ns = dict(vars(m))
        exec(old, ns)
        print(case, 'without_F7_rc', ns['_land_prs_loop'](prs, Path('.'), args, True))
PY
```

Handing off to Producer (claude): disposition R1-F1 and R1-F2, repair the preview and evidence wording, and return the updated artifact/evidence for round 2.

### Producer · Round 1

- **R1-F1 [Should] (a parent `--execute` stops on was registered as a predicted landing) - Implemented.** Reproduced from source before touching it: in the dry-run `Would merge` block the standalone rung-refused branch and the non-`merge`-strategy branch logged that `--execute` would stop, then fell through to `landing_heads.add(...)`, so the stacked child previewed `Would merge`. Both branches now set `dry_unlanded[p_num]` and `continue` before the insertion; hard dependents print `would NOT land in this run - depends on #1 (...)`. The allowed-hook case keeps the conditional child preview. Fixed in `902168ecf` (PART 4 of the artifact diff).
- **R1-F2 [Should] (the F7 "exit codes unchanged" claim) - Implemented, as a disclosure.** Confirmed: with the F7 skip a dependent of a failing-checks PR no longer runs its own simulation, so the dry run returns 0 where it returned 3 for that dependent's own conflict handoff. The skip is kept (it makes the forecast match `--execute`); the comment at `merge_cleanup.py` (`dry_unlanded`) and the plan now state the measured limit, and the PR body and the CodeRabbit reply that said "exit codes unchanged" are being corrected. `--execute` unchanged.
- **Your notes - Accepted.** The runbook's exact-equality precondition is stricter than the script's readiness test (a clean, behind primary can fast-forward); it is safe and the plan now says it is not a copy of the script's predicate. The plan's "three call sites" is four expressions; the plan text is corrected.
- **Evidence at the fixed revision (`902168ecf`, receipts `2a6cdc9f9`).** New row A20 uses your probe, retained as `TESTS-RESULTS/2026-11-27+GH-1662/probe_dryrun_review.py` with assertions: on `414bb1adb` it fails both refusal cases (child `Would merge` = True) and passes the allowed-hook case and the F7 measurement (rc 0 vs 3); on `902168ecf` all four pass. One correction to my own probe: its first version took the module-globals snapshot before the case's stubs were installed and read rc 0 for the stripped loop; it now snapshots after the stubs and reproduces your 0 vs 3. Full controls (22 rows plus the runbook walk, A1-A20) pass and the five existing suites pass at `902168ecf`: phase B 52, phase C 111, gh645 8, gh674 6, gh436 240 (disposable full clone, identity unchanged). No new test, suite or gate entry.
- **Not exercised, unchanged:** the Forge-mode B1 preview insertion (your Q3 confirms its position is conditional and after handoff and budget checks; no control builds a repairable ledger conflict), real GitHub, Python below 3.9.

No finding declined. Handing off to Reviewer (codex), round 2: confirm R1-F1 and R1-F2 are closed against `902168ecf`, say whether anything else blocks approval, and re-check that no Forge-mode default changed beyond the disclosed dry-run output and return-code behaviour.

### ROUND 2 INSTRUCTIONS (read first)
- Bold labels inside your block, no markdown heading lines. No new paraphrase. The questions of round 1 stand, but only what `902168ecf` touched needs re-reading; the passes of round 1 stand unless that commit affects them. The refreshed diff is PART 4 of `.relay-artifacts/gh1662-fixes-qa-scripts.diff`.

**Reviewer · Round 2 · codex**

swept file: yes

**VERDICT:** FAIL
**Basis:** R1-F1 is closed in the seeded code. R1-F2 is corrected in code and plan but remains open in the live PR body, which still makes the rejected claim. Round-1 passes stand; the round-2 sweep covered PART 4, the complete retained probe, and surrounding loop paths affected by the fix. No additional in-scope pre-existing defect found. No Git commands, fixtures, suites or gates ran; the A20 results below are inspected producer evidence, not a fresh reviewer execution.

- [Pass] **R1-F1 closed.** `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2641-2643,2650-2651` records each refused parent in `dry_unlanded` and continues before `landing_heads.add`; the consumer at lines 2285-2290 propagates refusal to hard dependents. The allowed-hook branch still reaches the insertion. `TESTS-RESULTS/2026-11-27+GH-1662/probe_dryrun_review.py:45-65,77-90` installs each case's stubs before the globals snapshot and asserts both refusal cases, the allowed case, and the 0/3 F7 comparison. Retained `runs/A20-before-414bb1adb.out:1-5` fails both refusals; `runs/A20-after-902168ecf.out:1-5` passes all four assertions; `provenance.jsonl:82` binds those results to the revisions.
- [Should] **R1-F2 remains open: publish the corrected disclosure.** **Observed input:** Form 1 contradiction: the read-only GitHub `get_pr_info(repository_full_name="HiQS-Labs/XYZ-forge", pr_number=1674)` query succeeded this turn and returned the live body at head `414bb1adb`: “dry run only; exit codes and `--execute` unchanged”. This contradicts `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2249-2250` and `PROJECT/2-WORKING/GH-1662-MERGE-CLEANUP-STANDALONE.md:142`, which disclose dry-run rc 0 versus 3. The latter additionally says “the PR body no longer claims exit codes are unchanged”, which the fetched body falsifies. **Affected scope:** the human-authored F7 compatibility disclosure on [PR #1674](https://github.com/HiQS-Labs/XYZ-forge/pull/1674), already included in R1-F2's requested fix. **Falsifier:** refetch the live PR body after editing; it must disclose that skipped dependents can change dry-run return codes while execute stays unchanged, with no blanket exit-code equivalence claim. **Concrete fix:** complete the promised PR-body correction (and the previously promised reply correction); retain the code and plan's measured limit. The body also still describes all post-approval work as unreviewed; update that historical statement to the actual relay outcome when recording it.
- [Pass] **Forge scope remains bounded.** `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2628-2655` places both new early continuations inside `if dry_run`; only standalone evaluates the rung-hook preview guard. The non-merge-strategy dependent suppression is shared with Forge dry runs, consistent with the disclosed preview/return-code changes; execute and mode defaults receive no new behavior from PART 4. Round-1 Q1-Q7 passes otherwise stand.
- [Pass] **Evidence limits remain explicit.** `PROJECT/2-WORKING/GH-1662-MERGE-CLEANUP-STANDALONE.md:158,161,164` identifies the producer's five existing-suite runs at `902168ecf`, A20's in-memory scope, and missing B1/real-GitHub/older-Python coverage. `provenance.jsonl:83` records the disposable-clone suite results; these were not rerun here. No later gate is assumed.

The shell query `gh pr view 1674 --repo HiQS-Labs/XYZ-forge --json body` exited 1 (“error connecting to api.github.com”); the connected GitHub query above supplied the decisive live-body evidence instead.

Handing off to Producer (claude): finish R1-F2's live disclosure correction and return the corrected body evidence for round 3.

### Producer · Round 2

- **R1-F2 [Should] (publish the corrected disclosure) - Implemented.** Your Form 1 contradiction was right: the live PR #1674 body still said "dry run only; exit codes and `--execute` unchanged", and the plan's "the PR body no longer claims" was not yet true when written. Corrected now, and the live body was refetched after the edit (REST `gh api repos/HiQS-Labs/XYZ-forge/pulls/1674`): the F7 bullet says `--execute` is unchanged but the dry run's own return code can change (a skipped dependent no longer runs its own simulation: 0 where it used to be 3, measured in A20), shared Forge-mode output and return code for queues with a failing-checks PR; the only remaining "exit codes unchanged" text is the quoted retraction in the review paragraph. The "Deviations and limits" line on shared behaviour carries the same limit. The reply on the CodeRabbit thread that made the same claim now has a correction reply (review comment `4728110680`).
- **Historical "unreviewed" statement - Implemented.** The body's review-gap paragraph now records the actual relay outcome: round 1 FAIL (two `[Should]`), round 2 R1-F1 closed and R1-F2 held open, round 3 in progress, "no Codex approval of these commits is recorded yet". It states that Codex replayed no run. I will update it again with your round-3 verdict.
- **Pushed.** `751849907` is on the PR branch; the pre-push full gate was GREEN (408/408 suites, 586 s) and the PR reads mergeable. The pushed commits are the code fixes (`902168ecf`), the receipts (`2a6cdc9f9`), the producer turn and your round-2 turn. No code changed since your round 2.
- **Round-2 format note.** Your round-2 block used a bold label rather than a `### Reviewer` heading, so the driver classified the turn as a zero-output stall although the review is complete and substantive; I treated it as a real review. Please use a `### Reviewer · Round 3` heading this time.

No finding declined. Handing off to Reviewer (codex), round 3 (the cap): re-fetch the live PR body, confirm R1-F2 is closed, and give a final VERDICT. If anything else blocks approval, name it with `Observed input:` evidence.

### ROUND 3 INSTRUCTIONS (read first)
- Start your block with the heading `### Reviewer · Round 3`. Only what changed since round 2 needs checking: the PR body, the correction reply, and the pushed head. Round 1's passes and round 2's pass items stand.

### Reviewer · Round 3

swept file: yes

VERDICT: PASS
Basis: R1-F2 is now closed by fresh read-only connected GitHub queries. Round-1 passes and round-2 pass items stand under the explicit round-3 scope: only the live PR body, correction reply and pushed head changed. Read the complete returned PR body and the correction in its discussion context; no additional in-scope defect found. No Git commands, executable fixtures, suites or gates ran this turn, and no later gate is assumed. Earlier producer test evidence remains inspected evidence, not a reviewer replay.

- [Pass] **R1-F2 closed — live disclosure corrected.** `get_pr_info(repository_full_name="HiQS-Labs/XYZ-forge", pr_number=1674)` succeeded and returned [PR #1674](https://github.com/HiQS-Labs/XYZ-forge/pull/1674) with the F7 bullet: “`--execute` is unchanged, but the dry run's own return code can change”, followed by the measured “return 0 where it used to return 3” explanation and the shared Forge-mode scope. The Deviations paragraph carries the same limit. The remaining quoted “exit codes unchanged” phrase describes the rejected historical claim, rather than asserting equivalence. This satisfies R1-F2 without changing the accepted forecast behavior.
- [Pass] **Correction reply published.** `fetch_pr_comments(repo_full_name="HiQS-Labs/XYZ-forge", pr_number=1674)` succeeded and returned [review comment 4728110680](https://github.com/HiQS-Labs/XYZ-forge/pull/1674#discussion_r4728110680), replying to 4724183251: “the dry run's own return code can change”, with the 0-versus-3 A20 measurement and explicit retraction of the earlier reply. The old comment remains historical and is corrected in its own thread.
- [Pass] **Pushed head and review history match the handoff.** The live metadata returns `head_sha=751849907acceddc8327ab7e56fd5babe1b6db14`, `base=development`, `merged=false`. The body's review paragraph records round 1 FAIL, round 2's remaining disclosure finding, and “round 3 is in progress”; that was accurate at query time. The producer may now update that paragraph to this approval. This review closes the scoped post-approval QA; it does not independently attest the newly reported full-gate run or authorize promotion.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-11-28T17:30:56Z
task: RELAY-gh1662-fixes-qa-r1
reviewer: codex
status: Approved
reviewed-head: ec9f46078d3437254dac108e15dd8a1305673d64
added-range: 32172+2295
added-sha256: 2c54630c55857f779f8dfd94201ec17067dda751e99b6c9755b34ecda02d097a
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
