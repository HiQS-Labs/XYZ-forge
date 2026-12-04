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
| Recon, rating and this plan written. | Round 1 and 2 plan reviews found blockers on the Kickstart recording path, all adopted in this revision. Next: round 4 (relay cap is 4), then the skill edits and a manual receipt. |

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
   - Every directory a run creates sits in the maintained primary checkout's parent folder (`$(dirname <primary>)`, for example `~/Documents/GH Repos/`), never directly under `$HOME`. That folder must be one merge-cleanup can scan: `sibling_root` returns nothing when the parent is, or contains, a `NEVER_DELETE` root (`$HOME`, `~/Documents`, `~/Desktop`, `~/Downloads`, `/` and system folders; `scan_clones.py:42-62`). So a primary at `~/Documents/XYZ-forge` has no eligible parent. A run in that state stops before creating anything and reports the conflict; it never falls back to `$HOME` or another folder. For an eligible parent the scan runs as a default root when it is `~/Documents/GH Repos`, otherwise as the primary's parent folder, where only same-origin checkouts are inspected.
   - Each clone (execution, publication, checkpoint, landing, lane, observer, control or scratch clone) is a direct child of that folder, named `<repo-name>-flywheel-<run>-<role>`. The scan reads direct children only (`scan_clones.py:1318-1337`), so a nested clone would be invisible; this is why clones are flat.
   - The run folder `<repo-name>-flywheel-<run>/` is a plain folder, not a clone. Logs, `.out` files, scratch files, Kickstart's queue file and its `--save-inputs` capture folder go inside it, not next to it. Files and subfolders inside a clone or the run folder need no entry of their own; a directory an engine manages inside its own checkout (Jog's temporary directories) stays with that engine. The run record itself stays outside the run folder, because closeout still writes to it.
   - Record: each directory the run creates (every clone, the run folder, and Kickstart's `--save-inputs` capture folder) is written down with its role and absolute path in a private inventory, from the first creation, kept outside every directory it lists. Standalone, the inventory is the run's existing plan/results handoff. Under Kickstart, it is a plain file beside the run record named `<run record file name>.dirs`, one `<role> <absolute path>` line per directory, so the run chooses the run record's path before creating its first directory. It is not the run record, and `run_record.py checkpoint` reads only `--record`, so the inventory adds no absolute path to the published checkpoint (the redactor rewrites only `/Users/<name>` and `/home/<name>`, `run_record.py:77`). The guarantee is about the inventory only: the existing `LANDING_CLONE:` header is unchanged and is published as the redactor leaves it, so a primary outside a home folder still publishes that one path today. This change neither adds nor fixes that. No grammar, writer or redactor change. A run that stops straight after its first directory leaves that entry for the original run and for closeout to read. GitHub comments name folders, never absolute paths.
2. Same file, closeout section: the audited set is every directory the run recorded, so recorded observer, lane, control and scratch clones join the Jog execution, publication, checkpoint and landing clones. The run folder is audited last and qualifies for recoverable Trash only when its exact recorded path is a direct child of the primary's parent folder named `<repo-name>-flywheel-<run>`, and it passes the rest of start-task Step 9's scratch-directory predicate (cited, not restated): no symlink alias, not the current directory or an ancestor, no live process, nothing named `.git` inside, and nothing in it still cited by the closeout report or a receipt. Kickstart's capture folder is local replay evidence cited by hash in the run record, so a run folder that holds it is preserved with that reason until the operator releases the evidence (no evidence is discarded by this change). A folder that fails any check is preserved with the reason. Everything else in the closeout stays as GH-1729 wrote it: recoverable Trash only, never `rm -rf`, never the operator's primary or a peer's clone, retire nothing on a held or blocked run.
3. `skills/1-hourly/kickstart/SKILL.md`: (a) Step 1, one sentence citing step 1's placement rule for the four clones; (b) section 1 Parent step 2 and section 6 Step 2, where `build_queue.py` is called: the queue file and capture folder go in the run folder (the capture folder still new, owner-only and outside the checkout; the queue file still a sibling of it, never inside it), and the capture folder is entered in the inventory; (c) Transition 1 and Step 4b's terminal-rule write consume the whole recorded inventory, so the run folder and any recorded extra clone are audited by Flywheel's closeout, not only `checkpoint`, `publication`, `exec` and `LANDING_CLONE`. `skills/2-daily/jog/SKILL.md` preparation handoff step 5: one sentence citing the rule where it names the execution and checkpoint-publication clones.
4. Manual receipt under `TESTS-RESULTS/2026-12-03+GH-1803/` with `provenance.jsonl`: per-file `git grep` of the marker for the base commit (expected exit 1 in each of the three files) and the PR head (exit 0, with the matching spans), a valid v1 throwaway record (both required headers) with and without a sibling `.dirs` file holding a distinct synthetic sentinel path: `run_record.py snapshot` is identical in both, the sentinel is absent, done/landing counts match, `validate` exits 0 and `check-amendments` is unchanged; the existing `LANDING_CLONE:` header is accounted for as above; a placement walkthrough that accepts `~/Documents/GH Repos/XYZ-forge` and refuses `~/Documents/XYZ-forge` (`sibling_root` returns None); a first-entry-before-initialization read; and a read-through of the changed text from Kickstart Step 1 to Transition 1 for a completed run (every recorded entry audited once), a held run (nothing retired), and a run folder with a nested `.git` (preserved). No suite, no registry entry (GH-831).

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
