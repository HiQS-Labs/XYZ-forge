# GH-2011 · skill at the top of a repository: manual check

Recorded evidence, not a registered suite (GH-831). Platform: macOS, Python 3.14.7. New scripts:
`dc6d3daee4`. Old scripts: the deployed copy, byte-identical to `development` @ `7bac79a0da`.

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
| `--migrate`, `--migrate-from` | refused | link moved, previous target recorded; wrong bytes or wrong source still refused |

**Red controls** (section 7 of the new output). Each removes one protection from a copy of the new script:

| Removed | What then happens |
|---|---|
| uncomposed file names | the ignored accented file is copied |
| raw bytes for names | the untracked carriage-return file is copied |
| second listing | a file that appears mid-read is copied, by `add` and by `init` |
| script check in `init` | a collection is created from a manager whose `sync.py` is not tracked |

The two old-script rows that show copied private files (`.git` through `init`, the stray projection file) were
defects before this change and are fixed by it.

Known and intended: a repository top with only untracked files is recorded as `dirty`, although none is copied.

Existing suites on `dc6d3daee4`, in a disposable clone whose HEAD, origin, `core.bare` and local identity were
unchanged afterwards: `skills-army-hq.sh` 34 passed; `gh620-skills-army-mini-sync.sh` 28 passed, 0 failed.
