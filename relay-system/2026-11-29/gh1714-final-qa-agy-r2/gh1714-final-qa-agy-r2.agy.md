## 1. ANSWER

**Code revision `66cf70616` is clean and every Round 1 code, evidence-script, citation, and privacy finding is resolved — but one new receipt contradiction blocks publishing as-is (`FIX THEN PUBLISH` / `STATUS: Changes requested`).**

1. **Round 1 findings:** All 7 rows in Producer Round 2 (all four Agy Round 1 blockers, the Codex capture-race/A3/citation findings, and the docstring nits) are genuinely fixed in `66cf70616` and the refreshed receipts, confirmed by read-only scratch probes.
2. **Anything new wrong:** Yes — **one `[Should]` artifact contradiction in the new A5 receipts**: `TESTS-RESULTS/2026-11-29+GH-1714/suites-and-gate.log:4` reports `checks printed: 265 pass, 0 fail`, whereas `TESTS-RESULTS/2026-11-29+GH-1714/SUMMARY.md:11`, `TESTS-RESULTS/2026-11-29+GH-1714/provenance.jsonl:16`, and `relay-system/2026-11-29/gh1714-final-qa.md:184` all report `262 pass, 0 fail`. Four minor `[Nit]` items are also noted below (none requires code rework).
3. **Publication set:** Clean and strictly limited to this lane's **24 files** (`git diff --name-only b82a45bd5...HEAD`): 2 Kickstart files, 11 files under `TESTS-RESULTS/2026-11-29+GH-1714/`, and 11 files under `relay-system/2026-11-29/gh1714-*`. Zero ledger changes, zero new `test/` suites, zero new Bash scripts, none of the 46 unrelated relay files appear in any commit on `b82a45bd5..HEAD`, and `HEAD` has zero privacy hits across all 24 files.

---

## 2. FINDINGS

### New findings

- **[Should] A5 pass-count contradiction across committed receipts (`265` vs `262`)** (`TESTS-RESULTS/2026-11-29+GH-1714/suites-and-gate.log:4` vs `TESTS-RESULTS/2026-11-29+GH-1714/SUMMARY.md:11`, `TESTS-RESULTS/2026-11-29+GH-1714/provenance.jsonl:16`, `relay-system/2026-11-29/gh1714-final-qa.md:184`).
  - **Observed input:** Direct read of the four committed files: `suites-and-gate.log:4` states `checks printed: 265 pass, 0 fail`, while `SUMMARY.md:11` (`262 pass, 0 fail`), `provenance.jsonl:16` (`pass; gh280 262 pass, 0 fail; ...`), and Producer Round 2 (`gh1714-final-qa.md:184`: `suites-and-gate.log records gh280 at 262 pass and 0 fail`) all cite `262`.
  - **Affected scope:** Committed A5 evidence consistency (`SUMMARY.md`, `provenance.jsonl`, `suites-and-gate.log`).
  - **Falsifier:** Reconcile `SUMMARY.md:11` and `provenance.jsonl:16` with the exact summary line printed by `test/gh280-jog-marathon-adapter.sh:1693` in `suites-and-gate.log:4` so all three receipts agree on the same count.

- **[Nit] Concurrent `.partial` creation after preflight raises an uncaught `FileExistsError` rather than `sys.exit`** (`skills/1-hourly/kickstart/scripts/build_queue.py:429-431, 609`).
  - Scratch probe (`[late .partial dir]`): when a second writer creates `<capture>.partial` after preflight, `partial.mkdir(parents=True)` at line 609 raises `FileExistsError` (exits non-zero, writes no `--out`, and clobbers neither `<capture>` nor the rival `.partial`). Wrapping line 609 in `try / except FileExistsError: sys.exit(...)` would match line 431's clean CLI diagnostic; optional.

- **[Nit] Relay Round 2 header and handoff line omitted** (`relay-system/2026-11-29/gh1714-final-qa.md:7-9, 190`).
  - Commit `f2957b3de` flipped `NEXT: Reviewer` but left `ROUND: 1 / 3` instead of bumping to `ROUND: 2 / 3` (ground rule 5, line 63) and omitted the explicit handoff line (ground rule 7, lines 67–72).

- **[Nit] A3 red-control check is printed but not folded into `ok`, and `privacy-scan.log` predates commit `f2957b3de`** (`TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence.py:179-185`, `TESTS-RESULTS/2026-11-29+GH-1714/provenance.jsonl:17`).
  - `gh1714_evidence.py:180` computes `ok` without including `rest(tb, left) != rest(altered, left)` (line 185 evaluates and prints it as `True`).
  - `privacy-scan.log` was recorded at `7e9c65484` before `f2957b3de` appended Round 2 to `gh1714-final-qa.md`; our independent scan over all 24 `HEAD` files confirmed zero new hits.

- **[Nit] Intermediate branch commits retain the owner's public login before redaction** (`git rev-list b82a45bd5..HEAD`: commits `9a13bf0dd` and `6ce031067`; `relay-system/2026-11-29/gh1714-plan-qa.md:143`, `relay-system/2026-11-29/gh1714-final-qa-agy/gh1714-final-qa-agy.agy.md:42`).
  - Commit-history scan over every commit in `b82a45bd5..HEAD` (exit `0`) found **zero** machine/scratch paths, zero keys/PATs, and zero personal names in any commit; only the GitHub login (already public in git `Author:` headers and `TESTS-RESULTS/2026-11-19+GH-1527/queue-replay-1.md`) appears in `9a13bf0dd` (1 line) and the deleted directory in `6ce031067` (2 lines). Also note that `6ce031067` / `7e9c65484` redacted earlier turns strictly for login scrubbing without changing any finding or verdict (leaving the slightly self-referential phrase `contains <owner> twice` in `gh1714-final-qa-agy.agy.md:42`).

### Round 1 findings — per-finding verification

- **[Pass] Round 1 Blocker #1 (Agy & Codex) — `_view()` step matching and unused-entry rejection: RESOLVED** (`skills/1-hourly/kickstart/scripts/build_queue.py:443-448, 618-619`; `TESTS-RESULTS/2026-11-29+GH-1714/a1-a6.txt:53-58`).
  - `_view()` now checks `head.get("step") != step or head.get("number") != num` (`build_queue.py:445-447`), and lines `618-619` refuse any non-empty `lookups` before `render()` and `--out`.
  - Independent read-only scratch probe (`python3 -`, exit `0`) on `build_queue.py`:
    - `[mixed live+replay] live_rc=0 rep_rc=0 ident=True parked_903=2`
    - `[mixed reversed] rc=1 out_empty=True msg='build_queue: the lookup log has 1 unused entries (--lookups-json)'`
    - `[state live+replay] live_rc=0 rep_rc=0 ident=True`
    - `[state drop-first] rc=1 out_empty=True msg='build_queue: the lookup log is out of step at selection #903 (--lookups-json)'` (exact Round 1 falsifier)
    - `[state swapped] rc=1 out_empty=True msg='build_queue: the lookup log is out of step at selection #903 (--lookups-json)'`
    - `[state trailing-extra] rc=1 out_empty=True msg='build_queue: the lookup log has 1 unused entries (--lookups-json)'`

- **[Pass] Round 1 Should (Codex) — Post-preflight capture protection: RESOLVED** (`skills/1-hourly/kickstart/scripts/build_queue.py:429-431, 609-617`; `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence.py:227, 259-263`; `TESTS-RESULTS/2026-11-29+GH-1714/a1-a6.txt:52, 59`).
  - Preflight refuses a stale `.partial` directory (`build_queue.py:429-431`); publish writes exclusively into `partial` (`open(..., "x")`, lines `609-612`) and renames once via `os.rename(partial, capture)` (`613-617`), cleaning up `partial` and exiting non-zero before `render()`/`--out` on `OSError`.
  - Independent scratch probe (exit `0`):
    - `[pre-existing empty capture dir] rc=0 err='' out_nonempty=True files=['daily_goals.json', 'issues.json', 'lookups.json', 'pr_meta.json', 'pr_minder.json', 'replay.json']`
    - `[late non-empty dir] rc=1 ... out_empty=True kept=["earlier capture"] partial_left=False`
    - `[late regular file] rc=1 ... out_empty=True kept='sentinel-file' partial_left=False`

- **[Pass] Round 1 Blocker #2 (Agy) / Should (Codex) — A4 singleton controls and missing-entry check: RESOLVED** (`TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence.py:89, 234-263`; `TESTS-RESULTS/2026-11-29+GH-1714/a1-a6.txt:53-59`).
  - `meta(n)` now uses `{"login": "o"}` (`gh1714_evidence.py:89`). Mixed and changed-state one-row controls assert `rc3 == 0`, non-empty output, and exact per-number routing (`clean == [902, 904]` at lines `243-244`; `line_for(live2, 903) == ""` and `"held" in line_for(onerow2, 903)` at line `255`). Completeness (`line 234`) requires non-zero exit, empty `--out`, and `out of step at selection #1684` in stderr.

- **[Pass] Round 1 Should (Codex) — A3 exact moves and remaining-output comparison: RESOLVED** (`TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence.py:45-66, 174-192`; `TESTS-RESULTS/2026-11-29+GH-1714/a1-a6.txt:16-40`).
  - `needs()` (`lines 45-51`) reads only the leading number of each parked bullet; `moves()` (`lines 174-186`) requires exact nine-ID equality (`left == gained == sorted(expected)` with `len(expected) == 9` on live at line `190`), prior `unclassified` reasons, identical remaining output via `rest()`, and demonstrates detection of one altered numbered queue line (`lines 179, 185`).

- **[Pass] Round 1 Blocker #3 (Agy) / Should (Codex) — A5 suite run & provenance revision binding: SUBSTANTIVELY RESOLVED (count typo tracked above)** (`TESTS-RESULTS/2026-11-29+GH-1714/suites-and-gate.log:1-28`, `TESTS-RESULTS/2026-11-29+GH-1714/provenance.jsonl:1-17`).
  - `suites-and-gate.log` records `gh280` (`rc=0`), `ci-local.sh --fast` (`rc=0`, PDDA no errors), and unchanged disposable-clone identity (`changed=0`) on `7e9c65484` (verified `git diff 66cf70616..HEAD -- skills/` exited `0` with empty diff). All 17 `provenance.jsonl` rows parse cleanly and every cited log file exists (`[provenance.jsonl] rows=17 missing_logs=[]`), and A1 still matches `b82a45bd5` byte-identically (`[A1] base_rc=0 cand_rc=0 ident=True sha=4c383133b71ae6ee 4c383133b71ae6ee`).

- **[Pass] Round 1 Blocker #4 (Agy) / Should (Codex) — Privacy scan and publication scope: RESOLVED** (`TESTS-RESULTS/2026-11-29+GH-1714/gh1714_privacy_scan.py:1-53`, `TESTS-RESULTS/2026-11-29+GH-1714/privacy-scan.log:1-6`, `git diff --stat b82a45bd5...HEAD`).
  - The copied GH-1700 log is replaced with a live GH-1714 scan over the 24-file publication set with a 2-of-2 planted control. Independent scan over all 24 files at `HEAD` (exit `0`) found zero keys/PATs, zero machine/scratch path prefixes, zero emails, and zero owner-login hits (only the reviewed `home/scratch` prose phrase in `gh1714-final-qa-agy.agy.md:42`). `git log --name-status b82a45bd5..HEAD` confirms none of the 46 unrelated relay records were ever committed on this branch.

- **[Pass] Round 1 Should (Agy) / Nit (Codex) — Docstring synopsis and `SKILL.md` citation boundaries: RESOLVED** (`skills/1-hourly/kickstart/scripts/build_queue.py:14, 37-47`, `skills/1-hourly/kickstart/SKILL.md:39, 578, 583-584, 591, 593`).
  - `build_queue.py:14` now cites `issue rules 1-4`; lines `37-47` accurately document `issues.json` fallback, atomic `.partial` rename, and `--lookups-json` step/unused-entry refusal.
  - Read-only citation probe (exit `0`) verified **every** `build_queue.py:`/`BQ:` span in `SKILL.md` exact: `SKILL.md:39` (`356-361, 620-623`), `SKILL.md:578` (`402-417, 423-435` and `356-361, 620-623`), `SKILL.md:583` (`478, 508-509, 522-531`), `SKILL.md:584` (`275-301`), `SKILL.md:591` (`102-108, 338-352`), and `SKILL.md:593` (`169`).

swept file: yes

---

## 3. RECOMMENDATION

Keep code revision `66cf70616` unchanged, reconcile the `265 pass` vs `262 pass` A5 count mismatch across `SUMMARY.md:11`, `provenance.jsonl:16`, and `suites-and-gate.log:4` (and bump `ROUND: 2 / 3` in `gh1714-final-qa.md:9`), then publish.

STATUS: Changes requested
FIX THEN PUBLISH
CONFIDENCE: High — every code fix, citation span, A1 hash, provenance entry, and privacy/scope check across both `HEAD` and full branch history `b82a45bd5..HEAD` was directly verified with read-only probes.
