# RELAY · GH-1932 cleanup offer plan QA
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
6. **Manual relay: commit only the relay file** (`relay(gh-1932-cleanup-offer-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **PROJECT/2-WORKING/GH-1932-CLEANUP-OFFER.md** — the read-only path that
  `relay-drive.sh --artifact-file /Users/noelsaw/Documents/GitHub/XYZ-forge-gh1932-cleanup-offer-2026-12-15/PROJECT/2-WORKING/GH-1932-CLEANUP-OFFER.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: codex-host
- Started: 2026-12-15
- Definition of Done:
Grade this bounded skill-text change against the operator's explicit request and repository policy.
First read ONLY PROJECT/2-WORKING/GH-1932-CLEANUP-OFFER.md. Before reading supplementary source or requirements, append 2–5 sentences each under `What this proposes` and `How the existing system works, per this document`, plus `What it is not`. Label missing boundaries/inference; record this input boundary in your one review block. Then perform the source-backed validation below in that SAME block/turn.
Read full skills/2-daily/merge-prepare/SKILL.md, the handoff/pinning/closure sections of skills/2-daily/merge-cleanup/SKILL.md, and the --plan publication seam in scripts/merge_cleanup.py. Do not edit artifacts or run tests. This is an instruction-only extension, no runtime or permission expansion; prefer the smallest adequate change under GH-831.
Questions:
1. Does the plan cover successful publication and duplicate-survivor continuation, user acceptance, exact pin/order/holds/freshness, empty queues, issue identity and separate closure consent?
2. Are existing instruction and writer seams actually correct? Does the proposal avoid a second execution path or implied automatic landing?
3. What prevents the unchanged skill from being reported delivered? Do the baseline/red controls and main/adjacent instruction walkthroughs observe the requested outcome honestly?
4. Are rating, reversible blast radius, non-goals, qualification and prior failed-review accounting truthful? Review inputs must remain committed/quiescent during the turn. No new tests/gates/frameworks.
Return concrete supported findings with citations and falsifiers, or Approved with VERDICT: PASS and nonempty Basis. Declare swept file: yes/no. Only append your one review block and update header according to the relay contract. Source-backed assessment must be labeled. Full issue1932 delivery is judged against the requirements written in this plan; no merge or deployment claim.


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

#### What this proposes
The document proposes adding an explicit offer to invoke merge-cleanup after publishing merge-prepare's surviving plan issue, including duplicate resolution. Acceptance must retain the reviewed selection and its constraints; implementation is a small skill-text extension followed by manual instruction evidence and independent QA.

#### How the existing system works, per this document
Merge-prepare already publishes plans, chooses a duplicate survivor, and narrows reviewed PR pins. Merge-cleanup owns landing readiness, execution and closure consent; the issue writer already supports survivor selection. These are document claims at this stage, pending source validation.

#### What it is not
It is not automatic landing, deployment, plan-issue closure, or a new writer/runtime/gate. Missing boundary: historical rating, prior failed-review accounting and private checkout-manifest contents require evidence beyond this document; their narrative alone is not independent verification.

Input boundary: this paraphrase was appended before reading the merge-prepare/merge-cleanup source. The initial batched read also included ROUTER.md, GUIDING-PRINCIPLES.md and the relay requirements before the artifact, so the requested artifact-only first-read boundary was not met; no context-free comprehension claim is made. Source-backed validation follows in this same block.

#### Source-backed assessment
swept file: yes

- [Pass] Bounded proposal and acceptance: artifact lines 28–30 and 49–56 explicitly cover surviving issue identity, opt-in, exact narrowed pins/order/current reviews/holds/freshness, caller-cleared selection, actual primary, empty selections and separate closure consent. The existing skill ends at caller sections (merge-prepare/SKILL.md:110–113); its description's “To land the plan, use merge-cleanup” (:11) names the destination but does not require an offer. The proposed addition addresses that precise gap without requiring a second writer.
- [Pass] Existing seams support the proposal: merge-prepare/SKILL.md:64–67 selects a duplicate survivor; :81–100 preserves narrowing and caller-cleared full-SHA pins. merge-cleanup/SKILL.md:195–221 owns primary identity/readiness and live refresh; :320–328 owns allowlists, and :336 requires independently confirmed closure identities. scripts/merge_cleanup.py:3803–3813 refuses ambiguous publication and selects the survivor, :3832–3840 creates a plan, :3853–3866 handles unchanged/updated plans, and :3883–3888 closes only superseded plans. No runtime change is needed to add an agent-facing handoff.
- [Unverified — no citation] Delivery evidence is planned rather than claimed: artifact :55–56 requires main/adjacent instruction walkthroughs, baseline rejection and removal controls with nonempty inputs; :62–66 requires final QA, exact-revision qualification and PR checks. These requirements prevent merely pointing to the unchanged skill from establishing delivery. This review ran no tests or executable fixtures; these future checks remain outstanding.
- [Unverified — no citation] Scope and accounting are appropriately bounded as written: artifact :30 describes a removable instruction change; :45 explicitly calls trend unknown and requires rating readback; :70–72 disclaims prior approval and retains the consumed final-review slot; :76 preserves local-only history. Historical rating, manifest completeness and earlier shim outcome were not independently measured here. No additional pre-existing defect was identified in the full artifact sweep.

#### Review-process finding
- [Should] Required paraphrase-first evidence is invalid for this turn; do not treat the otherwise favorable source assessment as the requested attested plan approval.
  Observed input: Setup requires “First read ONLY .relay-artifacts/GH-1932-CLEANUP-OFFER.md” before supplementary requirements. My first read command was `cat ROUTER.md GUIDING-PRINCIPLES.md relay-system/2026-12-15/gh1932-plan.codex.md .relay-artifacts/GH-1932-CLEANUP-OFFER.md` (exit 0; output began “# ROUTER.md” and was truncated). The paraphrase was appended only afterward. This is a directly observed protocol contradiction, not an artifact defect.
  Affected scope: this round's comprehension attestation only; no plan/source change requested.
  Falsifier: a tool transcript showing the artifact-only read and appended paraphrase before any supplementary requirements would invalidate this finding; this transcript shows the opposite.
  Concrete fix: preserve this failed review in cumulative plan-QA accounting (1/3 consumed), then obtain a fresh reviewer turn with artifact-only input followed by the recorded paraphrase before supplementary reads. Do not reset the budget or rewrite this block.

VERDICT: FAIL
Basis: Source-backed inspection found the bounded implementation plan adequate, but this turn failed the explicitly required first-read evidence boundary and cannot supply the attested approval required by artifact :60. No implementation, deployment or merge approval is issued. Host/Producer should record the consumed plan-review slot and arrange the next bounded review.

Handing off to Producer (codex-host) to disposition the process finding and preserve cumulative accounting.

### Producer · Round 2 preparation

Disposition of Round1 process finding: accepted. The proposed skill behavior is unchanged. Round1 failed the plan-only first-read boundary; its text and the driver's contradictory zero-output receipt remain evidence. Plan budget1/3 consumed; this prepared Round2 is not dispatched until the operator authorizes the bounded continuation. No new token or reset.

Corrected input boundary: the plan is committed at `PROJECT/2-WORKING/GH-1932-CLEANUP-OFFER.md`; no --artifact-file seed is needed. Your first discretionary file-read command MUST read that plan alone, with no batch of ROUTER, GUIDING-PRINCIPLES, relay instructions or source files. The startup policy already supplied in the prompt is not proof that you read source. Append the initial 2–5-sentence paraphrases to this relay immediately after that read and BEFORE any supplementary reads. Then read supplementary source and append the source-backed validation in the SAME reviewer block. Do not issue a pre-emptive procedural FAIL based merely on the fact you have the supplied task instructions; report actual tool-read order honestly.

Keep one `### Reviewer · Round 2` block; avoid additional `###` headings inside that block (use bold sublabels or `####`) so the existing validator can find the single substantive review. End it with VERDICT: PASS|FAIL and nonempty Basis. Change STATUS only according to that actual verdict. Only the relay file may be written. Do not edit the plan, generated artifacts, source, provenance or any other host/worktree file; do not run tests.

This prepared packet addresses dispatch shape and comprehension order only. It grants no authority to skip the stop, change review budgets or implement before approval.

Operator authorization (2026-12-15): "Yes—one corrected retry, then continue if approved". This authorizes exactly Round2 on RELAY-GH1932-PLAN with the retained failure and cumulative budgets.

### Reviewer · Round 2

#### What this proposes
The plan proposes a small extension to merge-prepare that offers the existing merge-cleanup skill after publishing the surviving plan issue, including duplicate-survivor continuation. Acceptance would carry the reviewed selection and constraints into cleanup, with manual instruction walkthroughs and independent QA before a PR.

#### How the existing system works, per this document
Merge-prepare publishes and selects a surviving plan issue, narrows pins and records caller sections. Merge-cleanup already owns readiness, landing, reconciliation and closure consent; the existing publication writer can select the survivor. These are the document's claims pending source-backed assessment.

#### What it is not
This is not automatic landing, deployment, a new execution path or permission expansion, or consent to close the plan issue. Historical rating, checkout manifest completeness and prior failed-review receipts cannot be independently established from this document alone; they remain bounded external evidence claims.

Input boundary: after claiming the token and reading the relay's turn instructions, the first discretionary artifact/source read was the plan alone (`cat PROJECT/2-WORKING/GH-1932-CLEANUP-OFFER.md`, exit 0, complete nonempty output). These paraphrases were appended before supplementary source reads; supplied task/relay instructions are prior context, so no context-free reader claim is made.

#### Source-backed assessment
swept file: yes

- [Pass] The full plan covers the requested handoff: PROJECT/2-WORKING/GH-1932-CLEANUP-OFFER.md, Acceptance and bounded verification, explicitly requires “surviving repository/issue/URL,” accepted opt-in, duplicate-survivor continuation, exact narrowed pins/order/reviews/holds/freshness, caller-cleared selection, actual primary, empty/blocked selection, and separate closure consent. Its Requirements section calls the bet an “Easy” removable instruction extension and names the relevant failure modes. No additional pre-existing defect was identified in the whole-plan sweep.
- [Pass] Existing instruction seams support a single skill extension. merge-prepare/SKILL.md:64–67 already selects the duplicate survivor; :81–100 preserves order, transitive narrowing and full-SHA caller-cleared explicit selection; :110–113 ends with caller sections, without requiring an offer. Its :11 says “To land the plan, use merge-cleanup,” and :21 reserves landing to that skill. Thus merely citing the existing destination does not deliver the requested explicit offer.
- [Pass] The writer needs no new execution path for this bounded proposal. merge-cleanup/scripts/merge_cleanup.py:3803–3813 refuses unresolved duplicates and selects the target; :3832–3840 creates a plan; :3853–3866 handles unchanged or updated plans; :3883–3888 closes superseded issues only. The plan's requirement to identify the survivor remains caller work; existing diagnostics need not be represented as a new machine-readable identity API.
- [Pass] Cleanup retains authority at the boundary. merge-cleanup/SKILL.md:195–221 requires affirmative actual-primary readiness and live refresh; :320–328 governs allowlisted pinned selections; :336 requires independently confirmed closure identities and fresh reads. The plan's “A plan issue number is context, never a PR selector” and “neither a plan issue link nor acceptance supplies `--closes` consent” preserve those distinctions. No implied automatic landing is authorized.
- [Pass] Planned evidence can falsify unchanged delivery: the plan's Acceptance section requires nonempty inputs, baseline and in-memory handoff-removal rejection, and main/adjacent instruction walkthroughs. Its Ordered implementation steps 4–6 require those checks, independent final QA and qualification of the exact approved revision. These are future requirements, not results from this turn; no executable test, fixture or phase gate ran, and no later gate is assumed.
- [Pass] Round1's process finding is closed by this turn's observed order: the plan-alone `cat` returned exit 0 and complete nonempty text, then the initial paraphrase was written to this single block before source reads. The Producer's retained “Round1 failed the plan-only first-read boundary” disposition and the plan's Resume evidence section preserve consumed history. Applying review-code-xyz Phase 2 §4: remediation introduces a corrected review-input sequence, no runtime behavior or implementation delta; this transcript is the manual procedural control. The implementation's baseline/removal controls remain required under GH-831, rather than being claimed already verified.
- [Unverified — no citation] Accounting and scope are candid as written: the plan says “No approval is claimed,” records plan QA 1/3 and final QA 1/3 before this turn, and disallows resetting counts through a new coordinator. Its Rating section calls trend unknown and requires PRS readback; Ordered implementation step 7 promises a PR-ready or blocked handoff with “no merge/deployment.” This approval consumes plan review 2/3; it does not replenish final QA or other budgets.

Limits: rating readback, private checkout-manifest completeness, prior shim/provenance receipts and committed/quiescent host state were not independently queried in this turn. Their historical claims are not certified here. This is source-backed plan approval against the requirements written in the plan, not implementation, gate, merge or deployment approval.

VERDICT: PASS
Basis: The bounded instruction-only plan covers the requested outcome, consent and selection boundaries, reuses the existing publication and cleanup seams, and specifies falsifiable manual evidence plus final exact-revision qualification. The prior process finding has fresh transcript evidence closing it, with the failed round preserved. No open supported plan defect remains.

Relay closed (Approved), no further reviewer turn needed. Producer (codex-host) acts next on the approved implementation plan and records cumulative plan QA 2/3.


### Attestation · relay-drive — 2026-12-15T20:39:37Z
task: RELAY-GH1932-PLAN
reviewer: codex
status: Approved
reviewed-head: 64bb22952c6eabb2340cfdce2959808dab69ddb3
added-range: 18971+6123
added-sha256: 7738afa5bc51fda5194813347c1d4213c69e8176df561ee436cc4473f23763d1
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
