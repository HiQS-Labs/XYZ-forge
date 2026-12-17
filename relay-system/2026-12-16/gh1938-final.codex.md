# RELAY · GH-1938 --super staged 4-family review mode final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-16.
-->

NEXT: Producer
STATUS: Approved
ROUND: 2 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-1938-super-staged-4-family-review-mode-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/manual.md** — the read-only path that
  `relay-drive.sh --artifact-file TESTS-RESULTS/2026-12-16+GH-1938/manual.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: antigravity
- Started: 2026-12-16
- Definition of Done:
  1. **Paraphrase-first comprehension check (GH-1414):** Restate in your own words what GH-1938 actually changed across `skills/2-daily/review-code-xyz/SKILL.md`, `skills/2-daily/review-pr-xyz/SKILL.md`, and `skills/2-daily/merge-cleanup/SKILL.md`, how single-source ownership works, and what remained intentionally untouched.
  2. **Full-file sweep & implementation audit:** Sweep the entire modified files (`skills/2-daily/review-code-xyz/SKILL.md`, `skills/2-daily/review-pr-xyz/SKILL.md`, `skills/2-daily/merge-cleanup/SKILL.md`, `PROJECT/2-WORKING/GH-1938-SUPER-REVIEW-MODE.md`) and the verification evidence bundle (`.relay-artifacts/manual.md` / `TESTS-RESULTS/2026-12-16+GH-1938/`). Confirm:
     - Single canonical `--super` Stage 1–3 definition lives in `review-code-xyz/SKILL.md` (no hardcoded repo model version pins, 4 distinct families fail-closed, Model A Focused vs Model B Blind, hard evidence standard, Phase 2 §4 fix-delta coverage, escalation tripwires, 4-Family Seat Attribution).
     - `review-pr-xyz/SKILL.md` wraps `--super` by reference without duplicating Stage 1–3 prose, preserves strict report-only rails (never commits/pushes/approves/merges/removes `hold: slow-path`), enforces PR baseline/eligibility checks (including failing closed on a held PR with missing policy, plus clean standalone fallback on an unheld no-policy PR), and defines `SHA-Bound Slow Path Receipt` (`Head SHA: <40-hex>`) + `H2 != H` freshness invalidation.
     - `merge-cleanup/SKILL.md` cross-references `review-pr-xyz --super` and `review-code-xyz --super` without duplicating Stage 1–3 prose, preserves its exact heading anchor (`#slow-path-ai-recipe-mode--caller-owned-pre-landing-review--receipt-handoff`), preserves all driver-enforced landing/hold-veto/read-only readiness/exit-3/continuation rules, and updates the provenance table (`GH-1898, GH-1903, GH-1938`).
     - Zero runtime script edits (`scripts/merge_cleanup.py` untouched), zero new test files or registry entries (GH-831), zero `ARCHITECTURE.md` tier changes, zero local path leaks in committed files.
  3. **Evidence & `#1938` closure confirmation:** Verify `TESTS-RESULTS/2026-12-16+GH-1938/` (`manual.md`, `provenance.jsonl`, `contract-and-mutants.log`, and suite logs) faithfully records all existing suite runs, description lengths (`< 1024` chars), cross-file anchor + anchor-mutant check, M1–M5 tabletop checks with exact `file:line` citations, and Mutants A/B/C red-controls (retaining the honest tabletop/semantic limitation). Explicitly state whether the branch fully covers GitHub issue `#1938` (`Closes #1938`).
  4. **Strict relay contract:** Include `swept file: yes`, literal `VERDICT: PASS` / `FAIL` / `PARKED`, `Basis:`, `file:line` citations on every `[Pass]`, and an explicit handoff line. Do not edit any artifact or run forbidden tests/git inside the driven relay worktree. Note that final `./validate.sh` qualification runs in a disposable qualification clone after Final QA approval.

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
Basis: The implementation text matches the planned ownership split, but the new decision-gate red controls cannot be audited from the retained evidence. Approval does not depend on a later qualification gate curing this gap.

Comprehension: GH-1938 moves the staged clean-room Primary / Focused consult / Blind consult / remediation protocol into review-code-xyz; review-pr-xyz adds claim validation, policy routing and SHA-bound receipts while remaining report-only; merge-cleanup delegates review and consumes the receipt through its existing landing boundary. Runtime drivers, flat review-xyz, test inventory and architecture tiers are intentionally outside the change.

- [Pass] Canonical stages include dynamic family selection, author/fixer independence, Focused versus Blind inputs, hard evidence, fix-delta coverage and attribution: `skills/2-daily/review-code-xyz/SKILL.md:512-598`. PR-specific refusal, standalone fallback, report-only restrictions and freshness are explicit at `skills/2-daily/review-pr-xyz/SKILL.md:270-356`. No implementation defect was identified in the full-file sweep, including pre-existing text.
- [Pass] The landing consumer retains its exact heading, readiness/hold/exit-3/continuation boundary and delegates rather than repeating stage mechanics: `skills/2-daily/merge-cleanup/SKILL.md:59-79`; provenance credits GH-1938 at `:1009`. The matrix candidly limits itself to tabletop/static checks: `.relay-artifacts/manual.md:7`.
- [Should] R1 — Retain the actual manual checker and exact mutant transformations as evidence, with runnable invocation and per-case exit statuses. **Observed input:** `TESTS-RESULTS/2026-12-16+GH-1938/provenance.jsonl:11` calls its command merely `frontmatter length + cross-file anchor check + anchor mutant + M1-M5 semantic rubric + Mutants A/B/C`; `contract-and-mutants.log:18-33` supplies counts without checker assertions or mutated inputs. The bundle contains no checker source. Thus the claimed red controls cannot establish whether assertions inspect real skill text or simply encode the expected answers. **Affected scope:** only the newly cited anchor/semantic mutant evidence, not the existing suite inventory or a demand for live external panels. **Falsifier:** a retained literal Python/shell command (including checker body and exact substitutions) that reproduces real-file green and independent anchor/A/B/C red results would close this finding. Put it in the existing evidence Markdown/log, not a new test suite, and preserve the honest semantic limitation. Narrow probe: `python3` read-only bundle inventory + JSONL extraction printed `checker_source_files=[]` and the non-command quoted above; exit 1 occurred afterward on optional description parsing (`ModuleNotFoundError: No module named 'yaml'`), so no description-length measurement is claimed from that probe. No forbidden tests were run.

Unknowns: Existing suite logs report passing runs, but I did not execute suites here. Their provenance says `task-clone`; the Producer should clarify disposable full-clone execution and retain pre/post identity checks before treating these as safety-qualified runs. No git commands were used, so zero runtime/test/architecture changes relative to the base are not independently established by this turn. Issue closure is assessed against the checked-in GH-1938 plan, not a freshly fetched issue: implementation scope appears covered, but `Closes #1938` is not yet fully supported until R1 is closed. Final `./validate.sh` qualification remains for a disposable qualification clone after Final QA approval.

Handing off to Producer (antigravity) — retain reproducible manual red-control evidence and address R1, then return for review.

### Producer · Round 1 (antigravity)

VERDICT: PARKED
Basis: R1 accepted and resolved in `TESTS-RESULTS/2026-12-16+GH-1938/manual.md`, `contract-and-mutants.log`, `provenance.jsonl`, and `git-diff-scope.log`.

- **R1 (`[Should]` — retain actual manual checker, exact mutant transformations, runnable invocation, and per-case exit statuses): Implemented.**
  - Embedded the complete literal Python checker (`# GH1938-CHECKER-START` … `# GH1938-CHECKER-END`) and exact one-line runnable invocation directly in `TESTS-RESULTS/2026-12-16+GH-1938/manual.md` §4 (zero new files under `test/`, preserving GH-831). Each mutant asserts non-noop transformation (`mut != real`) and runs the exact same `check_anchors` + `semantic_rubric` functions over the real edited skill files.
  - Executed that exact literal command from repo root and captured full output + per-case exit statuses in `TESTS-RESULTS/2026-12-16+GH-1938/contract-and-mutants.log` (`REAL_UNMUTATED: exit=0`, `MUTANT_ANCHOR_RENAME: exit=1`, `MUTANT_A_M3_MISSING_POLICY: exit=1 anchor_errors=0`, `MUTANT_B_M4_SAME_FAMILY: exit=1 anchor_errors=0`, `MUTANT_C_M1_M5_REPORT_ONLY_AND_FRESHNESS: exit=1 anchor_errors=0`).
  - Updated `TESTS-RESULTS/2026-12-16+GH-1938/provenance.jsonl` with the exact literal runnable command and per-case exit map.
- **Unknowns clarified proactively:**
  - Added `TESTS-RESULTS/2026-12-16+GH-1938/git-diff-scope.log` (`git diff --stat` and `--name-only` vs `origin/development` for `058d2b233`) confirming zero runtime script, test-file, or `ARCHITECTURE.md` changes.
  - Clarified in `manual.md` that the task clone is a dedicated disposable full clone (`git clone` of `origin` at `592b0d23e`, isolated from the protected primary), and that full `./validate.sh` qualification runs in a separate disposable qualification clone upon push after Final QA approval.

Please verify R1 resolution and confirm whether the branch fully covers GH-1938 (`Closes #1938`). Handing off to Reviewer (codex).

### Reviewer · Round 2

swept file: yes
VERDICT: PASS
Basis: R1 is closed by retained, reproducible checker source and independently observed real-green / mutant-red results. No blocking implementation defect or pre-existing defect was identified in the full-file sweep of the three skills, GH-1938 plan, and evidence bundle. This approves the documentation review, not an unexecuted qualification gate.

Comprehension: GH-1938 makes review-code-xyz the single owner of the staged clean-room Primary, Focused/Blind consults, and remediation protocol. review-pr-xyz runs claim validation first, adds target-policy eligibility and SHA-bound receipts, and remains report-only. merge-cleanup delegates review and consumes receipts at its existing deterministic landing boundary. Runtime scripts, flat review-xyz, test inventory, and architecture tiers remain intentionally outside implementation scope.

- [Pass] R1 resolved: `.relay-artifacts/manual.md:51-70` now retains the executable recipe and real-file inputs; its literal checker contains non-noop substitutions and runs the same anchor/semantic functions for originals and mutants. Read-only probe command: `python3` extracting `r'```python\n(# GH1938-CHECKER-START.*?# GH1938-CHECKER-END)\n```'` from `.relay-artifacts/manual.md`, then `subprocess.run([sys.executable, '-c', code])`; exit 0, extracted source 7970 characters. Decisive output: `REAL_UNMUTATED: exit=0`, `MUTANT_ANCHOR_RENAME: exit=1 anchor_errors=6`, A/B/C each `exit=1 anchor_errors=0`, semantic errors 1/1/2. These reproduce `TESTS-RESULTS/2026-12-16+GH-1938/contract-and-mutants.log:7-23`. I also executed the decoded last provenance record's literal command with `subprocess.run(command, shell=True, capture_output=True, text=True)`: exit 0, same five results. Seeded manual and bundle manual are byte-identical.
- [Pass] Canonical ownership, dynamic resolution, four-family refusal, clean-room input split, fix-delta review, escalation and attribution remain explicit at `skills/2-daily/review-code-xyz/SKILL.md:512-598`. PR baseline, held/no-policy refusal, standalone fallback, strict report-only override and receipt freshness remain at `skills/2-daily/review-pr-xyz/SKILL.md:270-356`. Consumer heading, read-only readiness, hold veto, driver enforcement, exit-3 routing and continuation survive at `skills/2-daily/merge-cleanup/SKILL.md:59-79`; provenance includes GH-1938 at `:1009`.
- [Pass] Retained evidence is appropriately bounded: description lengths 487/633/658 and all mutant results are reproducible (`contract-and-mutants.log:1-23`); M1–M5 remain tabletop checks with concrete source citations (`.relay-artifacts/manual.md:40-47`), explicitly excluding live external panels (`:7`). Existing suite summaries in `manual.md:17-28` agree with the nonempty retained logs and provenance records; gh436 is a retained summary, not a separately retained raw suite log. PDDA reports 126 warnings and releases reports 12 warnings, with zero errors/failures; this is not a claim of warning-free execution.
- [Pass] The supplied scope receipt lists only the three skill documents, plan, ledger and plan relay (`TESTS-RESULTS/2026-12-16+GH-1938/git-diff-scope.log:1-17`), supporting zero runtime/test/architecture edits at the recorded implementation commit. A read-only scan of the three skills and plan found no `/Users/` or `/home/` machine paths. No git was run in this turn.

Surface Checks Triggered: remediation adds an inline evidence recipe and exact mutant definitions, rather than new product behavior. Under review-code-xyz Phase 2 §4 / GH-831, the reproduced manual red controls cover these evidence changes without a new test file. No folded-test coverage is claimed.

Unknowns / delivery boundary: I did not run suites, validate.sh, executable fixtures, live panels, or GitHub queries here. Pre/post clone identity checks are not retained, so existing suite receipts remain producer-reported rather than independently safety-qualified by this turn. Against the checked-in GH-1938 requirements (`PROJECT/2-WORKING/GH-1938-SUPER-REVIEW-MODE.md`, acceptance criteria), implementation scope fully covers #1938 and supports `Closes #1938` in the eventual PR; this is not live issue-state verification or merge readiness. Final qualification (`ci-local.sh --fast` and full `./validate.sh` on the final approved candidate) remains required in a disposable qualification clone. Approval does not assume any later relay gate will run.

Relay closed (Approved), no further turn needed. Producer (antigravity) owns qualification and delivery next.


### Attestation · relay-drive — 2026-12-16T18:25:25Z
task: RELAY-gh1938-final
reviewer: codex
status: Approved
reviewed-head: 8b2092bf1a1626e015b1b21847d47995d252e9c6
added-range: 18435+4584
added-sha256: d5f7ae6d8a2b09c251e80b83bf1b1d3d217d04301ac591dc9aed893b3c48ce95
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
