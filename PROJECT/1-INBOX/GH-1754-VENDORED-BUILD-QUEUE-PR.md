---
gh_issue: 1754
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1754
title: "GH-1754: build_queue.py resolves pr_minder.py from --repo-root so vendored Kickstart §6 Step 2 exits 1"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: Kickstart harness owner (skills/1-hourly/kickstart)
doc_type: bugfix
effort: 1
complexity: 2
risk: 2
phases: 1
ratings_provisional: true
goal: "Resolve the pr-minder script relative to the harness root in build_queue.py so the section 6 Step 2 queue build works in a vendored target with --repo-root .."
rating: "pri/sev/appeal/effort 50/45/50/90 · calc 235"
rating_ovr:
is_manual_override: false
---

# GH-1754 · Vendored build_queue pr-minder path

## Status

| What was just completed | What's next |
|---|---|
| Verified the defect at the prepared commit (build_queue.py:526; the issue's line 483 predates the recon commit), confirmed the issue has no acceptance section and zero comments (no operator choice between the code and doc fix), confirmed no open PR touches the files, found the in-repo fix idiom (pr_minder.py:27-35 _bundle), and proposed the code-fix spec with two-layout manual verification per GH-831. | A builder resolves the pr-minder script from the harness root in build_queue.py (keeping --repo-root str(root) as pr_minder's target argument) with a line-count-neutral edit, runs the vendored and plain-layout checks, and retains both as required receipts under TESTS-RESULTS/2026-12-05+GH-1754/. This contract carries the code change; the issue's documentation route needs a refreshed contract. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1754.md`.

### Current behavior and boundaries

`skills/1-hourly/kickstart/scripts/build_queue.py:452` defaults `--repo-root` to `.`; `:471` sets `root = Path(args.repo_root).resolve()` (the target repo root); `:526` builds the pr-minder script path as `minder = root / "skills/2-daily/pr-minder/scripts/pr_minder.py"`; `:527` runs it with `--repo-root str(root)`. In a vendored target (harness under `.xyz/`), `<target>/skills/2-daily/pr-minder/scripts/pr_minder.py` does not exist, so the subprocess fails with `can't open file` and Step 2 exits 1. Kickstart SKILL.md:633 documents only the `--repo-root .` form and `:588-590` promises the recipe works "from this section alone" with "Paths are relative to the Forge checkout", never mentioning `.xyz/`. `build_queue.py` contains no `__file__`-based path (grep count 0); the harness copy of `pr_minder.py` exists (`skills/2-daily/pr-minder/scripts/pr_minder.py`), and `pr_minder.py:27-35` (`_bundle`) is the in-repo idiom for locating a sibling skill from the script's own location. Probes on the baseline: the line-526 pattern matches (bug present) and `__file__` is absent (bug present).

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution. Scope: the issue allows two routes, a code change in build_queue.py or a documented vendored form in Kickstart section 6. This contract carries the code change only. If the operator chooses the documentation route, the contract is refreshed first.

- [ ] build_queue.py resolves the pr-minder script relative to the harness root, so the section 6 Step 2 command works in a vendored target when it is run from where the harness is installed (`.xyz/skills/1-hourly/kickstart/scripts/build_queue.py`) with `--repo-root .` naming the target: no `can't open file` for pr_minder.py.
- [ ] In a plain Forge checkout the section 6 Step 2 command behaves as before.
- [ ] pr_minder.py still receives the target repo root (--repo-root str(root)), so PR state still comes from the target repo.
- [ ] The change is line-count-neutral in build_queue.py, so the BQ line cites in the Kickstart skill still point at the described lines. That file is not in the artifact list.
- [ ] Verification uses the two required witness receipts under TESTS-RESULTS/2026-12-05+GH-1754/; no new test suite (GH-831).

## PRS

Ledger selection `rmi-01M94HQHQA1N3ZNDWQCYGADA83` · rated **50/45/50/90** · no override.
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
      "type": "grep_present",
      "path": "skills/1-hourly/kickstart/scripts/build_queue.py",
      "pattern": "minder = root / \"skills/2-daily/pr-minder/scripts/pr_minder\\.py\""
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1754/vendored-run.txt"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1754/provenance.jsonl"
    }
  ],
  "artifacts": [
    "skills/1-hourly/kickstart/scripts/build_queue.py",
    "TESTS-RESULTS/2026-12-05+GH-1754/vendored-run.txt",
    "TESTS-RESULTS/2026-12-05+GH-1754/provenance.jsonl"
  ],
  "remediation": {
    "source": "issue#1754",
    "criteria": "Kickstart section 6 Step 2's documented build_queue command succeeds in a vendored target with --repo-root ., because build_queue.py resolves pr_minder.py from the harness root. This contract carries the code change; the issue's alternative, documenting the vendored form, needs a refreshed contract. The registered gate only stages this file. The proof is the vendored-target run, kept as the required witness."
  },
  "lanes": {
    "agy_safe": [
      "skills/1-hourly/kickstart/scripts/build_queue.py",
      "TESTS-RESULTS/2026-12-05+GH-1754/vendored-run.txt",
      "TESTS-RESULTS/2026-12-05+GH-1754/provenance.jsonl"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1754/vendored-run.txt",
    "TESTS-RESULTS/2026-12-05+GH-1754/provenance.jsonl"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `skills/1-hourly/kickstart/scripts/build_queue.py` `TESTS-RESULTS/2026-12-05+GH-1754/vendored-run.txt` `TESTS-RESULTS/2026-12-05+GH-1754/provenance.jsonl` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/gh280-jog-marathon-adapter.sh` `test/_setup.sh` |

## Phase 1

- [ ] In skills/1-hourly/kickstart/scripts/build_queue.py, derive the harness root from the script's own location (the _bundle idiom of pr_minder.py:27-35) and resolve `minder` from it; keep line 527 passing `--repo-root str(root)` so pr_minder still reads the target -> expect line 526 to no longer concatenate `root /` ; how the harness root is found is the builder's choice
- [ ] Keep the edit line-count-neutral. SKILL.md is not in the artifact list: if the edit cannot be line-count-neutral, the lane stops for a contract refresh rather than editing it.
- [ ] Red control (already on record): #1750's Day 7 pre-flight exit 1 in a vendored target, issue body quote plus TESTS-RESULTS/2026-12-02+GH-1750-run-e/ control and provenance.jsonl -> expect the manual check to be able to fail
- [ ] Manual check, vendored layout: in a target with the harness at .xyz/, run the section 6 documented form `python3 .xyz/skills/1-hourly/kickstart/scripts/build_queue.py --repo-root . --repo-slug <owner>/<repo> --daily-goals <N> --out <queue file> --save-inputs <capture folder>` -> expect exit 0 and no `can't open file` (not just the --repo-root .xyz workaround)
- [ ] Manual check, plain Forge layout: the same command with the unprefixed script path -> expect exit 0 and unchanged behavior
- [ ] Witness receipts (required): TESTS-RESULTS/2026-12-05+GH-1754/vendored-run.txt records the section 6 command with its documented flags, run in a vendored target from where the harness is installed: `python3 .xyz/skills/1-hourly/kickstart/scripts/build_queue.py --repo-root . --repo-slug <owner>/<repo> --daily-goals <N> --out <queue file> --save-inputs <capture folder>`. And the same flags in a plain Forge checkout with the unprefixed script path. Command lines, exit codes, and that no `can't open file` appears. `--repo-root .` is the behavior under test. provenance.jsonl cites both. The gate test/gh280-jog-marathon-adapter.sh only stages build_queue.py without invoking it, so the gate alone does not prove this change. Done means the gate passes and both receipts exist, vendored-run.txt ending with RESULT: PASS. No new test suite (GH-831).

## Merge evidence

- PR #1860 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
