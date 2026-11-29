## Paraphrase First (GH-1414)

**What this proposes**
GH-1714 adds four changes to Kickstart's queue builder (`build_queue.py`) and skill instructions (`SKILL.md`). First, `--save-inputs DIR` captures a live run's fetched inputs (`pr_minder.json`, `pr_meta.json`, `issues.json`), `replay.json` (arguments plus ready replay command), and—when scoped by `--daily-goals`—`daily_goals.json` plus an ordered `lookups.json` log of every extra issue lookup, refusing replay flags, non-empty `DIR`, or `--out` overlapping `DIR` before any fetch or write. Second, a replay-only `--lookups-json` flag replays each logged lookup at the step that requested it and exits if a required lookup is missing. Third, three record-title shapes are added to `OUT_OF_SCOPE` without changing closed-list precedence, and Kickstart's two queue commands pass `--save-inputs` with recomputed router line citations.

**How the existing system works, per this document**
The base router fetches live PR and issue data (or reads saved JSON files under `offline_replay` guards), applies daily-goals scoping with supplemental selection and closing-target safety lookups, classifies items in fixed closed-list order, and writes the rendered queue to `--out`. Previously, it could not save live inputs directly, and a merged one-row-per-number capture could not replay a run where selection and safety lookups for the same issue observed different states. Kickstart's `SKILL.md` invokes `build_queue.py` from two commands and cites exact line numbers in the router.

**What it's not**
It is not a change to `OUT_OF_SCOPE` precedence, fail-closed rules, queue ordering, or resume behaviour; it introduces no new test suite, gate, Bash script, or ledger change, and does not land while Run C (#1695) is live.

---

## 1. ANSWER

**Changes requested (FIX THEN PUBLISH).** The core `--save-inputs`, `OUT_OF_SCOPE`, and old-replay-path design is sound and proportionate, and the ordered lookup log closes the round-3 changed-state design gap in principle—**but four blockers remain**: (1) `_view()` in `build_queue.py:438` ignores `step` in `--lookups-json`, so dropping a `selection` entry silently consumes a `safety` entry for the same issue number and exits `0` with a corrupted queue; (2) A4's mixed-lookup red control in `gh1714_evidence_a3.py:81,189-195` passed on an uncaught `AttributeError` and empty output file (`"author": "o"` instead of `{"login": "o"}`); (3) A5's cited receipt `suites-and-gate.log` does not exist and A5 is missing from `provenance.jsonl`; and (4) `TESTS-RESULTS/2026-11-29+GH-1714/privacy-scan.log` is a copy-pasted scan from **GH-1700** while `relay-system/2026-11-29/gh1714-plan-qa.md:143` contains the owner's GitHub login. Two shifted router line citations in `SKILL.md:578,591` also truncate the newly added lines.

---

## 2. FINDINGS

- **[Blocker] `_view()` ignores `"step"` in `--lookups-json`, letting a missing selection lookup consume a safety lookup and exit `0` with a wrong queue** (`skills/1-hourly/kickstart/scripts/build_queue.py:436-444, 519, 549`; `skills/1-hourly/kickstart/scripts/build_queue.py:43`).
  - Plan revision 4 and the docstring state that `--lookups-json` "hands each logged row back at the step that asked for it" and "a replay needing a lookup the log lacks exits." Line 438 checks only `lookups[0].get("number") != num` and ignores `lookups[0].get("step") != step` (and never rejects unconsumed trailing entries after line 559).
  - Observed input: Scratch probe on the real CLI using A4's changed-state fixture (`#900` selecting `#901` and `#903`; PR `#901` closing `#903`; live `lookups.json` = `[{"step":"selection","number":903,"row":<CLOSED>}, {"step":"safety","number":903,"row":<OPEN HELD>}]`). After deleting entry 0 (`selection`), replaying with the recorded command exited `0` (`DROP-FIRST-LOOKUP (step mismatch!) rc=0 err='' diff=True`): `_view(903, "selection")` consumed the `"safety"` entry, added `#903` to `sel_issues` and `safety_by_num` (bypassing `_view(903, "safety")`), and emitted `- #903 Cap the refactor: held (body HELD: marker)`, which was absent from the live queue.
  - Affected scope: Any `--lookups-json` replay where a lookup entry is missing or shifted across `"selection"` and `"safety"` for the same issue number, or where stale trailing entries remain unconsumed.
  - Falsifier: Change line 438 to check `lookups[0].get("step") != step or lookups[0].get("number") != num` (and check `if args.lookups_json and lookups: sys.exit(...)` after the daily-goals block); the same drop-first-entry probe must then exit non-zero (`out of step at selection #903`), while faithful replays of both A4 scripted fixtures still exit `0` byte-identically.

- **[Blocker] A4's mixed-lookup red control passed on an uncaught `AttributeError` and empty output file** (`TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence_a3.py:81, 189-195, 204`; `skills/1-hourly/kickstart/scripts/build_queue.py:258`).
  - `meta(n)` at `gh1714_evidence_a3.py:81` sets `"author": "o"` (a `str`) instead of `{"login": "o"}`. In the live run and faithful replay, PRs `#902` and `#904` hit rule 3 (`closing & parked`) before reaching `build_queue.py:258`. When the dedup red control reduced `lookups.json` to one row per number, PR `#902` reached line 258 and crashed (`rc3=1`), writing no output file; line 194 checked `dedup_text != live1` without asserting `rc3 == 0` or non-empty output, violating AGENTS.md's "Reject empty evidence" rule. Separately, line 204's `"#903 Issue" not in live2` is a dead assertion (`build_queue.py` prints `#903 <title>: ...`, never `#903 Issue`).
  - Observed input: Scratch probe running the exact `gh1714_evidence_a3.py` fixture: `[mixed/a3_str_author] dedup rc=1 err="...File \".../build_queue.py\", line 258, in classify_prs\n    elif ((m.get(\"author\") or {}).get(\"login\")) != owner:\nAttributeError: 'str' object has no attribute 'get'" diff=True dedup_lines=[]`. Re-running with `"author": {"login": "o"}` (`[mixed/dict_author]`) confirmed the **router** itself behaves correctly: `live rc=0 replay rc=0 ident=True parked_903=2`, and `dedup rc=0 diff=True dedup_lines=['1. #902 fix: thing 902: CLEAN. Wait for review, then merge.', '2. #904 fix: thing 904: CLEAN. Wait for review, then merge.']`. For the changed-state fixture (`[state/dict_author]`), `live rc=0 replay rc=0 ident=True` (no `#903` issue entry in `live2`) and `onerow rc=0 diff=True` (adds `- #903 Cap the refactor: held (body HELD: marker)`). Thus the router design closes the round-3 finding once Blocker #1 is fixed, but the committed evidence script did not prove the mixed-lookup control cleanly.
  - Affected scope: `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence_a3.py:81, 189-206` and `TESTS-RESULTS/2026-11-29+GH-1714/a3-a6.txt:27-29`.
  - Falsifier: Fix `meta(n)` to `"author": {"login": "o"}`, assert `rc3 == 0 and bool(dedup_text)` and `rc3 == 0 and bool(one_text)` (and `"- #903 " not in live2`), re-run `gh1714_evidence_a3.py`, and commit the updated `a3-a6.txt`.

- **[Blocker] A5 receipt (`suites-and-gate.log`) is missing and unrecorded in `provenance.jsonl`** (`TESTS-RESULTS/2026-11-29+GH-1714/SUMMARY.md:11`, `TESTS-RESULTS/2026-11-29+GH-1714/manual-check.md:19`, `TESTS-RESULTS/2026-11-29+GH-1714/provenance.jsonl:1-12`).
  - Both `SUMMARY.md:11` and `manual-check.md:19` defer A5 (`bash test/gh280-jog-marathon-adapter.sh` in a disposable clone) to `see suites-and-gate.log`, but that file is absent from the branch and `provenance.jsonl` has no A5 entry.
  - Observed input: `git diff --name-status b82a45bd5...HEAD` lists 10 files under `TESTS-RESULTS/2026-11-29+GH-1714/` and zero `suites-and-gate.log`; `provenance.jsonl:1-12` records only A1/A2, A3, A4, A6, and the patch application.
  - Affected scope: Acceptance criterion A5 and its receipt links in `SUMMARY.md` and `manual-check.md`.
  - Falsifier: Execute `bash test/gh280-jog-marathon-adapter.sh` in a disposable full clone, commit `TESTS-RESULTS/2026-11-29+GH-1714/suites-and-gate.log`, record the observed pass/fail result in `SUMMARY.md:11` and `manual-check.md:19`, and add the A5 record to `provenance.jsonl`.

- **[Blocker] `privacy-scan.log` is a stale receipt from GH-1700, and `gh1714-plan-qa.md:143` contains the owner's GitHub login** (`TESTS-RESULTS/2026-11-29+GH-1714/privacy-scan.log:1-5`, `relay-system/2026-11-29/gh1714-plan-qa.md:143`).
  - `privacy-scan.log:1-3` reads `GH-1700 privacy scan 2026-11-29T20:18:15+00:00`, `files scanned: 9 (the evidence folder without this log, and the working doc)`, and `missed one scratch path in labels/provenance.jsonl`—a copy from another issue.
  - Observed input: Scanning all 20 files in `git diff --name-only b82a45bd5...HEAD` (exit `0`) found zero keys/secrets, zero machine/home/scratch paths, zero emails, and zero private repo names across the diff, and zero hits in `skills/` or `TESTS-RESULTS/`, **except** `relay-system/2026-11-29/gh1714-plan-qa.md:143`, which contains `noelsaw1` twice (in `--owner noelsaw1` and `Merge PRs authored by noelsaw1`, quoted from the already-public `TESTS-RESULTS/2026-11-19+GH-1527/queue-replay-1.md`).
  - Affected scope: Committed privacy receipt (`TESTS-RESULTS/2026-11-29+GH-1714/privacy-scan.log`) and public-repo login hygiene for GH-1714.
  - Falsifier: Replace `privacy-scan.log` with an actual scan of all GH-1714 committed files and explicitly record (or redact, respecting relay-history rules) the `gh1714-plan-qa.md:143` historical-quote login match.

- **[Should] Two shifted router line citations in `skills/1-hourly/kickstart/SKILL.md` clip the newly added lines** (`skills/1-hourly/kickstart/SKILL.md:578, 591` vs `skills/1-hourly/kickstart/scripts/build_queue.py:98-104, 398-413`).
  - `gh1714-build-patch.py:121-141` shifted line endpoints 1-to-1, truncating multi-line insertions at the end of two spans:
    - `SKILL.md:578` cites `BQ:398-411`, stopping at `--daily-goals-json` (line 411) and omitting `--save-inputs` (line 412) and `--lookups-json` (line 413).
    - `SKILL.md:591` cites `BQ:98-100, 334-348`, stopping at `OUT_OF_SCOPE = re.compile(` (line 100) and cutting off the regex body at lines `101-104`.
  - Observed input: Read-only citation verification probe (exit `0`) printed `build_queue.py:398-411` (missing lines 412–413) and `build_queue.py:98-100` (missing lines 101–104). All other citations (`SKILL.md:39` `build_queue.py:352-357,604-607`; `SKILL.md:578` `BQ:352-357, 604-607`; `SKILL.md:583` `BQ:470, 500-501, 514-523`; `SKILL.md:584` `BQ:271-297`; `SKILL.md:593` `BQ:165`) verified exact.
  - Affected scope: `skills/1-hourly/kickstart/SKILL.md:578, 591`.
  - Falsifier: Update `BQ:398-411` → `BQ:398-413` and `BQ:98-100` → `BQ:98-104`.

- **[Nit] Minor regex spacing difference on `Merge sequence` and dead tail in `gh1714_evidence.py`** (`skills/1-hourly/kickstart/scripts/build_queue.py:103` vs `relay-system/2026-11-29/gh1714-plan-qa.md:204,289`; `TESTS-RESULTS/2026-11-29+GH-1714/gh1714_evidence.py:116-117`).
  - `build_queue.py:103` uses `(?:,\s+#\d+)*$` (requiring space after comma) rather than plan rev 2/3's `(?:,\s*#\d+)*$` (optional space); matches `#1634` and plan rev 4 prose (`Merge sequence <date>: #N, #N`).
  - `gh1714_evidence.py:116-117` references undefined `moved` and `ok_live` (acknowledged as superseded in `manual-check.md:3`).

- **[Pass] Plan match for `--save-inputs`, `OUT_OF_SCOPE` shapes & precedence, and red-control falsifiability** (`skills/1-hourly/kickstart/scripts/build_queue.py:100-104, 345-346, 419-428, 583-603`, `skills/1-hourly/kickstart/SKILL.md:34-43, 574-593`).
  - `--save-inputs` refuses before any fetch or write on replay flags (including `--save-inputs` + `--lookups-json`, verified in scratch: `rc=1`, `dir_exists=False`, `build_queue: --lookups-json applies to an offline replay only`), non-empty/file `DIR`, and `--out` equal to or inside `DIR`; writes the exact 4 unscoped / 6 scoped files after the last fetch without mutating `issues`.
  - Closed-list order in `classify_issues` (`build_queue.py:322-348`) and queue order are unchanged.
  - **Inverted red control (Question 4):** Replacing `OUT_OF_SCOPE` in a scratch copy of `build_queue.py` with plan rev 1's broad patterns caused A4's work-title control to fail as expected (`[INVERTED RED CONTROL - broad OUT_OF_SCOPE] candidate misfiled=[] (expect []), broad misfiled=[9500, 9501, 9502, 9503, 9504]`, exit `0`).
  - All numbers in `SUMMARY.md` for A1 (8 historical titles, byte-identical), A2 (4/6 files, 2 lookup entries, SHA-256 prefixes identical to `capture-hashes.json`), A3 (exact 9 record IDs `#1609,#1610,#1611,#1616,#1634,#1657,#1658,#1659,#1695`), A4 (6 work titles, 8 moved on mutation, 5 refusals), and A6 (exit 0) trace directly to `a1-a2.txt`, `a3-a6.txt`, and `capture-hashes.json` (except A5, flagged in Blocker #3, and A4 mixed-lookups, flagged in Blocker #2).

- **[Pass] Old offline replay path without `--lookups-json` is unchanged except for the three new `OUT_OF_SCOPE` shapes (Question 3)** (`skills/1-hourly/kickstart/scripts/build_queue.py:418, 516, 546`).
  - When `--lookups-json` is omitted, `not args.lookups_json` is always `True`, so `offline_replay and not args.lookups_json` at lines 516 and 546 evaluates identically to `offline_replay` on every input—no input changes behavior through those two guards.
  - Scratch probes against base `b82a45bd5` (all exit `0` unless noted): A1 `2026-11-19` replay `base rc=0 cand rc=0 ident=True`; scoped missing-ref offline replay `base rc=1 cand rc=1 same_err=True`; scoped uninspectable closing target `base rc=0 cand rc=0 byte_ident=True parked=True`. The only old-style replay inputs that differ from base are open in-window issues reaching rule 12 with one of the three newly added `OUT_OF_SCOPE` titles (intended by Change 3).

- **[Pass] Docstring truthfulness, resume behaviour, and branch scope (Questions 5 & 6)** (`skills/1-hourly/kickstart/scripts/build_queue.py:31-45`, `skills/1-hourly/kickstart/SKILL.md:41-42, 576, 581`, `git diff --name-status b82a45bd5...HEAD`).
  - `build_queue.py:31-45` truthfully narrows the read-only claim to `"Read-only on the repository and GitHub: writes nothing except --out and --save-inputs."`, lists all 4/6 capture files, and documents `--repo-slug`, `--daily-goals-json`, `--lookups-json`, and `replay.json` (line 43's "at the step that asked for it" becomes strictly true once Blocker #1 lands).
  - Documented resume lines (`SKILL.md:41-42, 576, 581`) are untouched.
  - `git diff --name-status b82a45bd5...HEAD` touches only `skills/1-hourly/kickstart/SKILL.md`, `skills/1-hourly/kickstart/scripts/build_queue.py`, `TESTS-RESULTS/2026-11-29+GH-1714/*`, and `relay-system/2026-11-29/gh1714-*`—no ledger files, no new `test/` suite, no new Bash script.

swept file: yes

---

## 3. RECOMMENDATION

Enforce `step` (and trailing-entry emptiness) in `_view()`, fix `meta(n)` and non-empty exit-0 assertions in `gh1714_evidence_a3.py`, run and commit A5 (`suites-and-gate.log` + `provenance.jsonl`), replace the copied GH-1700 `privacy-scan.log` (accounting for `gh1714-plan-qa.md:143`), and expand the two clipped `BQ:` line citations in `SKILL.md:578,591` before publishing.

STATUS: Changes requested
FIX THEN PUBLISH
CONFIDENCE: High — every code path, citation, privacy scan, and red control was directly verified by read-only probes in scratch against both base `b82a45bd5` and `HEAD`.
