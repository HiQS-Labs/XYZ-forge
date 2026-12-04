---
gh_issue: 1803
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1803
title: "Flywheel work directories pile up in $HOME and nothing retires them (41 entries, 8.4 GB)"
status: "Active (2-WORKING)"
created: 2026-12-03
updated: 2026-12-03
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
| Recon, rating and this plan written. | Plan review (Codex relay), then the three skill edits and a manual receipt. |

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

## Plan (one ordered list)

1. `skills/2-daily/flywheel/SKILL.md`: add one short section, "Work directory placement (GH-1803)", before "Completion contract". It states, once, and the other two skills cite it:
   - Every directory a run creates sits in the same parent folder as the primary checkout, never directly under `$HOME`.
   - Each clone (execution, publication, checkpoint, landing, lane, observer, control or scratch clone) is a direct child of that folder, named `<repo-name>-flywheel-<run>-<role>`, so the merge-cleanup scan sees it. (A nested clone would be invisible to the scan; this is why the layout is flat for clones.)
   - The run folder `<repo-name>-flywheel-<run>/` is a plain folder, not a clone, and holds logs, `.out` files and scratch files. Logs and `.out` files go inside it, not next to it.
   - The run records the absolute path and role of every directory it creates (the run folder included) when it creates it, in the run's existing record: the plan/results handoff, or Kickstart's run record.
2. Same file, closeout section: say the recorded observer, lane, control and scratch clones join the audited set, and the run folder follows start-task Step 9's existing scratch-directory rule (cited, not restated). Everything else in the closeout (Trash only, never `rm -rf`, never the primary or a peer's clone, retire nothing on a held or blocked run) stays as it is.
3. `skills/2-daily/jog/SKILL.md` preparation handoff step 5 and `skills/1-hourly/kickstart/SKILL.md` Step 1: one sentence each, citing step 1's rule, where they name the clones.
4. Manual receipt under `TESTS-RESULTS/2026-12-03+GH-1803/`: `git grep` witnesses that the rule and both citations exist at the PR head, plus a red control (the same search run against the base commit finds nothing), and one walk of the changed text from Kickstart Step 1 to the closeout audit. No suite, no registry entry (GH-831).

## Non-goals

- Deleting or moving any existing `~/flywheel-*` entry (a separate read-only audit owns that).
- A merge-cleanup `--root ~/` one-shot audit: it is code, it is not in the operator's scope for this task, and it stays open on #1803 for a later task. The pre-rule entries sit in `$HOME` and still need that audit or a per-entry decision.
- Any new daemon, tool, scanner change or run-record grammar change (`run_record.py` is untouched).
- Widening execution authority. The text adds a placement rule and a recording duty. Trash-only retirement stays as GH-1729 wrote it.

## Preflight bet check

- Outcome: a future run leaves no directory the scan cannot see or the audit cannot name.
- Smallest bet: three skill edits. Not built: scanner changes, a new record format, a cleanup tool.
- Alternative rejected: a wrapper folder holding the clones. The scanner reads direct children only, so nested clones would stay invisible and need a scanner change.
- Rollback: revert the commit. Easy.

## Reversibility and blast radius

Easy. Text only, three skill files read by agents at run start. A wrong rule would misplace a future run's folders, never delete anything. No code, DB or gate surface changes; the PR also adds this doc and the `releases` ledger row.

## Verification plan

- `utils/pdda/pdda.sh run` (docs route) and the classified gate once on the approved commit.
- Manual receipt as in plan step 4, with `provenance.jsonl`.
- Independent review: Codex relay plan QA before the edits, and final QA after. Every SKILL.md edit needs the attested review.
