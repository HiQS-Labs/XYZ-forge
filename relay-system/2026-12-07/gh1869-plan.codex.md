# RELAY · GH1869 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-07.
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
     This includes earlier [Nit] findings; only a newly raised [Nit] with VERDICT: PASS on STATUS: Open remains optional.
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
     `STATUS: Open` until re-run cleanly or escalated/parked). Make approved changes, then add new work.
4. **Append ONE block** at the very bottom, directly **above** the marker line. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
   Reviewer headings may be `### Reviewer · Round N`, `### Round N · Reviewer · <agent>`, `### Reviewer (<agent>)` (optionally followed by `— rN`), or `### Reviewer — Round N` (optionally followed by `(<agent>)`); follow the heading with a non-empty review body.
5. **Update the header:** flip `NEXT`; set `STATUS` (`Approved` closes — Reviewer only; else `Open`);
   the Producer bumps `ROUND` when opening a new cycle. If the max `ROUND` ends without `Approved`,
   set `STATUS: Escalated`.
6. **Manual relay: commit only the relay file** (`relay(gh1869-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/GH-1869-TRIAGE-ROUTE.md** — the read-only path that
  `relay-drive.sh --artifact-file PROJECT/1-INBOX/GH-1869-TRIAGE-ROUTE.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: host
- Started: 2026-12-07
- Definition of Done: Plan Acceptance and operator decisions in the Review packet.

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

## Review packet
First read only PROJECT/1-INBOX/GH-1869-TRIAGE-ROUTE.md. Before source reads append 2–5 sentences under each of What this proposes and How the existing system works, per this document, and a short What it is not. Record this input boundary. Then source-backed review of conveyor, skills README, Skills Index and start-marathon. Operator explicitly chose a thin /triage route to conveyor stopping at published preparation then start-task/Jog. Is the adapter the smallest shape? Does it preserve native skill discovery and avoid a second owner? Do acceptance checks reject unchanged missing triage? No production changes or tests; commensurate complexity, local instruction-only operational envelope. Writes limited to this relay file. Grade scope and acceptance, not speculative new machinery.

## Log

Host: round 1 returned PASS but driver refused review-body-rewritten due to misplaced packet below marker. Corrected scaffold, no plan change. Recheck same plan and verdict; review 2 of 3.


### Reviewer · Round 1

#### What this proposes
Add a named `/triage` skill adapter that forwards issue IDs/URLs and constraints to conveyor. Keep conveyor as preparation owner, stop at published preparation, and hand execution to start-task/Jog. Add discovery documentation and verify with retained manual walks, a missing-adapter red control, docs qualification and independent QA.

#### How the existing system works, per this document
Conveyor already owns existing-issue intake, recon, capture, contracts, ratings, validation, publication and handoff. Idea creates new issues, start-marathon prepares marathons, and start-task executes work. The missing piece is the requested named discovery entry point.

#### What it is not
This is not another preparation workflow, installation into app skill directories, an execution grant, or a new test/gate mechanism.

Input boundary: before source reads, read only `PROJECT/1-INBOX/GH-1869-TRIAGE-ROUTE.md` as instructed by the review packet. The Setup seed `.relay-artifacts/GH-1869-TRIAGE-ROUTE.md` was absent (`cat` exit 1: `No such file or directory`); the packet's explicit PROJECT path supplied the complete plan. The paragraphs above were recorded before source inspection.

#### Findings and verdict
swept file: yes

- [Pass] Smallest adequate shape: plan lines 35–48 retain one conveyor owner, one native `skills/1-hourly/triage/SKILL.md` adapter and an index row. `skills/README.md:17–24` establishes native discovery via `skills/*/*/SKILL.md` and the index; lines 25–28 explain the mode-first policy whose narrow adapter exception the plan explicitly documents. No additional registry or runtime wrapper is needed. Implement the planned shape.
- [Pass] Preparation/execution boundary agrees with the owner: plan lines 22–23 and 47–50 preserve authority and handoff; conveyor's opening says “It does not authorize implementation, merge, deployment, execution admission or installation”, Step 6 names `/jog N` or `/start-task N`, and Handoff distinguishes held, awaiting publication/merge and ready states. Retain that delegation rather than copying its workflow. `start-marathon` frontmatter reserves legacy `/marathon-triage`; the proposed exact `/triage` trigger need not replace it. There is no first-match classification table in this plan, so the overlap lesson does not require another routing mechanism.
- [Pass] Acceptance rejects the unchanged missing entry point: plan lines 49 and 54 require the adapter and Skills Index row, plus a baseline red control. Narrow read-only probe: `python3` loaded `Path('skills/1-hourly/triage/SKILL.md')` and `ARCHITECTURE.md`, printed existence and checked `assert not p.exists() and not any(line.startswith('| [triage]') for line in idx.splitlines())`; exit 0, decisive output `triage_skill_exists=False`, `triage_index_row_exists=False`, `baseline_missing_adapter=confirmed; proposed existence acceptance would reject unchanged baseline`. Record the planned before/after evidence during implementation; this is plan approval, not a claim that implementation passes.
- [Unverified — no citation] Verification cost matches the instruction-only scope: plan lines 49–50 and 69–73 require retained walks/provenance, independent QA and classified docs qualification in a disposable clone, while expressly limiting the walks to routing. No new tests, production edits or actual unrelated preparation publication are required. No pre-existing defect found in the fully swept plan. No gate was run in this reviewer turn; none is assumed to run later to justify this verdict.

VERDICT: PASS
Basis: The complete plan satisfies the review packet's explicit operator choices: native source-tree discovery, a thin adapter, canonical conveyor ownership, a published-preparation stop and falsifiable missing-entry acceptance. The Setup Definition of Done is an unfilled scaffold; the concrete review packet and plan Acceptance provide the criteria assessed here. Implementation and final exact-head qualification remain future work.

Relay closed (Approved), no further turn needed. Producer/host may proceed with the approved plan under the existing authorization.

### Reviewer · Round 2

#### What this proposes
The plan adds a native `/triage` skill that delegates existing issue inputs and constraints to conveyor. It adds discovery documentation, retains conveyor as the preparation owner, and stops at published preparation before start-task/Jog execution.

#### How the existing system works, per this document
Conveyor already owns capture, recon, contracts, ratings, validation, publication and handoff. Idea creates new issues, while start-marathon prepares marathons and start-task executes work. The stated gap is the named discovery entry point.

#### What it is not
This is not another preparation implementation, an app installation, an execution grant or a new test mechanism.

Input boundary: read the entire seeded `.relay-artifacts/GH-1869-TRIAGE-ROUTE.md` first; the current seed exists and supplies the authoritative review input. Recorded this interpretation before reading conveyor, skills README, Skills Index or start-marathon. Also read the relay instructions and repository startup principles; no artifact or source edits.

#### Findings and verdict
swept file: yes

- [Pass] Minimal native adapter: `.relay-artifacts/GH-1869-TRIAGE-ROUTE.md:35–48` explicitly justifies the named entry point and documents the mode-before-skill exception. `skills/README.md:17–24` defines native depth/discovery and the index requirement; lines 37–38 require canonical URLs. The planned adapter uses that mechanism without another registry or preparation owner.
- [Pass] Scope and authority align: plan lines 22–23, 47 and 56 preserve the preparation stop and execution handoff. `skills/1-hourly/conveyor/SKILL.md:10` excludes implementation, merge and execution admission; lines 105–109 distinguish publication/merge/readiness and hand off explicit IDs to Jog/start-task. Its line 19 provides the no-ID clarification. `skills/2-daily/start-marathon/SKILL.md:5–10` reserves marathon and legacy `/marathon-triage`, so the exact `/triage` adapter does not replace that owner. Retain conveyor's held/awaiting-publication states when implementing.
- [Pass] Acceptance falsifies the unchanged baseline: plan lines 49 and 54 require the missing skill and index row, with a retained red control. Narrow probe command: `PYTHONDONTWRITEBYTECODE=1 python3 -` with `from pathlib import Path; p=Path('skills/1-hourly/triage/SKILL.md'); idx=Path('ARCHITECTURE.md').read_text(); print('triage_skill_exists='+str(p.exists())); print('triage_index_row_exists='+str(any(x.startswith('| [triage]') for x in idx.splitlines()))); assert not p.exists() and not any(x.startswith('| [triage]') for x in idx.splitlines()); print('unchanged baseline fails proposed existence acceptance')`. Exit 0; decisive output: `triage_skill_exists=False`, `triage_index_row_exists=False`, `unchanged baseline fails proposed existence acceptance`. This measures the baseline only; implementation must retain its own before/after evidence.
- [Unverified — no citation] Verification is proportionate to this instruction-only plan: plan lines 49–50 require manual walks/provenance, independent QA and classified docs qualification in a disposable clone; lines 69–73 limit the claim to source-tree routing rather than actual unrelated publication. No new tests or production machinery are proposed. No pre-existing defect found in the fully swept seeded plan. No gate ran this turn, and no later gate is assumed for approval.

VERDICT: PASS
Basis: The complete seeded plan meets its Acceptance and the operator choices in the Review packet: discoverable native adapter, canonical conveyor ownership, preserved preparation boundary and discriminating missing-entry acceptance. Approval covers the plan, not implementation or exact-head qualification. The earlier round's uncited verification-cost observation is supported here by the explicit plan citations; no earlier blocking findings remain.

Relay closed (Approved), no further turn needed. Producer/host may proceed with implementation under the existing authorization.


### Attestation · relay-drive — 2026-12-07T17:25:51Z
task: GH1869-PLAN-R2
reviewer: codex
status: Approved
reviewed-head: f959af6f14bcb4bd58bc86cb32a903876fd5a304
added-range: 14036+4047
added-sha256: fd3fd628838b085861d72dfe256347df66dd15ff81cbbc8a9ee6360685d0558e
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
