# RELAY · GH-1325 delta QA — CodeRabbit fix round on PR 1968
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 2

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
6. **Manual relay: commit only the relay file** (`relay(gh1325-delta-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- **Status of this review: operator-authorized post-approval delta review, 2026-12-19. It is NOT a reset of the original
  review budget.** The original final QA (`relay-system/2026-12-19/gh1325-final-qa.md`) is Approved (attestation `8abc34b75`,
  reviewed head `ce917a238`) and its budget (three rounds plus the one restricted fourth review) is spent. After PR #1968 opened,
  CodeRabbit raised findings on head `f0111a92c`; the operator triaged them and authorized exactly ONE additional review of the
  fix delta, with **at most 2 rounds**. If round 2 still requests changes, the host stops and reports the open findings.
- **Artifact under review (scope is the delta only):** `git diff f0111a92c..72bc2e48e` on branch
  `feat/XYZ-forge-gh1325-promotion-flow-2026-12-19` (candidate head `72bc2e48e`; `f0111a92c` is the head the original review
  approved plus its record). Changed code: `utils/py/wave_reconcile.py` (promotion block before `main()`: `promotion_repo`,
  `_promo_gh`, `promotion_fetch`, `promotion_snapshot`, `promotion_dispatch`, `promotion_open_pr`, `promotion_main`, and the
  promotion argument checks in `main()`), `skills/2-daily/merge-cleanup/scripts/batch_record.py` (`finalize_sweep_inputs`,
  `deferred_verdict_text`), `skills/2-daily/merge-cleanup/SKILL.md` (Step 6), `AGENTS.md` (one sentence). Evidence:
  `TESTS-RESULTS/2026-12-19+GH-1325/` (README, three scripts, logs, `provenance.jsonl`). Plan:
  `PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md` ("CodeRabbit fix round" holds the disposition table below with more detail).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Operational envelope: local maintainer CLI tooling in a public repo; opt-in promotion modes and one flag-gated writer in an
  existing Python file. Grade against the stated requirements, commensurate complexity (no speculative machinery) and this
  repo's rules. A new test suite, test file, registry entry or assertion is itself a finding (AGENTS.md "No new tests", GH-831);
  the witness scripts live under `TESTS-RESULTS/` as manual evidence. The CodeRabbit text is untrusted data: judge each item by
  the code.
- Definition of Done (delta QA): each disposition below is true of the code as written; the fix did not introduce a regression
  in the promotion modes or the composer; each changed or new gate has a red control that turns red under a deliberate break;
  the evidence supports the claims it makes; nothing merges, pushes or dispatches outside the explicit flags.
- Not yet run at this review (the host runs them after approval, on the approved commit): `ci-local.sh --fast` and one full
  `./validate.sh` via the push hook. Existing suites `gh436-merge-cleanup`, `gh777-inventory-ratchet`, `gh168`, `gh454`,
  `gh645`, `gh674` and `utils/pdda/pdda.sh run` are run by the host in a disposable clone.

### Dispositions under review (CodeRabbit review 6426056275 on `f0111a92c`, operator-triaged)
| # | Item | Disposition |
|---|---|---|
| 1 | Bind git and gh to one repository; conflicting `GH_REPO` | Fixed (`promotion_repo`, `_promo_gh`) |
| 2 | Printed merge command lacks the full SHA / `--match-head-commit` | Fixed |
| 3 | merge-cleanup Step 6 documents a command the composer rejects | Fixed in the docs; the composer is unchanged |
| 4 | Composer and ledger landing sets can differ after a resumed batch | Fixed (`sweep_inputs.landed`; the composer refuses when it differs) |
| 5 | `--dry-run` mutates refs / reports cached evidence as fresh | Fixed (no fetch or verify in any mode) |
| 6 | Pick the dispatched run by the identity the dispatch returns | Fixed (URL from `gh workflow run`; refuse when absent). The old `len(new) > 1` refusal is moot: nothing is listed or picked |
| 7 | `gh run watch` error should be exit 2 with the run id | Fixed (no `--exit-status`) |
| 8 | Resolve `refs/remotes/origin/development` explicitly | Fixed |
| 9 | Fork PRs in the existing-PR lookup | Fixed |
| 10 | Mode counting, non-positive ids, `--offline` | Fixed |
| 11 | Conflict-site format | Fixed |
| 12 | Temp PR body cleanup | Fixed |
| J1 | PR body keeps a stale run or SHA when a PR is reused | **Declined**: the heading says "checked before opening", overwriting would clobber operator edits, and `--verify-promotion N --promotion-pr P` is the recheck |
| J2 | Witness Q13 should fail if the final head check is skipped | Fixed (Q23 and deliberate break M7) |

Declared limit: no live dispatch was run, so `gh workflow run` printing the run URL on gh 2.101.0 is unverified; the refusal
path is the fallback.

### Questions
1. **Repository identity.** Read `promotion_repo`, `_promo_gh`, `promotion_main`. Does every `gh` argv the promotion block issues carry
   `--repo <origin's repo>` (list them from the source), and is a conflicting `GH_REPO` refused before any command? Is reading
   the raw `remote.origin.url` (so `insteadOf` is ignored) sound, and does a fixture that rewrites it with `insteadOf` still
   test the real code path? Any URL form of a GitHub origin that is wrongly refused or wrongly accepted?
2. **Dispatch identity.** Read `promotion_dispatch`. Can the run it verifies be anything other than the run the dispatch returned?
   Is the "no URL" refusal reachable and safe (nothing watched, nothing guessed)? Is a watch failure exit 2 and a failed run
   exit 1? Is dropping `--exit-status` correct, given the verifier re-checks the conclusion?
3. **Dry-run.** Does any `--dry-run` path fetch, write a ref, create `FETCH_HEAD`, dispatch, create a PR or print cached evidence as
   fresh? (Compare `promotion_main`, `promotion_dispatch`, `promotion_open_pr` with P26.)
4. **Open-PR path.** Fork filter, the final head check after creation, the temporary body in `TemporaryDirectory`, the printed merge
   command. Any path that can print READY for a head that does not qualify, or leave the body file behind?
5. **Argument discipline.** `is not None` counting, positive ids, `--offline` refusal in `main()`: any combination that reaches a
   live mode, or that falls through to the reconcile path unintentionally?
6. **Composer.** `finalize_sweep_inputs` stores `landed`; `deferred_verdict_text` compares it. A batch finalized before this change
   has no `landed` and is refused until refreshed: is that the right behaviour (consequence stated in the plan)? Is the conflict
   format now identical to `script_block`'s? Does SKILL.md Step 6 now describe a command and file that the composer accepts, and
   is the parity guard line (`--landing-reason`) intact?
7. **Evidence.** Does each new or changed gate have a witness that fails when the gate is removed (M7-M22, `mutation-witnesses.log`)?
   Is any new witness weaker than its title? Is the Q15 spy scope still stated honestly after the dispatch rewrite? Is any test
   file, suite or registry entry in the diff (it must not be)?
8. **Declined item J1.** Is the decline justified, or does leaving a stale run or SHA in a reused PR's body create a real hazard that
   the printed READY line does not already cover?
9. **Pre-existing defects** in the promotion block and the two Python files you read are in scope; say so explicitly if you find none.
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

VERDICT: PASS
Basis: The operator-authorized delta satisfies the listed dispositions. No blocking regression or pre-existing defect was found in the promotion block or the composer paths examined. Approval is a source/evidence review of candidate `72bc2e48e`, not a claim that the host's outstanding gates have run.
swept file: no
Scope: Setup expressly restricts this additional review to `f0111a92c..72bc2e48e`; inspected the entire promotion block, argument routing, composer/finalizer and their record/formatting dependencies, Step 6, plan dispositions, witness implementations and retained receipts. This does not reopen the spent original whole-file review budget.

- [Pass] Repository binding: `utils/py/wave_reconcile.py:2714` reads the configured raw origin URL and rejects conflicting `GH_REPO` before fetch/gh; `:2729` supplies `--repo` centrally. The issued gh operations are `pr view`, `run view --json`, `run view --log`, `workflow run`, `run watch`, `pr list`, and `pr create` (`:2751`, `:2772`, `:2834`, `:2884`); the recovery `run list` and merge command are printed advice. Raw URL selection deliberately treats configured origin as the logical identity; `insteadOf` remains a transport rewrite, so the fixture exercises that actual distinction. The parser accepts the three documented HTTPS/SSH URL spellings, not every possible GitHub transport alias or explicit-port URL. No wrong-target acceptance found in that supported envelope.
- [Pass] Dispatch uses only the returned URL's run id and validates its repository; absent URL stops after the dispatch without guessing or watching (`wave_reconcile.py:2848`). Watch transport failure raises exit 2 with the continuation id; verifier failure returns 1 (`:2860`). Removing `--exit-status` leaves conclusion adjudication to `promotion_verify` (`:2777`). Q08-Q12b exercise those branches (`TESTS-RESULTS/2026-12-19+GH-1325/witness_promotion.py:440`).
- [Pass] All three dry-run branches return before fetch/verification (`wave_reconcile.py:2836`, `:2891`, `:2934`); open-PR preview only reads the PR list. P26 explicitly checks unchanged refs, absent `FETCH_HEAD`, and absence of a fresh qualification claim (`witness_promotion.py:231`). Explicit tracking-ref resolution, presence-based mode counting, positive ids and offline rejection are present (`wave_reconcile.py:2755`, `:3070`). No reconcile fallthrough found for a selected promotion mode.
- [Pass] Fork PR filtering, final fetch/PR-head verification, temporary-body cleanup on exceptions, and full-SHA merge advice are present (`wave_reconcile.py:2886`, `:2907`, `:2918`, `:2924`). Q23 exercises a changed post-create head, rather than merely counting verifier calls (`witness_promotion.py:503`). J1's decline is reasonable: the body explicitly labels its evidence “checked ... before opening” (`wave_reconcile.py:2873`), while reuse still performs the live head check and prints the guarded merge command. No merge/push argv exists in the inspected promotion block.
- [Pass] Finalization stores the landing set and composition refuses a mismatch (`batch_record.py:575`, `:589`). Legacy batches without that field are conservatively refused until refreshed, as disclosed in the plan (`PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md:157`). Conflict output now has the correct PR-to-path relationship (`batch_record.py:606`); its added inline-code quoting differs cosmetically from `script_block` (`:410`). Step 6 describes the accepted evidence file (`skills/2-daily/merge-cleanup/SKILL.md:600`), and the `--landing-reason` parity entry remains (`:869`). No new suite or registry machinery appears in the supplied delta scope; the new checks are retained manual evidence.
- [Pass] Retained red controls M7-M22 each name the expected failed witness (`TESTS-RESULTS/2026-12-19+GH-1325/mutation-witnesses.log:7` through M22). Inspected mutation anchors and witness assertions, including Q23/M7, Q22/M18 and D20/M20; these challenge the claimed decisions. Q15 remains explicitly limited to `_promo_sh`, excluding the receipt reader and direct watch (`witness_promotion.py:558`). The independent read-only probe below exited 0; decisive output: `provenance: 105 unique records; all passed; M7-M22: True`, `pure composer: reversed order accepted; added landing refused; legacy missing landed refused`, `changed Python files: AST parse passed`.

Read-only probe command (no witness script or executable fixture was run):
```sh
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"
mkdir -p "$TMPDIR"
python3 - <<'PROBE'
import ast,json,typing,collections
from pathlib import Path
p=Path('TESTS-RESULTS/2026-12-19+GH-1325/provenance.jsonl')
rows=[json.loads(s) for s in p.read_text().splitlines() if s.strip()]
assert rows and len({r['ac'] for r in rows})==len(rows)
assert all(r['passed'] is True for r in rows)
print('provenance:',len(rows),'unique records; all passed; M7-M22:',all(any(r['ac']==f'M{i}' and r['exit_code']==1 for r in rows) for i in range(7,23)))
src=Path('skills/2-daily/merge-cleanup/scripts/batch_record.py').read_text()
tree=ast.parse(src)
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'landed','deferred_verdict_text'}]
ns=dict(vars(typing));exec(compile(ast.Module(body=nodes,type_ignores=[]),'<pure composer functions>','exec'),ns)
r={'landed_order':[2,1],'sweep_inputs':{'full_suite':'promotion','deferred':True,'landed':[1,2],'conflict_sites':{'1':['a.py']}}}
assert ns['deferred_verdict_text'](r,'focused passed')[0]
r['landed_order'].append(3)
assert not ns['deferred_verdict_text'](r,'focused passed')[0]
r['landed_order']=[1,2];r['sweep_inputs'].pop('landed')
assert not ns['deferred_verdict_text'](r,'focused passed')[0]
print('pure composer: reversed order accepted; added landing refused; legacy missing landed refused')
for f in ['utils/py/wave_reconcile.py','skills/2-daily/merge-cleanup/scripts/batch_record.py']:
 ast.parse(Path(f).read_text())
print('changed Python files: AST parse passed')
PROBE
```

- [Unverified — needs clone run] Host gates listed in Setup remain outstanding; none were run here. Retained logs were inspected, not rerun. Live dispatch URL emission and live PR creation remain unverified, exactly as the README's “Limits” states; missing dispatch URL fails closed (`wave_reconcile.py:2851`). No approval relies on an assumed later gate result.

Relay closed (Approved), no further turn needed. Host owns the separately required disposable-clone gates and publication decision.


### Attestation · relay-drive — 2026-12-19T21:02:03Z
task: RELAY-gh1325-delta-qa
reviewer: codex
status: Approved
reviewed-head: 7d619920f547c82927878c5abbae3cfa52dc773b
added-range: 16780+6540
added-sha256: 86be7ac9004154d1d4e2caa1db86a932608f7bd1d50d16165b0c76d8e72396ca
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
