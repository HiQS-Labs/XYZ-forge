# RELAY · GH-1716 final QA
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
6. **Manual relay: commit only the relay file** (`relay(gh-1716-final-qa): <role> r<N>`); no push.
   **Driven turn (relay-drive, marathon): do not run git — the harness commits the turn.** **Stop** and report one line.
7. **Hand off explicitly — EVERY turn, not just the first** (GH-268). End your turn by naming who acts
   next and what they should do: *"handing off to <other role> — go to the <other> window and say
   'take your turn'"*, or *"relay closed (Approved), no further turn needed"*. (The window wording is
   for a manual relay; in a driven turn, name the next role.) The beta report singled
   this out: the Reviewer turn never told the user to return to the Producer window, so a relay that
   was merely waiting looked stalled. A turn that ends without this line is not finished.

## Setup
- Artifact under review: Committed implementation and evidence at `70c0e161b430d16b413cc7c2c4ef7973ae462bc8`.
- Reviewer: agy   ·   Producer: codex
- Started: 2026-11-29
- Definition of Done: Review the exact HEAD above. Scope is the existing local/hosted wave reconciler and GH-1716, with commensurate complexity. Gate qualification happens outside this review worktree after approval.

   Read `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md`, its approved plan relay `relay-system/2026-11-29/gh1716-plan-agy.md`, the changed source and test, and `TESTS-RESULTS/2026-11-29+GH-1716/SUMMARY.md` plus provenance.jsonl. The base for candidate delta is `cf22c444a86b59b32823a68af19ae7b8b11dd56a` (from development); the separate live baseline is the original development snapshot. GH-1716 tracks the fix. Origin GH-1713 remains under the hosted reporter and GH-926 (transferred issues) is a separate follow-up.

   1. Trace missing issue handling through the issue helper, active-doc/roadmap catch-up scan, selected landed PR, references, force-promotion, planner attribution, Jog transition and hosted skip reporter. Confirm per-landing qualification remains intact.
   2. Evaluate the exact issue diagnostic and REST wire checks against deletion, missing 404, transfers, access-masked 404, malformed output, auth/rate/network/CLI errors, and positive OPEN/CLOSED plus legacy offline behavior. Flag only a reproducible risk affecting this envelope.
   3. Test-honesty audit: What rejects the unchanged reconciler from delivery? Cite observed red controls, what the fixtures stub, what real state and CLI paths they exercise, any reversed historical invariant, and what the live smoke does and does not establish. Existing suite only, no new gates or writers.
   4. Check the final git diff and scope, ledger rating, receipt revisions, and examine both exact-code proof and limitations. Verify independent plan approval and resolve proper signal routing of GH-1713 and #1716.
   5. Write graded conclusions in this relay file only and cite relevant spans. No fixture or gate execution in the worktree. Set STATUS: Approved only with VERDICT: PASS. Do not declare a gate run; the separate committed test receipts are producer evidence.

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

Reviewed exact `HEAD` `70c0e161b430d16b413cc7c2c4ef7973ae462bc8` against development base `cf22c444a86b59b32823a68af19ae7b8b11dd56a` (`8 files changed, 487 insertions(+), 9 deletions(-)`; read-only AST/syntax check passed: `ast.parse` on `utils/py/wave_reconcile.py` -> `AST OK`, `bash -n test/gh202-wave-reconcile-issue-state.sh` -> `BASH -N OK`). Swept full `test/gh202-wave-reconcile-issue-state.sh:1-493`, touched seams in `utils/py/wave_reconcile.py:325-419,1652-1710,1944-1983,2239-2315,2656-2689,2885-3110`, `utils/py/hosted_lane_report.py:1-152`, and `.github/workflows/wave-reconcile.yml:1-96`; no unrelated pre-existing defects found in those seams.

1. **Missing-issue lifecycle trace & per-landing qualification:**
   - `[Pass]` **Issue helper & active-doc/roadmap catch-up scan:** `fetch_issue_state` (`utils/py/wave_reconcile.py:355-390`) returns `"NOT_FOUND"` only after exact GraphQL miss + REST confirmation (`:380-383`). `catch_up_prs` (`:1658-1677`) scans manifests, nonterminal `roadmap_items`, and `PROJECT/{RECONCILE_FOLDERS}/GH-*.md`, and skips timeline retrieval whenever `fetch_issue_state(...) != "CLOSED"` (`:1676`).
   - `[Pass]` **Per-landing qualification preserved:** `unreconciled_prs` (`:1672`) and `qualify_landings` (`:2914`) execute before the per-landing issue loop (`:2929-3075`), so a landed PR whose closer is `"NOT_FOUND"` retains its qualification receipt.
   - `[Pass]` **Selected landed PR, force-promotion, planner attribution, references, Jog, and hosted skip reporter:**
     - Closer & `--force-promote`: in `for issue_num in action_issues:` (`:2972-2980`), `if issue_state == "NOT_FOUND": reconciled_issues.discard(issue_num); continue` runs before `find_active_doc_for_issue` (`:2981`), `_may_terminalize_issue` (`:2997,:3032`), `record_merge_evidence` (`:2995`), `ship_manifest_items` (`:3007,:3034`), `validate_and_update_doc` (`:3009`), and `update_roadmap_entry` (`:3016,:3035`), preventing both issue-specific writes (even under `--force-promote`) and planner attribution in `handle_marathon_plan_result` (`:1965-1978`, called via `run_subprocesses` `:3103-3108`).
     - Reference-only mentions (`:3058-3074`): `is_open = (issue_state == "OPEN") or (issue_state is None and is_multiphase)` (`:3071`) evaluates `False` for `"NOT_FOUND"`, skipping `record_merge_evidence` (`:3074`).
     - Jog closeout (`reconcile_delivered_issue`, `:2671-2672`): still requires `fetch_issue_state(...) == "CLOSED"` and exits 6 on `"NOT_FOUND"`.
     - Hosted skip reporter (`utils/py/hosted_lane_report.py:35,40,65,126-127`, `utils/py/wave_reconcile.py:44,382`): `log("  Issue #{issue_num} is missing on GitHub — leaving issue artifacts untouched")` does not start with `wave-reconcile: SKIPPED ` or `wave-reconcile: ERROR — `, so the hygiene-skip attention signal never fires for a missing issue.

2. **Exact GraphQL diagnostic & REST wire checks:**
   - `[Pass]` **Fail-closed envelope preserved (`utils/py/wave_reconcile.py:325-390`):**
     - GraphQL guard (`:380-381`) requires exact `r.returncode == 1` and `r.stderr.strip() == f"GraphQL: Could not resolve to an issue or pull request with the number of {issue_num}. (repository.issue)"`.
     - Deletion (`:340-341`): `gh api repos/{owner}/{repo}/issues/{issue_num}` exit 1 with JSON dict `("410", "This issue was deleted")` -> `True`.
     - Missing 404 vs access-masked 404 (`:342-350`): exact `("404", "Not Found")` requires `gh api repos/{owner}/{repo}/issues?per_page=1 --jq type` exit 0 and stdout `"array"`; permission-masked 404 fails the listing check and returns `False` -> exit 6.
     - Transfers (`:334-335`): REST redirect returns exit 0 (`returncode != 1`) -> `False` -> exit 6.
     - Malformed output & auth/rate/network/CLI errors (`:336-338,351-352,375-377,384-390`): non-JSON, non-dict, `OSError`, `ValueError`, unresolved `{owner}/{repo}`, or non-matching diagnostics all fail closed at exit 6.
     - Positive `OPEN`/`CLOSED` (`:388`) and legacy offline manifest `None` (`:362-366`) keep their exact semantics. No reproducible risk found within the stated envelope.

3. **Test-honesty audit (existing suite only; no new gates or writers):**
   - `[Pass]` **Red control rejects unchanged reconciler:** Producer evidence (`TESTS-RESULTS/2026-11-29+GH-1716/SUMMARY.md:7-22`, `provenance.jsonl:1`) ran the final fixture (`7fc73e1e531a`) against the original reconciler (`b82a45bd54f3`) in a disposable full clone and recorded `48 pass, 4 fail` (`rc=1`): all three missing-issue runs (`deleted:4002`, `missing:4003`, `deleted:4004`) exited 6 and the next landing (`4005`) failed to record OPEN merge evidence.
   - `[Pass]` **Fixture stubs vs real paths & no reversed invariants:** `test/gh202-wave-reconcile-issue-state.sh:75-82,304-354,394-403` stubs `gh` (`pr`/`issue`/`api`, failing exit 2 on unexpected API endpoints at `:348-349`), `releases_app.py`, `export_timeline.py`, `pdda.sh`, and `marathon-plan.sh`, while exercising the real `utils/py/wave_reconcile.py` CLI (`main()`, `catch_up_prs`, `fetch_issue_state`, `_rest_confirms_issue_missing`, landing loops, `record_merge_evidence`, `RollbackJournal`, git cleanliness). Pre-existing assertions (`:1-425`) are intact; rate-limit fail-closed (`:382`) was tightened from `-ne 0` to `-eq 6`. No new test file, `validate.sh` entry, gate, or writer was added (GH-831 compliant).
   - `[Pass]` **Live smoke scope & limitations honestly bounded:** Producer's read-only `--dry-run` smoke on real PR `#1586` (`SUMMARY.md:58-73`, `provenance.jsonl:5-6`) establishes that real GitHub GraphQL exit 1 + HTTP 410 deletion for `#1585` transitions from exit 6 (baseline `b82a45bd54f3`) to exit 0 with ordinary missing-issue logging (candidate `2d14665c1e5d`). It does *not* exercise live writes, `--catch-up`/`--qualify`, live 404+list/transfer/403 wire paths (covered by `gh202` stubs), or full `validate.sh` qualification (which occurs in a disposable clone post-approval).

4. **Final diff, scope, ledger rating, receipt revisions, plan approval, and issue routing:**
   - `[Pass]` **Diff, scope, and ledger rating:** `cf22c444a86b..70c0e161b430` touches only the 8 expected files (`wave_reconcile.py`, `gh202`, `GH-1716` doc, plan relay, `SUMMARY.md`, `provenance.jsonl`, `releases.db`/`releases.sql`). Ledger rating `94/88/50/84` in `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:40` matches `releases.sql:1093` (`rmi-01M8MFTNSG5HRPZCN7CJ1PM96T`, `In progress`, `🚧`).
   - `[Pass]` **Receipt revisions:** `git diff 7fc73e1e531a..70c0e161b430 -- utils/py/wave_reconcile.py test/gh202-wave-reconcile-issue-state.sh` is empty, matching the focused `gh202` (`52 pass, 0 fail`), `gh421` (`36 tests OK`), and `gh646` (`42 tests OK`) Producer receipts (`provenance.jsonl:2-4`). `git diff 2d14665c1e5d..70c0e161b430 -- utils/py/wave_reconcile.py` changes only docstrings (`:358-359,396-397`), confirming `SUMMARY.md:4` for the `live-smoke` receipt (`provenance.jsonl:6`).
   - `[Pass]` **Independent plan approval & issue routing:** `relay-system/2026-11-29/gh1716-plan-agy.md:166-202` records `STATUS: Approved` (`VERDICT: PASS`) attested at `65fbe69ff48e` (`5cc8df26c`). `PROJECT/2-WORKING/GH-1716-WAVE-MISSING-ISSUE.md:2-3,23,29,36` correctly routes the fix to `#1716`, leaves origin `#1713` to `hosted_lane_report.py`'s auto-close on the next green dispatch, and keeps `#926` (transferred issues) separate.

*(Note: no fixture or gate was executed in this review worktree; all test/smoke results cited above are Producer evidence committed in `TESTS-RESULTS/2026-11-29+GH-1716/`. Gate qualification runs outside this worktree after approval.)*

**VERDICT:** PASS
**Basis:** The committed implementation at `70c0e161b430d16b413cc7c2c4ef7973ae462bc8` matches the approved plan (`65fbe69ff48e`), preserves fail-closed semantics across all non-confirmed error/transfer/access-masked paths, leaves missing-issue artifacts untouched across catch-up, closers, references, `--force-promote`, and planner attribution without firing the hosted skip marker, and is backed by honest disposable-clone red-control, focused-suite, and read-only live-smoke Producer receipts.

relay closed (Approved), no further turn needed.


### Attestation · relay-drive — 2026-11-29T20:36:21Z
task: RELAY-gh1716-final-agy
reviewer: agy
status: Approved
reviewed-head: 70c0e161b430d16b413cc7c2c4ef7973ae462bc8
added-range: 9845+8219
added-sha256: 193bca08c3a9d660e1477756f038f5675e6c02d61a730de54bba6b8325948f33
gate-run: undeclared
<!-- ↓↓↓ NEXT TURN goes here (append above nothing — this marker stays last) ↓↓↓ -->
