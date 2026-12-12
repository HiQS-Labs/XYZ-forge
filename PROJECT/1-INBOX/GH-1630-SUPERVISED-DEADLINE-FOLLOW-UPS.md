---
gh_issue: 1630
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1630
title: "Recheck the supervised deadline after the hold lookups, plus dirty-clone refusal and status-table cell fix"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: Jog runtime maintainer (utils/py/jog_run.py)
doc_type: bugfix
effort: 2
complexity: 2
risk: 2
phases: 1
ratings_provisional: true
goal: "Close the three deferred PR #1628 review findings: recheck the supervised dispatch deadline between the hold check and the lease, refuse a dirty clone in the GH-1476 run-suites script, and repair the 3-cell status row under the 2-column header."
rating: "pri/sev/appeal/effort 45/35/50/80 · calc 210"
rating_ovr:
is_manual_override: false
---

# GH-1630 · Supervised deadline follow-ups

## Status

| What was just completed | What's next |
|---|---|
| Research receipt: all three findings located and probe-verified on prepared_commit 85b517e (each probe reads bug-present today); supervised-path suite, gate and red-then-green control mapped; acceptance copied verbatim from the issue's inline 'Acceptance:' paragraph label (not a '## Acceptance' heading). | Builder implements the three fixes in a disposable full clone (GH-564), witnesses the supervised red-then-green control as a recorded manual check under TESTS-RESULTS/2026-12-05+GH-1630/ with provenance.jsonl, and runs test/gh280-jog-marathon-adapter.sh. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1630.md`.

### Current behavior and boundaries

**Finding 1 — supervised deadline not rechecked before the lease** (`utils/py/jog_run.py`, supervised wake loop; the issue's `:2961` anchor has drifted, live site is 3578-3594). Loop-top check exists at 3528 (`if deadline is not None and time.monotonic() >= deadline:`). Lines 3578-3579: `held = None if simulate else (hold_refusal(target, gh_num)` / `or stale_evidence_refusal(target, gh_num, deadline=deadline))`. Line 3594: `jog_acquire_lease(root, gh_num, os.getpid(),` — no recheck between. The lookups are deadline-blind: `_gh_run_json` line 1961 is a raw `subprocess.run(..., timeout=45)` (REST 2014 + GraphQL fallback 2019 + one call per open dependency at 2108); `stale_evidence_refusal` takes `deadline` and bounds git via `_jog_process` (2149; guard raises at 3242-3244) but early-`continue`s with no subprocess for no-contract (2164), no-`prepared_commit` (2172-2174) or no-paths (2200-2201) captures, so an expired deadline reaches the lease. Bounded to supervised mode: the retry-build site (1294-1302) has no supervision deadline; the 3041 lease is the checkpoint `_replay` writer.

**Finding 2 — no dirty-clone refusal** (`TESTS-RESULTS/2026-11-25+GH-1476-holds/run-suites.sh`, 16 lines): `cd "$clone"` at 9, then line 15 prints `head=$(git rev-parse --short HEAD)` per suite; no `git status`/porcelain check anywhere.

**Finding 3 — 3-cell row under 2-column header** (`PROJECT/2-WORKING/GH-1476-RAW-TASK-PREPARATION.md`): line 24 header `| What was just completed | What's next |`, line 25 `|---|---|`, line 26 row measured at 3 cells (header 2). The 3-column tables at lines 56-73 and 451-458 are legitimate and must stay untouched.

PR #1628 is MERGED (a54cfabe, 2026-11-26), so all three apply to `development`; no commit or open PR fixes this issue.

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] (1) a supervised run whose deadline passes during the hold lookups stops before the lease, red on the PR #1628 code and green after, on the real path with the worker stubbed
- [ ] (2) and (3) by inspection.
- [ ] Existing suites only (GH-831).

## PRS

Ledger selection `rmi-01M94J4KZTV0AR05DKD2QXBSJE` · rated **45/35/50/80** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash test/gh280-jog-marathon-adapter.sh",
  "fix_probes": [
    {
      "type": "command",
      "cmd": "python3 -I -B -c 'import sys\ntry:\n    lines = open(\"PROJECT/2-WORKING/GH-1476-RAW-TASK-PREPARATION.md\").read().splitlines()\nexcept OSError:\n    print(\"the GH-1476 doc cannot be read\")\n    sys.exit(1)\ni = [k for k, l in enumerate(lines) if l.strip() == \"## Status\"]\nb = [l for l in lines[i[0] + 1:] if l.strip()][:3] if len(i) == 1 else []\ncells = lambda s: len(s.split(\"|\")) - 2\n# landed only after positively verifying a two-row table with equal cell counts; anything else is not fixed\nverified = len(b) == 3 and all(l.strip().startswith(\"|\") for l in b) and cells(b[0]) == cells(b[2]) > 0\nprint(\"status table verified:\", verified)\nsys.exit(0 if verified else 1)'",
      "expect_nonzero": true
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1630/run-cases.sh"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1630/provenance.jsonl"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1630/tree-check.txt"
    }
  ],
  "artifacts": [
    "utils/py/jog_run.py",
    "TESTS-RESULTS/2026-11-25+GH-1476-holds/run-suites.sh",
    "PROJECT/2-WORKING/GH-1476-RAW-TASK-PREPARATION.md",
    "TESTS-RESULTS/2026-12-05+GH-1630/run-cases.sh",
    "TESTS-RESULTS/2026-12-05+GH-1630/provenance.jsonl",
    "TESTS-RESULTS/2026-12-05+GH-1630/tree-check.txt"
  ],
  "remediation": {
    "source": "issue#1630",
    "criteria": "A supervised run whose deadline passes during the hold lookups stops before the lease (red on PR #1628 code, green after, real path with the worker stubbed); items 2 and 3 by inspection; existing suites only (GH-831)."
  },
  "lanes": {
    "agy_safe": [
      "utils/py/jog_run.py",
      "TESTS-RESULTS/2026-11-25+GH-1476-holds/run-suites.sh",
      "PROJECT/2-WORKING/GH-1476-RAW-TASK-PREPARATION.md",
      "TESTS-RESULTS/2026-12-05+GH-1630/run-cases.sh",
      "TESTS-RESULTS/2026-12-05+GH-1630/provenance.jsonl",
      "TESTS-RESULTS/2026-12-05+GH-1630/tree-check.txt"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1630/run-cases.sh",
    "TESTS-RESULTS/2026-12-05+GH-1630/provenance.jsonl",
    "TESTS-RESULTS/2026-12-05+GH-1630/tree-check.txt"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `utils/py/jog_run.py` `TESTS-RESULTS/2026-11-25+GH-1476-holds/run-suites.sh` `PROJECT/2-WORKING/GH-1476-RAW-TASK-PREPARATION.md` `TESTS-RESULTS/2026-12-05+GH-1630/run-cases.sh` `TESTS-RESULTS/2026-12-05+GH-1630/provenance.jsonl` `TESTS-RESULTS/2026-12-05+GH-1630/tree-check.txt` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/gh280-jog-marathon-adapter.sh` `test/_setup.sh` |

## Phase 1

- [ ] Cut a disposable full clone of development at the prepared commit (GH-564); compare pre/post HEAD, core.bare, remotes and user.email before trusting any run.
- [ ] Red control (acceptance 1): drive the real `jog run --supervise-until` path with a stubbed `gh` on PATH that sleeps past the deadline inside the hold lookup and stubbed codex/agy worker bins (gh280 fixture pattern), one pending row with no contract capture. -> expect on prepared_commit the row is leased past the deadline (jog_queue.status = running): bug witnessed on the real path.
- [ ] Insert the deadline recheck in utils/py/jog_run.py between the hold check (3578-3579) and jog_acquire_lease (3594), stopping the wake before the lease. -> expect the same control to show the row still pending with no execution record (green). The contract has no probe for this item: the defect is an omission, and the same comparison legitimately exists at the loop top. The red-then-green control in the receipts is its proof.
- [ ] Add the dirty-clone refusal at the top of TESTS-RESULTS/2026-11-25+GH-1476-holds/run-suites.sh before any suite runs or results are attributed. -> expect the script to exit nonzero on a dirty clone and zero on a clean one, recorded in tree-check.txt.
- [ ] Reflow the ## Status row at PROJECT/2-WORKING/GH-1476-RAW-TASK-PREPARATION.md:26 to 2 cells. -> expect the status-table probe to read fixed and the 3-column tables at 56-73 and 451-458 are unchanged.
- [ ] Record the red-then-green control and receipts under TESTS-RESULTS/2026-12-05+GH-1630/ with provenance.jsonl (GH-430/GH-831; no new test/ suite), and run `bash test/gh280-jog-marathon-adapter.sh` in the disposable clone as the regression gate for the supervised path.
- [ ] Witness receipt (required): TESTS-RESULTS/2026-12-05+GH-1630/tree-check.txt records run-suites.sh on a clean clone (exit 0) and on a clone with one modified tracked file (nonzero, nothing attributed). The contract has no probe for the dirty-clone refusal, so the receipt is its proof. It ends with RESULT: PASS.

## Merge evidence

- PR #1860 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
