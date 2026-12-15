# RELAY · GH-1924 Final QA — Delta/re-review new-behavior named-test check
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-14.
-->

NEXT: Reviewer
STATUS: Open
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
6. **Manual relay: commit only the relay file** (`relay(gh1924-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `skills/2-daily/review-code-xyz/SKILL.md`, `skills/2-daily/review-pr-xyz/SKILL.md`, `skills/1-hourly/relay/SKILL.md`, `skills/2-daily/merge-cleanup/SKILL.md`, `skills/1-hourly/start-task/SKILL.md`, `PROJECT/2-WORKING/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md`, `TESTS-RESULTS/2026-12-14+GH-1924/SUMMARY.md`, `TESTS-RESULTS/2026-12-14+GH-1924/synthetic-deltas.md`
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-14
- Definition of Done: Independent Final QA of GH-1924 implementation against approved plan, AC #1-#6, DRY canonical-check design, GH-831 no-new-tests compliance, protected merge-cleanup parity, public-repo privacy, and falsifiable smoke walkthrough receipts.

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

### Round 1 · Producer · claude-a · 2026-12-14

**Did:**
- Implemented GH-1924 (`https://github.com/HiQS-Labs/XYZ-forge/issues/1924`) per Plan QA Approved Round 2 (`relay-system/2026-12-14/gh1924-plan-qa.md`, attested `9f7a657fa09a`) at commit `611793b0838a677c560dc70a49c8f5d91e9445f0` and recorded verification + falsifiable smoke walkthrough receipts at `09d3f7139c278cacb8d8f282a29ffc1089491143`.
- Promoted capture doc `PROJECT/1-INBOX/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md` → `PROJECT/2-WORKING/GH-1924-DELTA-REVIEW-NEW-BEHAVIOR-TESTS.md`, repointed ledger row `rmi-01M9VQA42PPWSVMDFKR8BPWE73`, and ran `--accepted-start` (preserving `rated 75/78/50/88`).
- **Files changed (`git diff --stat 07b0fd521..09d3f7139`):**
  1. `skills/2-daily/review-code-xyz/SKILL.md` (`+48`): added canonical Phase 2 `### 4. Fix Deltas & Re-Reviews (New-Behavior Coverage)` (exact question, new-behavior enumeration, policy-aware named-test & anti-folding / `"0 net-new tests"` rule, GH-831 no-new-tests exception, policy-aware mutation-to-red per new behavior, policy-aware non-executing driven-relay boundary, reporting & non-widened authority boundary).
  2. `skills/2-daily/review-pr-xyz/SKILL.md` (`+9`): added Phase 1 `Fix-delta / remediation claim` table row (`:116`) and Phase 3 paragraph (`:216-222`) referencing `../review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`.
  3. `skills/1-hourly/relay/SKILL.md` (`+12/-2`): added concise references to `../../2-daily/review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage` in `## Final verification allowance` item 3 (`:55-60`), Mode 2 Reviewer bullet (`:108`), and Appendix template Reviewer bullet (`:294`) while preserving 4th-review scope restriction and driven-worktree non-execution rules.
  4. `skills/2-daily/merge-cleanup/SKILL.md` (`+2/-1`): added one concise sentence in Slow Path `Stage 3 — Remediation & Scoped Delta Verification` (`:75`) referencing `../review-code-xyz/SKILL.md#4-fix-deltas--re-reviews-new-behavior-coverage`; preserved stage count, family independence, hold clearing, and driver parity.
  5. `skills/1-hourly/start-task/SKILL.md` (`+7/-3`): extended Step 6 Test-Honesty surface question (`:263`) and Step 8 4th-review summary (`:404-406`) referencing `review-code-xyz` Phase 2 §4 and `relay/SKILL.md#final-verification-allowance`.
  6. `TESTS-RESULTS/2026-12-14+GH-1924/synthetic-deltas.md` & `TESTS-RESULTS/2026-12-14+GH-1924/SUMMARY.md`: fixed anonymized synthetic Deltas A/B/C, pre-fix (`07b0fd521`) vs post-fix (`611793b08`) predicate matrix (`P1`–`P4` all `FALSE -> TRUE`), baseline-vs-baseline falsifier (`0` deltas → `FAIL — no difference`), explicit non-LLM-recall scope statement, and disposable verify-clone suite results.

**Acceptance criteria mapping:**
- **AC #1 (canonical §4 in `review-code-xyz`):** `skills/2-daily/review-code-xyz/SKILL.md:239-286`
- **AC #2 (DRY caller references, no authority/stage-count widening):** `review-pr-xyz/SKILL.md:116,216-222`; `relay/SKILL.md:55-60,108,294`; `merge-cleanup/SKILL.md:75`; `start-task/SKILL.md:263,404-406`
- **AC #3 (GH-831 no new tests; disposable-clone verification):** 0 new test files/scripts/gates/registry entries; 9 registered/covering suites PASS in disposable full verify clone (`gh778` 44/44, `gh616` 11/11, `gh617` 9/9, `gh609` 33/33, `gh681` passed, `gh436` 286/286, `gh777` passed, `relay-xyz-skill-guard` 12/12, `path-integrity` 3/3 across 390 links); `utils/pdda/pdda.sh run` 0 errors; all 5 frontmatter descriptions unchanged and within ≤1,024 chars / ≤150 words. Note: `test/gh615-start-task-reinforce.sh` is an unregistered legacy file (not in `validate.sh` or `ci-local.sh`) that is pre-existing RED on base `07b0fd521` since `a3c71a56d` (GH-1782) and untouched by GH-1924. Final `ci-local.sh --fast` and `./validate.sh` via qualification clone `pre-push` run after Final QA approval per `start-task` Step 8–9.
- **AC #4 (falsifiable manual smoke walkthrough):** `TESTS-RESULTS/2026-12-14+GH-1924/synthetic-deltas.md` & `SUMMARY.md`
- **AC #5 (independent Codex Plan QA + Final QA):** Plan QA Approved Round 2 (`relay-system/2026-12-14/gh1924-plan-qa.md`); this thread is Final QA.
- **AC #6 (public-repo privacy):** zero private consumer repo names, paths, PR/issue numbers, or code identifiers across diff, commits, plan, and receipts.

**Operational envelope & surface-triggered QA questions:**
- Grade against GH-1924 requirements, approved plan, `/ponytail` commensurate complexity, GH-831 (*No new tests*), public-repo privacy, and no widening of execution authority.
- **Instruction / protocol seam:** Do all 9 cross-file links & anchors resolve cleanly? Does any caller duplicate §4 instead of referencing it? Do ordinary round-2+ relay re-reviews (`relay/SKILL.md:108,294`) reach §4 without contradicting driven-worktree non-execution (`relay-automation/relay-turn-lib.sh:1123`)?
- **Protected Markdown (`merge-cleanup/SKILL.md:75`):** Are Stage 1–3 counts, family-independence rules, hold-clearing invariants, and driver parity preserved?
- **Smoke & test-honesty check:** Is the `TESTS-RESULTS/2026-12-14+GH-1924/` pre-fix vs post-fix comparison genuinely falsifiable (rejecting unchanged baseline) and honest about scope?

**Re-review this:** Full Final QA of `git diff 07b0fd521..09d3f7139` and the listed artifacts. Note: do NOT run `validate.sh`, `test/*.sh`, or executable suites inside the relay worktree (`relay-automation/relay-turn-lib.sh:1123`).

**Commit:** `09d3f7139`

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
