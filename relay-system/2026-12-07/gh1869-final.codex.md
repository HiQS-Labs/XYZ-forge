# RELAY · GH1869 final QA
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
6. **Manual relay: commit only the relay file** (`relay(gh1869-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/SKILL.md** — the read-only path that
  `relay-drive.sh --artifact-file skills/1-hourly/triage/SKILL.md` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: host
- Started: 2026-12-07
- Definition of Done: GH-1869 operator decisions and Acceptance in the task doc.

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
Review the complete diff against b008e623ab8032b3f917f7e4c8efef62d3e3ed1f,
PROJECT/2-WORKING/GH-1869-TRIAGE-ROUTE.md, skills/1-hourly/triage/SKILL.md,
conveyor, skills README, ARCHITECTURE index and TESTS-RESULTS/2026-12-07+GH-1869.
Operator chose thin /triage route to conveyor, publish preparation then handoff to
start-task/Jog. Is the whole issue satisfied by this scope? Is native discovery
preserved, workflow owner singular and execution authority unchanged? Do manual
walks and missing-adapter baseline substantiate routing claims? Inspect new wrapper
against native skill discovery; no runtime wrapper needed. No new tests permitted.
Operational envelope: instruction-only skill adapter, source-tree discovery; no app
installation or actual unrelated issue preparation run. Gate follows final approval.
Grade commensurate complexity; writes only this thread. Cite concrete findings.
Independent plan QA is in gh1869-plan.codex.md (attested second review).

## Log

### Reviewer · Round 1

swept file: yes

- [Pass] Native discovery and minimal ownership: `.relay-artifacts/SKILL.md` defines `name: triage`, says “Resolve the local or installed `conveyor` skill by name first” and delegates the complete workflow. `skills/README.md` explicitly documents named routing adapters; `ARCHITECTURE.md:59` indexes this exact path. No competing preparation implementation is present in the complete seeded artifact; no pre-existing defect found there.
- [Pass] Authority and publication boundary: the adapter forwards “issue numbers/URLs, repository, selection bounds and operator constraints unchanged,” delegates no-input clarification, and says “this invocation does not authorize execution.” Conveyor's Inputs and bounds requires one clarification without IDs/scope; Preparation flow Step 6 withholds readiness until published integration-ref validation and hands off explicit IDs to Jog/start-task. The adapter explicitly preserves awaiting-publication/merge versus ready-for-pickup. This satisfies the operator's thin-route scope without a runtime wrapper or app installation.
- [Pass] Evidence is appropriately limited: `TESTS-RESULTS/2026-12-07+GH-1869/walks.md` records the missing-adapter baseline (exit 128), `/triage 1869` and no-argument textual walks; its provenance explicitly says “textual routing only; no app invocation or preparation publication.” Independent narrow probe: `PYTHONDONTWRITEBYTECODE=1 python3 -` read both skill copies, asserted equality, one native `name: triage` entry, the index row, existing local conveyor, and parsed nonempty provenance with red exit 128 and the textual-only scope. Exit 0; decisive output: `seed_matches_source=True; unique_triage=True; native_index=True; local_conveyor=True; provenance_scope=textual-only`. This corroborates source discovery and evidence consistency, not installed execution or the historical baseline command itself.

Verification limits: no git command or base diff query was run under this turn's explicit prohibition. Review covered the complete seeded artifact and current task, owner, discovery and evidence files; it does not attest that no other paths changed relative to the pinned base. No gate ran here. The task doc's outstanding docs qualification remains outstanding; no later gate is assumed to justify this source-review verdict, and this approval is not merge readiness.

VERDICT: PASS
Basis: The seeded instruction adapter satisfies the chosen routing scope: native discovery, one conveyor owner, preserved inputs and holds, publication-state distinction and an explicit execution boundary. Retained manual evidence supports the bounded textual claims. Exact-head docs qualification and the host's base-diff scope check remain delivery responsibilities.

Relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-12-07T17:27:59Z
task: GH1869-FINAL
reviewer: codex
status: Approved
reviewed-head: 9626f122916a1bfbe42f7a08cbfee1c5cb0169fb
added-range: 9823+2844
added-sha256: 77ee92d57e45a73254c70162e9220d1b365ffcc5b69938d4a6bd81d0ba7233a1
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
