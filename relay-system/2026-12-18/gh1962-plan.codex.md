# RELAY · GH-1962 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-18.
-->

NEXT: Producer
STATUS: Approved
ROUND: 1 / 3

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
6. **Manual relay: commit only the relay file** (`relay(gh-1962-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1962-PORTABLE-WORKFLOWS.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/2-WORKING/GH-1962-PORTABLE-WORKFLOWS.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: author
- Started: 2026-12-18
- Definition of Done: Plan QA only. Before supplementary sources read the plan alone and record the input boundary, 2–5 sentences each under What this proposes and How the existing system works, per this document, plus What it's not. Then give a Source-backed assessment. Operator wants only Phase 1 of #1962: README-linked standalone Markdown, five jobs as listed in plan, copyable multi-step recipes with examples, concrete results, checks and skill links, no tool/install/action dependencies, newcomer and incomplete-input walkthrough. Verify against README, named skills, ledger and plan. Check rating, duplication, rollback, missing requirements and whether unchanged baseline would fail. Grade proportionately for public documentation, no runtime, no tests per GH-831. Write only this relay thread.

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
VERDICT: PASS
Basis: The whole 35-line plan is sufficient for the authorized Phase 1 documentation deliverable. No blocking or pre-existing defect found in the artifact. Approval is of the plan, not a claim that the guide or walkthrough has shipped. No later gate is assumed.

#### Input boundary

Read the seeded plan in full. Boundary limitation: my initial read bundled ROUTER and GUIDING-PRINCIPLES before the plan, so this was not the requested uncontaminated plan-alone exercise. The descriptions below report what the plan says, not independent proof of newcomer comprehension. Supplementary assessment used README, named skill files, PDDA and the committed ledger dump; no issue discussion, private checkout manifest or runtime execution was used.

#### What this proposes

Publish one README-linked Markdown guide that lets a newcomer try five useful methods in an ordinary chat without installing Forge. Each recipe has a self-contained prompt, sample, observable result, success check and skill sources; instructions must work without opening the source links. A complete example and an incomplete-input example supply editorial evidence, retained with provenance.

#### How the existing system works, per this document

The README currently introduces the local harness, while individual skills assume different environments. A newcomer following skill links must assemble the procedure themselves. RELEASES owns intake, and these portable recipes adapt existing methods rather than becoming full skill runs or a new execution system.

#### What it's not

This is not a web publication, catalog export, MCP server, tracking system, private-policy lookup or outreach effort. It does not establish five-minute usability, comparative benefit or repeat use; those decisions remain open on #1962.

#### Source-backed assessment

- [Pass] Scope and dependency boundary: plan lines 25, 29 and 34 specify “without automating them,” “adaptations, not full skill runs,” and “Keep instructions in chat, use supplied information only.” This is necessary because `skills/4-occasional/feynman/SKILL.md` §File delivery requires saved files and an index, and `skills/1-hourly/better-options/SKILL.md:30` normally invokes available tools. Keep the recipe steps inside each copyable prompt; source links are attribution, not prerequisites. That implements the proposed manual chains without reproducing the harness.
- [Pass] All five requested jobs are explicitly mapped at plan line 34. Sources match the intended methods: `skills/1-hourly/sanity-check/SKILL.md:325-350` assesses goal and necessity; `better-options/SKILL.md:28-35` falsifies necessity and favors the smallest survivor; `debug-mantra/SKILL.md:22-32,48-78` requires observation, disproof and an experiment ledger; `ponytail/SKILL.md:39-55,99-110` removes speculative machinery while preserving requirements; `skills/4-occasional/feynman/SKILL.md` §The method supplies explanation layers and an honesty check. Plan line 34 also correctly avoids treating Five or Converge as generic diagnosis/choice tools: `skills/1-hourly/five/SKILL.md` §The output contract is an artifact checksum, and `skills/3-weekly/converge/SKILL.md:4-14,35-41` requires multiple convergence maps.
- [Pass] Rating and duplication: `releases.sql:1191` records GH-1962, the owning working-doc pointer and 55/22/50/85, matching plan line 27. Its low-consequence, cheap-editorial rationale is proportionate to a documentation-only bet, rather than a validated demand claim. README lines 3-17 and 51-64 introduce the local agent system and installation path; adapting the skill methods adds a different entry route rather than another canonical skill implementation. Prior-art and trend search claims at line 27 remain producer-reported; this review did not independently reproduce those searches.
- [Pass] Reversibility and blast radius: plan line 29 rates this contained change as reversible and gives the concrete rollback, “removing the README link and guide.” Affected public surfaces are the README route and the guide; the stated failure modes are hidden tool dependencies and fabricated missing facts. No runtime writer, schema or installation change is authorized (lines 25, 29).
- [Pass] Acceptance can fail on the unchanged baseline. Narrow read-only probe: `python3 -c 'from pathlib import Path; print("guide_exists=" + str(Path("docs/portable-workflows.md").exists())); print("readme_route=" + str("portable-workflows" in Path("README.md").read_text()))'` → exit 0; decisive output: `guide_exists=False` and `readme_route=False`. Thus line 33's file-and-route requirement is not satisfied by current state. Line 35 also explicitly rejects empty prompt blocks, checks links and requires concrete output versus an explicit missing-information question, retaining the manual walkthrough and provenance. These are proportionate checks for public prose, not new runtime gates or tests.
- [Unverified — no citation] Missing-requirement sweep: lines 33-35 cover the standalone destination, README entry, all five jobs, examples, concrete outcomes, checks, skill links, supplied-information/privacy boundary, newcomer reading path and incomplete-input behavior. Line 25 defers pilots and expansion. No additional installation, action, automation or test machinery is needed. The copyable prompts should embody the short multi-step manual recipes already required by line 25; the walkthrough must disclose its reader context and limits rather than claiming a context-free newcomer experiment.

No validate.sh, test/*.sh, pytest, executable fixture or phase gate was run. The guide and walkthrough are future implementation acceptance, not verification supplied by this plan review.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-19T01:59:25Z
task: RELAY-gh1962-plan
reviewer: codex
status: Approved
reviewed-head: 54cb7b76e7b01cec59ddfa60d8b3d18cfe8e78e8
added-range: 10416+5828
added-sha256: 6686dec112b0a613984341518754a0523cca8ca5d20d14e24887b3ab143c6d53
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
