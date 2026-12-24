# GH-1897 manual checks — 2026-12-09

These are manual checks; no test or `validate.sh` entry was added (GH-831).

- **Fix:** `72c03d006`, then final-QA round 1 repair `5a248c3b1` round 2 repair `5c9189d21` and round 3 repair `89f95de35` (checked at `89f95de35`)
- **Base:** `28f710931`
- **Input:** both sides render the same pinned blob, `28f710931:releases.db` (649 rows).
- **Script:** `check_gh1897.py <dir with releases_app.py> <pinned db>`. Base ran from `28f710931`'s
  `utils/py` copied to a scratch directory.

## 1. Whole-ledger round trip (render, then sync's own `parse_roadmap_ledger`)

| | Rows / parsed | Marker disagreements (rows with a stored marker) | Sync-key disagreements |
|---|---|---|---|
| Fix | 649 / 649 | **0** | 9 |
| Base (red control) | 649 / 649 | **151** | 9 |

155 of 655 rendered blocks change. 151 are the mismatched rows. The other 4 already matched but
also carried a competing marker in their prose, which the plan's compatibility decision removes.

## 2. Witnesses

- GH-1861 (In progress): the fix reads 🚧, base read 🆕.
- GH-1881 (Completed, marker already matching): byte-identical to base.
- The sparse no-`raw_text` path is covered by `test/gh423-roadmap-render.sh` (GH-424 fixture).

## 3. Ambiguous and link entries (fix helper, then the real parser)

| Input | Stored | Fix reads | Base reads |
|---|---|---|---|
| `- **GH-1** 🆕 previously 🆕` | ✅ | ✅ | 🆕 |
| `- **GH-1** 🆕 formerly 🚧` | ✅ | ✅ | 🆕 |
| `- [GH-2](PROJECT/X.md)` | 🚧 | 🚧, title GH-2, doc `PROJECT/X.md` | none |
| `- [GH-3] summary` | 🚧 | 🚧, title GH-3 | none |
| `- [GH-4](PROJECT/🆕.md)` | ✅ | 🆕 (documented exception; doc `PROJECT/🆕.md` preserved byte-for-byte) | 🆕 |
| `- [Guide](PROJECT/guide(v2).md)` | ✅ | ✅, rendered `… (PROJECT/guide(v2).md) ✅`, target intact | none |
| `- **GH-5** 🆕 use 🆕flag` | ✅ | ✅, `use flag` (no joined words) | 🆕 |
| leading newline + `- **GH-6** 🆕 old` | ✅ | ✅, leading newline kept | 🆕 |
| `- **GH-7** 🆕` + continuation `    🆕detail` | ✅ | ✅, four-space indent kept | 🆕 |
| `- [Guide](PROJECT/guide(v2(en)).md)` | ✅ | ✅, whole link kept, then ` ✅` | none |
| `- [Guide [v2]](PROJECT/X.md)` | ✅ | ✅, whole link kept (sync's existing title rule reads `Guide [v2`, same on base) | none |
| `- **GH-8** 🆕 see 🆕[guide](PROJECT/X.md)` | ✅ | ✅, `see [guide](…)` keeps its space | 🆕 |
| `- [Guide \] v2](PROJECT/X.md)` (escaped `]`) | ✅ | ✅, whole link kept | none |
| `see [guide](PROJECT/a\)🆕.md)` (escaped `)`) | ✅ | 🆕 (documented exception), target kept byte-for-byte | 🆕 |
| `was 🆕🚧 active` | ✅ | ✅, `was active` (one space) | 🆕 |

`check_gh1897.py` exits 0 on the fix and 1 on base (acceptance 1's mismatch count).

## 4. Marathon planner (adjacent path)

`QUEUE_PLAN_GH=off python3 utils/py/marathon_plan.py --format json --dry-run`, run in a disposable
clone of the fix (at `72c03d006`, `40d3d744a`, `5c9189d21` and `89f95de35`), then with base's `releases_app.py` swapped in: 163 JSON lines each, identical once
`timestamp` is stripped. Both exit 4. This is consistent with the planner acting only on 🟢, which
no row carries.

## 5. Existing suites (head `89f95de35`, disposable clone; also passed at `72c03d006`, `40d3d744a`, `5c9189d21`)

| Suite | Result |
|---|---|
| `test/gh423-roadmap-render.sh` | OK, including its negative control |
| `test/marathon-plan.sh` | 70 passed, 0 failed, 2 skipped |
| `test/gh418-planner-ledger-source.sh` | PASS |

## 6. Recheck on current development — 2026-12-21

The fix commits were carried onto `development@6f2e550ed` with `git cherry-pick -x`; the commit
IDs above are the originals and the new commits name them. `utils/py/releases_app.py` at the
carried head `22a73a1aa` is byte-identical to the original head `2dfc9996c`.

| Input ledger | Side | Rows / parsed | Marker disagreements | Sync-key disagreements | Exit |
|---|---|---|---|---|---|
| `28f710931:releases.db` | Fix | 649 / 649 | **0** | 9 | 0 |
| `28f710931:releases.db` | Base `6f2e550ed` | 649 / 649 | **151** | 9 | 1 |
| `6f2e550ed:releases.db` | Fix | 680 / 680 | **0** | 9 | 0 |
| `6f2e550ed:releases.db` | Base `6f2e550ed` | 680 / 680 | **156** | 9 | 1 |

All 15 synthetic inputs in section 3 read as listed.

The earlier final verification review failed on one input: a backslash at the end of a line let an
unfinished link run on to the next line and keep its stale marker. `check_line_break.py` runs that
input with and without the backslash, for LF and CRLF line endings.

| Side | LF, no backslash | LF, backslash | CRLF, no backslash | CRLF, backslash | Exit |
|---|---|---|---|---|---|
| Fix `22a73a1aa` | ✅ | ✅ | ✅ | ✅ | 0 |
| Previous commit `51543033b` (red control) | ✅ | **🆕** | ✅ | ✅ | 1 |

Existing suites at `4640054b8`, in a disposable clone: `test/gh423-roadmap-render.sh` passed,
`test/marathon-plan.sh` gave 70 passed, 0 failed, 2 skipped, and
`test/gh418-planner-ledger-source.sh` passed.

One independent Codex review (gpt-6.3-astra), limited to the last fix commit `22a73a1aa`, approved
it. Its own probe varied unfinished labels and targets with 0–3 trailing backslashes over LF, CR and
CRLF: every case read the stored marker, and removing the two added lines failed again for LF and CR.

## 7. Landing hold fix — 2026-12-21

A Codex (gpt-6.3-astra) review of `72a59c434` found that removing a marker from a multi-line entry
could turn a continuation line into a new entry (`- 🆕 **GH-123** x`) or a heading (`🆕## x`), so
entries appeared or disappeared when parsed. Such a line now shows the stored marker instead.

`check_multiline.py` compares the parsed entries before and after rendering, for 12 named shapes and
18,724 random single entries:

| Side | Named shapes failed | Random entries failed | Exit |
|---|---|---|---|
| Fix | 0 | 0 | 0 |
| `72a59c434` (red control) | 10 | 269 | 1 |

- **Angle-bracket link targets** (`[x](<PROJECT/a)🆕.md>)`, with or without spaces around the
  target) are now protected like other targets.
- **Current ledger:** no row is multi-line. The whole render of `c8531ce5c:releases.db` (683 rows) is
  byte-identical before and after this fix. Its marker disagreements are 0, and so are those of
  `28f710931` (649 rows) and `6f2e550ed` (680 rows).
- **This branch's own ledger has 1 disagreement, not 0:** GH-1897's title contains 🆕 while the row
  stores 🚧. That is the documented title exception. The zero results above predate that row.
- **Not changed:** many unmatched `[` make the link scan quadratic (4,000 take 1.0 s). The longest
  current row is 1,491 characters, so it was left as is.
- `check_gh1897.py`, `check_line_break.py` and `test/gh423-roadmap-render.sh` still pass.
