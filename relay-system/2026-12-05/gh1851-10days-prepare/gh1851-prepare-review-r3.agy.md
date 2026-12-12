### 1. ANSWER

**Request changes on `0b3b0c62b`.** Every round-2 blocker (`GH-1771`, `GH-1794`, `GH-1631`, `GH-1754`, `GH-1776`) is genuinely resolved, all 20 captures' receipts/ownership/JSONL formats/`agy_safe` boundaries are clean, and four of the five rewritten command probes (`GH-1623`, `GH-1806`, `GH-1834`, `GH-1846`) are read-only and sound. However, Commit 3 introduced **one blocker** — `GH-1630`'s replacement `grep_present` probe on `utils/py/jog_run.py` matches the existing loop-top deadline check at line 3528 and therefore cannot flip to `landed` after any correct fix — plus **four should-fix items** (`GH-1630` Probe 2's `expect_nonzero: false` false-positive path, two stale checklist lines in `GH-1763` and `GH-1820` that contradict their updated contracts, and `GH-1732`'s still-broken research-receipt pointer that `qa-dispositions.md` claims was fixed).

---

### 2. Review Summary by Requested Area

1. **Round-2 blockers — all gone:**
   - **a. `GH-1771`:** `goal` (`:15`), `## Status` (`:27`), `## Acceptance` (`:40-41`), `## Acceptance — deviations from the issue` (`:45-46`, `[added]` + `[dropped]`), and `remediation.criteria` (`:84`) all agree that the hosted GitHub leg is unauthorized (no push, PR, or merge on any remote without explicit per-run authorization naming that remote) and that done requires a witnessed hosted result or recorded operator acceptance of the local-only result. `preflight/GH-1771.dry.json` reports `acceptance_fidelity.status = "match"` (`declared: 2`, `:106-114`) and `acceptance_inline` (`criteria: 2`, `lossless: true`, `:123-128`). Nothing invites a remote push, PR, or merge. (Two minor Phase 1 nits noted below.)
   - **b. `GH-1794`:** Gate (`:62`) walks `ast.Constant` strings (quote- and wrap-independent) and checks `+ [ ]`, `+ [x]`, `- [ ]`, `* [ ]`, `- [x]`, and negative `"text [ ] not a task"`. Phase 1 (`:128`) explicitly states the gate does not run the classifier and is not proof alone, names `replay-output.txt` (`RESULT: PASS`) and its owner (`orchestrator-owned`, matching `:101-105`), and `:130` includes the two receipts. (Minor AST edge cases noted below.)
   - **c. `GH-1631`:** Phase 1 (`:123`) now requires `RESULT: PASS` and explicitly states *"A FAIL line, or a missing log, means the item is not done."* A failed witness can no longer count as done.
   - **d. `GH-1754` and `GH-1776`:** Each carries one route consistently across `goal`, `## Status`, `## Acceptance`, `remediation.criteria`, and `## Phase 1` (`GH-1754`: code change only; `GH-1776`: supersession only) and states the alternative requires a refreshed contract. `skills/1-hourly/kickstart/SKILL.md` is absent from `GH-1754`'s `artifacts`, `lanes`, `Effective writable scope`, and `preflight/GH-1754.dry.json`.
2. **Receipts and markers across all 20 captures — all pass:**
   - **a.** Every new `TESTS-RESULTS/` file named in Phase 1 across all 20 captures is in `artifacts`, `artifacts_new`, covered by a `path_absent` probe, and owned by exactly one lane (verified in both declared `lanes` and `preflight/GH-*.dry.json` `lane_plan`).
   - **b.** Zero captures ask for a plain-text line inside `provenance.jsonl`; `GH-1623:121`, `GH-1806:164`, and `GH-1846:123` specify a final JSON record with `"result": "PASS"`.
   - **c.** Zero kernel or shared-ledger paths (`.tick/`, `src/project.js`, `releases.db`, `releases.sql`, `CHANGELOG.md`) appear in any `agy_safe` (or `lane_plan.agy_lane`) list (`GH-1723` keeps `CHANGELOG.md` in `orchestrator_only`).
3. **Probes on the base (`85b517e96`):** All 20 contracts (55/55 probes) evaluate `unfixed` on the base. Four of the five inspected command probes (`GH-1623`, `GH-1806`, `GH-1834`, `GH-1846`) are read-only to the repo and sound. **`GH-1630` Probe 1 is broken (Blocker 1)** and **`GH-1630` Probe 2 has an `expect_nonzero: false` false-positive path (Should-Fix 2)**.
4. **Regressions in Commit 3 (`HEAD` vs `HEAD~1`):** Found three checklist-vs-contract contradictions (`GH-1630:140`, `GH-1763:118`, `GH-1820:118`) and one unresolved research-receipt pointer (`GH-1732:32`). Acceptance lists in `GH-1771`, `GH-1754`, and `GH-1776` match their issues; zero home paths or account identifiers were added in `HEAD` (or anywhere in `85b517e96..HEAD` outside the pre-existing ledger); `HEAD`'s commit message ends with `Refs #1851` and has no GitHub closing keyword followed by an issue number.

---

### 3. Graded FINDINGS

1. **[Blocker] / BLOCKER — `PROJECT/1-INBOX/GH-1630-SUPERVISED-DEADLINE-FOLLOW-UPS.md:69-72`, `:140` (also `TESTS-RESULTS/2026-12-05+GH-1851/SUMMARY.md:28`, `relay-system/2026-12-05/gh1851-10days-prepare/qa-dispositions.md:48`)**
   - **What is wrong:** Commit 3 replaced `GH-1630`'s deadline probe with `{"type": "grep_present", "path": "utils/py/jog_run.py", "pattern": "monotonic\\(\\)\\s*>=\\s*deadline"}`. On the base, `utils/py/jog_run.py:3528` already has the legitimate loop-top check `if deadline is not None and time.monotonic() >= deadline:`. Because `grep_present` reads `landed` only when the pattern is **absent** from the whole file, inserting the required second deadline recheck between `hold_refusal`/`stale_evidence_refusal` (`:3578-3579`) and `jog_acquire_lease` (`:3594`) leaves line 3528 intact and keeps the probe `unfixed` forever after any correct fix. Phase 1 (`:140`) directly contradicts this (*"Insert the deadline recheck ... -> expect the deadline bug marker to read fixed"*), `SUMMARY.md:28` and `qa-dispositions.md:48` misclassify it as a bug marker, and `RC12` (`red-controls.txt:93-98`) never tested it.
   - **Smallest fix:** Remove this `grep_present` probe (the defect is an omission, not defective text) and rely on the required witness receipts (`run-cases.sh` + `provenance.jsonl`) — or replace it with a read-only `expect_nonzero: true` command probe that checks the slice between the hold lookup and `jog_acquire_lease` and exits `1` when anchors move — then update `GH-1630:140`, `SUMMARY.md:28`, `qa-dispositions.md:48`, `red-controls.txt`, and `preflight/GH-1630.dry.json`.

2. **[Should] / SHOULD-FIX — `PROJECT/1-INBOX/GH-1630-SUPERVISED-DEADLINE-FOLLOW-UPS.md:74-77`**
   - **What is wrong:** The status-table command probe uses `"expect_nonzero": false`, under which `eval_probes` treats **any** nonzero exit as `landed`. If `PROJECT/2-WORKING/GH-1476-RAW-TASK-PREPARATION.md` is missing or moved to `3-COMPLETED`, `open(...)` raises `FileNotFoundError` (exit 1) and reads `landed`. In addition, if the three non-empty lines under `## Status` are plain prose (no `|` pipes), `cells(b[0]) == cells(b[2]) == -1` exits `1` and also reads `landed`.
   - **Smallest fix:** Flip to `"expect_nonzero": true`, require `all(l.strip().startswith("|") for l in b)` and `cells(b[0]) == cells(b[2]) > 0`, and `sys.exit(0 if ... else 1)` so errors and non-table text fail safe as `unfixed`. Re-run `RC12` and `preflight/GH-1630.dry.json`.

3. **[Should] / SHOULD-FIX — `PROJECT/1-INBOX/GH-1763-ONE-PRE-LAUNCH-ASK.md:118`**
   - **What is wrong:** Commit 3 removed both `grep_absent` probes from `GH-1763`'s contract (`:63-72`) and added `:120` (*"The contract has no wording probe. The instruction is the deliverable and its wording is flexible..."*), but left Phase 1 `:118` intact: `- [ ] Re-run both fix-probe greps on the edited file -> expect both to match (bug gone): 'live-check|live check' and 'planned remote write|reconciles the plan'.` This checklist item directly contradicts both the contract and `:120`.
   - **Smallest fix:** Delete line 118 of `PROJECT/1-INBOX/GH-1763-ONE-PRE-LAUNCH-ASK.md`.

4. **[Should] / SHOULD-FIX — `PROJECT/1-INBOX/GH-1820-GH436-FIXTURE-PATH-SAFETY.md:118`**
   - **What is wrong:** Commit 3 added `TESTS-RESULTS/2026-12-05+GH-1820/fixture-isolation.txt` to `artifacts`, `artifacts_new`, `fix_probes` (`path_absent`), and Phase 1 `:119`, but left `:118` saying `- [ ] Commit only test/gh436-merge-cleanup.py ...`, contradicting the contract and `:119`.
   - **Smallest fix:** Update `:118` to say *"Commit only `test/gh436-merge-cleanup.py` and `TESTS-RESULTS/2026-12-05+GH-1820/fixture-isolation.txt` (git diff --stat must show no runtime edits to `skills/2-daily/merge-cleanup/scripts/`)"*.

5. **[Should] / SHOULD-FIX — `PROJECT/1-INBOX/GH-1732-SUITE-TEMP-DIR-LEAKS.md:32` and `relay-system/2026-12-05/gh1851-10days-prepare/qa-dispositions.md:51`**
   - **What is wrong:** `GH-1732:32` still points to the nonexistent `TESTS-RESULTS/2026-12-05+GH-1732/research/GH-1732.md` (the file lives at `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1732.md`). Commit 3 fixed `GH-1630`, `GH-1776`, and `GH-1806` and missed `GH-1732`, while `qa-dispositions.md:51` claims all four including `GH-1732` are `Addressed`.
   - **Smallest fix:** Change `+GH-1732/research/` to `+GH-1851/research/` at `PROJECT/1-INBOX/GH-1732-SUITE-TEMP-DIR-LEAKS.md:32`.

6. **[Nit] / NOTE — `PROJECT/1-INBOX/GH-1771-CHANGELOG-UNION-MERGE-TEST.md:122`, `:124`**
   - **What is wrong:** (a) `:124` still says *"until the operator either authorizes the hosted leg or accepts the local legs as the result"*, slightly behind `:27`, `:41`, `:46`, and `:84` which require *"a witnessed hosted result or the operator's recorded acceptance of the local-only result"* (authorization alone produces no result). (b) `:122` names `SUMMARY.md` and `provenance.jsonl` (*"commit both"*) without mentioning `local-merge-trial.log` (declared in `artifacts`/`artifacts_new`/`fix_probes`).
   - **Smallest fix:** Align `:124` with `:41` (`witnessed hosted result`) and mention `local-merge-trial.log` in `:122`.

7. **[Nit] / NOTE — `PROJECT/1-INBOX/GH-1794-PLUS-BRACKET-CHECKBOX-GAP.md:62` (AST gate boundary)**
   - **What is wrong:** The AST gate is much stronger than round 2's regex scraper and passes any minimal line-102 edit, but: (a) a valid fix that splits the pattern into concatenated constants (`BULLET + r"\[ \]"`) or uses `re.I` with `\[x\]` instead of `[xX]` fails the `ast.Constant` literal filter; (b) `any(...)` over all string constants could match an unused/docstring literal while line 102 stayed broken (mitigated by the two `grep_present` bug-marker probes at `:64-73` and the required `replay-output.txt` witness at `:128`); and `* [x] Verify` is not tested alongside `- [x] Verify`.
   - **Smallest fix:** Acceptable as-is given the `grep_present` probes and the Phase 1 disclaimer; optionally add `c(tick_pats, "* [x] Verify")` if touching the gate.

8. **[Nit] / NOTE — `PROJECT/1-INBOX/GH-1776-SWEEP-TIMEOUT-SUPERSEDE.md:66` and `PROJECT/1-INBOX/GH-1834-README-FLYWHEEL-SECTION.md:74`**
   - **What is wrong:** (a) `GH-1776:66` (`grep_present` `DEFAULT_SWEEP_TIMEOUT_S = 900`) would stay `unfixed` if a builder derives the Small-tier timeout at the call site (`merge_cleanup.py:3725`) while leaving `DEFAULT_SWEEP_TIMEOUT_S = 900` as a fallback constant, even though `:42`/`:136` permit deriving from policy/tier. (b) `GH-1834:74` only searches inside the Flywheel section for reference-link definitions, so valid markdown reference definitions placed at the bottom of `README.md` would fail, and if the `Flywheel` heading were renamed without `"Flywheel"`, `else: section = t` falls back to scanning the whole `README.md`.
   - **Smallest fix:** In `GH-1776:136`, clarify that `DEFAULT_SWEEP_TIMEOUT_S = 900` itself should be updated/replaced; `GH-1834:74` is fine as-is (inline links are `README.md`'s existing style), or optionally resolve file-level reference definitions only for `[label][id]` references found in `section`.

9. **[Nit] / NOTE — `PARKED/2026-12-05-gh1851-prepare-sweep.md:9`**
   - **What is wrong:** States `"131 inferred paths added to 71 declared across 20 contracts"`, whereas Commit 3 added 10 new receipt artifact paths so the actual declared count is `81` (matching `SUMMARY.md:174` and `effective-scope.tsv`).
   - **Smallest fix:** Change `71` to `81` at `PARKED/2026-12-05-gh1851-prepare-sweep.md:9`.

10. **[Pass] — Verified clean areas**
    - All four round-2 blockers (`GH-1771`, `GH-1794`, `GH-1631`, `GH-1754`/`GH-1776`) are resolved as described in Area 1.
    - All 20 captures' Phase 1 `TESTS-RESULTS/` receipts, `artifacts_new`, `path_absent` probes, single-owner lane assignments, `Effective writable scope` tables, and `preflight/GH-*.dry.json` contracts match 100%; zero plain-text lines in `provenance.jsonl`; zero kernel/shared-ledger paths in `agy_safe`.
    - Command probes in `GH-1623`, `GH-1806`, `GH-1834`, and `GH-1846` are read-only to the repo, evaluate `unfixed` on the base, and handle the round-2 edge cases (`GH-1846` verified `ok(10)=True`, `ok(11)=ok(15)=ok(16)=False` directly against `adapters/t3.py`).
    - Zero home paths or account identifiers added in `HEAD` (or non-ledger files in `85b517e96..HEAD`), and zero GitHub closing keywords in `HEAD`'s commit message.

---

### What I checked

- **Contracts read and evaluated on base (all 20 evaluated via `swarm_preflight.eval_probes`; 12+ inspected in full against target base files):**
  - Evaluated all 20 (`GH-1623`, `GH-1630`, `GH-1631`, `GH-1665`, `GH-1686`, `GH-1723`, `GH-1732`, `GH-1754`, `GH-1763`, `GH-1771`, `GH-1776`, `GH-1789`, `GH-1794`, `GH-1799`, `GH-1803`, `GH-1806`, `GH-1818`, `GH-1820`, `GH-1834`, `GH-1846`) against base `85b517e96` and checked all 20 `preflight/GH-*.dry.json` files (including direct read of `GH-1771.dry.json` and `GH-1754.dry.json`).
  - Evaluated every probe directly against live base source files for **12 contracts**: `GH-1623` (`test/skills-army-hq.sh`), `GH-1630` (`utils/py/jog_run.py:3520-3605`, `PROJECT/2-WORKING/GH-1476-RAW-TASK-PREPARATION.md:1-40`), `GH-1723` (`utils/py/wave_reconcile.py:2963`), `GH-1754` (`skills/1-hourly/kickstart/scripts/build_queue.py:526`), `GH-1776` (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3795-3835`), `GH-1789` (`relay-automation/new-relay.sh`, `skills/1-hourly/relay-xyz/SKILL.md`), `GH-1794` (`skills/3-weekly/stale-issues/scripts/stale_issues.py`), `GH-1806` (`relay-automation/README.md`, 4 doc targets), `GH-1818` (`skills/2-daily/merge-cleanup/scripts/batch_record.py:439`, `TESTS-RESULTS/2026-12-02+GH-1780/README.md:7`), `GH-1820` (`test/gh436-merge-cleanup.py:1226`), `GH-1834` (`README.md:160-200`), and `GH-1846` (`skills/3-weekly/task-sync/scripts/adapters/t3.py:225-290`, `skills/3-weekly/task-sync/SKILL.md:90-125`).
- **Live GitHub issues read via `gh issue view` (16):** `#1623`, `#1630`, `#1631`, `#1723`, `#1754`, `#1763`, `#1771`, `#1776`, `#1789`, `#1794`, `#1799`, `#1806`, `#1818`, `#1820`, `#1834`, `#1846`. (Did not re-fetch `#1665`, `#1686`, `#1732`, `#1803`, whose `## Acceptance` sections were unchanged in Commit 3.)
- **Commits, receipts, and governance files read:** `git log --oneline -4`, `git show --stat HEAD`, full `git show HEAD -- PROJECT/`, `relay-system/2026-12-05/gh1851-10days-prepare/{qa-dispositions.md,gh1851-prepare-review-r2.codex.md,gh1851-prepare-review-r2.agy.md}`, `TESTS-RESULTS/2026-12-05+GH-1851/{SUMMARY.md,red-controls.txt,effective-scope.tsv,overlaps.json}`, `PARKED/2026-12-05-gh1851-prepare-sweep.md`, and `utils/py/swarm_preflight.py` (`eval_probes`).
- **Not run (read-only review):** Did not run mutation-heavy test suites, `validate.sh`, or builder lanes.

---

### 4. RECOMMENDATION

Fix `GH-1630`'s unsatisfiable `grep_present` deadline probe and its `expect_nonzero: false` status-table probe, delete/update the stale checklist lines in `GH-1763:118` and `GH-1820:118`, repair `GH-1732:32`'s research-receipt path, and rerun preflight on the touched captures.

VERDICT: REQUEST CHANGES
