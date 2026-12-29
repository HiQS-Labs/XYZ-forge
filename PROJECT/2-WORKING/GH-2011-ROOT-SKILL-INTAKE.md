---
gh_issue: 2011
source: https://github.com/HiQS-Labs/XYZ-forge/issues/2011
title: "skills-army-hq: accept a skill whose SKILL.md is at the top of its repository"
status: Active
created: 2026-12-28
updated: 2026-12-28
owner: noelsaw1
goal: >
  intake.py and sync.py handle a skill that sits at the top of its own Git repository, copying only
  tracked files under the skill's name, while every existing refusal and every nested-skill digest
  stays the same.
doc_type: bugfix
effort: 1
complexity: 2
risk: 2
phases: 1
non_goals:
  - Any change to how a nested skill is copied or hashed (#1500, copied .pyc files, stays open)
  - Remote downloads, submodule support, or a second import path
  - A new test suite or registry entry (GH-831)
  - Updating any deployed manager; that is a separate operator step after landing
---

# GH-2011 · Skills at the top of a repository

## Status

| What was just completed | What's next |
|---|---|
| Recon and plan written against `development` @ `7bac79a0da`. | Codex plan review, then the build. |

## Problem

`intake.py add` refuses a repository that is one skill. Observed on `7bac79a0da`, preview only:

    skills-army-hq: Expected regular file: …/wp-automatic-plugin-updates-skill-fork/.xyz-forge-revision   (exit 2)

## Recon (all in `skills/3-weekly/skills-army-hq/scripts/`)

- `intake.py` `package_info`: a folder whose name differs from the skill name must be a generated
  projection (`.xyz-forge-revision` plus `MANIFEST.txt`). A clone is named after its repository.
- `intake.py` `source_record`: `within(source, repo)` is strict. `source == repo` passes only when the
  ignore set is non-empty, which today means a projection. Renaming the clone therefore does not help.
- The ignore set already runs through `snapshot`, `digest`, `source_record` and `stage_payload`. It
  matches names in the top folder only, so it cannot name an ignored file deeper in the tree.
- `init` calls `package_info` and passes the ignore set on, with no Git needed. That must stay true.
- `inventory`, `list`, `catalog`, `archive` and `commit_skill` read the copy at `<root>/<name>`, whose
  folder name is the skill name. They need no change. Receipts hold `source` and `repository` as plain
  paths; `source == repository` is valid under `validate_state`.
- `sync.py` `main` (`--migrate-from`): requires folder name == skill name and a strictly nested source.
- `sync.py` `reconcile` (`--migrate`): compares `digest(source)` with the copy. At a repository top that
  hashes `.git` too, so it could never match.
- `sync.py` `retire_legacy`: archives a real folder whole, `.git` included. That is right as it is.
- Pinned by existing suites and must not move: `gh620` expects `Expected regular file` for a mismatched
  folder with no Git and no projection marker, and `Folder/name mismatch` for a bad projection manifest.

Probe of `git ls-files --others --directory -z` in a fixture: it names ignored files at any depth, whole
ignored or untracked folders once, empty folders, and embedded repositories. Two gaps:

1. A file with a decomposed accent (NFD) in its name is returned composed (NFC) when
   `core.precomposeunicode` is true, the macOS default, so it would not match the name on disk and an
   ignored file would be copied. With the setting off for that one call, the names match.
2. A populated submodule is tracked as one entry, so its `.git` and untracked files are not named.

Prior art: #1608, #1486, #1750, #508 and #1081 match the search but none changes source acceptance; the
refusal reproduces on the current head. #955 confirms XYZ-forge is the upstream of this skill.

## Bet

- **Outcome:** a one-skill repository installs, updates and links like any other skill, and nothing
  untracked travels with it.
- **Smallest bet:** let the existing ignore set hold relative paths, and fill it from Git when the source
  is a repository top. No new command, flag, state field or import path.
- **Rejected:** (a) restructuring such repositories into `skills/<name>/`: every author would have to do
  it for our installer; (b) a `git archive` export: a second copy path with its own link, mode and digest
  rules, and it would drop the documented support for dirty working folders; (c) refusing any clone
  with untracked files: ignored local configuration is normal at a repository top, so it would refuse
  the real case.
- **Rollback:** revert the commit. Copies already made stay valid: they are ordinary folders with
  ordinary receipts. Reversibility: Easy.

Triangulate: reversible, crossing (two scripts, stored digests) → recon-lite + falsify. Falsified first:
"one Git listing names everything that must stay out" was false in the two ways above.

## Decisions

1. **Name.** The collection folder is the skill's `name`. `stage_payload` already receives it.
2. **Contents.** Tracked files as they are in the working folder, so local edits to tracked files still
   copy and are still recorded as `dirty`. `.git` never copies. Untracked and ignored paths are left out
   and listed on stderr in preview and apply.
3. **Refusals added.** An untracked `SKILL.md` (the copy would have none), a submodule, and a link to a
   path that is left out.
4. **Projections win.** A folder with `.xyz-forge-revision` keeps the projection rules, valid or not.
5. **Nested skills unchanged.** Their ignore set stays empty and their digests identical.

## Plan

1. `intake.py`: add `root_ignores(folder)`, which returns `.git` plus every path from
   `git ls-files --others --directory -z` (through the existing `git_at`, with
   `core.precomposeunicode=false`), and refuses submodules and an untracked `SKILL.md`.
   -> expect the fixture's ignored, untracked, empty, embedded and NFD paths all named.
2. `intake.py` `package_info`: a folder that has `.git` and no projection marker returns
   `root_ignores`. The folder-name shortcut applies only without `.git`, so a projection clone that
   happens to be named like its skill gets the projection rules too. The rest is unchanged.
   -> expect the two pinned `gh620` refusals unchanged.
3. `intake.py` `snapshot` and `stage_payload`: match the ignore set by path relative to the skill folder
   instead of top-folder name. For today's projection names the two are the same.
   `snapshot` also refuses a link whose target is left out, so preview and apply agree.
   -> expect an identical digest, before and after, for nested skills and for a projection.
4. `intake.py` `main`: print the left-out paths for `add` and `update`.
5. `sync.py`: `--migrate` hashes the source with its ignore set; `--migrate-from` identifies the source
   with `package_info` and accepts a repository top.
6. `SKILL.md`: one bullet on what is copied from a repository top, and one command example.
7. Verify, below. Evidence in `TESTS-RESULTS/2026-12-28+GH-2011/` with `provenance.jsonl`.

## Verification

Existing suites: `test/skills-army-hq.sh`, `test/gh620-skills-army-mini-sync.sh`, in a disposable clone.
Manual check, each command run on the old and the new scripts, collection in a temporary `--root`:

| Check | Observes | Old | New |
|---|---|---|---|
| Real repository: add, list, update | copied files equal `git ls-files`; receipt; `Unchanged` | refused | works |
| Fixture top with ignored, untracked, NFD, empty, embedded paths | none in the copy; all on stderr | refused | works |
| Clone folder already named like the skill | copy has no `.git` | refused | works |
| Tracked edit, then update | new bytes copied, ZIP made, `dirty` recorded | refused | works |
| Nested skill | digest string | D | same D |
| Projection source | digest string; bad manifest refused | D | same D |
| Absolute, external, dangling, cyclic link at a top | exit 2, nothing copied | refused | refused |
| Untracked `SKILL.md`, submodule, link to an ignored file | exit 2 in preview | refused | refused, own message |
| `sync --apply`, `--migrate`, `--migrate-from` | link text points at the copy | refused | works |

Red control for the leak check: the same fixture with the NFD setting left at its default must show the
ignored file in the copy.

## Rating (2026-12-28): `rated 60/45/50/85`

- **sev 45:** blocks every one-skill repository, but refuses cleanly and loses nothing.
- **pri 60:** the operator asked for it today; a real skill is waiting on it.
- **appeal 50:** neutral default.
- **effort 85:** two scripts, one existing mechanism.
- **Recurrence:** no other report found in the last 14 days or the 14 before (issue search on
  `skills-army-hq`, `intake.py`, `repo root skill`). #1500 is the neighbouring untracked-file case.

## Acceptance

- [ ] The example repository can be added, updated and listed in a temporary collection under the name `wp-plugin-updates`
- [ ] No `.git`, untracked or ignored file reaches the collection, and the left-out paths are named on stderr
- [ ] `update` with no source change reports `Unchanged`
- [ ] An ordinary nested skill produces the same digest as before the change
- [ ] The existing link and projection refusals still refuse
- [ ] `sync.py` links the copy, and `--migrate` / `--migrate-from` accept such a source
