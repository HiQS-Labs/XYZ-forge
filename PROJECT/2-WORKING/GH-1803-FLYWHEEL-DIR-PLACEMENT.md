---
gh_issue: 1803
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1803
title: "Flywheel work directories pile up in $HOME and nothing retires them (41 entries, 8.4 GB)"
status: "Active (2-WORKING)"
created: 2026-12-03
updated: 2026-12-05
owner: start-task
doc_type: docs
effort: 1
complexity: 1
risk: 1
phases: 1
goal: "A Flywheel run creates every directory beside the primary checkout and records it, so merge-cleanup can see it and the GH-1729 closeout audit can retire it."
---

# GH-1803 · Flywheel work directory placement

## Status

| What was just completed | What's next |
|---|---|
| PR #1805 merged 2026-12-04: the placement rule, the run-directory inventory and the closeout audit. A contract for the remaining scope was added 2026-12-05 by a `/10days` prepare-only sweep. | The remaining scope, the opt-in `--root` audit, is prepared below and waits on the operator. The backlog it targeted had 41 entries on 2026-12-03 and none on 2026-12-05, so the operator decides whether it is still wanted. |

## Rating (2026-12-03, existing `rated` vocabulary)

`pri 60 / sev 40 / appeal 50 / effort 85`. Consequence: 41 entries and about 8.4 GB piled up in `$HOME` over five runs (Nov 26-30), and disk ran low on Dec 3 (25 GiB free). The same class repeats every run, so every further run adds to it. Nothing is lost or corrupted, hence severity 40, not the high band. Appeal is the neutral 50. Effort 85: three skill files, text only. Recurrence window: 5 runs in 5 days, one incident class; no earlier window exists, so the trend before Nov 26 is unknown.

## Operator decision (final, 2026-12-03)

Flywheel work directories live inside the repos folder, in the same parent as the primary checkout (for example `~/Documents/GH Repos/XYZ-forge-flywheel-<run>/`), where merge-cleanup already scans and origin-filters them (`skills/2-daily/merge-cleanup/SKILL.md:242`, `SAFE_ROOTS`). Logs and `.out` files go inside the run's folder, not next to it.

## Observed problem (recon, base `608f3cb86`)

1. `merge-cleanup` Phase 1 scans `SAFE_ROOTS` plus the primary's parent folder, and `$HOME` is `NEVER_DELETE` (`SKILL.md:242-243`). `scan_directories` (`skills/2-daily/merge-cleanup/scripts/scan_clones.py:1311-1330`) inspects the direct children of each root only, and keeps a child only when it is itself a git checkout. So a clone directly under `$HOME` is never seen, and a clone nested inside another folder is not seen either.
2. The Flywheel closeout (`skills/2-daily/flywheel/SKILL.md`, "Run closeout checkout retirement (GH-1729)") audits "recorded paths" only. Nothing tells a run to record its scratch, checkpoint, observer, lane or control directories, so those are "unrecorded" and are never audited. A held, blocked or stopped run retires nothing, by design.
3. The skills name no location for these directories. Jog's preparation handoff step 5 and Kickstart's Step 1 name clone roles but no path, so each run picks one by hand (`~/flywheel-*`).
4. Prior art: `prior_art_recon.py` finds no merged PR or closed issue that already places these directories. GH-1729 is the closeout this builds on; GH-1768 added the R9 handoff wording near it.
5. No suite reads the Flywheel or Kickstart skill text, and `gh280` reads only Kickstart's scripts. No suite pins the new wording, and AGENTS.md "No new tests" (GH-831) forbids adding one.

## Plan (one ordered list) — as built

Plan QA: Codex relay, Approved at round 4 (`relay-system/2026-12-03/gh1803-plan-qa.md`, attested at reviewed head `055f8beb1`). Round 1-3 findings were all adopted. The supervisor then narrowed the text further: no path-privacy claims beyond what the existing Kickstart `LANDING_CLONE:` pin already does, and no non-home-parent or other edge-case claims that need new mechanism.

1. `skills/2-daily/flywheel/SKILL.md`: new section "Work directory placement (GH-1803)" before "Completion contract".
   - Every directory sits in the maintained primary's parent folder (for example `~/Documents/GH Repos/`), never loose in `$HOME`. That folder must be one merge-cleanup scans under its discovery rules (`merge-cleanup/SKILL.md:242-243`); if the parent is a protected root, stop before creating anything and report the conflict.
   - Clones are direct children named `<repo-name>-flywheel-<run>-<role>` (the scan reads direct children only, `scan_clones.py:1318-1337`). The run folder `<repo-name>-flywheel-<run>/` is a plain folder for logs, `.out` files, scratch and, under Kickstart, the queue file and capture folder.
   - Inventory: each clone, the run folder, the capture folder and any other directory made on purpose is written down (role, absolute path) when created, in a private file outside every directory it lists: the existing plan/results handoff standalone, a `<run record file name>.dirs` file beside the run record under Kickstart. No run-record grammar change.
2. Same file, closeout: the audited set is the inventory; the run folder is audited just before the landing clone (which stays last), under start-task Step 9's scratch checks (cited) plus an exact-name boundary; plain support directories (`logs/`, `scratch/`) live inside it and are inventoried and audited with it, and is preserved while it holds cited evidence (Kickstart's capture). Other closeout rules unchanged.
3. `skills/1-hourly/kickstart/SKILL.md`: Step 1 clones placement sentence, capture folder and queue file inside the run folder (section 1 Parent step 2 and section 6 Step 2), Transition 1 and Step 4b audit the whole inventory. `skills/2-daily/jog/SKILL.md` preparation handoff step 5: one sentence.
4. Manual receipt `TESTS-RESULTS/2026-12-03+GH-1803/`: per-file marker search at the base commit (red control, exit 1 each) and at the head (exit 0 with spans), plus a read-through from Kickstart Step 1 to Transition 1. No suite, no registry entry (GH-831).

## Non-goals

- Deleting or moving any existing `~/flywheel-*` entry (a separate read-only audit owns that).
- A merge-cleanup `--root ~/` one-shot audit: it is code, it is not in the operator's scope for this task, and it stays open on #1803 for a later task. The pre-rule entries sit in `$HOME` and still need that audit or a per-entry decision.
- Any new daemon, tool, scanner change or run-record grammar change (`run_record.py` is untouched).
- Widening execution authority. The text adds a placement rule and a recording duty. Trash-only retirement stays as GH-1729 wrote it.

## Preflight bet check

- Outcome: a future run leaves no directory the scan cannot see or the audit cannot name.
- Smallest bet: three skill edits. Not built: scanner changes, a new record format, a cleanup tool.
- Alternative rejected: a wrapper folder holding the clones (round-1 reviewer agreed the flat layout is the smallest reading that works). The scanner reads direct children only, so nested clones would stay invisible and need a scanner change.
- Rollback: revert the commit. Easy.

## Reversibility and blast radius

Easy. Text only, three skill files read by agents at run start. A wrong rule would misplace a future run's folders, never delete anything. No code, DB or gate surface changes; the PR also adds this doc and the `releases` ledger row.

## Verification plan

- `utils/pdda/pdda.sh run` (docs route) and the classified gate once on the approved commit.
- Manual receipt as in plan step 4, with `provenance.jsonl`.
- Independent review: Codex relay plan QA before the edits, and final QA after. Every SKILL.md edit needs the attested review.

## Merge evidence

- PR #1805 merged 2026-12-04 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Swarm Preflight Contract

This contract covers the REMAINING scope only: the opt-in `--root` audit. The placement rule, the
inventory and the closeout audit above are delivered. Contract auto-drafted by /10days from the issue
and the research receipt (`TESTS-RESULTS/2026-12-05+GH-1851/research/GH-1803.md`). Artifacts and lanes
are not yet operator-verified. Prepared against `origin/development` at `85b517e965002bab422dd7e95579fedb06564024`.

```json
{
  "target": {
    "repo": ".",
    "ref": "development"
  },
  "prepared_commit": "85b517e965002bab422dd7e95579fedb06564024",
  "gate": "bash test/gh436-merge-cleanup.sh",
  "fix_probes": [
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1803/provenance.jsonl"
    },
    {
      "type": "path_absent",
      "path": "TESTS-RESULTS/2026-12-05+GH-1803/audit-fixture.txt"
    }
  ],
  "artifacts": [
    "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py",
    "skills/2-daily/merge-cleanup/scripts/scan_clones.py",
    "skills/2-daily/merge-cleanup/SKILL.md",
    "TESTS-RESULTS/2026-12-05+GH-1803/provenance.jsonl",
    "TESTS-RESULTS/2026-12-05+GH-1803/audit-fixture.txt"
  ],
  "remediation": {
    "source": "issue#1803",
    "criteria": "merge-cleanup accepts a one-shot, opt-in `--root ~/` audit that classifies each `~/flywheel-*` entry by the clean/published/Trash rules with per-entry checks (clean tree, refs published or landed, no live process), retires only to Trash, never `rm -rf`, and never requires moving entries out of `$HOME`."
  },
  "lanes": {
    "agy_safe": [
      "skills/2-daily/merge-cleanup/scripts/merge_cleanup.py",
      "skills/2-daily/merge-cleanup/scripts/scan_clones.py",
      "skills/2-daily/merge-cleanup/SKILL.md"
    ],
    "orchestrator_only": [
      "TESTS-RESULTS/2026-12-05+GH-1803/audit-fixture.txt",
      "TESTS-RESULTS/2026-12-05+GH-1803/provenance.jsonl"
    ]
  },
  "artifacts_new": [
    "TESTS-RESULTS/2026-12-05+GH-1803/provenance.jsonl",
    "TESTS-RESULTS/2026-12-05+GH-1803/audit-fixture.txt"
  ]
}
```

## Effective writable scope (from the preflight dry-run)

Preflight adds covering tests and helpers it infers to the lane's writable paths (`expand_effective_artifacts` in `utils/py/swarm_preflight.py`) and hands them to the builder lane. They are listed here so the full set is visible when artifacts and lanes are verified. This capture does not approve editing them: a lane that needs to change one stops for a contract refresh.

| Lane | Paths |
|---|---|
| Declared, agy_safe | `skills/2-daily/merge-cleanup/scripts/merge_cleanup.py` `skills/2-daily/merge-cleanup/scripts/scan_clones.py` `skills/2-daily/merge-cleanup/SKILL.md` |
| Declared, orchestrator_only | `TESTS-RESULTS/2026-12-05+GH-1803/provenance.jsonl` `TESTS-RESULTS/2026-12-05+GH-1803/audit-fixture.txt` |
| Declared, builder lane | none |
| Added by preflight, not approved | `test/gh267-express-skill.sh` `test/gh549-work-events.sh` |

## Phase 1 (remaining scope)

- [ ] Read the issue and the Non-goals of PROJECT/2-WORKING/GH-1803-FLYWHEEL-DIR-PLACEMENT.md (the audit was explicitly deferred to a later task; the capture doc itself is the parent's to reuse).
- [ ] Design the opt-in one-shot: one explicit flag so `--root ~` (or a dedicated audit flag) lifts the NEVER_DELETE refusal ONLY for flywheel-prefixed entries, classification plus explicit-confirm Trash retirement; default Phase 1 scan unchanged.
- [ ] Implement classification by reusing inspect_checkout dispositions (clean / published / Trash) in merge_cleanup.py (and scan_clones.py helpers); per-entry checks per the issue: clean tree, refs published or landed, no live process; classify loose `.log`/`.out` files too.
- [ ] Report-first: the run prints a per-entry classification table and retires only to Trash after explicit confirmation; never `rm -rf`; moving entries out of `$HOME` is never required (issue wording).
- [ ] Document the one-shot audit in skills/2-daily/merge-cleanup/SKILL.md near Phase 1; keep SAFE_ROOTS, NEVER_DELETE defaults and the gh436 parity pin (WORKTREE-SAFETY.md §16.1) untouched.
- [ ] Witness receipts (required, orchestrator-owned): TESTS-RESULTS/2026-12-05+GH-1803/audit-fixture.txt records the opt-in audit on a disposable fixture under temp/, never on real entries: red control at base (no opt-in flag, nonzero exit), the dry-run classification table, and the Trash route. provenance.jsonl cites the commands. The gate bash test/gh436-merge-cleanup.sh pins existing behavior; it does not by itself show the audit classifying a fixture entry, so done means the gate passes and both receipts exist, audit-fixture.txt ending with RESULT: PASS. No new suite (GH-831).
- [ ] Gate: `bash test/gh436-merge-cleanup.sh` in a separate disposable full clone (GH-564) plus the docs route `utils/pdda/pdda.sh run` for the SKILL.md edit.
- [ ] Independent Codex QA via relay before sign-off (GH-784); the Trash route wording gets the same scrutiny PR #1805's unfixed round-4 finding demanded.
- [ ] No new ledger row: the issue's existing row (pri 60/sev 40/appeal 50/effort 85) is preserved.

## Merge evidence

- PR #1860 merged 2026-12-06 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).

## Merge evidence

- commit e4b653130466 landed 2026-12-04 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
