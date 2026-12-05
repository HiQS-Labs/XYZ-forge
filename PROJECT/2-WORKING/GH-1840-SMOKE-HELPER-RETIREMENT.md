---
gh_issue: 1840
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1840
title: "start-task: smoke and other helper clones can never be retired (dirty and unpushed by design)"
status: "Active (2-WORKING)"
created: 2026-12-05
updated: 2026-12-05
owner: start-task
doc_type: bugfix
effort: 1
complexity: 2
risk: 2
phases: 1
goal: "A /start-task smoke helper whose leftover run output is already committed as PR evidence is retired at Step 9; any helper holding content not covered by that evidence is still preserved."
---

# GH-1840 · start-task retires evidence-captured smoke helpers

## Status

| What was just completed | What's next |
|---|---|
| Recon and plan drafted on base `81667da66`. | Codex plan QA, then implementation. |

## Rating (2026-12-05, existing `rated` vocabulary)

`pri 40 / sev 35 / appeal 50 / effort 80`. Consequence: disk is consumed and never reclaimed (the #1790 run left six 352 MB clones, about 2.1 GB, on a machine already low on space), and an operator or later session must hand-verify each clone before deleting it. No work is lost; the failure mode is safe but costly. Recurrence: one observed run (#1790, 2026-12-03) in the last 14 days; zero in the 14 before, but smoke cell clones are new with the GH-1088 smoke rule and Form 2 clone probes, so the trend is unknown rather than flat. Same class as the open umbrella #1359. Appeal neutral (no operator value given).

## Observed problem

1. Step 7 (`skills/1-hourly/start-task/SKILL.md:336`) already says to record smoke clones in the Checkout Manifest, but the naming rule (`:145-150`) defines only `<folder>-gate` and `<folder>-verify` helpers, so a `<folder>-smoke-<cell>` clone is not a recognised helper and the resume scan does not ignore it.
2. Step 9's published-PR driver (`merge_cleanup.py --retire-published-pr`) refuses a smoke cell clone: preview on the #1790 `codex-verbatim` cell returned `PRESERVE_DIRTY` on the edited relay file; under it are the run's own commits on a local-only branch, which would then read as unpushed.
3. Step 9's fallback for helpers outside the driver's scope (`:495-503`) requires a clean tree and no unpushed commits, which a smoke cell never has. The GH-1729 synthetic-ref clause (`:504-522`) covers only a `-verify`/`-gate` helper preserved solely for a synthetic ref and depends on the driver passing after the ref is deleted; a smoke cell's dirty tree keeps the driver refusing.
4. Result: the agent preserves every cell, as written, and leaves. On 2026-12-05 the six #1790 cells were checked by hand against PR #1800's `TESTS-RESULTS/2026-12-03+GH-1790/cells/` and deleted; the only differences were absolute paths the PR replaced with `<TMPDIR>`/`<WORKSPACE>` (evidence in the #1840 issue body).

## Preflight bet check

- **Outcome sought:** smoke helpers stop accumulating on disk, without loosening protection for helpers that hold work the PR does not have.
- **Smallest viable bet:** a fingerprint taken when the run's evidence is copied into `TESTS-RESULTS/`. If the helper's fingerprint is unchanged at Step 9, nothing in it has changed since the evidence was captured, so its run output is already preserved in the PR. No content comparison against redacted evidence is needed.
- **Not built:** no change to `merge_cleanup.py` or its dispositions (the driver stays conservative); no new script, suite, registry entry or fixture (GH-831); no generic diff-against-redacted-evidence matcher; no change to `-gate`/`-verify` rules or the GH-1729 clause.
- **Alternatives rejected:** (a) teach the driver an `--evidence-dir` mode — larger blast radius in a protected, shared tool, and comparing against redacted evidence needs task-specific placeholder maps; (b) make smoke runs leave clean, pushed helpers — the local-only branch and edited relay file are the thing being tested in Form 2 smokes, so this would change what the smoke observes; (c) keep hand verification — that is the current failure.
- **Rollback / containment:** documentation-only change to one skill file; revert the commit. The clause only ever moves a clone to recoverable Trash, so a wrong retirement is recoverable.

## Plan

All edits are in `skills/1-hourly/start-task/SKILL.md` (existing subsystem: start-task Step 3 manifest, Step 7 helper rules, Step 9 retirement audit; the canonical writer stays the agent following that skill).

1. **Naming (`:145-150`).** Add `<folder>-smoke` / `<folder>-smoke-<cell>` beside `-gate`/`-verify` as a disposable helper name, and include `-smoke*` in the "ignore helpers" list of the resume scan.
2. **Manifest (`:120-128`, one sentence).** For a smoke helper, record its base SHA, its evidence directory under `TESTS-RESULTS/`, and its capture fingerprint (item 3).
3. **Step 7 (`:336`, beside "Record gate, verify and smoke clones").** When a smoke helper's run leaves its own output in the checkout (dirty files, commits on a local-only branch), record the fingerprint the moment its evidence is copied into `TESTS-RESULTS/`:

   ```bash
   { git -C "$H" rev-list --reverse "$BASE"..HEAD
     git -C "$H" diff --binary "$BASE"
     git -C "$H" status --porcelain=v1 --untracked-files=all
     git -C "$H" ls-files -z -o --exclude-standard | xargs -0 shasum -a 256 2>/dev/null
     git -C "$H" stash list
     git -C "$H" for-each-ref --format='%(refname) %(objectname)' refs/heads refs/tags
   } | shasum -a 256
   ```

   The fingerprint covers commits since base, tracked and untracked content changes, stashes and local branch/tag positions. Ignored files are not covered: anything the run wrote to an ignored path that is needed as evidence must be copied into `TESTS-RESULTS/` before the fingerprint is taken.
4. **Step 9 (new bullet after the GH-1729 clause).** A manifest smoke helper the preview preserves as `PRESERVE_DIRTY` or `PRESERVE_UNPUSHED` is retired only when all hold: its manifest entry has base, evidence directory and fingerprint; that evidence directory exists at the live PR head verified on canonical origin; the recomputed fingerprint equals the recorded one; it has no linked worktree and no live process, and the CWD is outside it. Then move it to recoverable Trash and record `retired (fingerprint match)` with the evidence directory in the audit. A missing field, a mismatch, a failed command or any doubt preserves it with the exact reason. State that this is the one case where the driver's dirty/unpushed refusal is answered by proof rather than binding, because the fingerprint shows the refused content is the captured evidence.

## Acceptance checks

- **A1 (retires):** a smoke helper with a dirty relay-style file and a local-only commit, fingerprinted at capture, is retired by the Step 9 clause after the driver preview returns `PRESERVE_DIRTY`.
- **A2 (still preserves):** the same helper changed after capture (one extra line, or one extra untracked file) fails the fingerprint and is preserved with the reason.
- **A3 (not a no-op):** the unchanged skill text gives A1's helper no retirement path: driver `PRESERVE_DIRTY`, fallback requires a clean tree. This is the red control; it is observed by the same driver preview, before the clause is applied.
- **A4 (no regressions):** the existing suites that read this skill pass: `test/gh609-sdlc-agent-gaps.sh`, `test/gh615-start-task-reinforce.sh`, `test/gh616-start-task-commensurate-envelope.sh`; PDDA docs route `utils/pdda/pdda.sh run`; final gate per the changed-path classifier.

## Test scope

No new tests, suites or registry entries (GH-831). A1–A3 are a manual smoke under `TESTS-RESULTS/2026-12-05+GH-1840/`: two disposable sibling helpers (`<folder>-smoke-main`, `<folder>-smoke-adjacent`) cloned from the task clone with canonical origin, each given a local-only commit and a dirty file, evidence directory pointing at an existing `TESTS-RESULTS/` directory on `origin/development` (the clause checks presence, not content). Main path: fingerprint, driver preview, recompute, Trash. Adjacent path: fingerprint, then change the helper, recompute, observe preservation; then retire that helper with the existing fallback only after the test, by hand, and record it. Commands, output and verdicts go to the receipt with provenance.

## Non-goals

- Changing `merge_cleanup.py`, `scan_clones.py` or any driver disposition.
- Retiring helpers that were not fingerprinted (older runs keep today's preserve behaviour; their cleanup is hand verification, as done for #1790).
- Other skills' helpers (kickstart, flywheel, conveyor); #1359 tracks those.

## Risks

- A fingerprint taken too early (before the run's last write) would mismatch and preserve: safe failure.
- A fingerprint taken after a later, unrelated edit would bless that edit. Containment: the clause requires the fingerprint at the moment the evidence is copied, and the plan QA should judge whether that is specific enough.

## Checkout Manifest

Kept in private handoff state outside the checkouts, keyed by task ID GH-1840.

## Lessons Learned

(filled at handoff)
