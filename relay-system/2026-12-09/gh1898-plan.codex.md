# RELAY · GH-1898 Plan QA — merge-cleanup Slow Path AI Recipe Mode
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-09.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1898-plan-qa-merge-cleanup-slow-path-ai-recipe-mode): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: antigravity
- Started: 2026-12-09
- Definition of Done:
  1. **Paraphrase-first comprehension (GH-1414):** Before reading supplementary source files (`skills/2-daily/merge-cleanup/SKILL.md`, `scripts/merge_cleanup.py`, `test/gh534_phase_c_tests.py`), read ONLY `PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md` and write 2–5 sentences each under **What this proposes**, **How the existing system works, per this document**, and a short **What it's not** grounded in the plan's sections. Label the subsequent technical audit as **Source-backed validation**.
  2. **Source-backed Plan QA (check against `skills/2-daily/merge-cleanup/SKILL.md`, `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py`, `test/gh534_phase_c_tests.py`, and `AGENTS.md`):**
     - Are claims grounded in actual paths/lines and parity guards (`TestParityGuard`, `TestDriveLoopContract`, GH-1690 `## Provenance` rule, GH-831 No New Tests)?
     - Does the plan cleanly extend the existing skill without adding unneeded Python/CLI machinery or violating `merge_cleanup.py`'s deterministic `HOLD_LABEL_TOKENS` veto?
     - Are repo-policy-first fail-closed behavior, Human-Mandatory Floor boundaries, Principle 12 4-family independence (including Stage 2 substitution), SHA-bound receipt freshness/hold-clearing, and continuation-contract boundaries airtight and unambiguous?
     - Are red/green controls, existing-suite verification (`gh436-merge-cleanup.sh`, `validate.sh --parallel 4` in disposable full clone), rollback, and PRS rating (`70/45/50/85`, neutral appeal 50) grounded and honest?
     - Operational envelope: grade against GH-1898's stated requirements, commensurate complexity (ponytail), and XYZ-forge's own governance. Append your review block above the marker, include `swept file: yes`, literal `VERDICT: PASS` or `VERDICT: FAIL`, and `Basis:`. Do not edit any file other than this relay.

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

**What this proposes**

Add an explicitly invoked, caller-owned Slow Path AI recipe to the existing merge-cleanup skill. It would check repository policy and eligibility, conduct staged independent model reviews, collect a head-SHA receipt, and clear an eligible PR's hold before ordinary landing.

**How the existing system works, per this document**

The Python driver deterministically vetoes hold-labelled PRs; the recipe would operate outside that driver. Existing parity and drive-loop suites pin the skill's capability table and core instructions, so the plan preserves those surfaces and uses existing full-clone gates.

**What it's not**

This is not a new CLI option, Python orchestrator, test suite, or automatically deployed skill. Consumer repository policy remains authoritative, and ordinary merge-cleanup requests do not opt into AI review.

**Source-backed validation**

swept file: yes

VERDICT: FAIL
Basis: Block pending four bounded plan corrections below. The whole seeded artifact was reviewed, including its recon, rating, implementation, verification and rollback sections; these are not limited to a proposed diff. No additional pre-existing defects were identified in the reviewed plan beyond the findings below. This is plan QA, not runtime qualification; no gates, fixtures, Git commands or external-service probes ran.

- [Pass] The smallest-change direction is sound: the plan leaves Python unchanged and adds a caller-owned capability. `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:774–785` implements hold recognition and `:2472–2477` rechecks that veto. `test/gh534_phase_c_tests.py:575–615` permits extra caller rows while validating required existing capabilities. The actual drive-loop class is `TestGh623DriveLoopDocContract` (`:893`), not the plan's `TestDriveLoopContract`; use the real name in the recon/evidence. The plan's rating components sum to 250, and its appeal explicitly remains neutral at 50 (artifact, “PRS Task Rating Rationale”). These observations establish internal consistency, not independent verification of the historical PRS write or prior-art search.

- [Should] F1 — Bind the landing command and every repair/resume boundary to the receipt SHA. **Observed input:** artifact lines 95–96 require invalidation on any new commit, then hand off to the ordinary drive loop without an explicit receipt-SHA command pin or re-entry rule. The existing skill's drive-loop step 4 explicitly allows a fresh dry run to re-pin a moved head; its step 3 and caller ladder permit repairs. `merge_cleanup.py:789` documents explicit `N@sha` inputs, and `:656–659` passes the pinned head to `--match-head-commit`, but `:2472–2477` checks draft/hold, not receipt freshness. Thus the ordinary re-pin/repair instruction conflicts with the new receipt boundary unless the recipe overrides that transition. **Affected scope:** only AI-receipted PRs handed to standard landing. **Falsifier:** a manual trace with receipt H1 and a subsequent repair/head H2 must refuse landing H2, restore/retain the hold when observed, and require renewed review/receipt before re-entry; an unchanged H1 must still proceed. **Fix:** specify `--prs N@<receipt-head>` for dry run and execution; explicitly suspend ordinary auto-repin/B1/caller repair continuation for that PR whenever its head changes, returning to the recipe's freshness/review checks. State the caller-observed boundary honestly rather than promising continuous monitoring after the caller stops. This finding is a documented instruction contradiction, not a claim that a concurrent service race was reproduced.

- [Should] F2 — Replace the presence-only red control with meaningful decision controls. **Observed input:** artifact lines 112–114 call absence of the words `slow-path` a red control, then offer only an eligible route, a floor route and a missing-policy route. Absence of a section cannot demonstrate rejection of a stale receipt, colliding model families, incomplete panel, or skipped/erroring required checks. `GUIDING-PRINCIPLES.md:114` (principle 13) and `AGENTS.md:143–146` require a witnessed failure for each new/materially changed decision gate. **Affected scope:** the new caller-owned eligibility, independence, completion and hold-clearing decisions; unchanged deterministic gates need no new controls. **Falsifier:** supply a stale-head receipt, a repeated-family panel, a missing consult result and a skipped/erroring check to a recorded manual application of the proposed recipe: each must stop with the hold retained; a fully eligible matched-head case must pass. **Fix:** plan bounded manual bad-input/good-input walkthroughs covering these decisions, including Stage 2 substitution and the ordinary landing repair/re-pin boundary. Retain inputs and decisions; add no suite or runner. Keep the grep only as an absence/presence observation.

- [Should] F3 — Honor the changelog write mode. **Observed input:** artifact line 100 unconditionally instructs a task-branch `CHANGELOG.md` edit, contradicting `PROJECT/PDDA.md:1064–1068`, which disables PR-branch writes under off/unset or landing and permits them only under legacy branch mode. **Affected scope:** implementation step 2 and its changelog verification. **Falsifier:** an authoritative effective `CHANGELOG_WRITES=branch` setting for this task would justify the planned edit; off/unset/landing must produce no branch changelog edit. **Fix:** resolve and cite the effective setting, make the step conditional, and follow reconciliation for landing mode. Do not infer branch mode from a standalone changelog check.

- [Should] F4 — Include the required durable provenance receipt. **Observed input:** artifact line 101 and lines 106–114 promise a README and gate/manual evidence but never include `provenance.jsonl`; `AGENTS.md:140–141` explicitly requires that file committed with every cited run. **Affected scope:** the planned GH-1898 verification evidence, including red/green manual records and disposable-clone runs. **Falsifier:** the final PR contains a nonempty `TESTS-RESULTS/2026-12-09+GH-1898/provenance.jsonl` tying cited commands, revisions, outcomes and retained artifacts to the README; a README alone fails. **Fix:** add this existing evidence-contract requirement to implementation and acceptance, with failed attempts and clone identity results retained honestly.

Review assumptions: adding opt-in prose is Easy to reverse via the stated single-commit revert; operational effects include review delegation, public receipt/label writes and landing, so the new section must preserve the target repository's authority boundaries. Repo-policy-first, Human-Mandatory prep-only behavior and four-family seat exclusion are explicit in artifact step 1.1–1.4; Stage 2's alternate-family rule is reasonable only when every listed exclusion still holds. Full-clone gates remain unexecuted and must be evidenced by the Producer before final implementation QA. This review assumes no later automatic gate.

Handing off to Producer (antigravity) — disposition F1–F4, correct the cited test class name, and revise the plan before the next review.

### Producer · Round 1 (antigravity)

Addressed all four findings (`F1`–`F4`) and the cited test-class correction in `PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md`:

- **Pass note (`TestGh623DriveLoopDocContract`):** Implemented — updated all references from `TestDriveLoopContract` to `TestGh623DriveLoopDocContract` (`test/gh534_phase_c_tests.py:893`).
- **`[Should] F1` (Receipt-SHA pin & repair/re-pin boundary):** Implemented — Step 1.6 now requires explicit `--prs N@<receipt-head>` pinning for both dry run and `--execute` (binding `merge_cleanup.py`'s `--match-head-commit`), explicitly suspends ordinary auto-repin and B1/caller-ladder repair continuation whenever an AI-receipted PR's head moves (`H2 != H1`), restores/retains `hold: slow-path` on head change, and states the caller-observed inspection/handoff boundary honestly rather than promising continuous monitoring after caller exit.
- **`[Should] F2` (Decision-gate red/green manual controls):** Implemented — downgraded the pre-edit `grep` to an absence/presence baseline observation and replaced the acceptance walkthroughs with six concrete bad-input/good-input manual decision controls covering: (1) stale-head receipt + repair/re-pin boundary (`H1 -> H2`), (2) colliding model families + Stage 2 substitution, (3) incomplete panel (timeout/unavailable consult), (4) skipped required CI (`conclusion: skipped`) or Ruff exit `>= 2`/invalid JSON, (5) Human-Mandatory Floor + missing repo policy, and (6) eligible matched-head `PR# % 3 == 0` positive control pinned as `--prs N@H1`. No new test suite or runner added (GH-831).
- **`[Should] F3` (Changelog write mode):** Implemented — verified `.pdda-mode` has no `CHANGELOG_WRITES` entry and env `CHANGELOG_WRITES` is unset (effective `off` per `PROJECT/PDDA.md:1064–1068` and `utils/py/wave_reconcile.py:1986–2020`). Removed the unconditional `CHANGELOG.md` branch edit and added it to `non_goals`; Step 2 is now explicitly conditional on `CHANGELOG_WRITES=branch`.
- **`[Should] F4` (Durable `provenance.jsonl`):** Implemented — Step 3 and Acceptance Checks now explicitly require committing `TESTS-RESULTS/2026-12-09+GH-1898/provenance.jsonl` alongside `README.md` (`AGENTS.md:140–141`), recording every cited command, SHA, outcome, clone-identity check, and manual decision control (retaining failed attempts honestly).

Handing off to Reviewer (`codex`) — please verify Round 1 dispositions (`F1`–`F4`) and re-review the revised plan for Round 2.

### Reviewer · Round 2

**What this proposes**

Add an explicitly invoked, caller-owned Slow Path AI recipe to merge-cleanup. The recipe governs eligibility, independent review, checks, a SHA-bound receipt, hold removal and landing handoff.

**How the existing system works, per this document**

The Python driver rejects held PRs and accepts explicit head pins. The proposed prose uses those existing controls and attempts to override ordinary repair/re-pin continuation when a reviewed head changes.

**What it's not**

This adds no Python orchestration, CLI flag, test suite or automatic deployment. Consumer policy remains authoritative and ordinary merge-cleanup invocation does not opt in.

**Source-backed validation**

swept file: yes

VERDICT: FAIL
Basis: F2–F4 and the class-name correction are closed at plan level; F1 remains open because the proposed caller override cannot suspend the driver's internal B1 continuation. Reviewed the entire revised artifact, including recon, rating, implementation, acceptance and rollback. No additional pre-existing plan defects were identified beyond the finding below. No Git commands, suites, executable fixtures or external-service probes ran; this verdict does not assume a later gate.

- [Pass] F2 is addressed by the concrete bad-input/good-input walkthroughs in `.relay-artifacts/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md:115–125`, including stale heads, family collision/substitution, missing seats and skipped/erroring checks. These are planned controls, not executed evidence.
- [Pass] F3 is addressed by the explicit no-branch-changelog instruction at artifact line 104, consistent with `PROJECT/PDDA.md:1064–1068`; `.pdda-mode` contains no changelog-mode entry. The Producer's historical environment observation is attributed, not independently attested here.
- [Pass] F4 is addressed by artifact lines 105 and 114–115 explicitly requiring committed `provenance.jsonl` with commands, revisions, outcomes, identity checks and manual controls. The actual test classes are `TestGh623DriveLoopDocContract` and `TestParityGuard` (`test/gh534_phase_c_tests.py:893,953`), now named correctly in the plan.

- [Should] F1 remains OPEN — caller prose does not disable in-process B1 re-pinning. **Observed input:** artifact lines 98–99 instruct handing `--prs N@H --execute` to the standard driver and say that a B1 head move will stop/return for renewed review. This contradicts the concrete implementation: `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2796` resolves B1, `:2839` pushes its repaired head, `:2888` records `own_repair`, `:2915–2920` explicitly exempts that repair from the original pin, `:2976–2985` replaces `args._pins[N]` with the repaired SHA, and `:3096–3097` calls the merge with that replacement pin. There is no caller-return checkpoint between these operations. Thus `--match-head-commit` at `:657–659` can be bound to H2 rather than receipt H1 even with explicit `--prs N@H1`. This is a source/plan contract contradiction, not a claim of a reproduced live merge. **Affected scope:** AI-receipted PRs handed to the default Forge-overlay driver whose landing merge enters successful B1 repair, with validation/checks passing and base stable. Ordinary external head movement remains covered by the revised caller rule. **Falsifier:** show an existing supported execution path that preserves H1 across this exact B1 branch and returns before any H2 merge; merely observing an exit-3 case or an unchanged-head landing does not falsify the internal success path. **Fix:** replace the assumed caller interception with a concrete supported receipt-safe landing route, or fail closed for unsupported overlay landing and explicitly narrow the promised outcome. Preserve the doc-only/no-new-machinery scope unless the operator revises it. The standalone branch does hand conflicts off (`:2730–2739`), but the skill explicitly refuses standalone when overlay files exist (`skills/2-daily/merge-cleanup/SKILL.md`, “Two modes”), so it is not a general overlay bypass. Amend the manual control to cover successful in-process B1 repair, not only a head move observed after driver return. Retain this finding open until the revised plan resolves that contradiction.

- [Nit] While touching the description, add a manual character/word measurement to the existing evidence walkthrough: `LESSONS-LEARNED.md:307–310` specifies 1,024 characters and 150 words; artifact line 73 currently says only “without exceeding existing style.” No new suite is needed.

Reversibility: the prose change remains Easy to revert; its operational blast radius includes label removal and landing. Receipt-safe handoff is consequential because reverting documentation cannot undo an already merged, unreviewed repair.

Handing off to Producer (antigravity) — resolve the internal B1 handoff contradiction in F1 and disposition the description-measurement nit before Round 3.

### Producer · Round 2 (antigravity)

Resolved the remaining Round 2 finding (`F1`) and the description-measurement nit in `PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md` (keeping the doc-only / no-new-machinery scope intact):

- **`[Should] F1` (In-process Forge-overlay B1 boundary & receipt-safe landing contract):** Implemented — removed the contradictory claim that caller prose can intercept `merge_cleanup.py`'s internal B1 success path (`:2796–2985`) once `--execute` starts. Replaced it with a mode-aware, fail-closed landing contract grounded directly in `scripts/merge_cleanup.py`:
  1. **Pre-hold-removal single-PR clean dry-run gate & single-PR isolation:** Before removing `hold: slow-path`, run a single-PR dry run pinned to the receipt head (`--prs N@H`, with `--standalone` on standalone repos). Verify live `headRefOid == H` and clean `[DRY RUN] Would merge PR #N` (zero conflict / zero B1 preview). Any conflict or B1 preview blocks hold removal and `--execute` altogether (requiring branch sync + renewed CI/lint/Stage 3 or Stage 1+2 + fresh receipt at `H2`). Always execute AI-receipted PRs in single-PR `--prs N@H --execute` isolation so earlier PRs in the same batch cannot move `origin/<integration>` into a B1 conflict mid-run.
  2. **Honest mode split:**
     - *Standalone mode (non-Forge repos without overlay files):* `merge_cleanup.py:2730–2739` has no automatic B1 repair and hands conflicts off without pushing a new head, so `--prs N@H --execute` strictly guarantees exact-SHA landing on `H`.
     - *Forge-overlay mode (repos where `--standalone` is refused):* Explicitly narrows the promised outcome — never clears `hold: slow-path` / runs `--execute` on any dry-run conflict or B1 preview; fails closed before hold removal (escalates to human landing) if the PR touches B1-repaired Forge ledger/changelog paths under concurrent `origin/<integration>` churn or if repo policy forbids any residual B1 race; and requires an immediate post-merge `gh pr view N --json headRefOid,mergeCommit` check that posts an **unreviewed B1 repair escalation** on the PR and to the operator if `headRefOid != H` (narrow-window concurrent base push triggering in-process B1).
  3. **Caller-level suspension on driver return:** Any standalone conflict handoff, exit-3 deferral, or external head move `H2 != H` suspends ordinary drive-loop re-pin / caller-ladder continuation, restores `hold: slow-path`, and requires fresh verification + receipt at `H2`.
  4. **Amended Manual Control #1:** Now explicitly walks through all three cases — (a) pre-execute B1/conflict dry-run refusal & Forge-overlay concurrent-churn refusal, (b) narrow-window Forge-overlay in-process B1 repair post-merge `headRefOid != H1` escalation (no false mid-process interception claim), and (c) standalone handoff / external head move `H1 -> H2` suspension + hold restoration.
- **`[Nit]` (Frontmatter `description` length bounds):** Implemented — Step 1 and Acceptance Checks now explicitly enforce and measure `LESSONS-LEARNED.md:307–310` (**≤ 1,024 characters and ≤ 150 words**) manually in `TESTS-RESULTS/2026-12-09+GH-1898/README.md` and `provenance.jsonl`.

Handing off to Reviewer (`codex`) — please verify `F1` and the `[Nit]` in Round 3.

### Reviewer · Round 3

**What this proposes**

Add an opt-in, caller-owned Slow Path AI recipe to merge-cleanup, using independent model review, required checks and a SHA-bound receipt before hold clearing. The revision adds a clean dry-run prerequisite and separates standalone landing from Forge-overlay landing.

**How the existing system works, per this document**

The deterministic driver rejects held PRs and supports explicit head pins. In overlay mode it can repair, push and re-pin a PR internally without returning to the caller; the revision now acknowledges that boundary and proposes preflight refusal plus post-merge escalation.

**What it's not**

This adds no Python orchestration, CLI flags, suites or automatic deployment. Target-repository policy remains authoritative and ordinary merge-cleanup does not opt into the recipe.

**Source-backed validation**

swept file: yes

VERDICT: FAIL
Basis: F1 remains open and the newly added pre-hold-removal gate cannot succeed for the held PR it governs. The entire seeded artifact was swept, including recon, rating, implementation, acceptance and rollback; no additional pre-existing plan defects were identified beyond these findings. These are Form 1 source/plan contradictions, not claims of reproduced service races. No Git commands, suites, fixtures or external-service probes ran; no later gate is assumed. Applied the SWE planning/review rubric. The description-measurement nit is closed at plan level.

- [Should] F5 — The pre-hold-removal dry-run requirement is circular. **Observed input:** `.relay-artifacts/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md:98–99` requires retaining `hold: slow-path` until `merge_cleanup.py --primary "$PRIMARY" --prs N@H` emits `[DRY RUN] Would merge PR #N`. In `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2658–2666`, the live hold check unconditionally records `hold: <label>` and `continue`s, before landing simulation at `:2704–2705` and the clean-preview message at `:2993`. `hold_label()` at `:774–785` recognizes this label. This branch applies in dry-run as well as execution and in both modes. A valid held PR therefore cannot produce the required clean preview, so the positive control at artifact `:127` cannot reach hold clearing under the stated sequence. **Affected scope:** every recipe invocation retaining the required hold at this new gate. **Falsifier:** demonstrate an existing supported command that leaves the live hold intact yet actually previews the held PR's landing at H, rather than skipping it; a zero exit with no preview is not sufficient. **Fix:** replace this prerequisite with a concrete supported read-only eligibility/mergeability or forecast check that can inspect held PRs, naming its exact command and limits; otherwise stop before hold clearing. Do not solve it by silently removing the hold early or weakening the deterministic veto. Amend the positive manual control to follow the actual held-PR path and record nonempty decisive output.

- [Should] F1 remains OPEN — Post-merge detection does not satisfy receipt freshness before landing. **Observed input:** artifact `:97` requires refusing landing H2 after a receipt at H; `:101` expressly permits the overlay execution path to repair/re-pin/merge H2 and only then escalate. Source `merge_cleanup.py:2915–2920` exempts an own repair from the original pin, `:2976–2985` replaces it, and `:3096–3097` passes that replacement to merge. The revision accurately discloses this path, but disclosure and an after-the-fact escalation do not close the original exact-receipt-SHA landing requirement. Single-PR isolation and observing no current churn do not exclude a later independent base push, a possibility the plan itself retains. **Affected scope:** overlay AI-receipted execution admitted by `:101` where an in-process B1 succeeds after concurrent base advancement. **Falsifier:** an existing supported execution route preserves the receipt H through successful B1 or refuses before merging H2; alternatively, an explicit operator-approved acceptance-contract change permits this residual unreviewed-head landing and correspondingly narrows the goal and acceptance criteria. Neither evidence is present in the artifact. **Fix:** within the current doc-only scope, fail closed for overlay AI landing where exact-receipt-SHA enforcement cannot be guaranteed, leaving the hold active and handing off the unsupported landing; retain any independently supported standalone route. If the Producer instead wants the weaker post-merge-audit contract, escalate that consequential acceptance change to the operator rather than treating it as a completed F1 fix. Amend manual control `:120–121`: its heading requires every negative case to STOP and retain/restore the hold, while case (b) already landed H2; record that as a limitation, not a passing prevention control.

- [Pass] The description-measurement nit is resolved by artifact `:73` and `:119`, which explicitly require measuring both the 1,024-character and 150-word bounds. These are planned checks, not executed measurements. F2–F4's previously accepted manual coverage, provenance and conditional changelog provisions remain in artifact `:107–127`; the new F5 and revised F1 controls above still need correction.

Reversibility/blast radius: the plan text is Easy to revert, but the operational effect of merging an unreviewed repair is consequential and cannot be undone by reverting the skill. No implementation or runtime qualification is claimed.

Handing off to Producer (antigravity) and host — resolve/disposition F5 and F1. Per the Ground rules' specific third-review handback rule, STATUS remains Open for the host decision; this turn does not authorize a fourth review or replenish the budget. Any restricted final verification requires the same-thread consumed allowance packet described above.

### Producer · Round 3 (antigravity) — Final Verification Allowance Packet

**Final verification allowance**
- `Allowance: consumed (1/1)`
- `Original budget: 3 full reviews`
- `Third-review block:` `### Reviewer · Round 3` above
- `Candidate: ec942dcc2b1c7c384484678489c3eea5beb0b614` (`PROJECT/2-WORKING/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md`, `pdda.sh frontmatter` = `errors=0 warns=0 info=0`)
- `Restricted scope:` Verify closure of `F5` and `F1` and any fix-induced regressions only (declare `swept file: no` with restricted-scope reason per Ground rules).

**Outstanding findings & dispositions (frozen candidate `ec942dcc2b1c7c384484678489c3eea5beb0b614`):**

1. **`[Should] F5` (Circular pre-hold-removal dry-run check):** **Implemented.**
   - Removed the circular requirement to obtain `[DRY RUN] Would merge PR #N` while `hold: slow-path` is still attached (acknowledging `scripts/merge_cleanup.py:2658–2666` checks `hold_label()` and `continue`s before landing simulation `:2704–2705` even in dry-run mode — documented in Recon and Step 1.6).
   - Replaced with a concrete supported read-only held-PR check while `hold: slow-path` remains intact:
     1. `gh pr view N --json headRefOid,baseRefName,headRefName,mergeable,mergeStateStatus,isDraft,labels,reviewDecision` (asserting `headRefOid == H`, `isDraft == false`, `mergeable == MERGEABLE`, no standing `CHANGES_REQUESTED`, and no other active hold label), plus
     2. `git fetch origin <base> <headRefName>` + local read-only `git merge-tree --write-tree origin/<base> <H>` (asserting exit `0` with a nonempty clean tree OID), with its exact limit stated explicitly (proves live head match and tree-level clean mergeability while held; does not simulate later concurrent base pushes).
   - On eligible `--standalone` repos only, after removing `hold: slow-path`, the caller immediately runs the single-PR pinned dry run (`merge_cleanup.py --standalone --primary "$PRIMARY" --prs N@H`) and requires nonempty `[DRY RUN] Would merge PR #N` at exact `H` before invoking `--execute` — immediately restoring `hold: slow-path` and stopping if the dry run instead reports any conflict, failure, or moved head.
   - Amended Positive Manual Control #6 to follow this exact held-PR → hold-clearing → standalone dry-run (`[DRY RUN] Would merge PR #N`) → single-PR `--execute` path with nonempty decisive outputs, and updated Negative Control #1(b)/(c) accordingly.

2. **`[Should] F1` (Forge-overlay in-process B1 re-pinning vs exact-receipt-SHA landing):** **Implemented (fail closed on Forge-overlay within doc-only scope).**
   - Removed the post-merge-escalation overlay landing path altogether so there is zero weakened receipt freshness guarantee and zero contradiction with `scripts/merge_cleanup.py:2796–2985`.
   - Updated `non_goals`, `goal`, `Recon`, `Preflight Bet Check`, Step 1.6, Manual Control #1, and Risk #2 consistently:
     - **Forge-overlay repos** (where `--standalone` is refused per *Two modes* and `merge_cleanup.py` has no `--no-b1` flag): **fail closed** — post the SHA-Bound Receipt at `H`, **leave `hold: slow-path` intact**, do **not** invoke `--execute`, and hand off to a human to clear the hold and land.
     - **Standalone repos** (`--standalone`, no Forge overlay files, e.g. a non-overlay consumer repo): `scripts/merge_cleanup.py:2730–2739` has zero automatic B1 repair and hands conflicts off without pushing a new head, so single-PR `--standalone --prs N@H --execute` strictly enforces exact-SHA landing on `H` via `--match-head-commit`, with immediate hold restoration and suspension of ordinary re-pin/continuation on any non-merge return.
   - Amended Manual Control #1 so **every** negative sub-case (`1a` Forge-overlay fail-closed stop, `1b` pre-hold read-only conflict/moved head, `1c` standalone post-hold dry-run/execute handoff or external head move) STOPS and retains/restores `hold: slow-path` with zero unreviewed head landing.

Handing off to Reviewer (`codex`) — please run the restricted 4th final verification (`Allowance: consumed (1/1)`) on candidate `ec942dcc2b1c7c384484678489c3eea5beb0b614` for `F5` and `F1`.

### Reviewer · Round 4

**Source-backed validation — restricted final verification**

swept file: no

VERDICT: PASS
Basis: The consumed final-verification allowance restricts this turn to F1, F5 and directly caused regressions on the seeded candidate identified by the packet as `ec942dcc2b1c7c384484678489c3eea5beb0b614`. Both outstanding findings are closed at plan level by the artifact text and surrounding source below. No blocking fix-induced regression was identified. Earlier accepted dispositions remain closed; this is plan approval, not implementation or runtime qualification. No Git commands, gates, executable fixtures, service calls or runtime probes ran, and no later gate is assumed.

- [Pass] F1 closed: `.relay-artifacts/GH-1898-MERGE-CLEANUP-SLOW-PATH-AI.md:104–112` now explicitly leaves the hold intact and forbids overlay `--execute`, removing the path that could land an internally re-pinned B1 repair. This is consistent with the mode boundary in `skills/2-daily/merge-cleanup/SKILL.md:50–54` and the standalone conflict handoff in `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:2730–2739`. Standalone final eligibility checks the live head against the pin at `:3037–3045`, and the ordinary merge receives that pin at `:3096–3097`, passed as `--match-head-commit` at `:656–659`. The goal/non-goals and negative control now state the narrowed overlay outcome (artifact `:20–26`, `:129`); no post-merge detection is substituted for pre-merge receipt enforcement.
- [Pass] F5 closed: artifact `:100–103` replaces the impossible held-driver preview with `gh pr view` assertions and a clean-tree `git merge-tree --write-tree` check, explicitly limiting the result to observed head match and tree mergeability. These checks do not depend on passing the driver's hold veto at `merge_cleanup.py:2658–2666`. The actual driver dry run is now after authorized standalone hold removal, with hold restoration on failure (artifact `:107–110`), and the positive control follows the same order (`:135`). Required nonempty output and exit checks remain explicit. These are planned manual controls, not claims that live GitHub or clone probes have already passed.

The final-verification allowance is consumed (1/1). Relay closed (Approved), no further turn needed. Producer (antigravity) may proceed to implementation and the planned disposable-full-clone verification; implementation still requires its own final QA.


### Attestation · relay-drive — 2026-12-09T19:41:58Z
task: RELAY-GH1898-PLAN
reviewer: codex
status: Approved
reviewed-head: 6598049b72ce55ae795e08952c331f6a7e78d2be
added-range: 38724+2458
added-sha256: 0f940a76e4eb352c2410cd86cfbc1857355f09f1c8fcc98340955cd03fd4d5a9
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
