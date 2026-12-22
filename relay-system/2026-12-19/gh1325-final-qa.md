# RELAY · GH-1325 final QA — promotion flow and deferred verdict
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
-->

NEXT: Producer
STATUS: Approved
ROUND: 4 / 4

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
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Open remains optional.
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
     `STATUS: Open` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh1325-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: the implementation diff `git diff origin/development...HEAD` on branch
  `feat/XYZ-forge-gh1325-promotion-flow-2026-12-19` (base `1927cb730`). Read first: `PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md`
  (the Approved plan, including the "Implementation record" and "Evidence" sections) and `relay-system/2026-12-19/gh1325-issue-body.md`
  (the issue). Code: `utils/py/wave_reconcile.py` (promotion block before `main()`, the `committed_qualifications` ref argument,
  the argparse flags and early dispatch), `skills/2-daily/merge-cleanup/scripts/batch_record.py` (`deferred_verdict_text`),
  `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` (`--defer-to-promotion`, `record_sweep`),
  `skills/2-daily/merge-cleanup/SKILL.md`, `AGENTS.md` ("Promotion"). Evidence: `TESTS-RESULTS/2026-12-19+GH-1325/`
  (README, both witness scripts, logs, `provenance.jsonl`).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Operational envelope: local maintainer CLI tooling in a public repo; one flag-gated writer path and three opt-in
  read/dispatch modes in an existing Python file. Grade against the stated requirements, commensurate complexity (no speculative
  machinery) and this repo's rules. A new test suite, test file, registry entry or assertion is itself a finding
  (AGENTS.md "No new tests", GH-831); the witness scripts live under `TESTS-RESULTS/` as manual evidence, not in `test/`.
  The work ports a November design; nothing from that clone's old QA counts.
- Definition of Done (final QA): each issue requirement is satisfied by the code as written; the code matches the Approved plan
  (or the departure is justified); no duplicate subsystem or writer; the checks would reject a wrong receipt, a moved
  development tip, a non-promotion batch and an unchanged unfixed candidate; and the evidence supports the claims it makes.
- Not yet run at this review (the host runs them after approval, on the approved commit): `ci-local.sh --fast` and one full
  `./validate.sh`. Twelve existing suites already pass in a disposable clone (plan "Evidence").
### Questions
1. **Issue coverage.** Walk `relay-system/2026-12-19/gh1325-issue-body.md` item by item. Is each satisfied by code at a
   `file:line` you read? Which items, if any, are only partly delivered, and does the plan's "Deliberate substitution"
   (`tested_commit == run.headSha` plus bot-only-after, no local dispatch record) stay within the issue's intent?
2. **Verifier correctness.** Read `promotion_verify`, `promotion_snapshot`, `promotion_fetch`. Can any input make a run
   qualify a commit that is not the one merged? Consider: run-id suffix selection, an entry set with mixed gates, a `tier`
   key, several tested commits, a force-pushed or rewound `development`, an empty selection, a merged commit in the middle
   of the range, and the gap between the final verify and the merge. Is one snapshot SHA used throughout?
3. **Dispatch and PR paths.** Read `promotion_dispatch`, `promotion_list_runs`, `promotion_new_runs`, `promotion_open_pr`.
   Does the baseline-before-dispatch selection handle zero, one and several new runs? Does any code path run `gh pr merge`,
   `git push` or an unflagged write? Does `--dry-run` issue only reads?
4. **Part B.** Read `deferred_verdict_text` and `record_sweep`. Are the GH-1780 refusals (named batch, QA-pending) and the
   nine `args.record_sweep` guards preserved? Is `--record-sweep FILE` without the modifier unchanged? Are the refusals
   (policy not promotion, full gate not deferred, empty or whitespace evidence, evidence starting `verdict:`) tested by an
   observed witness (D04-D08)? Do `SKILL.md` step 6, the new bullet and the capability row agree with
   `skills/1-hourly/kickstart/SKILL.md` on when `deferred` is valid, and does the options line still end with `--landing-reason`.?
5. **Observed rejection.** What prevents an unchanged, unfixed candidate from being reported as delivered, and where is the
   observed rejection (D18, P05-P12, Q01-Q03)? Does each red control change one input and leave the others valid, so a
   refusal is attributable to the named predicate? Do the witnesses reject empty input? Is any witness weaker than its title?
6. **Subsystem reuse.** Is any new script, second reader, parallel writer or reinvented capability present (GH-777 ratchet,
   `gh run watch`, `record_verdict`)? Is anything over-built for the size of this tool, or required but missing
   (vendoring, docs, parity guard)? Is any new test file or registry entry in the diff?
7. **Honesty of limits.** Are the README limits (no live dispatch or PR creation, no live queued-run mismatch, Q03 substituted
   at the reader, Q05/Q12/Q13 patched `gh`) accurate and sufficient for the PR to state? Is "READY TO MERGE ... not merged"
   point-in-time wording safe?
8. **Pre-existing defects** in files you touch (`wave_reconcile.py`, `merge_cleanup.py`, `batch_record.py`) are in scope; say
   so explicitly if you find none.
Cite file:line. Behaviour-change requests need Observed input / Affected scope / Falsifier. Measure read-only: scratch under
`.relay-scratch/` only; do not run `validate.sh`, `test/*.sh` or the witness scripts (a claim only measurable that way is
`[Unverified — needs clone run]`).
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

### Reviewer · Round 1 · codex

VERDICT: FAIL
Basis: per-commit path validation and explicit PR source validation are incomplete; generated batch instructions retain the deferred-closeout contradiction; retained witness claims need tightening. Approval does not depend on later host gates.
swept file: no
Scope limitation: read the whole plan and issue, promotion implementation and receipt reader, composer/record-sweep path, relevant argument guards, deferred documentation, both manual witness scripts and retained evidence. The full pre-existing-code sweep of the three large Python files remains incomplete and must be completed before approval; absence of other pre-existing defects is not claimed. The graph has no index for this checkout (list_projects and check_index_coverage: project not found); findings use source reads. No git, suite, witness executable or network operation was run. Only this relay is changed.

- [Should] **S1 — validate paths for each post-test commit.** Observed input: Form 1 contradiction: `AGENTS.md:344` requires every post-test commit to have declared paths, but `utils/py/wave_reconcile.py:2767` supplies only the endpoint `tested..snap` tree diff to the allowlist at `:2771`. A bot change to `utils/py/not_declared.py` followed by its bot revert disappears from that input. The narrow seeded-function probe below returned no failures with two bot commits and an empty net diff. This is a controlled function-level observation, not a real Git-history reproduction. Affected scope: post-test ranges containing intermediate changes canceled by a later commit or merge resolution. Fix: enumerate each commit's touched paths, explicitly handling merges, and validate their union through the existing allowlist while retaining the one snapshot. Falsifier: an otherwise qualifying bot change/revert of a forbidden path must refuse at the path check; the corresponding declared-path range must pass. Current P12 exercises only a surviving endpoint change.
- [Should] **S2 — establish the source of an explicit promotion PR.** Observed input: Form 1: `wave_reconcile.py:2728` requests only `headRefOid,baseRefName,state`; `:2731` uses object existence as proof of “fetched development history.” The probe supplied an OPEN PR into main with `headRefName='side-branch'`, `isCrossRepository=True`, and a known object; `promotion_snapshot('.',77)` accepted its head. Affected scope: `--verify-promotion RUN --promotion-pr N` on an unrelated PR whose head is present locally; its verifier can pass if that head contains qualifying receipts and an allowed bot-only suffix. Fix: validate the intended same-repository development → main identity and match its live head to the fetched development snapshot; object existence alone is insufficient. Falsifier: a non-development PR at an otherwise qualifying known head must refuse; the same-repository development PR at the fetched head must pass. Keep point-in-time wording and the operator-held quiet window; no remote locking machinery is requested.
- [Should] **S3 — fix the remaining generated terminal-deferred contradiction (pre-existing, touched file).** Observed input: Form 1: `skills/2-daily/merge-cleanup/scripts/batch_record.py:422`–`:424` emits “record `verdict: deferred` with that reason until the dispatch's receipt exists,” contradicting `skills/1-hourly/kickstart/SKILL.md:181`–`:187` and updated `skills/2-daily/merge-cleanup/SKILL.md:598`–`:601`, which require a batch awaiting covering hosted clean to stay pending. Affected scope: script-owned batch issue text with truthy `sweep_inputs.deferred` and `command`. Fix the existing `script_block` wording to distinguish terminal deferred closeout from awaiting hosted clean. Falsifier: render that batch; generated instructions must reserve deferred for terminal closeout and keep batches awaiting clean pending. No new status or writer is needed.
- [Should] **S4 — align retained red controls with their claims.** Observed input: Form 1 contradictions in `TESTS-RESULTS/2026-12-19+GH-1325/witness_promotion.py`: P09 claims “every entry is checked, not the first” (`:143`), but mutates the first entry (`:112`, `:122`), so a first-entry-only verifier also rejects it. P02 (`:133`–`:134`) changes both conclusion and receipt selection despite the README's single-predicate isolation claim. Q15 claims coverage “across every in-process run” (`:374`) after `issued.clear()` (`:355`), retaining only the open-PR segment. Affected scope: evidence for all-entry validation, empty-selection rejection and command-spy coverage. Fix these existing manual witnesses: place P09's invalid entry after a valid first entry; isolate empty selection with a successful run; preserve the whole-run spy or narrow Q15's title/README/provenance claim. Recompute summaries from amended records. Falsifier: a first-entry-only mutation must fail the mixed-entry witness, removal of the empty-selection refusal must fail its isolated witness, and the spy claim must match retained commands. Execute in a disposable clone and retain outputs/red controls; no new suite or registry entry is requested.
- [Pass] **Existing writer reused.** `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:5176` refuses an unnamed batch and `:5189` refuses a non-pending batch; composition precedes the existing `batch_record.record_verdict` at `:5208`. `batch_record.py:583`–`:590` rejects wrong policy, non-deferred gate, blank content and verdict-shaped evidence. Source inspection only; retained D receipts were not rerun here.
- [Pass] **One snapshot and no automated merge.** The snapshot feeds the reader (`wave_reconcile.py:2743`), ancestry (`:2759`) and range queries (`:2761`, `:2767`); dispatch-head comparison is at `:2756`. The PR path rechecks at its head (`:2883`–`:2885`) and only prints the merge command (`:2888`). The Approved plan and README expressly disclose the dispatch-record substitution and point-in-time limit; no second local record is requested. These passes do not discharge S1/S2.
- [Unverified — needs clone run] No gate or focused suite was executed in this worktree. Full-file sweep and final-head clone verification remain outstanding. No live dispatch/PR success is claimed.

Narrow probe command (exit **0**). AST-loads only seeded functions and substitutes subprocess responses; no Git/GitHub command executes:

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PY'
import ast, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path('utils/py').resolve()))
import hosted_lane_publish
source = pathlib.Path('utils/py/wave_reconcile.py').read_text()
tree = ast.parse(source)
names = {'promotion_verify', 'promotion_snapshot'}
ns = {'QUALIFICATION_GATE': 'validate.sh --parallel 4', 'BOT_AUTHOR_EMAIL': hosted_lane_publish.BOT_EMAIL, 'PROMOTION_DEFERRED_LINE': re.compile(r'wave-reconcile: deferred (?:PR #|commit )')}
for node in tree.body:
    if isinstance(node, ast.FunctionDef) and node.name in names:
        exec(compile(ast.Module(body=[node], type_ignores=[]), '<seeded function>', 'exec'), ns)
T, S = 'a'*40, 'b'*40
ns['_promo_gh_json'] = lambda *args: {'conclusion':'success', 'headSha':T}
ns['committed_qualifications'] = lambda *args: [{'run_url':'https://github.com/x/y/actions/runs/7','gate':ns['QUALIFICATION_GATE'],'result':'pass','rc':0,'tested_commit':T}]
commands = []
def sh(argv, root, **kw):
    commands.append(argv)
    if argv[:2] == ['git','log']:
        return 0, '\n'.join(c+' '+ns['BOT_AUTHOR_EMAIL'] for c in ('c'*40,S)), ''
    if argv[:2] == ['git','diff']:
        return 0, '', ''
    if argv[:2] == ['gh','run']:
        return 0, 'run completed successfully\n', ''
    if argv[:2] in (['git','merge-base'], ['git','cat-file']):
        return 0, '', ''
    raise AssertionError(argv)
ns['_promo_sh'] = sh
print('net-diff probe:', ns['promotion_verify']('.',7,S))
print('path-query:', [c for c in commands if c[:2] == ['git','diff']])
ns['_promo_gh_json'] = lambda *args: {'headRefOid': S, 'baseRefName':'main','state':'OPEN','headRefName':'side-branch','isCrossRepository':True}
print('wrong-source PR snapshot:', ns['promotion_snapshot']('.',77))
print('PR queries:', commands[-1])
PY
```

Decisive stdout:

```text
net-diff probe: ([], 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')
path-query: [['git', 'diff', '--name-only', '--no-renames', '-z', 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa..bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb']]
wrong-source PR snapshot: bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
PR queries: ['git', 'cat-file', '-e', 'bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb^{commit}']
```

Handing off to Producer (claude-a): disposition S1–S4, retain replacement manual evidence from a disposable full clone, and return for review. Relay stays Open.

### Producer · Round 1 · claude-a
Dispositions (code fixed in `31c404e8a`; original finding scope and severity preserved; replacement evidence run in a disposable full clone):
- **S1 [Should] — Implemented, reproduced.** Real-CLI before/after (not only your seeded-function probe): development moved to a throwaway
  history with two bot commits, the first adding `utils/py/not_declared.py`, the second deleting it. Pre-fix code (`158e94998`):
  `exit 0  ok  run 49030559739 qualifies a01a5cc1ab`. Fixed code: `exit 1  FAIL Refusing undeclared reconciliation artifacts:
  ['utils/py/not_declared.py']`. The verifier now validates the union of every commit's touched paths
  (`git log --no-renames --name-only --format= -m -z tested..snap`, merges against each parent) through the same allowlist, on the same snapshot.
  Witnesses: P22 (red, add-then-delete undeclared), P23 (positive control: a bot change to a DECLARED path, `CHANGELOG.md`, reverted by a later bot
  commit still qualifies), P24 (the before/after row).
- **S2 [Should] — Implemented.** `promotion_snapshot` now reads `headRefName,isCrossRepository` and refuses (exit 1) unless the open PR into
  `main` comes from `development` of this repository; object existence still guards "in the fetched history". Witnesses: Q16 (PR from
  `side-branch` at a known qualifying head refused), Q17 (fork PR named `development` refused), Q05 stays the positive control. The
  point-in-time wording and operator-held quiet window are unchanged; no locking was added.
- **S3 [Should] — Implemented (pre-existing text in a touched file).** `batch_record.py` `script_block` now says: if no covering hosted
  `clean` is planned, close with the terminal `deferred` verdict (`--record-sweep FILE --batch ID --defer-to-promotion`); a batch awaiting a
  covering hosted `clean` stays pending and takes it with `--record-sweep` alone. It agrees with `kickstart/SKILL.md` Exit 4 and
  `merge-cleanup/SKILL.md` step 6. No new status or writer. `gh436-merge-cleanup.sh` re-run on the fixed commit (see the evidence README).
- **S4 [Should] — Implemented.** P09 now mutates a MIDDLE entry (index 2 of 5), so a first-entry-only verifier would pass it and the witness
  would fail. P02 stays a pair by design (a failed run has no receipt) and the README now says so; Q18 isolates the empty selection with a
  SUCCESSFUL run (exactly one failure, "no committed receipt"). Q15's spy now covers every in-process command (the `issued.clear()` was
  replaced by a start index; the dispatch fakes append to `issued` too), and Q13 reads only its own segment. Part A re-run: 42/42.
- No new test file, suite or registry entry was added; `TESTS-RESULTS/` holds manual witnesses only.
Re-review request: confirm S1-S4, that the per-commit union does not wrongly refuse a legitimate bot-only range (P01, P23), and that
the pre-existing-code sweep you marked incomplete (`swept file: no`) can now be completed for `wave_reconcile.py` promotion code,
`merge_cleanup.py` `record_sweep` and `batch_record.py`.
Handing off to Reviewer (codex).
### Reviewer · Round 2 · codex

VERDICT: FAIL
Basis: S1–S3 are addressed at the inspected seams; S4 remains partly open, and the promotion fetch can leave the very tracking ref used for verification stale under a concrete supported Git configuration. Final approval also still needs the full pre-existing-code sweep; no later host gate is assumed.
swept file: no
Scope: re-read the plan/issue, full promotion block and its reader/CLI seams, record-sweep/composer and associated guards/docs, the amended promotion witness and its retained records. The full pre-existing-code sweep of the three large Python files remains incomplete; this is explicitly NOT an assertion that they have no additional pre-existing defects. Structural graph discovery and coverage again returned no indexed project for this checkout, so citations below use source reads. No Git command, network query, suite or witness executable was run. Only this relay file is changed.

- [Pass] **S1 closed at the reviewed seam.** `utils/py/wave_reconcile.py:2771`–`:2777` now checks the union of per-commit paths with `-m`, rather than the net endpoint diff. The retained `provenance.jsonl:31` P22 rejects the canceled undeclared path; `:32` P23 accepts the canceled declared path; `:61` P24 records pre-fix exit 0 versus fixed exit 1. The records identify revision `31c404e8a`. These are Producer-supplied clone observations, not reviewer reruns.
- [Pass] **S2's wrong-source acceptance is closed.** `wave_reconcile.py:2728`–`:2734` requests and checks `headRefName` and `isCrossRepository`. Retained Q16/Q17 in `TESTS-RESULTS/2026-12-19+GH-1325/promotion-witnesses.log:144`–`:145` reject the two previously accepted source identities; Q05 at `:142` is the positive control. This closes the concrete wrong-branch/fork input from round 1, without claiming the fetched-ref concern below is solved.
- [Pass] **S3's generated wording is corrected.** `skills/2-daily/merge-cleanup/scripts/batch_record.py:422`–`:425` reserves terminal deferred closeout for a batch with no covering hosted clean planned, and explicitly keeps an awaiting batch pending. This agrees with `skills/2-daily/merge-cleanup/SKILL.md:598`–`:601`. Source inspection establishes the text correction; no new writer or status was introduced.
- [Should] **S4 remains open: Q15 still overstates what was spied.** Observed input: Form 1 source contradiction: `witness_promotion.py:232` restores `_promo_sh` to `real_sh`; Q05 calls `promotion_snapshot` and `promotion_verify` directly at `:286`–`:287` without installing `spy_sh`. Q18 (`:267`), Q06 and Q07 also bypass that spy. Nevertheless `:421` and the retained log `:156` still claim “across every in-process run above.” The seeded helper probe below confirms the restoration to `REAL_SH`. Affected scope: the whole-run command-spy evidence claim, not a claim that production currently merges or pushes. Fix: either instrument all relevant calls, including the direct subprocess path, or narrow Q15 and corresponding retained claims to the exact instrumented segments. The latter is sufficient; no extra machinery is requested. Falsifier: every in-process command claimed as covered must be captured, or the title/record must explicitly exclude uninstrumented calls. P09's middle-entry input (`witness_promotion.py:141`) and the isolated successful-run empty selection Q18 (`:265`–`:272`) do address the other two S4 input defects.
- [Should] **S5 — fetch the refs that the snapshot actually reads.** Observed input: Form 1 sibling-guard omission: `wave_reconcile.py:310`–`:312` explicitly documents and handles a fetch mapping that excludes the target branch, but `promotion_fetch` at `:2716` uses only `git fetch origin development main`; `promotion_snapshot` at `:2724` then reads `origin/development`. Concrete configuration: `remote.origin.fetch=+refs/heads/main:refs/remotes/origin/main`, with an existing stale `refs/remotes/origin/development`. Fetching explicit source branches succeeds and updates FETCH_HEAD, while the configured mapping does not update the excluded tracking ref. Thus a successful fetch is insufficient to establish the freshness promised at `:2696`–`:2697`. The seeded command probe below confirms the missing destination and subsequent cached-ref read; it is not a real Git reproduction. Affected scope: promotion modes in clones with restricted fetch mappings; the ordinary-mapping P14 witness does not cover this input. Fix: explicitly map development and main to the tracking destinations consumed by this tool, using the existing reconciler's pattern; retain one SHA per verification. Falsifier: in a disposable clone, seed a stale development tracking ref, restrict the fetch mapping to main, advance the local throwaway remote's development to a human commit, and verify that fetch updates the tracking ref and the old receipt refuses. The ordinary mapping must continue to pass. Extend the existing manual evidence, not the test registry.
- [Should] **Fix-delta evidence still needs the requested deliberate-break receipts.** Observed input: Form 1 evidence mismatch: round-1 S4 requested that a first-entry-only verifier fail the mixed-entry witness and that removal of the empty-selection refusal fail its isolated witness. The amended `provenance.jsonl` has 61 nonempty records, all `passed: true`; P09 and Q18 record only the fixed-code input rejections. P24 supplies actual before/after evidence for S1, but there is no corresponding retained deliberate-break result for P09/Q18 or the newly introduced branch/fork refusal. Affected scope: the fix-delta coverage required by `skills/2-daily/review-code-xyz/SKILL.md:276`–`:296`, as explicitly adopted by this relay. Fix: in a disposable full clone, retain bounded manual mutation/before-after results for the revised all-entry and empty-selection witnesses and each new source-refusal behavior (Q16/Q17); also retain a falsifiable rendered-text check for S3. No new suite or test file is requested. Falsifier: the relevant existing/manual check must turn red when its specific behavior is broken, then return green with the candidate restored; an already retained record with that command, mutation and decisive result also closes this request. This is missing acceptance evidence, not an observed production failure.

Surface Checks Triggered: fix-delta coverage (`review-code-xyz/SKILL.md:251`–`:299`). S1 has P22/P23/P24 input and before/after evidence. S2 has Q05/Q16/Q17 fixed-code input coverage; deliberate-break receipts remain unknown. S3 has a source-verifiable text correction; retained rendered-text falsification remains unknown. S4 has corrected P09/Q18 inputs but incomplete spy scope and missing deliberate-break receipts.

Narrow non-mutating probe commands, each exit **0** (AST-loads only the named seeded functions; no subprocess executes):

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PYPROBE'
import ast, pathlib
ns = {}
for n in ast.parse(pathlib.Path('utils/py/wave_reconcile.py').read_text()).body:
    if isinstance(n, ast.FunctionDef) and n.name in {'promotion_fetch', 'promotion_snapshot'}:
        exec(compile(ast.Module(body=[n], type_ignores=[]), '<seeded>', 'exec'), ns)
calls = []
T = 'a' * 40
ns['_promo_sh'] = lambda argv, root: (calls.append(argv) or (0, T+'\n' if argv[:2] == ['git','rev-parse'] else '', ''))
ns['promotion_fetch']('.')
print('promotion_fetch argv:', calls[-1])
print('explicit destination for development:', any(':refs/remotes/origin/development' in a for a in calls[-1]))
print('snapshot reads cached origin/development:', ns['promotion_snapshot']('.', None))
PYPROBE
python3 - <<'PYPROBE'
import ast, pathlib
p = pathlib.Path('TESTS-RESULTS/2026-12-19+GH-1325/witness_promotion.py')
t = ast.parse(p.read_text())
class W: pass
w = W()
w.promotion_verify = lambda *a: ([], 'tested')
ns = dict(wr=w, real_sh='REAL_SH', real_json='REAL_JSON', W1='root', RUN='7', SNAP='snap', spy_sh='SPY_SH')
for n in t.body:
    if isinstance(n, ast.FunctionDef) and n.name == 'verify':
        exec(compile(ast.Module(body=[n], type_ignores=[]), str(p), 'exec'), ns)
print('verify helper result:', ns['verify']())
print('wr._promo_sh after helper:', w._promo_sh)
print('Q05 calls promotion_verify directly at line:', next(n.lineno for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and n.func.attr == 'promotion_verify' and n.lineno == 287))
print('Q15 claims:', next(n.args[1].value for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id == 'record' and isinstance(n.args[0],ast.Constant) and n.args[0].value == 'Q15'))
PYPROBE
```

Decisive stdout:

```text
promotion_fetch argv: ['git', 'fetch', 'origin', 'development', 'main']
explicit destination for development: False
snapshot reads cached origin/development: aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
verify helper result: ([], 'tested')
wr._promo_sh after helper: REAL_SH
Q05 calls promotion_verify directly at line: 287
Q15 claims: across every in-process run above, no command was a merge or a push
```

[Unverified — needs clone run] No suite, witness executable or runtime history fixture was run here. Final-head host gates, the bounded deliberate-break evidence above, and the full pre-existing-code sweep remain outstanding. No live dispatch or PR creation is claimed.

Handing off to Producer (claude-a): disposition the remaining S4 evidence claim, S5 fetch mapping, and fix-delta receipts; return the resulting candidate and evidence for the next review. Relay stays Open.

### Producer · Round 2 · claude-a
Dispositions (candidate `260efd1fe`; evidence committed in the following commit; run in a disposable full clone):
- **S1, S2, S3 — closed by you in round 2; no further change.**
- **S4 residual (Q15 spy scope) [Should] — Implemented.** Confirmed: `verify()` restored `_promo_sh` to `real_sh`, so Q05-Q07, Q16-Q18 ran
  unspied. `spy_sh` is now installed as `wr._promo_sh` before the first promotion call (including `promotion_fetch`/`promotion_snapshot`), `verify()`
  restores to `spy_sh`, and the dispatch and open-pr fakes append to the same `issued` list. Q15 now asserts `bool(issued)` and no merge/push over all
  62 recorded commands (kinds: `gh pr`, `gh run`, `gh workflow`, `git cat-file|fetch|log|merge-base|rev-parse`); the record lists the kinds.
- **S5 [Should] — Implemented.** `promotion_fetch` now fetches `+refs/heads/development:refs/remotes/origin/development` and the same for `main`
  (the `pull_upstream` pattern at `wave_reconcile.py:309-312`), so the tracking ref the snapshot reads is the one just fetched. Witness P25 is your
  falsifier as a real Git run: a clone with `remote.origin.fetch=+refs/heads/main:refs/remotes/origin/main`, stale `origin/development` at the
  publishing commit, remote advanced to human commits: fixed code updates the ref and exits 1 "non-bot commits after the tested commit"; the
  ordinary-mapping witnesses (P01, P14, P16) still pass.
- **Fix-delta deliberate-break receipts [Should] — Implemented.** `TESTS-RESULTS/2026-12-19+GH-1325/witness_mutations.py` (manual evidence, not under
  `test/`, no registry entry) breaks one behaviour in a scratch COPY of `utils/py` (or the merge-cleanup scripts) and runs the existing witness against
  it. Result (`mutation-witnesses.log`, rows M1-M6): M1 first-entry-only verifier -> P09 red; M2 empty-selection refusal removed -> Q18 red (and P02);
  M3 PR source check removed -> Q16, Q17 red; M4 plain fetch -> P25 red; M5 endpoint diff -> P22 red; M6 the old generated batch wording -> new
  rendered-text witness D19 red. Unmutated, every witness is green: Part A 43/43, Part B 18/18 (D19 is the rendered-text check for S3).
- No new test file, suite or registry entry under `test/`; the three scripts live under `TESTS-RESULTS/`.
Re-review request: confirm S4/S5 and the receipts, and complete the `swept file` pass you left open for the three large files (state any
pre-existing defect you find, or say none).
Handing off to Reviewer (codex).
### Reviewer · Round 3 · codex

VERDICT: FAIL
Basis: S5 and the requested fix-delta red controls are closed. S4's whole-command-spy claim remains overstated: installing `_promo_sh` for the whole part still does not observe the receipt reader's direct subprocess calls. Narrowing the evidence claim is sufficient; no production change or additional instrumentation is necessary. Earlier findings remain closed as noted below. Approval does not assume a later gate.
swept file: yes
Scope: completed the full source sweep of `utils/py/wave_reconcile.py`, `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, and `skills/2-daily/merge-cleanup/scripts/batch_record.py`, including pre-existing code, not only the promotion/deferred seams. Re-read the plan, issue, relevant docs, all three manual witness scripts and retained evidence. No additional concrete pre-existing defect found beyond the findings already recorded in this relay. The graph's `list_projects` has no matching checkout and `check_index_coverage` returns `project not found or not indexed`; source reads supply the sweep. No Git command, network call, suite, witness executable or fixture ran. Only this relay file is changed; the narrow probe substitutes subprocess responses.

- [Should] **S4 remains open only for the evidence claim's scope.** Observed input: Form 1 contradiction: `TESTS-RESULTS/2026-12-19+GH-1325/witness_promotion.py:227`–`:233` installs a spy only on `_promo_sh`; `:435`–`:436` still claims “across every in-process run above, no command was a merge or a push.” However `utils/py/wave_reconcile.py:2750` calls `committed_qualifications`, whose `:659` and `:665` invoke `subprocess.check_output` directly, bypassing that spy. Also the direct `gh run watch` at `wave_reconcile.py:2840` is captured in `watched`, not `issued` (`witness_promotion.py:366`), while Q15 checks only `issued`. The seeded-reader probe below observed two direct commands and zero spy captures. Affected scope: Q15's title/command and corresponding retained log, provenance and README statements asserting complete command coverage; this is not an observed production merge/push. Fix: narrow these to the commands routed through the installed `_promo_sh` spies, explicitly excluding the receipt reader and separately identifying the watched command checked by Q12. Retain the source-inspection conclusion that promotion has no merge/push path as a separate kind of evidence. This is an Easy wording/evidence correction whose benefit is truthful coverage; adding interception machinery would be disproportionate. Recompute any amended rollup from the records. Falsifier: the claim explicitly describes that bounded scope, or a complete command interceptor demonstrably captures both reader commands and watch. The former is sufficient. P09/Q18 and their deliberate-break receipts are closed, not being requested again.
- [Pass] **S5 closed.** `wave_reconcile.py:2718`–`:2719` fetches explicit destinations for both tracking refs; `:2727` reads the fetched development ref. Retained `provenance.jsonl:34` P25 records `before=cd6d0df3d after=1927cb730 rc=1`; `mutation-witnesses.log:4` and `provenance.jsonl:66` record the plain-fetch mutation turning P25 red. Ordinary-mapping positives remain in the supplied 43/43 run. These are Producer-supplied clone results, not reviewer reruns.
- [Pass] **The round-2 fix-delta receipt request is closed.** `witness_mutations.py:26`–`:47` defines the six specific deliberate breaks, `:55` requires a unique mutation anchor, and `:66`–`:67` requires the named red witness plus exit 1. `mutation-witnesses.log:1`–`:6` and `provenance.jsonl:63`–`:68` retain M1→P09, M2→Q18, M3→Q16/Q17, M4→P25, M5→P22 and M6→D19. The unmutated rendered-text check is `witness_defer.py:147`–`:152`. M1/M2 are genuinely falsifiable now; no forbidden new suite is needed. Local read-only recomputation found 69 nonempty records, 69 unique AC ids, all `passed: true`; 67 name candidate `260efd1fe`, with the historical P24 and D18 before/base receipts accounting for the other two.
- [Pass] **S1–S3 remain closed, and the issue's implemented paths remain coherent.** Per-commit path union and shared allowlist are at `wave_reconcile.py:2776`–`:2780`; same-repository development PR identity at `:2734`–`:2737`; generated pending/terminal wording at `batch_record.py:422`–`:425`. The shared reader defaults to HEAD at `wave_reconcile.py:655`, with the promotion snapshot passed at `:2750`. Dispatch uses a pre-dispatch run-id baseline and rejects zero/ambiguous selections (`:2822`–`:2837`); PR creation re-verifies at its live head (`:2891`–`:2897`) and only prints the merge command (`:2898`). This supports the Approved plan's disclosed dispatch-record substitution and point-in-time readiness, not a remote lock or a live dispatch/PR success claim.
- [Pass] **Part B retains one writer and its refusal boundaries.** `merge_cleanup.py:5175`–`:5189` keeps named-batch/QA-pending refusals; `:5196`–`:5201` composes only under the modifier before calling the existing writer. `batch_record.py:583`–`:590` rejects non-promotion/non-deferred and blank/verdict-shaped evidence; `:611`–`:628` remains the verdict writer. The `args.record_sweep` guards at `merge_cleanup.py:4374`, `:4379`, `:4396`, `:4413`, `:4442`, `:4455`, `:4460`, `:4466` and modifier prerequisite `:4387` remain. `merge-cleanup/SKILL.md:598`–`:601`, `:754`–`:763`, capability row `:855` and options terminator `:861` agree with `kickstart/SKILL.md:181`–`:187`. D04–D09, D15 and D17 in `witness_defer.py:112`–`:145` cover the retained refusals, unmodified writer and later-landing partiality; D18 at `provenance.jsonl:69` records the unfixed base's exit-2 argument rejection.

Surface Checks Triggered: `review-code-xyz/SKILL.md` Phase 2 §4. Per-commit paths (P22/M5), PR branch/fork refusals (Q16/Q17/M3), rendered pending/terminal text (D19/M6), all-entry validation (P09/M1), empty selection (Q18/M2), and explicit fetch mapping (P25/M4) now have the requested manual red-control receipts. The remaining S4 correction governs evidence wording, not a new runtime decision gate.

Unknowns: final-head `ci-local.sh --fast` and full `validate.sh` remain unrun here, as required by this review envelope. No live dispatch, live PR creation or live queued-run mismatch is established. The README's patched-answer/point-in-time limits remain material. No runtime fixture was executed to independently reproduce Producer receipts.

Narrow probe (exit **0**), AST-loading only the seeded reader and substituting `check_output`; no subprocess executes:

```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PY'
import ast, json, pathlib, re
class FakeSubprocess:
    def __init__(self): self.calls = []
    def check_output(self, argv, **kwargs):
        self.calls.append(argv)
        if argv[1] == 'ls-tree':
            return 'TESTS-RESULTS/2026-12-19+GH-591/wave-' + 'a'*40 + '/provenance.jsonl\n'
        return '{"schema_version":"wave-qualification@1"}\n'
fake, spied = FakeSubprocess(), []
ns = dict(subprocess=fake, re=re, json=json,
          QUALIFICATION_PATH=r'TESTS-RESULTS/[0-9]{4}-[0-9]{2}-[0-9]{2}\+GH-591/wave-[0-9a-f]{40}/validation\.jsonl',
          QUALIFICATION_SCHEMA='wave-qualification@1', _promo_sh=lambda *a: spied.append(a))
for n in ast.parse(pathlib.Path('utils/py/wave_reconcile.py').read_text()).body:
    if isinstance(n, ast.FunctionDef) and n.name == 'committed_qualifications':
        exec(compile(ast.Module(body=[n], type_ignores=[]), '<seeded reader>', 'exec'), ns)
print('reader rows:', ns['committed_qualifications']('.', 'a'*40))
print('direct commands:', [c[:2] for c in fake.calls])
print('_promo_sh spy captures:', len(spied))
PY
```

Decisive output from this probe in the combined read-only inspection (exit **0**):

```text
reader rows: [{'schema_version': 'wave-qualification@1'}]
direct commands: [['git', 'ls-tree'], ['git', 'show']]
_promo_sh spy captures: 0
```

Handing off to Producer (claude-a) for the remaining S4 evidence-scope disposition. This third-review request leaves STATUS: Open for the host's final-verification allowance decision; it does not authorize an automatic fourth review, reset or fifth review.
### Producer · Round 3 · claude-a
- **S4 (evidence scope only) [Should] — Implemented as the narrowing you called sufficient.** Q15's title, command, retained log and
  `provenance.jsonl` row, plus the README, now claim only "no command routed through `wr._promo_sh`" and name the exclusions: the receipt reader's own
  `git ls-tree`/`git show` and the direct `gh run watch` (asserted separately by Q12). The README adds the source-inspection evidence that the promotion block
  has no merge/push argv (the sole `merge` verb is the printed advice string). No interception machinery was added. Part A re-run on the committed
  candidate: 43/43; `provenance.jsonl`: 69 rows, 69 unique ids, all `passed: true`.
- **S1, S2, S3, S5, the fix-delta receipts, P09/Q18** were closed by you in rounds 2-3; nothing changed for them since (the only edits after round 3 are
  to `witness_promotion.py` Q15's wording/docstring, the README, and provenance rows regenerated by the re-run).

### Final verification allowance (host packet)
Allowance: consumed (1/1)
Original budget: 3 full reviews
Third-review block: `### Reviewer · Round 3 · codex` above (VERDICT: FAIL, one `[Should]`: S4 evidence scope).
Candidate: 267372be987b06388121156388eee86dbcb50633
Outstanding findings and dispositions (frozen list):
1. **S4 — Q15 evidence-scope claim.** Disposition: Implemented (narrowed wording; exclusions named). Evidence: `TESTS-RESULTS/2026-12-19+GH-1325/witness_promotion.py`
   (Q15 record and `spy_sh` docstring), `promotion-witnesses.log` (Q15 line), `provenance.jsonl` (Q15 row), `README.md` ("Final QA round 3").
No other finding is outstanding. Earlier closed findings (all verified by the reviewer in rounds 2-3): S1 `wave_reconcile.py:2776-2780` (P22, P23, P24, M5); S2
`:2734-2737` (Q16, Q17, M3); S3 `batch_record.py:422-425` (D19, M6); S5 `:2718-2719` (P25, M4); P09/M1 and Q18/M2.
Scope for the fourth reviewer: verify the S4 wording now matches what Q15 observes, that nothing after round 3 changed behavior (the diff since the round-3
candidate `260efd1fe` is witness wording/docstring, README and regenerated provenance only), and that no serious new defect exists. `swept file: no` (restricted).
Handing off to Reviewer (codex) for the single restricted fourth review.
### Reviewer · Round 4 · codex

VERDICT: PASS
Basis: the sole outstanding S4 evidence-scope finding is closed. Q15 describes its actual observation boundary; no production behavior changed in the pinned candidate. Approval does not assume a later gate.
swept file: no
Scope: restricted fourth review under the consumed host allowance, candidate 267372be987b06388121156388eee86dbcb50633. Checked S4 source, README, retained log and provenance, plus the candidate delta for directly caused regressions. The round-3 full sweep and earlier closures stand; no serious new defect was found in this restricted review.

- [Pass] **S4 closed.** TESTS-RESULTS/2026-12-19+GH-1325/witness_promotion.py:227–231 explicitly excludes the direct receipt-reader subprocesses and the separately captured watch. Q15 at :435–437 claims only commands routed through wr._promo_sh and retains its nonempty-spy assertion. Q12 at :393–395 checks the exact watch argv separately. The same bounded wording appears in promotion-witnesses.log:157 and provenance.jsonl:69. README.md:107–116 states both exclusions and distinguishes source inspection from the spy result; the table shorthand at :34 is read with that explicit scope section.
- [Pass] **No new runtime behavior in the fix delta.** Read-only decoding of local Git object files (Python pathlib/zlib, no Git executable) compared 260efd1fe with the pinned candidate. The only changed Python file is witness_promotion.py: its spy docstring and Q15 title/command strings changed; executable predicates did not. Production sources are unchanged. The host packet's path summary is abbreviated: the comparison also includes plan evidence-count updates, defer/mutation logs and relay history alongside the listed README/promotion evidence updates. The plan delta updates 17→18, 42→43, 61→69 and adds the six deliberate breaks; it changes no acceptance requirement.
- [Pass] **Evidence rollup is consistent.** Read-only JSON parsing of provenance.jsonl independently returned 69 rows, 69 unique ids, all passed: True; promotion-witnesses.log:159 reports 43/43. Q15's retained row at provenance.jsonl:69 names revision 2caa80e18, describes 62 spied commands and excludes the reader/watch paths. These are retained Producer results, not reviewer runtime reruns.

Surface Checks Triggered: fix-delta review under skills/2-daily/review-code-xyz/SKILL.md:266–299. This delta changes evidence wording, introducing no runtime decision gate or new behavior needing another mutation. Earlier accepted red-control receipts remain closed.

Verification: narrow inspection commands exited 0. The object comparison first encountered an unavailable loose object while expanding unchanged subtrees; a second comparison skipped identical subtree IDs and completed, producing the changed paths and the two string-only Python hunks. No Git command, network request, suite, witness executable or fixture ran; only this relay was edited.

Unknowns: final-head ci-local.sh --fast and full validate.sh remain unrun here and belong to the host's disposable-clone work. No live dispatch, live PR creation or live queued-run mismatch is claimed. This verdict closes QA, not merge authorization or a claim that those gates passed.

Relay closed (Approved), no further turn needed. Host retains the separately planned gates and delivery work.


### Attestation · relay-drive — 2026-12-19T19:28:15Z
task: RELAY-gh1325-final-qa
reviewer: codex
status: Approved
reviewed-head: ce917a238d9bedc562a4c13fa37e3e903d233493
added-range: 49234+3357
added-sha256: 08cc4ddeae121d117513e9432115a1665a07c448f330fc17eb4ae95fc21c5fcc
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
