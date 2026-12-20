# RELAY · GH-1966 delta plan QA: pre-push shellcheck of pushed .sh files
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-19.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 4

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
6. **Manual relay: commit only the relay file** (`relay(gh1966-plan-qa-2): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **Part B** of `PROJECT/2-WORKING/GH-1966-PREPUSH-SHELLCHECK.md` (the plan; read it in full).
  Part A (two shebangs) was approved in `relay-system/2026-12-19/gh1966-plan-qa.md` and is implemented; it is context,
  not under review. This is a fresh plan review for a scope addition the operator made after that approval.
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-19
- Definition of Done: Part B is grounded in the actual hook, delivers the operator's request exactly, keeps the
  existing suites truthful without new tests, and its acceptance checks would reject an unchanged hook.

### Operator request (verbatim substance, 2026-12-19)
"I approve re-enabling the pre-push shellcheck of changed `.sh` files, per `PARKED/2026-11-13-pre-push-shellcheck.md`."
Build exactly the note's cheapest form: in `githooks/pre-push`, take the push's added or modified `*.sh` files
(`git diff --name-only --diff-filter=AM <range> -- '*.sh'`, reusing the range or paths the hook already computes where
possible) and run `shellcheck -S error` on them; a finding refuses the push; do not exclude `TESTS-RESULTS/`; no global
`shell=bash`; no new test suite. Prove it with a recorded manual check in a throwaway clone plus any existing hook suite:
shebang-less `.sh` refused; adding the shebang lets it through; a push with no `.sh` changes is unaffected. Settle what
happens without `shellcheck` installed; the operator recommends a loud warning with the `brew install shellcheck` hint and
continuing, unless repo policy or this review says otherwise. Resolve the PARKED note per the PARKED convention.

### Operational envelope
Local developer push hook in one repo; macOS developer machines are the main users. Commensurate machinery only.
AGENTS.md *No new tests* (GH-831): no new suite, TESTS entry or new assertions; asking for them is out of scope.
The operator's approval above is the GH-831 decision for the hook step itself.

### Read
- The plan doc (whole file), then `githooks/pre-push` (whole file; the plan cites lines 41, 68-99, 321-414, 416-426,
  453-477, 493-515, 556-568), `ci-local.sh:165-205`, `PARKED/2026-11-13-pre-push-shellcheck.md`, `PARKED/README.md`
  (Record and promote), `test/gh544-pre-push-gate.sh` (mkrepo/drive at 66-116 and every `printf 'x\n' > .../hq.sh`
  site), `test/gh365-shellcheck-parallel.sh:1-40`, `utils/py/gate_receipt.py:91-130` (admission reads `origin`, which is
  why the probe pushes to a second remote).

### Questions (answer each, cite file:line)
0. **Paraphrase first, before reading any source file:** 2-5 sentences under **What this proposes** and under **How the
   existing system works, per this document**, plus a short **What it's not**. Then read the sources.
1. Is the hook placement right? It runs after routing is computed and before dispatch, after the delete-only exit and
   `XYZ_SKIP_PREPUSH`, and reuses the refusal block. Any route (docs, tier 2, receipt reuse, full) that could skip it?
2. Is the range logic sound: `_base_pairs` when resolved (including GH-1537 own-diff pairs), otherwise remote SHA or
   the empty tree; `--no-renames --diff-filter=AM`; refusing on a failed diff of a readable pair; skipping an unreadable
   pushed SHA with a note? Is that skip acceptable, given real pushes always have the commit and the gh544 fixtures feed
   synthetic SHAs to cases (1)/(2)?
3. Linting pushed bytes via `git show <sha>:<path> | shellcheck -S error -` instead of working-tree paths: sound? The
   plan claims verdict equivalence over the 708-file corpus. Anything at error severity that depends on the filename?
4. Missing `shellcheck`: warn and continue, as the operator recommends. Does repo policy (hook header, AGENTS.md,
   `ci-local.sh` prerequisites) require failing closed instead?
5. Are the suite edits truthfulness edits, not new tests: the twelve gh544 `hq.sh` fixture lines, and gh365 S1 plus
   the `ci-local.sh` census comment? Is any other existing suite or doc made untrue by Part B (search for statements
   that pre-push does not run shellcheck)?
6. What prevents an unchanged hook from being reported as delivered? Is acceptance item 5 (old hook accepts the same
   push) an adequate red control, and are items 1-4 the right observations?
7. Anything over- or under-built?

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

**What this proposes** (paraphrased before reading implementation sources): Add an error-severity ShellCheck check of added/modified pushed shell scripts before route dispatch. Warn and continue without the binary; retain manual evidence and an old-hook red control.

**How the existing system works, per this document:** The hook resolves pushed ranges and selects docs, tier-2, receipt reuse, or full validation. Evidence scripts take the docs route and can reach qualification before ShellCheck catches them.

**What it's not:** A routing change, whole-repository scan on each normal push, or new test suite.

swept file: yes

Reviewed the whole plan and whole hook, including pre-existing code; no additional blocking pre-existing defect found within this plan review. Codebase-memory discovery/coverage reported this checkout unindexed; direct source reads and literal searches supplied evidence instead.

- [Pass] **Q1 — placement:** The proposed check precedes every successful dispatch exit: docs at githooks/pre-push:481-486, tier 2 at 506-509, receipt reuse at 532-536, full at 549-551. It follows delete-only/bypass exits (79-87) and routing (453-477). Preserve initialization of _gate_name and _start at 478-480 before calling the check so refusal at 558 remains valid.
- [Pass] **Q2 — ranges:** Reuse only fully resolved pairs: resolve_base_pairs clears its arrays at githooks/pre-push:321-327 and can return after a partially completed loop (389-412), so the plan's success predicate matters. GH-1537 replaces the pairs at 460. The specified fallback independently covers every real ref when resolution fails; remote-SHA/empty-tree fallback, no-renames, and refusing failed readable diffs fit the operator's scope (PROJECT/2-WORKING/GH-1966-PREPUSH-SHELLCHECK.md:76-86). Skipping unreadable synthetic local SHAs with a note is acceptable for these fixtures (test/gh544-pre-push-gate.sh:76-85,115); actual commit pushes supply their object. A non-commit tag is not a pushed script-bearing commit.
- [Pass] **Q3 — pushed bytes:** The stdin pipeline plus existing pipefail (githooks/pre-push:41) checks pushed content and propagates extraction failure. Narrow probe command: python3 calling subprocess.run(['shellcheck','-S','error','-'], input=data, stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for three byte strings: 'set -eu\necho ok\n', '#!/usr/bin/env bash\nset -eu\necho ok\n', and '#!/usr/bin/env bash\nx\n'. Wrapper exit 0; decisive output: "missing exit 1", "SC2148 (error): Tips depend on target shell and yours is unknown. Add a shebang or a 'shell' directive."; "bash exit 0"; "fixture exit 0". No filename-dependent error-severity counterexample found in the reviewed invocation. The reported 708-file equivalence measurement (plan:90-92) was not independently replayed here.
- [Pass] **Q4 — missing binary:** Accept warning/continue as the operator's explicit tradeoff. Hook fail-closed comments concern missing repository/gate (githooks/pre-push:43-55) and unsafe narrowing (101-112); they do not mandate a ShellCheck prerequisite. ci-local.sh:172-187 requires it for qualification, a different boundary. Keep the warning and installation hint described at plan:96-100.
- [Pass] **Q5 — truthful suites:** The twelve shebang-less hq fixture creation sites are test/gh544-pre-push-gate.sh:259,277,339,367,423,475,506,568,584,629,650,677. Adding the Bash shebang preserves route intent; the narrow probe above shows the proposed x body passes this severity. Updating the existing S1 census file list, threshold to three, and wording (test/gh365-shellcheck-parallel.sh:6-9,20-24) changes its existing pinned expectation without adding assertions. ci-local.sh:191-193 needs the planned wording update. PARKED promotion retains history as required by PARKED/README.md:15-20.
- [Nit] **Q5 — one more live census comment:** Include validate.sh:301 in the wording-only updates: it still says "census pinned (one local scan site, no suite executes shellcheck)". Update "one local scan site" to reflect the additional pre-push scan. Historical CHANGELOG and GH-1455 evidence statements can retain their dated meaning.
- [Pass] **Q6 — discriminating acceptance:** Items 1-5 (plan:124-132) compare the same bad push under candidate/old hooks, then observe the repaired script, no-script push, and missing-tool warning. An unchanged hook cannot produce the required SC2148 refusal in item 1 while accepting the same input in item 5. Record the bare ref outcome and actual route alongside status/output as specified. These are planned observations, not completed implementation evidence.
- [Pass] **Q7 — proportionate scope:** One existing-hook function, existing-suite truthfulness edits, PARKED disposition, and retained manual controls match the authorized cheapest form (plan:71-116). Disposable-clone suites and qualification remain delivery requirements (plan:133-137). No forbidden suites, executable fixtures, or Git commands were run during this review.

**VERDICT: PASS**
**Basis:** Part B is grounded in the hook, covers all dispatch routes, follows the operator's missing-tool choice, and has a meaningful old-hook red control. The single new Nit is optional for plan approval. This approves the plan only; implementation correctness and clone-run evidence remain to be reviewed.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-20T02:48:47Z
task: RELAY-gh1966-plan-qa-2
reviewer: codex
status: Approved
reviewed-head: 06cc45020a9058b005130e96b204b4c1e5240c21
added-range: 13640+5410
added-sha256: 4f532c23c4a5e05db5c4f16642f216567691444e544f1b88d2a47b86fef571fb
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
