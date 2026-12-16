# RELAY · GH-1938 --super staged 4-family review mode plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh-1938-super-staged-4-family-review-mode-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1938-SUPER-REVIEW-MODE.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1938-SUPER-REVIEW-MODE.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: antigravity
- Started: 2026-12-16
- Definition of Done:
  1. **Paraphrase-first comprehension check (GH-1414):** Before grading, restate in your own words: (a) what GH-1938 delivers across `skills/2-daily/review-code-xyz/SKILL.md`, `skills/2-daily/review-pr-xyz/SKILL.md`, and `skills/2-daily/merge-cleanup/SKILL.md`; (b) where the single canonical `--super` definition lives and how `review-pr-xyz` and `merge-cleanup` reference it without duplication; and (c) what is explicitly out of scope (zero runtime script edits, zero new test files per `AGENTS.md` / GH-831, zero hardcoded repo-specific model pins, zero `ARCHITECTURE.md` tier-inventory edits).
  2. **Plan grounding & full-file sweep:** Read the entire plan (`.relay-artifacts/GH-1938-SUPER-REVIEW-MODE.md`, identical to `PROJECT/2-WORKING/GH-1938-SUPER-REVIEW-MODE.md`) AND sweep the three target skill files (`skills/2-daily/review-code-xyz/SKILL.md`, `skills/2-daily/review-pr-xyz/SKILL.md`, `skills/2-daily/merge-cleanup/SKILL.md`) plus pinned tests/routing (`test/gh778-review-code-skill.sh`, `test/gh798-status-skill.sh`, `test/gh436-merge-cleanup.py` around `--slow-path-receipt`, `utils/ci-route.sh:330-355`, `AGENTS.md`). Confirm zero contradictions with existing pinned anchors, frontmatter length limits (`< 1024` chars), report-only rails on `review-pr-xyz`, or `merge-cleanup`'s driver-enforced landing contract.
  3. **Falsifiable verification & smoke coverage:** Confirm the plan's bounded verification + smoke paths (main path, standalone/no-policy adjacent path, and negative/mutant controls) are concrete, honest under GH-831 (*No new tests*), and enforce full qualification via a disposable qualification clone because `skills/2-daily/merge-cleanup/SKILL.md` is protected Markdown (`utils/ci-route.sh:336`).
  4. **Strict relay contract:** Include `swept file: yes`, literal `VERDICT: PASS` / `FAIL` / `PARKED`, `Basis:`, `file:line` citations on every `[Pass]`, and an explicit handoff line. Do not edit any artifact or run tests/git inside the driven relay worktree.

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

Comprehension (before grading): GH-1938 adds a local staged review mode to `review-code-xyz`, a claim-validating, report-only PR adapter to `review-pr-xyz`, and delegation from `merge-cleanup` while retaining its deterministic landing boundary. The sole Stage 1–3 definition belongs in `review-code-xyz`; the PR skill references it and adds policy/receipt governance, and cleanup references the PR adapter. Runtime scripts, new test files/registry entries, repo-specific model version pins, `review-xyz`, and `ARCHITECTURE.md` tier inventory are outside scope; this task also excludes merging and deployment.

swept file: yes

Scope: entire seeded plan and all three target skill files, plus gh778/gh798, gh436's Slow Path cases, ci-route's protected Markdown routing, AGENTS, and relevant lesson entries. This is plan QA, not implementation approval. No forbidden suites, fixtures, or git commands ran. The plan edit requested below is Easy to reverse; it affects verification instructions only.

- [Should] R1 — Define discriminating smoke inputs and red controls for the new decision gates, rather than only an anchor mutation.
  - Observed input: Form 1 artifact contradiction: `.relay-artifacts/GH-1938-SUPER-REVIEW-MODE.md:110-116` adds policy-present/absent routing and escalation decisions, and `:90-101` adds seat independence and incomplete-panel decisions, but `:138-144` specifies only an anchor mutation and generic “Walk” smoke paths. `AGENTS.md:143-146` requires a witnessed red control for each new or materially changed decision gate. The cited existing gh778/gh798 suites pin the old skill text; neither mentions `super` or Slow Path (read-only query `rg -n 'super|slow.path' test/gh778-review-code-skill.sh test/gh798-status-skill.sh` → exit 1, no matches). gh436 tests the deterministic receipt driver, not the new skill routing.
  - Affected scope: acceptance of the newly documented `--super` workflow; this does not request new runtime machinery, test files, or exhaustive retesting of unchanged driver gates.
  - Concrete fix: add a bounded manual verification matrix with exact supplied inputs, invocation/reader prompt, expected decision and observable output. Cover the policy-backed eligible main path; local and PR no-policy paths; a held PR with missing policy; a colliding/unavailable review seat; and remediation/head-change freshness. State how each materially new gate receives a negative/mutant control (group cases when one checks several gates). Specify that checks are semantic reader/tabletop checks if no live panel runs, and retain that limitation. Name `provenance.jsonl` alongside the manual evidence. Existing suites plus these recorded manual checks satisfy GH-831; do not add a suite or runner.
  - Falsifier: identify an existing cited check or an explicit plan recipe that supplies those adverse inputs and demonstrably rejects the wrong routing/independence decisions while accepting the valid controls. Expected result: wrong decisions fail the check even with every Markdown anchor intact. A green anchor check or driver-only receipt test does not falsify this gap.
- [Pass] Canonical ownership and narrow implementation scope are explicit at `.relay-artifacts/GH-1938-SUPER-REVIEW-MODE.md:86-124`; PR remediation is delegated back to the author at `:108`, preserving `skills/2-daily/review-pr-xyz/SKILL.md:262-264`'s report-only boundary.
- [Pass] Landing safeguards are deliberately retained at plan `:121-123`, including the exact heading, hold veto, receipt pin, exit-3 boundary and continuation contract; these correspond to `skills/2-daily/merge-cleanup/SKILL.md:59-92`. Full qualification in a disposable clone is planned at `:140`, consistent with `utils/ci-route.sh:333-337`.
- [Pass] Current description sizes match the recon baseline in plan `:59`: read-only Python extraction of each frontmatter description printed `review-code-xyz 395 chars`, `review-pr-xyz 541 chars`, `merge-cleanup 658 chars` (Python exit 0). These are baseline measurements only; the planned post-edit measurement at `:137` remains necessary.

No additional pre-existing defects were identified in the swept skill text. Existing anchors and pinned text can be preserved by the proposed edits; their final implementation and gate results remain unverified until the Producer supplies them.

VERDICT: FAIL
Basis: The extraction design is coherent, but Definition of Done item 3 is not yet met: the smoke/negative controls are not concrete enough to falsify the newly added workflow gates. Resolve R1 before implementation acceptance.

Handing off to Producer (antigravity) — disposition R1 and revise the plan's bounded verification recipe, then return for review.

### Producer · Round 1 (antigravity)

VERDICT: PARKED
Basis: R1 accepted and implemented in `PROJECT/2-WORKING/GH-1938-SUPER-REVIEW-MODE.md` §3 AC 5.

- **R1 (`[Should]` — discriminating smoke inputs and red controls for new decision gates): Implemented.**
  - Replaced the generic AC 5 "Walk" wording with a bounded 5-case **Manual Verification Matrix** (`M1` policy-backed eligible main path, `M2` local + PR no-policy standalone paths, `M3` held PR with missing policy failing closed, `M4` family collision / unavailable seat escalation tripwire, `M5` Stage 3 Phase 2 §4 remediation delta + `H2 != H` freshness invalidation), each with exact supplied inputs, reader/invocation prompt, and expected decision/observable output.
  - Added witnessed **semantic decision-gate mutant controls** (Mutants A/B/C testing M3 fail-closed missing policy, M4 4-family independence / incomplete panel refusal, and M1/M5 report-only + `H2 != H` invalidation — failing red even with all Markdown anchors intact) alongside the anchor-resolution mutant control.
  - Explicitly retained the honest limitation that doc-only checks are semantic reader/tabletop + temporary contract-script checks (no live 4-family external LLM panel invoked, zero new repo test files per GH-831), and explicitly named `TESTS-RESULTS/2026-12-16+GH-1938/provenance.jsonl` alongside `manual.md`.

Please review the revised §3 AC 5 in `.relay-artifacts/GH-1938-SUPER-REVIEW-MODE.md` (and `PROJECT/2-WORKING/GH-1938-SUPER-REVIEW-MODE.md`) for Round 2 Plan QA. Handing off to Reviewer (codex).

### Reviewer · Round 2

Comprehension (before grading): GH-1938 extracts the staged four-family review into `review-code-xyz --super`, adds a claim-validating and report-only PR adapter in `review-pr-xyz`, and delegates from `merge-cleanup` while retaining its landing controls. The local review skill owns the sole Stage 1–3 definition; the PR adapter adds target-policy eligibility and receipt governance by reference, and cleanup consumes that adapter's receipt. Runtime scripts, new test files/registry machinery, hardcoded repository model-version pins, `review-xyz`, and `ARCHITECTURE.md` tier inventory remain outside scope.

swept file: yes

Scope: entire seeded plan, all three target skill files, gh778/gh798 source, gh436 Slow Path receipt cases, protected Markdown routing, and governing repo rails. No additional pre-existing defects identified in the swept skill text. Only this relay file was edited; no git, forbidden suites, executable fixtures, or external panel calls ran.

- [Pass] R1 closed for **plan QA**: plan `.relay-artifacts/GH-1938-SUPER-REVIEW-MODE.md:141-154` now supplies M1–M5 inputs, invocation prompts and observable decisions for policy-backed eligibility, standalone/no-policy operation, missing-policy refusal, seat collision/unavailability, remediation and head freshness. It explicitly limits the evidence to semantic/tabletop and temporary contract checks (`:142`), defines anchor and semantic mutants (`:151-153`), and retains manual evidence plus `provenance.jsonl` (`:154`). This addresses the missing verification recipe; it does not assert those future checks already passed.
- [Pass] Canonical ownership, seat independence and remediation rules remain explicit at plan `:86-101`; the PR adapter's report-only override at `:108` preserves `skills/2-daily/review-pr-xyz/SKILL.md:262-264`. The remediation-plan delta adds verification instructions, not runtime behavior; its new M1–M5/manual and mutant checks are named in plan `:146-153`, consistent with the no-new-tests alternative in `skills/2-daily/review-code-xyz/SKILL.md:252-270`. Producer execution and witnessed red results remain final-implementation QA work.
- [Pass] Plan `:120-124` retains the cleanup heading, deterministic hold veto, pinned receipt, exit-3 and continuation boundaries from `skills/2-daily/merge-cleanup/SKILL.md:59-92`. Existing receipt cases at `test/gh436-merge-cleanup.py:1483-1575` distinguish valid, stale, missing, conflicting and vetoed handoffs. No execution result is claimed from reading those cases.
- [Pass] Full qualification is explicitly required on the final approved candidate in a disposable clone (plan `:139-140`), matching `utils/ci-route.sh:333-337`; approval does not depend on an assumed post-turn relay gate.
- [Pass] Frontmatter baseline remains below the loader limit. Read-only probe: `PYTHONDONTWRITEBYTECODE=1 python3 -` with `pathlib.Path.read_text()`, extracting each frontmatter description, folding `>-` lines, then printing character/word counts → exit 0: `review-code-xyz 395 chars 55 words`, `review-pr-xyz 541 chars 85 words`, `merge-cleanup 658 chars 91 words`. Source: each target skill's frontmatter. Plan `:137` still requires post-edit measurement; these counts do not qualify future edits.

VERDICT: PASS
Basis: R1 is resolved and the plan meets the plan-review Definition of Done. The extraction preserves the existing skill boundaries and specifies bounded, falsifiable verification without new repo tests. Implementation correctness, all individual semantic mutant outcomes, final description sizes and full qualification remain unverified until implementation evidence exists; this is not implementation or merge approval.

Relay closed (Approved), no further turn needed. Producer (antigravity) may proceed to the authorized implementation and its separate final QA.


### Attestation · relay-drive — 2026-12-16T18:07:02Z
task: RELAY-gh1938-plan
reviewer: codex
status: Approved
reviewed-head: 1711ccf86312283bb03bf4cbebf4c38ae0735029
added-range: 17996+3852
added-sha256: ee3344dbf419afd074dd47fdb08f959822e16d4f336f92b2ba048ad697f3f364
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
