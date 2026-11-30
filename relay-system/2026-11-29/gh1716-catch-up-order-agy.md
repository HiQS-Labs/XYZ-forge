# RELAY · GH-1716 confirmed-missing catch-up ordering  [Unverified — no citation]
<!--
  Single source of truth for this two-agent relay. Read the ENTIRE file before acting.
  Scaffolded by relay-automation/new-relay.sh on 2026-11-29.
-->

NEXT: Producer
STATUS: Escalated
ROUND: 1 / 1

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
6. **Manual relay: commit only the relay file** (`relay(gh-1716-confirmed-missing-catch-up-ordering): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: _<fill in the repo-relative path(s) the turn reviews>_
- Reviewer: agy   ·   Producer: codex
- Started: 2026-11-29
- Definition of Done: _<fill in the acceptance criteria the Reviewer grades against>_

- Definition of Done: Independently review the PR #1720 post-review delta at `721e4d2cfc9f700cfc6b37b1844fa0e40feb4b05` against `0d1385078793a552e5b8f0b5e1ea2643159abcb7` and its retained red/green provenance. The operating envelope is one local or hosted qualified catch-up invocation. Scope is the existing reconciler, its given test suite, and the evidence citation. Keep review proportionate to the three-line production change.
  1. Verify that the newer owner followed by an older catch-up closer cannot reintroduce a confirmed missing issue into the planner ownership set. Check the other paths that add to that set.  [Unverified — no citation]
  2. Verify that the regression would hit exit 6 before the fix and exercises real planner attribution, with an independent lifecycle write preserved after the fix. Read the evidence in TESTS-RESULTS/2026-11-29+GH-1716.
  3. Cite specific lines and give a PASS or concrete finding. Use only read-only source and Git probes. Edit this relay file only and run no fixtures or gates.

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

Reviewed `0d1385078793a552e5b8f0b5e1ea2643159abcb7..721e4d2cfc9f700cfc6b37b1844fa0e40feb4b05` (and retained evidence at `37e9d7c01811`) using read-only source and Git inspection only; ran no fixtures or gates. Swept all lines of `utils/py/wave_reconcile.py:1-3130`, `test/gh421-auto-wave-reconcile.sh:1-807`, `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:1-46`, `TESTS-RESULTS/2026-11-29+GH-1716/SUMMARY.md:1-86`, and `TESTS-RESULTS/2026-11-29+GH-1716/provenance.jsonl:1-11`.

1. **Planner ownership set & other paths adding to it:**
   - `[Pass]` **Same-run newer-then-older ordering fixed:** In `utils/py/wave_reconcile.py:2879,2963,2978-2982`, when the newer owner processes a closing issue and `fetch_issue_state` returns `"NOT_FOUND"`, `confirmed_missing_issues.add(issue_num)` (`:2980`) and `reconciled_issues.discard(issue_num)` (`:2981`) ensure a later older closer in the same `landing_items` loop cannot re-add it via `reconciled_issues.update(set(linked_issues) - confirmed_missing_issues)` (`:2963`). Older-then-newer in the same `landing_items` batch also ends with the issue discarded when the newer owner runs `:2981`. Line `:2963` is the sole site that adds to `reconciled_issues` in `utils/py/wave_reconcile.py` (`:2878,2963,2981,3109`).
   - `[Should]` **Unowned closer still leaks a missing (or unowned) issue into `reconciled_issues` when the newer owner is only in `metadata` (not `landing_items`):**
     - **Observed input:** Concrete code contradiction (Form 1 sibling guard omission) between `utils/py/wave_reconcile.py:2963` and `utils/py/wave_reconcile.py:1571-1574, 1644-1647, 2897-2913, 2917-2928, 2973-2982`:
       - `unreconciled_prs` (`:1571-1574`) and `unreconciled_commits` (`:1644-1647`) populate `metadata` with already-receipted newer closers while excluding them from `landing_items`; `--only-receipted` (`:2897-2913`) similarly drops unreceipted newer closers from `landing_items` while explicitly preserving them in `metadata` (`:2901`).
       - `issue_owners` (`:2917-2928`) is built over all of `metadata` (*"including when that closer already has a committed receipt"*, `:2919`), so `issue_owners[3003]` points to the newer closer (`('pr', '4004')`) even when only older closer `('pr', '4002')` is in `landing_items`.
       - Because `('pr', '4004')` is not in `landing_items` (and `catch_up_prs:1676` does not populate `confirmed_missing_issues`), `confirmed_missing_issues` (`:2879`) is empty. When the loop processes `('pr', '4002')`, `:2963` executes `reconciled_issues.update(set(linked_issues) - confirmed_missing_issues)`, adding `3003` to `reconciled_issues`; then `:2974-2977` sees `owner[1] != ('pr', '4002')` and executes `continue` before `:2978-2982` (`fetch_issue_state` / `reconciled_issues.discard`).
       - Consequently, `3003` remains in `reconciled_issues` passed to `run_subprocesses` (`:3109`) → `handle_marathon_plan_result` (`:2476`, `:1965-1978`), so a planner finding on `#3003` (including a confirmed-missing issue left untouched by `#4004`'s earlier run, or a deferred `--only-receipted` closer's issue) triggers `die(..., code=6)` and rolls back the entire run.
     - **Affected scope:** Any `--catch-up --qualify` (or `--only-receipted`) invocation where `landing_items` contains an older closer for `issue_num` while `issue_owners[issue_num]` resolves to a newer closer present in `metadata` but absent from `landing_items`.
     - **Falsifier:** A qualified catch-up fixture identical to `test/gh421-auto-wave-reconcile.sh:485-520` except `--pr 4004` is omitted from `argv` (simulating already-receipted `#4004` in `metadata` with only `#4002` returned by `discover`, or `--only-receipted` with `#4002` receipted and `#4004` deferred) where `planner.call_args.args[1]` excludes `3003` and `wave.main()` completes without exit 6. Under `721e4d2cfc9f`, `planner` receives `3003` in `reconciled_issues` and exits 6.
     - **Fix (smaller than the current patch):** Remove `confirmed_missing_issues` (`:2879`, `:2980`), remove `:2963` (`reconciled_issues.update(...)`), and remove `:2981` (`reconciled_issues.discard(issue_num)`). Instead, populate `reconciled_issues` inside the `for issue_num in action_issues:` loop immediately after the `owner` (`:2974-2977`) and `NOT_FOUND` (`:2978-2982`) guards:
       ```python
       if issue_num in linked_issues:
           reconciled_issues.add(issue_num)
       ```
       This deletes 4 lines, adds 2, eliminates the sidecar set, preserves exact behavior for all owned non-missing closers (including `--force-promote` and non-qualified runs), and guarantees neither a confirmed-missing issue nor an unowned closer can enter `reconciled_issues` in any catch-up ordering or receipt state.

2. **Regression quality & retained evidence:**
   - `[Pass]` **Pre-fix exit-6 reproduction and real planner attribution verified:** `test/gh421-auto-wave-reconcile.sh:485-520` wires `--pr 4004` (`Closes #3003. Closes #421.`, newer `2026-09-08`) ahead of catch-up `'4002'` (`Closes #3003.`, older `2026-09-07`), mocks `fetch_issue_state` to return `'NOT_FOUND'` for `3003` and `'CLOSED'` for `421` (`:503-504`), injects a real-shaped exit-4 JSON finding for `#3003` via `self.run_command` (`:115-118`, `:488-490`), and wraps the real `wave.handle_marathon_plan_result` (`:510`). At `0d1385078793`, `'4002'` re-added `3003` at `:2962` before skipping at `:2975`, causing real `handle_marathon_plan_result` (`:1966-1978`) to exit 6 and roll back; at `721e4d2cfc9f`, assertions verify one lookup for `3003` (`:514`), ownership-skip log (`:515`), `planner` called once with `{421}` (`:516-517`), unrelated-drift warning (`:518`), no rollback (`:519`), and `GH-421-fixture.md` promoted to `3-COMPLETED` (`:520`).
   - `[Pass]` **Retained provenance & summary match exact commits and counts:** `TESTS-RESULTS/2026-11-29+GH-1716/provenance.jsonl:7-11` and `SUMMARY.md:75-86` record the disposable-clone red control (`0d1385078793` with fixture from `721e4d2cfc9f`, `rc: 1`, `SystemExit: 6`) and all four green focused suites at `721e4d2cfc9f` (`gh421`: 37 tests — verified 37 `def test_` methods in `test/gh421-auto-wave-reconcile.sh`; `gh202`: 52; `wave-reconcile`: 23; `gh646`: 42).
   - `[Pass]` **Plan citation updated accurately:** `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:25` updates `catch_up_prs` to `utils/py/wave_reconcile.py:1652-1716`, matching `def catch_up_prs` (`:1652`) through its final `return` (`:1716`).

3. **Whole-file sweep notes (pre-existing, non-blocking):**
   - `[Nit]` Pre-existing log wording at `utils/py/wave_reconcile.py:2976` prints `newer PR #{owner[1][1]}` even when `owner[1][0] == "commit"` (from `unreconciled_commits:1644`). Out of scope for GH-1716.
   - `[Nit]` Pre-existing line references in `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:25` for the main landing loop (`2918-3036`, now `2930-3077`) and direct Jog closeout (`2620-2654`, now `2656-2689`) shifted slightly after the development refresh.
   - No other pre-existing defects in scope were found across `utils/py/wave_reconcile.py` or `test/gh421-auto-wave-reconcile.sh`.

**VERDICT:** FAIL
**Basis:** While `721e4d2cfc9f` fixes the same-run newer-then-older ordering case and its regression and retained provenance are solid, `utils/py/wave_reconcile.py:2963` still adds `linked_issues` to `reconciled_issues` before the `issue_owners` skip (`:2974-2977`). In the exact qualified catch-up / `--only-receipted` envelope where a newer owner exists in `metadata` (`:1572,1644,2901,2919`) without being in `landing_items`, `confirmed_missing_issues` is never populated and the older closer still leaks the missing/unowned issue into `reconciled_issues`, causing exit 6 on planner drift. Moving `reconciled_issues.add(issue_num)` inside the loop after `:2974-2982` (and dropping `confirmed_missing_issues`) is strictly smaller and closes all ownership orderings and receipt states.

handing off to Producer (codex) — max round (1/1) reached without approval (`STATUS: Escalated`); apply the ownership-gated `reconciled_issues.add` simplification and extend the GH-421 regression to cover a receipted-only newer owner.

### Producer · disposition

The [Should] finding reproduces on both the original head and the candidate when PR #4004 is metadata-only. The [comparison evidence](../../TESTS-RESULTS/2026-11-29+GH-1716/SUMMARY.md#independent-review-follow-up) keeps that open as a separate, pre-existing case. This update is scoped to the requested same-run ordering fix. The reviewer verdict remains FAIL overall and the one-round review is complete. The two pre-existing nits are outside this update.

<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
