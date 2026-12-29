# GH-2011 · skill at the top of a repository: manual check

Recorded evidence, not a registered suite (GH-831). Platform: macOS, Python 3.14.7. New scripts:
`a72db31915`. Old scripts: the deployed copy, byte-identical to `development` @ `7bac79a0da`.

    python3 manual_check.py <scripts folder> <clone of the example repository> [--red-controls]

`manual_check.py` builds throwaway repositories and a throwaway collection, prints what it sees and asserts
nothing. Compare `manual-check-old-scripts.txt` with `manual-check-new-scripts.txt`.

| Path | Old | New |
|---|---|---|
| Main: preview, add, list, status, update of `Hypercart-Dev-Tools/wp-automatic-plugin-updates-skill-fork` | refused, exit 2 | 14 tracked files copied as `wp-plugin-updates`; second update says `Unchanged` |
| Adjacent: a clone with ignored, untracked, accented, carriage-return, empty and embedded paths | refused | none copied, all named on stderr |
| Adjacent: update after a tracked edit | refused | new bytes, old bytes in the ZIP, `dirty` false to true |
| Control: nested skill digest | `944e1153…` | `944e1153…` |
| Control: clean projection digest | `932a9eaa…` | `932a9eaa…` |
| Projection clone with a stray file | stray file copied | left out |
| `init` from a projection clone named like the skill | `.git` copied into the collection | left out |
| Absolute, external, dangling, cyclic links at a top | generic refusal | refused with the link message, nothing copied |
| Manager update from a projection clone whose `sync.py` or `intake.py` is untracked | untracked script copied | refused in preview and apply; the manager keeps working; accepted once tracked |
| Manager update with a tracked script deleted from disk: projection, plain repository, nested folder; each script | projection and nested: incomplete copy installed; plain repository: refused | refused in preview and apply, manager unchanged, accepted once restored |
| Link through an omitted folder, directly, behind a folder link, or by leaving the clone folder and returning | generic refusal | refused in preview; the first two are accepted when the folder is tracked |
| `init` from a repository whose skill declares another name, with and without `sync.py`; then the right name in a differently named folder | all refused | the first two refused before anything is created; the third works, both links resolve |
| `--migrate`, `--migrate-from` | nothing to migrate (`add` had been refused); `--migrate-from` refused a top folder | link moved, previous target recorded; wrong bytes or wrong source still refused |

**Red controls** (section 7 of the new output). Each removes one protection from a copy of the new script:

| Removed | What then happens |
|---|---|
| uncomposed file names | the ignored accented file is copied |
| raw bytes for names | the untracked carriage-return file is copied |
| second listing | a file that appears mid-read is copied, by `add` and by `init` |
| copying accepted paths only | a file that appears during the copy is refused but stays in `.staging` |
| snapshot digest check before the copy | a file that appears just before staging is refused but stays in `.staging` |
| needed-file check | `init` creates a collection, and `update` breaks the installed manager, when `sync.py` is not tracked |
| the on-disk half of that check | an update with a deleted `sync.py` breaks the installed manager |
| resolving each link step | a link through an omitted folder behind a folder link passes the preview |
| the manager-name check in `init` | a collection is created whose two entry links do not resolve |

Each mutant changes only its own column; the unmodified script passes all of them, after a copy of 6 files is
shown to exist.

The two old-script rows that show copied private files (`.git` through `init`, the stray projection file) were
defects before this change and are fixed by it.

Known and intended: a repository top with only untracked files is recorded as `dirty`, although none is copied.

Existing suites on `a72db31915`, in a disposable clone whose HEAD, origin, `core.bare` and local identity were
unchanged afterwards: `skills-army-hq.sh` 34 passed; `gh620-skills-army-mini-sync.sh` 28 passed, 0 failed.
