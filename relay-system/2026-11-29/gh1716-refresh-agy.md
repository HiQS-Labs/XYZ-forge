# RELAY · GH-1716 final QA after development refresh
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-29.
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
6. **Manual relay: commit only the relay file** (`relay(gh-1716-final-qa-after-development-refresh): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: Refreshed candidate at `13a2ec5bce8746e2c718efb11f15740982bd751f`, final QA continuation.
- Reviewer: agy   ·   Producer: codex
- Started: 2026-11-29
- Definition of Done: PR #1720's first publication passed the full pre-push gate, then GitHub identified a RELEASES conflict from a development landing during that gate. Compare exact candidate HEAD to development `b257020386632a82638351bd5fa300d858219b08` and the previously approved publication head `99ad9a661aaab82b6262feff7e373eb4d05cf88b`. Read the [prior final review](gh1716-final-agy.md) and the committed verification provenance. Scope is the existing post-merge wave reconciler, its existing test fixture and GH-1716's registered intake.

   1. Verify whether the source, existing test, plan, and evidence are identical to the previously approved publication. If so, cite why the same red control and smoke directly apply, and confirm the fresh whole-head qualification must run after review.
   2. Inspect the ledger refresh against the new parent. Verify the exact #1716 issue URL, plan pointer, rating 94/88/50/84 and accepted-start in the dump, and confirm that the integrated upstream rows and state are preserved. Check the final change paths against the new development base. No unrelated modifications belong in this PR.
   3. Verify the approval still covers the full user requirements, including fail-closed behavior and reporter ownership of #1713. Use read-only source and git probes. Write only this relay file, run no fixture or qualification commands, and set STATUS: Approved only with VERDICT: PASS.

## Ground rules
1. This file is the single source of truth. The agents never share memory — read the whole file.
2. Take a turn only if `NEXT` names your role — otherwise reply "not my turn" and stop.
3. One turn = one block appended at the very bottom, above the marker. Never edit earlier turns. Plain blank separators may be added or removed between sections; preserve every substantive line, indentation, and fenced/literal blank line. A historical FAIL→PASS edit or changed fenced example is forbidden.
4. Stay tight — findings are bullets, not essays. Grade every finding.
5. **The Reviewer never edits the artifact.** It proposes graded findings; the Producer implements.
6. The relay ends on **Approved** (Reviewer only). In a manual relay, end each turn by committing just this file; no push. In a driven turn the harness commits.

## Log

### Reviewer · Round 1

swept file: yes

Reviewed exact candidate `HEAD` `13a2ec5bce8746e2c718efb11f15740982bd751f` (merge parents `99ad9a661aaab82b6262feff7e373eb4d05cf88b` and `b257020386632a82638351bd5fa300d858219b08`) against development `b257020386632a82638351bd5fa300d858219b08` (`9 files changed, 635 insertions(+), 9 deletions(-)`) and the previously approved publication head `99ad9a661aaab82b6262feff7e373eb4d05cf88b`. Swept `relay-system/2026-11-29/gh1716-final-agy.md:1-148`, `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:1-46`, `TESTS-RESULTS/2026-11-29+GH-1716/SUMMARY.md:1-73`, `TESTS-RESULTS/2026-11-29+GH-1716/provenance.jsonl:1-6`, the full `releases.sql` delta, and `releases.db` via read-only SQLite comparison against `b25702038663:releases.db`; no pre-existing or refresh-introduced defects found in scope.

1. **Byte-identity with previously approved publication & applicability of red control / smoke:**
   - `[Pass]` **Source, test, plan, and evidence unchanged:** `git diff 99ad9a661aaab82b6262feff7e373eb4d05cf88b..13a2ec5bce8746e2c718efb11f15740982bd751f` (and `70c0e161b430..13a2ec5bce87`) across `utils/py/wave_reconcile.py`, `test/gh202-wave-reconcile-issue-state.sh`, `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md`, `TESTS-RESULTS/2026-11-29+GH-1716/SUMMARY.md`, `TESTS-RESULTS/2026-11-29+GH-1716/provenance.jsonl`, `relay-system/2026-11-29/gh1716-plan-agy.md`, and `relay-system/2026-11-29/gh1716-final-agy.md` is empty (`0` bytes changed).
   - `[Pass]` **Same red control and live smoke directly apply:** `git diff --stat cf22c444a86b..b25702038663` shows the intervening development landing (PR `#1715` / GH-1710) touched only 14 Kickstart/Jog/marathon/leaderboard/RELEASES files with zero overlap against `utils/py/wave_reconcile.py`, `test/gh202-wave-reconcile-issue-state.sh`, `utils/py/hosted_lane_report.py`, or `.github/workflows/wave-reconcile.yml`. The committed disposable-clone red control (`provenance.jsonl:1`, `48 pass, 4 fail`), focused suites (`provenance.jsonl:2-4`, `gh202` 52/0, `gh421` 36 OK, `gh646` 42 OK), and live PR `#1586` read-only baseline/smoke (`provenance.jsonl:5-6`, `SUMMARY.md:58-73`) remain directly valid for the unchanged reconciler and fixture.
   - `[Pass]` **Fresh whole-head qualification still required post-review:** Because `13a2ec5bce87` merges new parent `b25702038663` and refreshes `releases.db`/`releases.sql`, a fresh whole-head qualification run in a disposable full clone is required after this review before publication/merge.

2. **Ledger refresh & final change paths against `b257020386632a82638351bd5fa300d858219b08`:**
   - `[Pass]` **GH-1716 dump fields verified (`releases.sql:3,16,1094,4653-4656,6534-6536`):**
     - Generation advances cleanly `3167` -> `3171` (`releases.sql:3,16`).
     - `roadmap_items` (`releases.sql:1094`): `rmi-01M8MHJTHSPBAM64K1EK6CYMVG`, `gh_number='1716'`, `section='In progress'`, `status_marker='🚧'`, `status_label='in-progress'`, plan pointer `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md`, exact issue URL `https://github.com/HiQS-Labs/XYZ-forge/issues/1716`, and rating `94`/`88`/`50`/`84` matching `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:40`.
     - `work_events` (`releases.sql:6534-6536`): `parked` -> `in_flight` -> `in_flight` with `"accepted_start": true` (`wev-01M8MHJVFS1V5PAYEC6JJ0KSZ2` at `:6536`).
     - `op_receipts` (`releases.sql:4653-4656`): `roadmap-pickup`, two `roadmap-update` rows, and `merge-rebuild` (`reanchor:342`) chain cleanly from development's `7400d528...` digest to `298521eb...`.
   - `[Pass]` **Upstream rows & `releases.db` integrity preserved:** Read-only SQLite probe (`file:releases.db?mode=ro` vs `b25702038663:releases.db`) reports `PRAGMA integrity_check = [('ok',)]`, `generation = 3171`, `0` missing development rows across `roadmap_items` (`577 -> 578`, `+1` GH-1716), `work_events` (`1876 -> 1879`, `+3` GH-1716), and `op_receipts` (`3499 -> 3503`, `+4`), and all other tables identical. Upstream PR `#1715` (`rmi-01M8MFSESTBJCNPD5E5N0ZKRC0`, GH-1710 `Completed` `✅`) is intact.
   - `[Pass]` **Final change paths strictly scoped:** `git diff --name-only b25702038663..13a2ec5bce87` lists only the 9 expected files (`PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md`, `TESTS-RESULTS/2026-11-29+GH-1716/SUMMARY.md`, `TESTS-RESULTS/2026-11-29+GH-1716/provenance.jsonl`, `relay-system/2026-11-29/gh1716-final-agy.md`, `relay-system/2026-11-29/gh1716-plan-agy.md`, `releases.db`, `releases.sql`, `test/gh202-wave-reconcile-issue-state.sh`, `utils/py/wave_reconcile.py`); no unrelated modifications exist.

3. **Full user requirements & issue ownership preserved:**
   - `[Pass]` **Prior approval coverage intact:** With `utils/py/wave_reconcile.py`, `test/gh202-wave-reconcile-issue-state.sh`, and `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md` byte-identical to `70c0e161b430` / `99ad9a661aaa`, the prior attested approval (`relay-system/2026-11-29/gh1716-final-agy.md:98-147`) still covers all user requirements: fail-closed GraphQL + REST confirmation (exit 6 on transfers, access-masked 404, auth/rate/network/CLI/malformed errors), missing-issue artifacts left untouched across catch-up, closers, references, `--force-promote`, and planner attribution, per-landing qualification retained, no hosted `wave-reconcile: SKIPPED ` emission, and reporter ownership of `#1713` left to `hosted_lane_report.py` (`PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:23,29,36`).

*(Note: only read-only source, git, and SQLite probes ran in this review worktree; no fixture or qualification commands were executed. Fresh whole-head qualification runs in a disposable full clone after approval.)*

**VERDICT:** PASS
**Basis:** Candidate `13a2ec5bce8746e2c718efb11f15740982bd751f` is byte-identical to previously approved `99ad9a661aaab82b6262feff7e373eb4d05cf88b` across all code, test, plan, and verification files, merges `b257020386632a82638351bd5fa300d858219b08` with zero unrelated paths, and cleanly refreshes `releases.db`/`releases.sql` (generation `3167 -> 3171`) preserving all upstream rows while accurately registering GH-1716 (`94/88/50/84`, `accepted_start: true`).

relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-11-29T21:01:02Z
task: RELAY-gh1716-refresh-agy
reviewer: agy
status: Approved
reviewed-head: 13a2ec5bce8746e2c718efb11f15740982bd751f
added-range: 9267+6215
added-sha256: fca63e93d510c327570baf2896dd1e2ac16be4cf0b6d9369caf5fd8b82ae1302
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
