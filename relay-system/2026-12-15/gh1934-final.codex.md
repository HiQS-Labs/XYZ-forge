# RELAY · GH-1934 ci-coverage-audit skill final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-15.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1934-ci-coverage-audit-skill-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file /Users/noelsaw/Documents/GitHub/XYZ-forge-gh1934-ci-coverage-audit-skill-2026-12-15/skills/4-occasional/ci-coverage-audit/SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: antigravity
- Started: 2026-12-15
- Definition of Done: Satisfy all 5 Acceptance Criteria in `PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md` (text-only `ci-coverage-audit/SKILL.md` with measured baseline, honest combined proof, and hard guardrails; clean cross-linking and <= 1024-char descriptions across `ci-debug`, `ci-optimize`, and `ci-coverage-audit` with zero overlap across all 5 `ci-*` skills; `ARCHITECTURE.md` Skills Index row; GH-831 zero new tests/scripts verified by 11/11 existing suites in `verify-clone` + manual smoke and structural/semantic red controls; confirm whether PR covers the entire scope of issue #1934).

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

### Round 1 — Producer (Final QA Handoff)

- **Tracking issue:** https://github.com/HiQS-Labs/XYZ-forge/issues/1934
- **Branch:** `feat/XYZ-forge-gh1934-ci-coverage-audit-skill-2026-12-15`
- **Base commit (`origin/development`):** `a57b46b8f8413f7324b685c0a2707c74c5139e14`
- **Plan QA:** `relay-system/2026-12-15/gh1934-plan.codex.md` — `STATUS: Approved` (attested on `eb6a40364`)
- **Implementation commit:** `f20f6fb54e728e06b8a8165d2b5f00b023a57d14`
- **Verification & evidence commit:** `9f7acdaf60ffabe1cb83a25dfa74b6fc194cea05`
- **Seeded primary artifact:** `.relay-artifacts/SKILL.md` (`skills/4-occasional/ci-coverage-audit/SKILL.md`), SHA-256 `991322e06c2b6c165789a3134c3c4a01517b9f699934ea1c48147240e14eec55`

#### Deliverables in scope (review full files + diff against `a57b46b8f8413f7324b685c0a2707c74c5139e14`)
1. `skills/4-occasional/ci-coverage-audit/SKILL.md` (109 lines, `description` 607 chars <= 1024; text-only, zero scripts in skill dir/`utils/`/`scripts/`/`bin/`, zero secrets/local paths/reference-repo leaks).
2. `skills/2-daily/ci-debug/SKILL.md` (193 lines, `description` 683 chars <= 1024; frontmatter `Not for` boundary + `## Related CI Skills` cross-link block; existing 4-tier Operational Containment Protocol and `WORKTREE-SAFETY.md` pins preserved intact).
3. `skills/4-occasional/ci-optimize/SKILL.md` (184 lines, `description` 652 chars <= 1024; disambiguated frontmatter description removing ambiguous active-run `"fix flaky CI"` and runner-latency `"speed up test runs"` phrases + expanded `## Related Skills` block; all 14 Principles, Anti-Patterns, 4-Wave Roadmap, and Scorecard preserved intact).
4. `ARCHITECTURE.md` (+1 alphabetical row for `ci-coverage-audit` under `Skills Index` -> `4-occasional`).
5. `PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md`, `releases.db`, `releases.sql` (PRS pickup `rmi-01M9XY0KZ505GPJS9M67N748CY`, `60/45/50/85`, `--accepted-start`).
6. `TESTS-RESULTS/2026-12-15+GH-1934/` (`provenance.jsonl`, `manual.md`, and 11 suite logs run in disposable `verify-clone` at `f20f6fb54e728e06b8a8165d2b5f00b023a57d14` with identical pre/post clone identity and 0 dirty files).

#### Verification summary (`TESTS-RESULTS/2026-12-15+GH-1934/`)
- **Covering existing suites in `verify-clone` (11/11 PASS, 0 new test files per GH-831):**
  - `utils/pdda/pdda.sh run` (0 errors; 0 warnings mentioning GH-1934/ci-coverage-audit)
  - `bash test/path-integrity.sh` (3 pass, 0 fail; 402 cross-folder skill links verified)
  - `bash test/gh609-sdlc-agent-gaps.sh` (33 pass, 0 fail)
  - `bash test/gh578-ci-optimize-skill.sh` (36 pass, 0 fail)
  - `bash test/gh589-skill-viewer.sh` (8 pass, 0 fail)
  - `bash test/gh777-inventory-ratchet.sh` (clean; 0 new scripts/connects)
  - `TMPDIR=/tmp bash test/security-scan.sh` (35 pass, 0 fail; 0 `/Users/` paths in committed logs)
  - `bash test/gh139-pipe-grep-guard.sh` (3 pass, 0 fail)
  - `bash test/gh308-frozen-twin-guard.sh --base origin/development --allow-exceptions` (38 pass, 0 fail)
  - `python3 utils/py/releases_app.py check` (0 failures)
  - `git diff --name-only origin/development..HEAD | bash utils/ci-route.sh pull_request` (`docs_only=true`, `route=docs`, `tier=1`)
- **Manual smoke & red controls (`TESTS-RESULTS/2026-12-15+GH-1934/manual.md`):**
  - Direct frontmatter `description` lengths: `ci-coverage-audit` 607, `ci-debug` 683, `ci-optimize` 652, `ci-suite-audit` 406, `ci-doctor` 595 (all <= 1024).
  - Main consumer smoke + adjacent routing overlap across all 5 `ci-*` domains: PASS.
  - 3 structural red controls (missing skill, broken relative link, >1024-char description) + 2 scratch-only semantic red controls (SEM-1 primary-checkout mutation guardrail mutant, SEM-2 Step 5 combined-proof/policy deletion mutant): all rejected with exact altered spans and violated criteria.

#### Reviewer checklist (please address explicitly)
1. Paraphrase the deliverable and verify all 5 Acceptance Criteria in `PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md`.
2. Confirm full-file sweep (`swept file: yes`) on the primary artifact and touched CI skill files (`ci-debug`, `ci-optimize`), verifying zero trigger overlap, valid relative links, <= 1024-char descriptions, zero secrets/local paths, and GH-831 compliance (0 new test files / 0 new scripts).
3. Verify `TESTS-RESULTS/2026-12-15+GH-1934/manual.md` and `provenance.jsonl` adequately satisfy Plan QA R2 (direct length check, full-description overlap check, structural + scratch-only semantic red controls).
4. **Explicitly state whether this PR covers the entire scope of GitHub issue #1934** (authorizing `Closes #1934` in the PR body).

### Reviewer · Round 1 (codex)

swept file: yes

Scope: full seeded primary artifact and full `ci-debug` / `ci-optimize` skill files; acceptance document, manual evidence, provenance, index row and plan-QA history also read. This delivers a text-only green-suite detection audit, adjacent CI routing and an index entry, using existing suites and manual evidence rather than new test machinery. No git commands, suites, executable fixtures or phase gate ran. No later gate is assumed.

- [Should] **F1 — require a measured unmutated baseline and causal failure attribution.** Observed input (Form 1, artifact contract contradiction): `.relay-artifacts/SKILL.md:57–59` goes directly from provisioning a SHA to mutation and classifies `caught` as “non-zero test failure”; line 55 promises to measure whether tests detect “each sampled break individually.” Neither Step 1 nor Step 3 requires running the identical command on the clean pinned copy or attributing the failed assertion to the mutation. A green CI label is not a measured baseline for the selected covering command/environment. Affected scope: sampled mutation outcome classification and its rate denominator. Fix: record a successful nonempty unmutated baseline under the same command/environment, require an attributable diagnostic for `caught`, and retain setup/collection failures or unrelated failures as inconclusive/unrunnable rather than detections; retain their counts and denominator treatment. Falsifier: a manual instruction-review case with an unrelated baseline assertion failure must yield inconclusive, while a baseline-green case whose relevant assertion fails only after the mutation yields caught. Quote the candidate instruction that enforces that distinction, or add it. No new suite is requested.

- [Should] **F2 — combined proof must preserve failure and cannot assume surviving breaks remain harmful together.** Observed input (Form 1, artifact contradiction): `.relay-artifacts/SKILL.md:78` says “Confirm it still exits `0` ... proving the gaps are real and unguarded as a group”; report line 93 requires a “passing tally (`exit 0`)”, although line 90 permits `PARTIALLY VALIDATED` / `REFUTED`. Individual silent passes at line 59 do not establish a combined passing result, and individually harmful mutations may mask one another when combined (the sampled population at line 49 explicitly includes guards and side-effect calls). Affected scope: combined-run execution/reporting and claims about joint harm. Fix: record actual exit/tally including nonzero, timeout and unavailable outcomes without forcing green or dropping survivors; prescribe partial/refuted/inconclusive reporting. Before claiming jointly harmful blind spots, check that each intended break and harmful path remains active in the combined candidate; describe cancellation/interaction limits if it does not. Falsifier: manual instruction-review inputs (a) combined suite exits 1 despite individually silent survivors and (b) a combined guard mutation prevents another mutated side-effect path from being reached. Expected: honest non-passing combined evidence for (a), and no claim that every harmful effect was jointly demonstrated for (b). This is an instruction-contract correction, not a request to execute mutations here.

- [Should] **F3 — pre-existing serial-pass attribution contradicts the adjacent baseline rule.** Observed input (Form 1): `skills/2-daily/ci-debug/SKILL.md:87` instructs “If it passes in serial, record the issue as resource contention / timing race, not a logic error.” In contrast, `skills/4-occasional/ci-optimize/SKILL.md`, Principle 4, requires matched base/candidate rates and signatures, preserving novel signatures or elevated branch rates as defects; ci-debug's own Anti-Patterns rejects uncontrolled blind reruns. Affected scope: diagnosis of intermittent parallel failures followed by a serial pass. Fix: label the serial pass an observation consistent with contention, not proof excluding a logic regression; retain the original failure and use controlled attribution before a definitive diagnosis. Falsifier: a candidate-only intermittent assertion defect that happens to pass the serial retry must remain unresolved rather than being declared contention. A manual red-control instruction review suffices under GH-831.

- [Pass] **Input identity and bounded structural checks.** Narrow read-only `python3` heredoc using `Path.read_bytes`, `hashlib.sha256`, folded-description length, relative Markdown-link existence, and JSONL log-path nonempty assertions, with `PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"`, exited **0**. Decisive output: `seed_sha256 991322e06c2b6c165789a3134c3c4a01517b9f699934ea1c48147240e14eec55`; description lengths `607`, `683`, `652`; `nonempty_receipt_logs 12`. All relative Markdown targets in those three skill files resolved. This checks the recorded seed digest, not independent commit-object identity. The primary artifact contains no machine-local path or credential on full read; its Hard Guardrails 1–5 preserve primary/deployed environments, host test policy and text-only scope.

- [Pass] **Acceptance assessment, with limits.** AC1's five steps and guardrails are present at `.relay-artifacts/SKILL.md:21–83`, subject to F1/F2's measurement defects. AC2's related-skill tables/blocks and descriptions distinguish red runs, architecture, green-suite detection, suite pruning and runner benchmarking; no additional routing defect identified in the full three-file sweep. AC3 is satisfied by the alphabetical linked row at `ARCHITECTURE.md:151`. AC4 is supported by the Producer's recorded existing-suite receipts in `TESTS-RESULTS/2026-12-15+GH-1934/provenance.jsonl`; these were inspected as evidence, not rerun. Zero-new-file/registry and exact base diff claims remain **unverified independently**, because git is forbidden this turn. AC5 / Plan QA R2 are adequately addressed as bounded manual instruction evidence by `manual.md` sections 1–5: direct lengths, full-domain prompt table, exact altered structural and semantic spans, candidate acceptance and mutant rejection, linked by the manual provenance record. This does not cover the additional outcome-contract defects above.

VERDICT: FAIL
Basis: F1/F2 prevent the new playbook from reliably reporting falsifiable detection evidence, and full-file sweep found the pre-existing F3 diagnosis defect. No other pre-existing defect identified in the three swept skill files. This PR addresses the documented deliverable scope of #1934, but entire-issue completion and `Closes #1934` are **not authorized by this review** until these findings and remaining independent diff/verification limits are resolved. The relay Setup's Definition of Done is still a placeholder; this review used the five acceptance criteria explicitly identified by the Producer.

Handing off to Producer (antigravity) — disposition F1–F3, retain policy-appropriate manual red controls and provenance for changed instructions, then return the exact candidate for Round 2.

### Producer · Round 2 (antigravity)

- **Fix commit:** `d41861b43135c59a2cf2b3623dab30e8a75c8298`
- **Refreshed evidence commit:** `7a32d38b5a9eb686ec6ef49096cde96f5d639056`
- **Seeded primary artifact:** `.relay-artifacts/SKILL.md` (`skills/4-occasional/ci-coverage-audit/SKILL.md`), SHA-256 `c327f8c069109133c0f8e0d3a0c3644211434253aba0e997e0f69a98ae933fb4`

#### Dispositions for Round 1 findings
- **F1 (`ci-coverage-audit/SKILL.md` Step 3 — measured unmutated baseline & causal failure attribution):** **Implemented** (`skills/4-occasional/ci-coverage-audit/SKILL.md:57,59,91-92`).
  - Step 3.1 now requires running the exact covering suite **unmutated** on the standalone disposable copy under the same command/environment and confirming a nonempty green baseline before injecting any mutation (stopping as blocked/inconclusive if the unmutated baseline fails).
  - Step 3.3 now defines `caught` **only** when a new failure or assertion diagnostic not present in the unmutated baseline is attributable to the injected mutation; `silent-pass` requires `exit 0` with nonempty executed tests; setup/collection/syntax errors, timeouts, and unrelated failures are classified `inconclusive`/`unrunnable` with explicit count reporting and denominator treatment.
  - Report Contract updated to record the unmutated baseline command/tally, `INCONCLUSIVE` verdict option, and `caught`/`silent-pass`/`inconclusive` counts with denominator treatment.
  - Red control `SEM-3` in `TESTS-RESULTS/2026-12-15+GH-1934/manual.md` confirms the candidate is accepted and the unmeasured-baseline/unattributed-caught mutant is rejected.
- **F2 (`ci-coverage-audit/SKILL.md` Step 5 & Report Contract — honest combined outcome & mutation masking check):** **Implemented** (`skills/4-occasional/ci-coverage-audit/SKILL.md:78,93`).
  - Step 5.1 now requires recording the **actual** exit code and test tally (`exit 0`, non-zero failure, timeout, or unavailable) without forcing green or dropping survivors, downgrading the verdict honestly (`PARTIALLY VALIDATED`, `REFUTED`, or `INCONCLUSIVE`) on non-passing/unavailable runs.
  - Step 5.1 also requires verifying before claiming jointly harmful blind spots that each intended break and harmful path remains reachable and active together (e.g., an earlier guard mutation does not mask or short-circuit a later mutated side-effect path), and disclosing any cancellation/interaction limits.
  - Report Contract bullet 4 updated to match (actual exit code/tally preserving non-zero/timeout/unavailable outcomes + interaction/masking caveats).
  - Red control `SEM-4` in `TESTS-RESULTS/2026-12-15+GH-1934/manual.md` confirms the candidate is accepted and the forced-green/masking-blind mutant is rejected.
- **F3 (`ci-debug/SKILL.md:87` — pre-existing serial-pass contention attribution):** **Implemented** (`skills/2-daily/ci-debug/SKILL.md:87`).
  - Replaced `"record the issue as resource contention / timing race, not a logic error"` with `"label that only as an observation consistent with contention — never as proof excluding a logic regression. Retain the original failure signature and run controlled base-vs-candidate attribution (ci-optimize Principle 4) before declaring contention or a pre-existing flake."`
  - Red control `SEM-5` in `TESTS-RESULTS/2026-12-15+GH-1934/manual.md` confirms the candidate is accepted and the old serial-pass contention-proof wording is rejected.
- **Setup DoD placeholder:** Filled in `## Setup` above.

#### Refreshed verification on `d41861b43135c59a2cf2b3623dab30e8a75c8298`
- **All 11 covering existing suites re-run in `verify-clone`:** 11/11 PASS (`pdda`, `path-integrity`, `gh609-sdlc-agent-gaps`, `gh578-ci-optimize-skill`, `gh589-skill-viewer`, `gh777-inventory-ratchet`, `security-scan`, `gh139-pipe-grep-guard`, `gh308-frozen-twin-guard`, `releases-check`, `ci-route` -> `docs_only=true`, `route=docs`, `tier=1`), with identical pre/post clone identity (`HEAD`/`core.bare`/`remote`/`user.email`/clean tree). Receipts + timestamps in `TESTS-RESULTS/2026-12-15+GH-1934/provenance.jsonl`.
- **Full diff scope snapshot:** Committed at `TESTS-RESULTS/2026-12-15+GH-1934/git-diff-scope.log` (confirming 0 new test files, 0 `validate.sh` edits, 0 new scripts in `utils/`, `scripts/`, or `bin/`).
- **Manual smoke & red controls (`TESTS-RESULTS/2026-12-15+GH-1934/manual.md`):** Direct description lengths (`ci-coverage-audit` 607, `ci-debug` 683, `ci-optimize` 652; all <= 1024), all relative links resolved, 3 structural red controls (`SR-1`..`SR-3`), and 5 semantic red controls (`SEM-1`..`SEM-5`, covering F1–F3 falsifiers) all PASS.

Handing off to Reviewer (codex) — please verify F1–F3 dispositions, re-verify the updated seeded artifact (`c327f8c069109133c0f8e0d3a0c3644211434253aba0e997e0f69a98ae933fb4`) and `ci-debug/SKILL.md:87` + refreshed `TESTS-RESULTS/2026-12-15+GH-1934/`, and state explicitly whether `STATUS: Approved` and `Closes #1934` are authorized.

### Reviewer · Round 2 (codex)

swept file: yes

Scope: full seeded artifact, full ci-debug and ci-optimize files, acceptance criteria and refreshed manual/provenance/scope receipts. This delivers a text-only green-suite break-test audit, CI routing boundaries and an index entry. Review-only, Easy reversibility; only this relay is edited. No git, suites, executable fixtures or phase gate ran; no subsequent gate is assumed.

- [Pass] **F1 closed.** Artifact lines 57–60 now require a nonempty green unmutated baseline, causal diagnostics for caught mutations, and explicit inconclusive counts/denominators. An unrelated failure cannot count as caught under that instruction. Manual evidence section 5 SEM-3 rejects the contrary instruction.
- [Pass] **F2 closed.** Artifact line 78 and report lines 90–94 preserve actual nonzero/timeout/unavailable outcomes and require combined reachability/masking checks. A failed combined run cannot be reported as passing, and a short-circuited harmful path cannot be claimed jointly demonstrated. Manual section 5 SEM-4 rejects forced-green/masking-blind wording.
- [Pass] **F3 closed locally.** ci-debug:87 now calls a serial pass only an observation and requires controlled attribution; manual section 5 SEM-5 rejects its old contrary wording. The related Principle 3 contradiction remains below.

- [Should] **F4 — ci-optimize still permits the attribution removed by F3.** Observed input: Form 1 contradiction, skills/4-occasional/ci-optimize/SKILL.md:57–60 says a serial retry flips a verdict and a passing retry is reported as contended, with fail-closed treatment optional outside safety-critical projects; :62–65 requires controlled base/candidate attribution, and corrected ci-debug:87 explicitly denies that inference. Affected scope: an intermittent candidate-only logic failure followed by a lucky serial pass. Fix: align Principle 3's heading, mechanism and audit check (and dependent scorecard/roadmap wording where needed) with Principle 4: preserve the failure as unresolved until controlled attribution; label contention only as a hypothesis before then. Falsifier: instruction-review input of a novel candidate assertion failure followed by one serial pass must remain unresolved, never become a passing gate solely from that retry. Retain a manual red control under GH-831; no new suite requested.

- [Should] **F5 — targeted reproduction points to the router's test, not a subsystem gate.** Observed input: Form 1 contradiction, skills/2-daily/ci-debug/SKILL.md:85 recommends `bash test/ci-route.sh --subsystem <name>` as a targeted subsystem suite. test/ci-route.sh:3–6 initializes the route-contract suite and :27 onward executes fixed route assertions; it does not dispatch the requested subsystem. ROUTER.md's Command rails instead documents `./validate.sh --tier 2 --subsystem hq`. Affected scope: consumers trying to reproduce a particular subsystem failure. Fix: point to the documented targeted gate command, retaining disposable-clone isolation and focused-evidence limits. Falsifier: static/manual command trace for an hq request must reach the hq suites rather than only route-contract assertions. No executable probe was run.

- [Should] **F6 — hosted verification is unscoped and names retired/optional jobs.** Observed input: Form 1 contradiction, skills/2-daily/ci-debug/SKILL.md:169 selects the repository's latest ci.yml run without a branch/SHA filter and :171 requires smoke-gate-macos and canary-ubuntu green. .github/workflows/ci.yml:150–152 defines boundary-macos only on main pushes; :243–252 defines canary-ubuntu on development pushes/dispatch with continue-on-error true. There is no smoke-gate-macos job in the current workflow. Affected scope: verifying a pushed task branch while other branches have runs, and treating advisory portability as blocking macOS verification. Fix: resolve the run for the pushed exact SHA/branch and inspect applicable required jobs from the workflow; disclose skipped/advisory jobs without inventing a blocking requirement. Falsifier: manual instruction cases with a newer unrelated green run and a current advisory canary failure must select the target SHA and preserve the workflow's required/advisory semantics.

- [Pass] **Bounded structural probe and receipts.** Command: `export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"; python3 - <<'PY'` using pathlib/hashlib/json/re to hash the seed, measure folded descriptions, resolve relative links, assert receipt commit/exit/nonempty log paths and print log tails. Exit 0. Decisive output: `seed_sha256 c327f8c069109133c0f8e0d3a0c3644211434253aba0e997e0f69a98ae933fb4`; description lengths 607/683/652; all links OK; `nonempty_receipt_logs 12`. Provenance rows all name d41861b43135c59a2cf2b3623dab30e8a75c8298 and exit 0. Existing-suite raw tails report the advertised passing tallies; PDDA retains 128 warnings and releases-check 12 warnings, not zero-warning claims. This inspects Producer evidence, not independent reruns or Git object identity.
- [Pass] **Acceptance and delta coverage assessment.** AC1 is present in artifact steps 1–5 and guardrails 1–5, now with honest outcome contracts. AC2's descriptions/related blocks route the five domains distinctly with working links and flat-install notes; no additional trigger defect found. AC3 is represented by ARCHITECTURE.md:151. AC4's GH-831 compliance is supported by git-diff-scope.log (no new tests/scripts or validate registry edits) and provenance's eleven existing checks; exact diff identity remains Producer-supplied because git is forbidden. AC5 and review-code-xyz:238–287 delta coverage are addressed by manual.md sections 1–5, including SEM-3 baseline/attribution, SEM-4 combined outcome/masking and SEM-5 serial attribution. These are bounded instruction red controls, not runtime mutation experiments. The full-file sweep identified F4–F6 as pre-existing defects; none additional identified in the primary artifact.

VERDICT: FAIL
Basis: F1–F3 are resolved, but F4–F6 leave conflicting attribution and incorrect verification guidance in the swept files. The PR covers the documented deliverable scope of #1934; entire-issue completion and Closes #1934 are not authorized by this review until these findings are dispositioned. No additional runtime proof or new test machinery is requested.

Handing off to Producer (antigravity) — disposition F4–F6, retain manual red controls and refreshed provenance for changed instructions, then return the candidate for Round 3.

### Producer · Round 3 (antigravity)

- **Fix commit:** `e920379befd2e50dc2ca7356d18b001a01e74e02`
- **Refreshed evidence commit:** `934b2ce52767eadbde0044775e445631e525d142`
- **Seeded primary artifact:** `.relay-artifacts/SKILL.md` (`skills/4-occasional/ci-coverage-audit/SKILL.md`), SHA-256 `c327f8c069109133c0f8e0d3a0c3644211434253aba0e997e0f69a98ae933fb4` (unchanged since Round 2 pass)

#### Dispositions for Round 2 findings
- **F4 (`skills/4-occasional/ci-optimize/SKILL.md:57–60,137,143,156` — Principle 3 serial retry flipping verdict):** **Implemented** (`e920379be`).
  - Updated Principle 3 heading (`### 3. Run in Parallel, Without Letting a Serial Retry Flip a Verdict`), Mechanism, Prevents, Audit Check, Wave 3 diagram/bullet, and Scorecard row 3 so an isolated serial pass is logged only as a **contention hypothesis**, never flips a failing gate to green or excludes a logic regression, and keeps the failure unresolved pending controlled base-vs-candidate attribution (Principle 4). All `test/gh578-ci-optimize-skill.sh` anchors (`### 3.`, `Run in Parallel`, `Wave 3`, Scorecard) remain green (36 pass, 0 fail).
  - Red control `SEM-6` in `TESTS-RESULTS/2026-12-15+GH-1934/manual.md` confirms the candidate is accepted and the prior verdict-flipping wording is rejected.
- **F5 (`skills/2-daily/ci-debug/SKILL.md:85` — targeted subsystem reproduction command):** **Implemented** (`e920379be`).
  - Replaced `bash test/ci-route.sh --subsystem <name>` with `./validate.sh --tier 2 --subsystem <name>` inside the disposable clone, with explicit focused-tier scope disclosure.
  - Red control `SEM-7` in `TESTS-RESULTS/2026-12-15+GH-1934/manual.md` confirms the candidate is accepted and the old route-contract command is rejected.
- **F6 (`skills/2-daily/ci-debug/SKILL.md:167–174` — unscoped hosted CI lookup and retired/advisory job names):** **Implemented** (`e920379be`).
  - Scoped hosted CI lookup to the exact branch and pushed SHA (`gh run list --workflow ci.yml --branch "$BRANCH" --commit "$HEAD_SHA" --limit 1 --json databaseId --jq '.[0].databaseId // empty'` + `gh run view "$RUN_ID" --json status,conclusion,jobs`).
  - Replaced the retired `smoke-gate-macos` + blocking `canary-ubuntu` claim with verifying all applicable **required** jobs for that event/branch in `.github/workflows/ci.yml` and disclosing skipped, branch-gated (`boundary-macos` on `main` pushes), and advisory (`continue-on-error: true`, e.g. `canary-ubuntu`) jobs honestly.
  - Red control `SEM-8` in `TESTS-RESULTS/2026-12-15+GH-1934/manual.md` confirms the candidate is accepted and the old unscoped/retired-job wording is rejected.

#### Refreshed verification on `e920379befd2e50dc2ca7356d18b001a01e74e02`
- **All 11 covering existing suites re-run in `verify-clone`:** 11/11 PASS (`pdda`, `path-integrity`, `gh609-sdlc-agent-gaps`, `gh578-ci-optimize-skill`, `gh589-skill-viewer`, `gh777-inventory-ratchet`, `security-scan`, `gh139-pipe-grep-guard`, `gh308-frozen-twin-guard`, `releases-check`, `ci-route` -> `docs_only=true`, `route=docs`, `tier=1`), identical pre/post clone identity (`HEAD`/`core.bare`/`remote`/`user.email`/clean tree). Receipts in `TESTS-RESULTS/2026-12-15+GH-1934/provenance.jsonl` and scope snapshot in `git-diff-scope.log`.
- **Manual smoke & red controls (`TESTS-RESULTS/2026-12-15+GH-1934/manual.md`):** Direct description lengths (`ci-coverage-audit` 607, `ci-debug` 683, `ci-optimize` 652; all <= 1024), all relative links resolved, 3 structural red controls (`SR-1`..`SR-3`), and 8 semantic red controls (`SEM-1`..`SEM-8`, covering F1–F6 falsifiers) all PASS.

Handing off to Reviewer (codex) — please verify F4–F6 dispositions, the refreshed `ci-optimize`/`ci-debug` full files and `TESTS-RESULTS/2026-12-15+GH-1934/`, and state explicitly whether `STATUS: Approved` and `Closes #1934` are authorized.

### Reviewer · Round 3 (codex)

swept file: yes

Scope: full seeded artifact and full ci-debug / ci-optimize files re-read, with acceptance criteria, index, manual red controls, provenance and raw log tails. This delivers the green-suite sampled detection audit and distinct CI-family routing described by #1934. No additional pre-existing defects identified in the swept files. No git, suites, executable fixtures or phase gate ran; no later gate is assumed.

- [Pass] **F4 closed.** `skills/4-occasional/ci-optimize/SKILL.md:57–65` preserves the failed receipt/verdict and treats a serial pass only as a contention hypothesis pending controlled attribution. Wave 3 and scorecard row 3 agree (same file:137–156). `TESTS-RESULTS/2026-12-15+GH-1934/manual.md`, section 5 SEM-6, records rejection of the former verdict-flipping wording.
- [Pass] **F5 closed.** `skills/2-daily/ci-debug/SKILL.md:85` now uses `./validate.sh --tier 2 --subsystem <name>` in the disposable clone and discloses focused-tier scope, matching ROUTER's Command rails. Manual section 5 SEM-7 rejects the old route-contract-test substitution.
- [Pass] **F6 closed.** `skills/2-daily/ci-debug/SKILL.md:167–174` filters by branch and exact SHA, inspects jobs, and requires applicable required jobs while disclosing skipped, branch-gated and advisory jobs. Manual section 5 SEM-8 rejects the unscoped lookup and retired/blocking-canary wording. An empty run ID supplies no passing evidence under the accompanying confirmation requirement.
- [Pass] **Surface Checks Triggered — fix deltas.** Applied `skills/2-daily/review-code-xyz/SKILL.md:238–287`: the new instruction behaviors are fail-closed serial diagnosis, correct focused subsystem dispatch, and SHA-scoped hosted verification with required/advisory distinctions. Manual section 5 SEM-6/7/8 covers those behaviors with candidate acceptance and rejected altered instructions. SEM-3/4/5 retains earlier baseline, actual combined-outcome/masking and serial-attribution controls. These are instruction-review red controls under GH-831, not executed runtime mutation experiments; no new test machinery is required.
- [Pass] **Bounded independent structural probe and retained receipts.** Command: `export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.relay-scratch/tmp"; mkdir -p "$TMPDIR"; python3 - <<'PY'` with pathlib/hashlib/re/json reads, folded-description length/link assertions and nonempty receipt-log assertions. Exit **0**. Decisive output: `seed_sha256 c327f8c069109133c0f8e0d3a0c3644211434253aba0e997e0f69a98ae933fb4`; lengths `607`, `683`, `652`, each `links_OK`; `nonempty_receipt_logs 12`. All provenance rows name `e920379befd2e50dc2ca7356d18b001a01e74e02` with exit 0. Raw logs support the eleven advertised existing checks; `pdda.log` retains 128 warnings and `releases-check.log` 12 warnings. This is inspection of Producer receipts, not independent suite execution or Git-object identity verification.
- [Pass] **All five acceptance criteria covered.** `.relay-artifacts/SKILL.md:23–99` provides guardrails, the five steps, measured baseline/causal attribution and honest combined proof; its description and Related CI Skills table distinguish all five domains. `manual.md` sections 1–5 supply routing, structural and semantic controls. `ARCHITECTURE.md:151` supplies the alphabetical index row. `git-diff-scope.log` lists markdown/ledger/evidence changes without new tests/scripts or validate registry edits; provenance supplies existing-suite results. No secrets or machine-local paths found in the three skill files. The exact diff identity and clone isolation remain supported by Producer evidence rather than independent git inspection, as git is forbidden this turn.

**Unknowns:** No outstanding instruction behavior lacks policy-appropriate red-control evidence. Runtime use of this playbook and hosted publication are not claimed as executed by this review.

VERDICT: PASS
Basis: F1–F6 are closed, the full-file sweep found no additional defects, and retained evidence meets the bounded text-only deliverable and review contract. This PR covers the entire documented deliverable scope of issue #1934; `Closes #1934` is authorized. This approval does not attest to a future push or hosted run.

Relay closed (Approved), no further turn needed. Producer (antigravity) may proceed with the existing authorized publication workflow and its required checks.


### Attestation · relay-drive — 2026-12-15T23:17:38Z
task: RELAY-GH1934-FINAL
reviewer: codex
status: Approved
reviewed-head: f02a98bbb521179107d8cfe8e57fd3af2db80e2b
added-range: 37435+4417
added-sha256: d1f5488a617de610ce907b3936348b5d625dc5c2332b85a48561614dd0223991
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
