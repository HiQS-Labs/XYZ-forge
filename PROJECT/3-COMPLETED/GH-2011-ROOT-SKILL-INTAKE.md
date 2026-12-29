---
gh_issue: 2011
source: https://github.com/HiQS-Labs/XYZ-forge/issues/2011
title: "skills-army-hq: accept a skill whose SKILL.md is at the top of its repository"
status: Complete
created: 2026-12-28
updated: 2026-12-29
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
| Built and checked: `TESTS-RESULTS/2026-12-28+GH-2011/`. | Full gate, PR, then the operator merges. Plan and final Codex reviews: Approved. |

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
- Other callers of `source_record`: `adopt_existing` (collection copies, nested, no `.git`) and `sync.py`
  `retirement` (one named legacy source, compared by its own digest). Recovery replays stored digests of
  copies (`action_apply`, `finish`) and never reads a source. None needs a change.
- Pinned by existing suites and must not move: `gh620` expects `Expected regular file` for a mismatched
  folder with no Git and no projection marker, and `Folder/name mismatch` for a bad projection manifest.

Probe of `git ls-files --others --directory -z` in a fixture: it names ignored files at any depth, whole
ignored or untracked folders once, empty folders, and embedded repositories. Three gaps:

1. A file with a decomposed accent (NFD) in its name is returned composed (NFC) when
   `core.precomposeunicode` is true, the macOS default, so it would not match the name on disk and an
   ignored file would be copied. With the setting off for that one call, the names match.
2. A populated submodule is tracked as one entry, so its `.git` and untracked files are not named.
3. Python's text mode turns a carriage return in a file name into a line feed (found by the plan
   review), so the output must be read as bytes.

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
  ordinary receipts. Reverting does bring back the refusal, so those copies could no longer be updated
  from a repository top or migrated from one. Reversibility: Easy.

Triangulate: reversible, crossing (two scripts, stored digests) → recon-lite + falsify. Falsified first:
"one Git listing names everything that must stay out" was false in the three ways above.

## Decisions

1. **Name.** The collection folder is the skill's `name`. `stage_payload` already receives it.
2. **Contents.** Tracked files as they are in the working folder, so local edits to tracked files still
   copy and are still recorded as `dirty`. `.git` never copies. Untracked and ignored paths are left out
   and listed on stderr in preview and apply.
3. **Refusals added.** At a repository top: an untracked `SKILL.md` (the copy would have none), a
   submodule, and a link that ends at or passes through a path that is left out. For the manager, from
   any source: either script missing or untracked, because installing that copy breaks the manager.
   `init` also refuses a source that declares another name, because its entry links would not resolve.
4. **Projections keep their proof and their six exclusions.** A folder with `.xyz-forge-revision` is
   checked as a projection, valid or not. When it is also a Git clone, untracked files are left out too,
   so the tracked-files rule holds for every repository top. A clean projection keeps its digest. One
   with stray files, or a clone named exactly like its skill, does not: both used to include files that
   should not have been there. A projection without `.git` (a downloaded archive) still needs no Git.
5. **Nested skills unchanged.** Their ignore set stays empty and their digests identical. The one
   exception is the manager with a missing script (decision 3), which used to install broken.

## Plan

1. `intake.py`: add `root_ignores(folder)`, which returns `.git` plus every path from
   `git ls-files --others --directory -z`, run through the existing `git_at` with
   `core.precomposeunicode=false` and decoded from bytes. It refuses submodules. -> expect the fixture's ignored, untracked, empty, embedded, NFD and CR paths all named.
2. `intake.py` `package_info`: a folder that has `.git` and no projection marker returns
   `root_ignores`. The folder-name shortcut applies only without `.git`. A valid projection returns its
   six names, plus `root_ignores` when it has `.git`. -> expect the two pinned `gh620` refusals unchanged.
3. `intake.py`: add `source_digest(folder, ignored)`, used by both `source_record` and `init`: take the
   digest, then call `package_info` again and refuse if the ignore set changed. A file that appears
   before the digest is caught here; one that appears later fails the digest comparison in
   `stage_payload`, which now also runs before the copy. No lock; without `.git` the second call runs no Git command.
   `package_info` refuses when a needed file is left out or absent from disk: `SKILL.md`, and for the manager itself its two
   scripts, so `init`, `add` and `update` share one check (final review). -> expect a file inserted between the two steps to refuse, for `add` and for `init`.
4. `intake.py` `snapshot` and `stage_payload`: match the ignore set by path relative to the skill folder
   instead of top-folder name. For the six projection names the two are the same.
   `stage_payload` copies only the paths in the accepted snapshot, so a file that appears during the copy
   does not reach staging either (final review).
   `snapshot` also refuses a link that ends at or passes through a path that is left out, so preview and apply agree;
   each step of the link is resolved from the real folder it starts in. -> expect an identical digest, before and after, for nested skills and a clean projection.
5. `intake.py` `main`: print the left-out paths for `add`, `update` and `init`; `.git` is implied, not listed. `sync.py`: `--migrate` hashes the
   source with its ignore set; `--migrate-from` stays an identity check (name and repository only) and
   accepts a repository top, where the folder name need not match.
6. `SKILL.md`: one bullet on what is copied from a repository top, and one command example.
7. Verify, below. Evidence in `TESTS-RESULTS/2026-12-28+GH-2011/` with `provenance.jsonl`.

## Verification

Existing suites: `test/skills-army-hq.sh`, `test/gh620-skills-army-mini-sync.sh`, in a disposable clone.
Manual check, each command run on the old and the new scripts, collection in a temporary `--root`.
Absence is judged only after the copy is shown to exist and to hold the expected files.

| Check | Observes | Old | New |
|---|---|---|---|
| Real repository: add, list, status, update | copied files equal `git ls-files`; receipt and the status line show path, revision and dirty state; `Unchanged` | refused | works |
| Fixture top with ignored, untracked, NFD, CR, empty and embedded paths, and a tracked internal link | tracked files and the link copied; nothing else in the copy; the rest on stderr | refused | works |
| Clone folder already named like the skill; linked worktree | tracked files copied, no `.git` | refused | works |
| Clean copy, then a tracked edit and update | `dirty` goes false to true, new bytes and mode copied, the ZIP holds the old bytes | refused | works |
| Compatibility control: nested skill | digest string | D | same D |
| Compatibility control: clean projection; bad manifest | digest string; refusal text | D; refused | same |
| Projection clone with a stray file and a nested `scripts/LICENSE` | stray left out, nested file kept, clean digest otherwise | stray copied | left out |
| Absolute, external, dangling, cyclic link at a top | the specific link message, nothing copied | generic refusal | link message |
| `init` from a projection clone: clean; stray file; `scripts/sync.py` untracked | installed files; the stray is absent; refusal before anything is created | stray copied; untracked script copied | left out; refused |
| `init` from a manager folder without Git, both name forms | installed files | works | works |
| Untracked `SKILL.md`, submodule, link into a left-out path | the specific message, in preview | generic refusal | own message |
| `sync --apply` | new link points at the copy | nothing to link | works |
| `--migrate` on a fresh foreign link | moves to the copy, previous target recorded; refused once the source bytes differ | refused | works |
| `--migrate-from` on a fresh foreign link | moves to the copy; refused when another source is named | refused | works |

Red controls, on copies of the new script: normalisation left on (pinned to true) copies the NFD file;
text mode copies the CR file; without the second listing, a file inserted before the digest is copied,
by `add` and by `init`. The final review added six more, listed in `SUMMARY.md`.

## Rating (2026-12-28): `rated 60/45/50/85`

- **sev 45:** blocks every one-skill repository, but refuses cleanly and loses nothing.
- **pri 60:** the operator asked for it today; a real skill is waiting on it.
- **appeal 50:** neutral default.
- **effort 85:** two scripts, one existing mechanism.
- **Recurrence:** trend unknown beyond this one report. Title and body searches on 2026-12-28 for
  `skills-army-hq`, `intake.py` and `repo root skill` (all states, first 12 hits each) returned no other
  report of this refusal, in 2026-12-14 to 12-28 or earlier. #1500 is the neighbouring untracked case.

## Acceptance

- [x] The example repository can be added, updated and listed in a temporary collection under the name `wp-plugin-updates`
- [x] No `.git`, untracked or ignored file reaches the collection, and the left-out paths are named on stderr
- [x] `update` with no source change reports `Unchanged`
- [x] An ordinary nested skill produces the same digest as before the change
- [x] The existing link and projection refusals still refuse
- [x] `sync.py` links the copy, and `--migrate` / `--migrate-from` accept such a source
