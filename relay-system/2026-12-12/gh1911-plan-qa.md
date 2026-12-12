# RELAY · GH-1911 plan QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-12.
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
6. **Manual relay: commit only the relay file** (`relay(gh1911-plan-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: `PROJECT/2-WORKING/GH-1911-FLIGHTDECK-SKILL.md` (plan only; no code yet)
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-12
- Definition of Done: the plan is grounded in the real code paths, covers every requirement in
  issue #1911 (below), extends the existing Flightdeck connectors/aggregator instead of building a
  second system, and has falsifiable acceptance checks. Approve when no Blocker/Should remains.

### Operational envelope

Local, single-operator developer CLI on one Mac. Read-only over local data plus `gh search`. No
server-side, multi-tenant or distributed concerns. Machinery and tests must be commensurate with
a ~150-line module plus one SKILL.md. XYZ-forge forbids new test suites/registry entries (GH-831);
verification is existing suites plus a manual smoke receipt under `TESTS-RESULTS/`.

### Step A — paraphrase first (GH-1414), before reading anything else

Read ONLY the plan file above. Before opening the issue, source files or anything else, write in
your block 2–5 sentences each under **What this proposes** and **How the existing system works,
per this document**, plus a short **What it's not**. Label inference as inference.

### Step B — then validate against sources (label this part source-backed)

Requirements (issue #1911, operator decisions 2026-12-12):
1. New skill `flightdeck` reusing the existing Flightdeck scripts to scan, in order: T3 Code logs,
   Rebalance HiQS signal (if it exists), Clio prompts, then plain GitHub activity.
2. Summarize all project/repo activity and the user's trajectory.
3. Break each segment up by repo and task/mini-project.
4. A summary for every segment whether or not an updated PR exists yet.
5. A parameter that optionally launches the Flightdeck web server.
6. Operator decisions: default window last 24h (overridable); output printed in chat + dated
   Markdown file outside any repo, nothing to GitHub; `--serve` enables `t3_code` for the server;
   GitHub scope = the operator's own PRs/issues across all orgs.

Source paths: `src/flightdeck/connectors.py`, `src/flightdeck/aggregate.py`,
`src/flightdeck/contract.py`, `src/flightdeck/server.py`, `web/flightdeck/README.md`,
`skills/README.md`, `skills/2-daily/file-xyz-bug/find-xyz.sh`,
`utils/pdda/check_inventory_ratchet.py`, `AGENTS.md`.

Questions:
1. Are the plan's claims about the snapshot shape, `ConnectorConfig`, server routes and the
   inventory ratchet true at the cited lines?
2. Is any requirement above missing or mis-scoped (e.g. "Rebalance if it exists": does the plan
   degrade cleanly when the Rebalance DB is absent)?
3. What prevents an unchanged candidate (skill not added, or digest that drops PR-less segments)
   from being reported as delivered — where is the intended rejection in the acceptance checks?
   Distinguish admission probes from final acceptance.
4. Does the plan extend the existing subsystem (connectors + aggregator + server) rather than
   duplicating it? Is `src/flightdeck/digest.py` the right home vs. the skill folder or `server.py`?
5. Segment-key rules (issue → PR → branch → thread → misc): any concrete input in the live
   data shape that would mis-group (cite the field)? Is the window logic (step 3, plus attaching
   older open PRs) consistent?
6. `--serve`: liveness probe, duplicate-server avoidance, t3_code enablement — correct against
   `server.py`? Is enabling `t3_code` in the digest's own config (stdout only) consistent with the
   README's reason for keeping it off by default?
7. Is anything over-built or under-built for the envelope? Challenge unneeded machinery.

Cite `file:line` for every claim. Behaviour-change requests need `Observed input:` /
`Affected scope:` / `Falsifier:` per the ground rules.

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

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
