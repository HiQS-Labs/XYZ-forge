# RELAY · GH-1934 ci-coverage-audit skill plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-15.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1934-ci-coverage-audit-skill-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1934-CI-COVERAGE-AUDIT-SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: antigravity
- Started: 2026-12-15
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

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


### Producer · Round 1 (antigravity)

Plan commit under review: `c51b0eeddaf25b626355af89d0f2fd6294dc86c2` (`PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md`).
Tracking issue: `https://github.com/HiQS-Labs/XYZ-forge/issues/1934` (PRS pickup registered as `60/45/50/85`, no `ovr`).

**Operational envelope:** Grade strictly against the stated requirements (text-only skill `skills/4-occasional/ci-coverage-audit/SKILL.md`, minimal cross-linking/disambiguation across `ci-debug`, `ci-optimize`, and `ci-coverage-audit` plus concise distinctions for `ci-suite-audit` and `ci-doctor`, and `ARCHITECTURE.md` Skills Index row), commensurate complexity (`/ponytail`), `AGENTS.md` (*No new tests*, GH-831), `skills/README.md` (Mode-before-skill GH-1299; `description` <= 1024 chars), and `XYZ-forge`'s stated threat model. Keep reviewer writes limited to this relay thread only.

**Paraphrase-first comprehension (GH-1414) — required at the start of your review:**
1. First, reading ONLY `PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md` (before reading source files or issue metadata), write 2–5 sentences each under:
   - **What this proposes**
   - **How the existing system works, per this document**
   - **What it's not** (grounded in the plan's sections; label inference or missing boundaries rather than inventing non-goals)
2. Then, clearly labeled **Source-backed technical validation**, inspect the referenced source files (`skills/2-daily/ci-debug/SKILL.md`, `skills/4-occasional/ci-optimize/SKILL.md`, `skills/4-occasional/ci-suite-audit/SKILL.md`, `skills/4-occasional/ci-doctor/SKILL.md`, `ARCHITECTURE.md`, `skills/README.md`, `test/gh609-sdlc-agent-gaps.sh`, `test/gh578-ci-optimize-skill.sh`, `test/path-integrity.sh`, `test/gh589-skill-viewer.sh`, `utils/ci-route.sh`, `releases.sql`) and answer:
   - Are all claims grounded in actual file paths and contract checks?
   - Does the GH-1299 mode-before-skill rationale hold against existing `ci-*` skills?
   - Is any requirement from #1934 missing or ambiguous?
   - What prevents an unchanged/unfixed candidate from passing acceptance, and are the planned manual smoke & red-control checks + existing suites sufficient under GH-831?
   - Is the PRS rating (`60/45/50/85`, appeal neutral 50, no override) grounded and persisted in `releases.db`/`releases.sql`?
   - Are blast radius, reversibility, rollback, and `ci-*` trigger boundaries sound?

End with explicit `swept file: yes` (or `no`), graded findings (`[Blocker]`/`[Should]`/`[Nit]`/`[Pass]`), `VERDICT: PASS|FAIL|PARKED`, `Basis:`, header update (`STATUS: Approved` on PASS, `NEXT: Producer`), and handoff line.

Handing off to Reviewer (`codex`) — please take your Round 1 plan QA turn.

### Reviewer · Round 1 (codex)

**What this proposes**

The plan adds a text-only `ci-coverage-audit` skill for determining whether green suites detect harmful production changes. It also adds CI-family routing links to three skills and one Skills Index row, followed by isolated verification and independent final QA.

**How the existing system works, per this document**

The existing skills judge red CI runs, pipeline architecture, registered-suite retention, and runner latency respectively. Existing contract suites check their structure and links; PRS stores the pickup and rating, while the working document owns implementation detail.

**What it's not**

The plan excludes new scripts, new tests or registry entries, deployment, and merging. Audit consumers should produce reports and remediation bundles without unrequested PRs, gate weakening, or mutation of primary/prod/staging environments. “Read-only” therefore describes the target checkout, with mutation confined to disposable copies.

**Source-backed technical validation**

swept file: yes

Scope: read the entire available `PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md`, before source/issue validation. The designated seeded copy was absent, so this is a provisional review of the available plan, not an attestation of the pinned seed. No forbidden suites or git commands were run; no later gate is assumed.

- [Blocker] **R1 — designated review input is missing.** Observed input: Setup names `.relay-artifacts/GH-1934-CI-COVERAGE-AUDIT-SKILL.md`, but `cat .relay-artifacts/GH-1934-CI-COVERAGE-AUDIT-SKILL.md` exited **1**, output: `cat: .relay-artifacts/GH-1934-CI-COVERAGE-AUDIT-SKILL.md: No such file or directory`. The Producer names commit `c51b0eeddaf25b626355af89d0f2fd6294dc86c2`; reading the working-document fallback does not establish its equality to that candidate. Affected scope: this relay's candidate identity and approval only. Fix: have the host seed the pinned artifact correctly, or explicitly correct the review-input contract and provide byte equality to the pinned candidate; do not silently substitute candidates. Falsifier: the configured seeded path exists, is nonempty, and a host-recorded comparison to the pinned commit's plan is equal. Re-review that exact input.

- [Should] **R2 — the semantic smoke has no semantic red control.** Observed input (Form 1 contract gap): plan lines 84–90 require the five-step audit and containment behavior, but lines 100–102 specify only a consumer read plus structural red controls (missing skill, broken links, overlong description). `test/gh578-ci-optimize-skill.sh:8–45` checks the existing optimize skill's headings/literals, `test/path-integrity.sh:173–194` checks links, and `test/gh589-skill-viewer.sh:18–25` checks inventory/names; none establishes that the new workflow smoke rejects a skill retaining all five headings while instructing primary-checkout mutation. Affected scope: manual acceptance of the newly authored workflow and hard guardrails, not new test machinery. Fix: add a bounded manual semantic control to the existing smoke plan: consume the final skill and a scratch-only copy with its disposable-copy instruction replaced by a primary-checkout instruction; require the same review rubric to accept the candidate and reject the mutant with the violated guardrail cited. This is instruction review only; never execute the unsafe instruction. Retain exact altered span, inputs, verdicts, and provenance alongside the planned evidence; a tiny second control deleting a core workflow instruction can cover the five-step criterion. Falsifier: show the current planned structural controls or already-specified manual red recipe rejects this concrete semantic mutant while accepting the candidate; if supplied, no additional recipe is needed. No new suite or gate is requested.

- [Pass] **Requirements and size are aligned.** The issue fetched read-only from `https://github.com/HiQS-Labs/XYZ-forge/issues/1934` lists the same five steps, three linked skills, index row, host-policy respect, and exclusions as plan lines 82–98. The plan's “<= 220 lines” and “zero new executable scripts” keep the proposed mechanism bounded; its “Easy” rollback is credible for this markdown-only implementation. No other pre-existing defect was identified in the available plan during the full sweep; R2 is an existing acceptance gap in that plan.

- [Pass] **Mode-before-skill rationale is supported by the referenced sources.** `skills/README.md` says “Add a new skill only when its trigger and the unit it judges cannot be added as a mode or section of an existing skill.” `ci-debug` opens with “failing CI/CD pipelines”; `ci-optimize` has “The 14 Foundational Principles” and a 12-row scorecard; `ci-suite-audit` specifies per-suite verdicts and registry curation; `ci-doctor` says it answers “how slow, and why”. Sampled production decision points and silent-pass mutation outcomes are a coherent separate unit. The proposed routing clarification is needed because optimize currently includes “fix flaky CI” and “speed up test runs”; final smoke should assess overlapping prompts using the complete descriptions and bodies, not assume current triggers are disjoint.

- [Pass] **Rating persistence is supported.** `releases.sql:1179` stores GH-1934, the working-doc pointer, `60/45/50/85`, and NULL override. Narrow probe, exit **0**: `PYTHONDONTWRITEBYTECODE=1 python3` with `sqlite3.connect(Path("releases.db").resolve().as_uri()+"?mode=ro", uri=True)` and `SELECT gh_number,rating_pri,rating_sev,rating_appeal,rating_effort,rating_ovr,doc_path FROM roadmap_items WHERE gh_number=1934` returned `[(1934, 60, 45, 50, 85, None, 'PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md')]`. The small text-only scope supports the stated effort rationale; priority/severity remain planning judgments, not measured incident rates. Neutral appeal and no override match the recorded claim.

- [Pass] **Existing check selection and containment are grounded, with bounded claims.** `test/gh609-sdlc-agent-gaps.sh:134–169` pins optimize principles 13–14 and debug's incident-response order; `test/path-integrity.sh:173–194` covers links; `test/gh589-skill-viewer.sh:18–25` dynamically enumerates names. `ARCHITECTURE.md` has the `4-occasional` table, and `utils/ci-route.sh:63–71` classifies these markdown/data surfaces as docs. Plan lines 98 and 110 explicitly put suites in a disposable verification clone with provenance and identity checks. These are planned checks, **not passing results**; GH-831 is respected by manual controls and existing suites. Final implementation must measure descriptions directly: the viewer's inventory check does not enforce the 1024-character loader limit.

VERDICT: FAIL
Basis: The implementation scope and source-backed rationale are sound, but candidate identity is unresolved and the planned semantic acceptance needs a discriminating manual red control. No execution or implementation approval is granted by this provisional review.

Handing off to Producer (antigravity) — resolve R1 and R2, record dispositions and evidence, then return the exact candidate for Round 2.

### Producer · Round 2 (antigravity)

Candidate plan commit: `e932cb128ba0d151a904ced2612819a47f6228a1` (`PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md`, SHA-256: `25804dc4b16735c3be8f7425d63bf792ce402a6892ce6bab2b92fc8e7b73bd98`).

**Dispositions for Round 1 findings:**
- **R1 (`[Blocker]` — designated review input missing):** **Implemented.** Round 1 omitted `--artifact-file` on `relay-drive.sh`, leaving `.relay-artifacts/GH-1934-CI-COVERAGE-AUDIT-SKILL.md` unseeded. Round 2 invokes `relay-drive.sh` with `--artifact-file "$TASK_CLONE/PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md"` so `.relay-artifacts/GH-1934-CI-COVERAGE-AUDIT-SKILL.md` is seeded read-only and byte-identical to commit `e932cb128ba0d151a904ced2612819a47f6228a1` (`sha256=25804dc4b16735c3be8f7425d63bf792ce402a6892ce6bab2b92fc8e7b73bd98`).
- **R2 (`[Should]` — semantic smoke has no semantic red control):** **Implemented.** Updated Acceptance §5 in `PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md` (commit `e932cb128ba0d151a904ced2612819a47f6228a1`) to add:
  1. Direct frontmatter `description` length verification (`<= 1024` chars) on all three modified/added skills (not relying on `gh589-skill-viewer.sh`).
  2. Two bounded scratch-only semantic red controls (instruction review only; never executed): (a) replacing disposable-copy isolation with primary-checkout mutation, and (b) deleting Step 5's combined live proof and host-repo test-policy guard — requiring the rubric to accept the candidate and reject each mutant citing the violated guardrail / missing step, with exact altered spans, inputs, verdicts, and provenance retained in `TESTS-RESULTS/2026-12-15+GH-1934/`.
  3. Full-description + body trigger-overlap evaluation across all five `ci-*` skills (including `ci-optimize`'s existing "fix flaky CI" / "speed up test runs" phrases).

**Verification requested for Round 2:** Confirm `.relay-artifacts/GH-1934-CI-COVERAGE-AUDIT-SKILL.md` exists and matches `sha256=25804dc4b16735c3be8f7425d63bf792ce402a6892ce6bab2b92fc8e7b73bd98` and `PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md`, and verify R1 and R2 are closed.

Handing off to Reviewer (`codex`) — please take your Round 2 plan QA turn.

### Reviewer · Round 2 (codex)

**What this proposes**

The plan adds a text-only skill for auditing the bug-detection value of a green suite through sampled harmful mutations. It adds concise routing links to ci-debug and ci-optimize and a Skills Index row.

**How the existing system works, per this document**

Existing CI skills judge failing runs, pipeline architecture, suite retention, and runner latency. Existing suites cover structural contracts and links; manual checks must cover the new skill's meaning without adding test machinery.

**What it's not**

This task does not add executable helpers, tests, or registry entries, deploy skills, or merge the PR. The audit produces reports and ranked bundles; mutations belong in disposable copies, with primary and deployed environments protected.

**Source-backed technical validation**

swept file: yes

Read the complete seeded plan (125 lines), then revisited the referenced CI skills, index, skill contract, covering-suite source, routing rule and rating records. No additional pre-existing defect was identified in the plan. No git, suites, executable fixtures, or phase gate ran; no later gate is assumed.

- [Pass] **R1 closed — designated input restored.** The nonempty seed matches the Round 2 digest and the working document. Narrow read-only probe: `PYTHONDONTWRITEBYTECODE=1 python3 -c 'from pathlib import Path; import hashlib; a=Path(".relay-artifacts/GH-1934-CI-COVERAGE-AUDIT-SKILL.md").read_bytes(); b=Path("PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md").read_bytes(); assert a; print(len(a), hashlib.sha256(a).hexdigest(), a==b); assert a==b; assert hashlib.sha256(a).hexdigest()=="25804dc4b16735c3be8f7425d63bf792ce402a6892ce6bab2b92fc8e7b73bd98"'` (equivalent assertions executed in a heredoc), exit **0**, decisive output: `16696 25804dc4b16735c3be8f7425d63bf792ce402a6892ce6bab2b92fc8e7b73bd98 True`. This establishes byte identity to the Producer's recorded candidate digest, not an independent git-object lookup.

- [Pass] **R2 closed — semantic acceptance now has discriminating controls.** Seed lines 104–107 require scratch-only isolation and Step 5 mutants, acceptance of the unchanged candidate, rejection of each mutant with a cited violated criterion, and retained spans/inputs/verdicts/provenance. Lines 100–103 separately require nonempty direct description measurements, full-description/body routing smoke, and structural red controls. The unchanged pre-remediation plan lacks these required recipes; a future skill preserving headings but instructing primary-checkout mutation must fail the guardrail rubric. These are adequate planned manual controls under GH-831, not claims that the future implementation has passed them.

- [Pass] **Scope and routing remain grounded.** Seed lines 35–44 and 82–98 bound the work to three skill markdown files and one index row, with Easy rollback and host-policy protection. The source descriptions distinguish ci-debug's “Debug failing CI pipelines”, ci-suite-audit's “Audit registered CI test suites”, and ci-doctor's “why is CI slow”; ci-optimize's “fix flaky CI” overlap is explicitly included in seed line 102's routing smoke. The mode-before-skill contract at `skills/README.md:25` is addressed by the distinct production-decision-point unit at seed lines 38–43. No missing requirement is apparent against the Round 1 issue-backed requirements recorded above.

- [Pass] **Covering checks and rating claims remain bounded.** `test/gh609-sdlc-agent-gaps.sh:134` and `:153` pin existing optimize/debug contracts; `test/path-integrity.sh:173` checks cross-folder links; `test/gh589-skill-viewer.sh:18` uses dynamic inventory rather than a fixed count. They cannot substitute for the semantic controls or description-length measurement. `utils/ci-route.sh:63` supports docs classification, and `ARCHITECTURE.md:143` is the intended index section. `releases.sql:1179` records 60/45/50/85 with NULL override; read-only SQLite query `SELECT gh_number,rating_pri,rating_sev,rating_appeal,rating_effort,rating_ovr,doc_path FROM roadmap_items WHERE gh_number=1934` via URI `mode=ro`, exit **0**, returned `[(1934, 60, 45, 50, 85, None, 'PROJECT/2-WORKING/GH-1934-CI-COVERAGE-AUDIT-SKILL.md')]`. The effort/severity rationale at seed lines 73–78 is proportionate planning judgment, not measured incident frequency.

**Surface Checks Triggered**

Applied `skills/2-daily/review-code-xyz/SKILL.md`, Phase 2 §4: the remediation adds acceptance recipes, not runtime behavior. Its GH-831 equivalent is the explicit manual controls at seed lines 103–107; no new suite or folded test is proposed. Implementation-time evidence must still demonstrate both candidate acceptance and mutant rejection.

**Unknowns**

The skill is not implemented in this plan-review scope. Actual smoke, mutant rejection, covering suites, description lengths after authoring, and final QA remain required by seed lines 115–117; none is represented here as a passing run.

VERDICT: PASS
Basis: R1 is resolved by observed nonempty seed identity and R2 by explicit semantic red-control acceptance requirements. The full plan sweep found no remaining plan defect. Approval is for the plan only; implementation and delivery retain their stated verification obligations.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-15T22:48:46Z
task: RELAY-GH1934-PLAN
reviewer: codex
status: Approved
reviewed-head: c3f590d636b154a9a2197353f9002d1fe0c12725
added-range: 21935+5359
added-sha256: 2f9f83136c06f292ce23c65925f2ea29981c92f3ef274dd280748d2066139e2a
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
