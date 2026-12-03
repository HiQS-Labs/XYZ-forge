# RELAY · GH-1704 live Flightdeck timeline + T3 connector final QA
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-12-03.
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
     (exactly PASS, FAIL, or PARKED) and a **Basis** (explanation). **Review the whole file, not just the diff** (GH-268):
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
6. **Manual relay: commit only the relay file** (`relay(gh1704-live-impl): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: **.relay-artifacts/gh1704-impl-final.diff** — the read-only path that
  `relay-drive.sh --artifact-file /tmp/gh1704-impl-final.diff` seeds into the isolated worktree (read it there; do NOT edit it).
- Reviewer: codex   ·   Producer: claude-a
- Started: 2026-12-03
- Definition of Done:
  1. **Read-only T3 Code event-level connector (`src/flightdeck/contract.py`, `src/flightdeck/connectors.py`, `src/flightdeck/aggregate.py`, `src/flightdeck/manual_harness.py`, `web/flightdeck/presentation.mjs`):**
     - `ConnectorConfig` adds `t3_db: Path | None = None` at the end (preserving positional callers), defaults to `~/.t3/userdata/statev2.sqlite` with `FLIGHTDECK_T3_DB` override, and enables `t3_code` by default.
     - `read_t3_code` is registered as `t3_code` in `REGISTRY`, opens SQLite strictly read-only via shared `_open_sqlite_ro` (zero writes, zero growth in `sqlite3.connect` inventory sites), checks `thread-projections` schema version `== 2` plus 6 `SELECT ... LIMIT 0` column probes, and degrades cleanly on missing/drifted DB.
     - Enforces the 5,000-message read cap (`message-cap` + `source.truncated=True`), propagated by `aggregate.py` into `snapshot.truncated` and `snapshot.coverage="partial"`.
     - Computes run-scoped outcomes strictly within each prompt's `run_id` window (never bleeding into the next prompt's run), sets `native_title` only from provider `nativeMetadata.title`, and resolves child-thread lineage strictly via `orchestration_v2_projection_subagents` → `orchestration_v2_projection_runs.payload_json.userMessageId` (never temporal heuristic; unmatched children marked `unlinked_child=True`).
     - Resolves project identity from `Path(workspace_root).name` (`local/<slug>`) and only promotes linked PR canonical GitHub repo keys whose repo slug matches the local slug so cross-repo PRs never split or hijack projects.
  2. **Standalone Flightdeck timeline UI & server (`src/flightdeck/server.py`, `web/flightdeck/timeline.html`, `web/flightdeck/timeline.css`, `web/flightdeck/timeline.js`, `web/flightdeck/README.md`):**
     - Serves `/timeline`, `/timeline/`, `/flightdeck/timeline`, `/flightdeck/timeline/` from the existing `FlightdeckServer` without relaxing CSP (`script-src 'self'; style-src 'self'`).
     - Zero inline `<script>`/`<style>`/`style=`/`on*` handlers; zero unresolved CSS variables; passes `python3 -m src.flightdeck.tokens --check` and `python3 -m src.flightdeck.manual_harness --check`.
     - Zero embedded synthetic activity or silent fallback to synthetic data; reads live `/flightdeck.json` and renders real prompt lanes, filters (repo, timeframe, search), row lock/unlock scroll alignment, spawned cards, unlinked child cards, and detail dialog.
     - Existing `/flightdeck/` overview remains intact and non-regressed.
  3. **Governance & scope (`PROJECT/2-WORKING/GH-1704-HORIZONTAL-HISTORY-APP.md`, `TESTS-RESULTS/2026-12-03+GH-1704/manual-check.md`):**
     - Matches the Codex-approved plan (`RELAY-gh1704-live-plan` at `c60f27535`); no new CI test suite (GH-831), no second server/store/scheduler, no Swift build, public synthetic mockup untouched.
     - Whole-file sweep of touched files confirms no critical/high pre-existing defects left unaddressed.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
