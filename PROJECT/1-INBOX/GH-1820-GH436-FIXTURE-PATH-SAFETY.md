---
gh_issue: 1820
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1820
title: "test/gh436: quote timeout-fixture PID redirect and stop Git discovery from the fake .git"
status: "Proposed (1-INBOX — not yet active)"
created: 2026-12-05
updated: 2026-12-05
owner: merge-cleanup skill maintainer
doc_type: bugfix
effort: 1
complexity: 2
risk: 2
phases: 1
ratings_provisional: true
goal: "Make the two gh436 fixtures independent of the temp path — quote the PID redirect and bar Git discovery from the fake .git — so the suite neither writes outside the fixture nor reads the enclosing checkout when TMPDIR sits inside a path containing a space."
rating: "pri/sev/appeal/effort 50/60/50/90 · calc 250"
rating_ovr:
is_manual_override: false
---

# GH-1820 · gh436 fixture path-safety

## Status

| What was just completed | What's next |
|---|---|
| Verified both fixture defects at the prepared commit (unquoted redirect at test/gh436-merge-cleanup.py:1226; empty fake .git at :1551 leaking git discovery to the enclosing checkout via scan_clones.py run_git), tested probe polarity against a simulated fix, and confirmed the narrow existing gate. | Builder quotes the :1226 redirect and adds a Git-discovery barrier to the :1551 fixture; witness the red control under spaced TMPDIR, then the suite green under the same condition, PR to development. |

## Recon Map

Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024` by a `/10days` prepare-only
sweep. Research receipt: `TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1820.md`.

### Current behavior and boundaries

**Defect 1 — unquoted redirect, data-loss hazard.** `test/gh436-merge-cleanup.py:1226`: `cmd = f'sh -c "sleep 60 & echo \\$! > {pid_file}; wait"'`. `pid_file` is interpolated unquoted; with a space in the suite temp path the inner shell splits the redirect — output lands on the pre-space path prefix and the rest of the path is passed as echo text, overwriting a file outside the fixture. The fixture then fails its own `pid_file.exists()` check at `:1229`. Deterministic whenever TMPDIR is inside a spaced path; sole occurrence (`pid_file` only at `:1224/:1226/:1229/:1230`).

**Defect 2 — fake `.git` leaks Git discovery to the enclosing checkout.** `test/gh436-merge-cleanup.py:1551`: `(repo / ".git").mkdir()` creates an empty gitdir with no HEAD — invalid, so Git skips it during upward discovery. The runtime under test `inspect_completion_confidence` (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:938`) runs `git -C <repo> log -n 10 --format=%h %s` (`run_git`, `scan_clones.py:149`); the suite pins TMPDIR at `:24-27`, so with TMPDIR inside a real checkout git reads the enclosing repo's history. Any of the last 10 subjects matching `QA_APPROVAL_PATTERNS` (`scan_clones.py:915-921`, e.g. `qa\s+approved`) sets `qa_attestation` and `completed=True` at `scan_clones.py:976-980`, contradicting `assertFalse(res_unpushed["completed"])` at `:1561`. Baseline history: 3 of the last 60 subjects match (e.g. `relay-drive: attest RELAY-gh1843-final-qa approved by codex`), none in the current last-10 — the loud failure is history-dependent, the uncontained discovery is structural. Default macOS temp dir passes (issue: 253/253).

Both sites present at prepared_commit `85b517e965002bab422dd7e95579fedb06564024`. Runtime functions unchanged by the fix scope (issue: AST comparison showed no #1791 regression).

## Acceptance

The issue has no acceptance section. These criteria are derived from its ask by the sweep and need confirmation before execution.

- [ ] The redirect target in the timeout fixture at test/gh436-merge-cleanup.py:1226 is quoted, so a space in the temp path cannot split the redirect or write outside the fixture
- [ ] The fake .git at test/gh436-merge-cleanup.py:1551 has a way to stop Git discovery (for example GIT_CEILING_DIRECTORIES), so the fixture cannot read the enclosing checkout
- [ ] No new test machinery; the existing suite covers it once the fixtures stop depending on the temp path
- [ ] The suite passes when TMPDIR is set inside a path containing a space

## PRS

Ledger selection `rmi-01M94HB0VW3MSCX6K3SP9F51EQ` · rated **50/60/50/90** · no override.
Read back from the ledger after pickup. `ratings_provisional: true` keeps this row out of automatic selection until the rating is confirmed.

## Swarm Preflight Contract

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "mkdir -p \"temp/spaced dir\" && TMPDIR=\"$PWD/temp/spaced dir\" python3 test/gh436-merge-cleanup.py",
  "fix_probes": [
    {
      "type": "grep_present",
      "path": "test/gh436-merge-cleanup.py",
      "pattern": "> \\{pid_file\\}; wait"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1820/fixture-isolation.txt"
    }
  ],
  "artifacts": [
    "test/gh436-merge-cleanup.py",
    "TESTS-RESULTS/2026-12-05+GH-1820/fixture-isolation.txt"
  ],
  "remediation": {
    "source": "issue#1820",
    "criteria": "The two gh436 fixtures stop depending on the temp path: the PID redirect is quoted and Git discovery is barred from the fake .git, so the suite neither writes outside the fixture nor reads the enclosing checkout when TMPDIR sits inside a path containing a space."
  },
  "lanes": {
    "agy_safe": [
      "test/gh436-merge-cleanup.py",
      "TESTS-RESULTS/2026-12-05+GH-1820/fixture-isolation.txt"
    ],
    "orchestrator_only": []
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1820/fixture-isolation.txt"
  ]
}
```

Contract auto-drafted by /10days from the issue and the research receipt. Artifacts and lanes
are not yet operator-verified.

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `test/gh436-merge-cleanup.py` `TESTS-RESULTS/2026-12-05+GH-1820/fixture-isolation.txt` |
| Declared, orchestrator_only | none |
| Declared, builder lane | none |
| Added by preflight, not approved | none |

## Phase 1

- [ ] Red control (GH-377): in a disposable full clone at a path containing a space (GH-564), run `TMPDIR=<clone>/temp python3 test/gh436-merge-cleanup.py` on the unfixed file -> expect the deterministic failure at :1229 (child pid file not created); capture a manual qa_attestation=True witness for defect 2 (fixture temp dir inside the spaced clone resolves the enclosing checkout's log) since :1561 fires only when the enclosing last-10 subjects match QA_APPROVAL_PATTERNS
- [ ] Edit test/gh436-merge-cleanup.py:1226 to quote the redirect target (e.g. `> "{pid_file}"`), keeping the `\$!` inner-shell expansion intact -> expect the inner sh to create exactly <tmp>/child.pid
- [ ] Edit the fixture at test/gh436-merge-cleanup.py:1548-1563 to stop Git discovery from the fake .git: set GIT_CEILING_DIRECTORIES (via mock.patch.dict on os.environ — run_git inherits it) at or below the fixture repo path, so `git -C <fixture-repo> log` can never resolve the enclosing checkout -> expect inspect_completion_confidence to return qa_attestation=False regardless of the enclosing checkout's history
- [ ] Gate: `TMPDIR=<clone>/temp python3 test/gh436-merge-cleanup.py` green under the spaced condition, then the default-temp-dir run green (no regression, 253 tests); full validate.sh registry per repo policy only in a disposable full clone -> expect no test writes outside the fixture temp dir
- [ ] Commit only test/gh436-merge-cleanup.py and TESTS-RESULTS/2026-12-05+GH-1820/fixture-isolation.txt (git diff --stat must show no runtime edits to skills/2-daily/merge-cleanup/scripts/) and PR to development; no new test files or machinery (GH-831)
- [ ] Witness receipt (required): TESTS-RESULTS/2026-12-05+GH-1820/fixture-isolation.txt records that the gh436 fixture repository resolves independently of the enclosing checkout. How the barrier is built is the builder's choice: the issue names GIT_CEILING_DIRECTORIES as an example. The contract keeps the one bug marker and has no wording probe. The gate runs the suite under a path containing a space; it does not by itself show the fixture stops discovering an enclosing checkout. fixture-isolation.txt ends with RESULT: PASS.
