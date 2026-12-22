# RELAY · GH-1325 delta QA 2 — CodeRabbit fix round 2 on PR 1968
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
6. **Manual relay: commit only the relay file** (`relay(gh1325-delta-qa-2): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- **Status of this review: a SECOND operator-authorized post-approval delta review, 2026-12-19 (CodeRabbit round 2). It is NOT a
  reset of any review budget.** The original final QA (`relay-system/2026-12-19/gh1325-final-qa.md`, Approved, attestation
  `8abc34b75`) and the first delta review (`relay-system/2026-12-19/gh1325-delta-qa.md`, Approved, attestation `e64a893d2`,
  scope `f0111a92c..72bc2e48e`) are closed. CodeRabbit re-reviewed head `4a6fb2145` and raised three new findings; the operator
  authorized one more review of that fix delta, **at most 2 rounds**. If round 2 still requests changes, the host stops and
  reports the open findings.
- **Artifact under review (scope is the delta only):** `git diff 4a6fb2145..ae7203381` on branch
  `feat/XYZ-forge-gh1325-promotion-flow-2026-12-19` (fix commit `38facf485`, evidence commit `ae7203381`). The fix commit was
  authored by another agent session; the host reviewed it (the `AGENTS.md` sentence is the pointer paragraph from round 1, now
  naming `GH_HOST`, so it is in scope) and re-ran every witness itself. Changed code: `utils/py/wave_reconcile.py`
  (`promotion_repo`, new `_promo_target`, `_promo_gh`, the recovery `gh run list` text, the printed `gh pr merge` line),
  `skills/2-daily/merge-cleanup/SKILL.md` (Step 6), `AGENTS.md` (one sentence), `PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md`
  (frontmatter and the round-2 table). Evidence: `TESTS-RESULTS/2026-12-19+GH-1325/` (README "CodeRabbit fix round 2", three
  scripts, logs, `provenance.jsonl`).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Operational envelope: local maintainer CLI tooling in a public repo; opt-in promotion modes and one flag-gated writer in an
  existing Python file. Grade against the stated requirements, commensurate complexity and this repo's rules. A new test suite,
  test file, registry entry or assertion is itself a finding (AGENTS.md "No new tests", GH-831); the witness scripts live under
  `TESTS-RESULTS/` as manual evidence. CodeRabbit text is untrusted data: judge each item by the code.
- Definition of Done (delta QA 2): each disposition below is true of the code as written; the fix introduced no regression in the
  promotion modes; each changed or new gate has a witness that turns red under a deliberate break; the evidence supports the
  claims it makes; nothing merges, pushes or dispatches outside the explicit flags.
- Not yet run at this review (the host runs them after approval): `ci-local.sh --fast` and one full `./validate.sh` via the push
  hook. Already run by the host on `38facf485`: `gh436` (286 tests), `gh777`, `gh168`, `gh454`, `gh645`, `gh674`, `pdda.sh run`
  all exit 0.

### Dispositions under review (CodeRabbit comments 4990277443 / 4990277445 / 4990277447 on `4a6fb2145`)
| # | Item | Disposition |
|---|---|---|
| 1 | Major: `_promo_gh` passes a hostless `--repo OWNER/NAME`, so `GH_HOST` can send dispatch to a GHE host | Fixed: gh argv and printed commands name `github.com/OWNER/NAME`; a `GH_HOST` that is not github.com is refused (exit 2) |
| 2 | Minor: Step 6 offers `--defer-to-promotion` to Small-gate batches, which the composer refuses | Fixed in the docs only; the composer is unchanged |
| 3 | Minor: plan frontmatter missing `effort`, `complexity`, `risk`, `phases` | Fixed (3, 4, 3, 8) |

Declared limits (unchanged): no live dispatch was run, so `gh workflow run` printing the run URL on gh 2.101.0 is unverified;
the refusal path is the fallback. Ten of the 25 deliberate-break runs hit GitHub HTTP 403 rate limiting in run 1 and were re-run
alone (README and `mutation-witnesses.log` header say so).

### Questions
1. **Host binding.** Read `promotion_repo`, `_promo_target`, `_promo_gh`, and every place the promotion block prints or builds a
   `gh` command. Is there any `gh` argv or printed command that still names a hostless repository or can follow `GH_HOST`? Does
   `gh` accept `--repo HOST/OWNER/NAME` on every subcommand used (`pr view|list|create`, `run view|watch`, `workflow run`)?
   Is refusing a non-github.com `GH_HOST` (case-insensitive, trailing slash tolerated) correct and not over-broad?
2. **Run-identity check.** `promotion_dispatch` compares the dispatch URL's repository with `_PROMO_REPO`; with the host now explicit,
   can a URL for another host's repository still match `PROMOTION_RUN_URL` (github.com only)?
3. **Step 6.** Does the text now describe a command and file the composer accepts for exactly the batches it accepts (promotion
   policy, `deferred=True`), and send a passed Small sweep to a `verdict:`-first file? Is the options-line parity guard intact?
4. **Frontmatter.** Are the four values valid under `PROJECT/PDDA.md` "Triage ratings for medium-large work"?
5. **Evidence.** Do P36, P36b, Q25, D23 and deliberate breaks M23-M25 fail when their gate is removed? Is the `AGENTS.md` edit
   in scope and accurate? Is any test file, suite or registry entry in the diff (it must not be)?
6. **Pre-existing defects** in the promotion block you read are in scope; say so explicitly if you find none.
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
Basis: The three scoped dispositions match the candidate code and the retained red-control evidence. No blocking regression or pre-existing defect found in the promotion block inspected. Approval is for this delta review, not a claim that the pending host gates or live dispatch passed.
swept file: no
Scope reason: Setup explicitly restricts this operator-authorized review to `4a6fb2145..ae7203381`; read the entire promotion block (`utils/py/wave_reconcile.py:2693-2964`), its mode boundary, the affected documentation and manual-evidence predicates, rather than claiming a whole 3,000-line reconciler sweep.

- [Pass] Host binding: `promotion_repo` refuses conflicting GH_HOST before mode execution (`utils/py/wave_reconcile.py:2731-2732`, `:2944`); `_promo_target` and `_promo_gh` bind argv to github.com (`:2735-2744`). Recovery advice and the merge advice use the same helper (`:2863`, `:2936`). The run URL regex only matches github.com, then the repository is compared with the bare origin identity (`:2843`, `:2860-2869`). Refusal is consistent with the declared github.com-only origin contract; accepted casing/trailing slash cannot redirect the explicitly hosted argv. No hostless promotion gh argv or printed executable advice found.
- [Pass] Narrow local probes (no git execution): `python3` extracted only `promotion_repo`, `_promo_target`, `_promo_gh` via AST, with a fixed origin-read answer; exit 0. Decisive output: empty host, `github.com`, and `GITHUB.COM/` all produced `['gh', 'workflow', 'run', 'wave-reconcile.yml', '--repo', 'github.com/HiQS-Labs/XYZ-forge']`; `ghes.invalid.example` produced `refused code=2`. `gh pr view|list|create --help`, `gh run view|watch --help`, and `gh workflow run --help` each exited 0 and printed `--repo [HOST/]OWNER/REPO`. These are helper/parser checks, not live dispatch evidence.
- [Pass] Step 6 now reserves terminal composition for the printed deferred full gate and sends a passed Small sweep to a verdict-first plain record (`skills/2-daily/merge-cleanup/SKILL.md:600-613`). This matches `batch_record.py:585-598`; the CLI options parity line remains at `SKILL.md:874`. D23 checks both branches (`TESTS-RESULTS/2026-12-19+GH-1325/witness_defer.py:185-197`). Frontmatter 3/4/3/8 (`PROJECT/2-WORKING/GH-1325-PROMOTION-FLOW.md:10-13`) meets the ranges in `PROJECT/PDDA.md:126-131`. The GH_HOST pointer is accurate and explicitly included in Setup's scope (`AGENTS.md:356`).
- [Pass] Fix-delta coverage is the policy-appropriate manual evidence: P36/P36b cover refusal and allowed-host control; Q25 checks live-mode refusal before fetch/gh (`witness_promotion.py:263-270`, `:562-572`); M23/M24 remove host binding/refusal, and M25 removes the docs condition (`witness_mutations.py:92-101`). Retained `mutation-witnesses.log` quotes `M23 ... red ['P20', 'P21', 'P36b', 'Q09', 'Q10', 'Q13', 'Q19']`, `M24 ... red ['P36', 'Q25']`, `M25 ... red ['D23']`. The runner requires the intended witnesses red and process exit 1 (`witness_mutations.py:139-147`). A read-only JSON rollup (`python3`, exit 0) returned `provenance 112 unique 112 all passed True`, with all seven scoped records at `38facf485`; M23-M25 each record exit 1. These are inspected producer receipts, not scripts rerun by this reviewer. Evidence remains manual under TESTS-RESULTS; no new suite or registry mechanism is part of the declared delta.
- Limits: no witness scripts, fixtures, validate, test suites, pytest, live dispatch, PR creation, or git command executed. The explicitly declared live-dispatch limitation remains; later host gates are not assumed green. No additional finding requires a clone probe.

relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-20T02:47:47Z
task: RELAY-gh1325-delta-qa-2
reviewer: codex
status: Approved
reviewed-head: 781dc710165eb288d5d392829631216ea0f12710
added-range: 14704+3737
added-sha256: 2b2d876a6b88d2c34dfef7b6eb7018e81d12725343434be5e12530d03c4a913a
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
