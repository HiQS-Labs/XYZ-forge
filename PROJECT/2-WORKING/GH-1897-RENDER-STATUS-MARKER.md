---
gh_issue: 1897
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1897
title: "roadmap render shows a stale marker: raw_text keeps 🆕 after status changes"
status: Active
created: 2026-12-09
updated: 2026-12-21
owner: start-task (operator /advance 2026-12-09)
doc_type: bugfix
effort: 1
complexity: 2
risk: 1
phases: 1
non_goals:
  - Rewriting stored raw_text, or a one-time data repair of existing rows
  - Changing the status-changing writers (accepted-start, --status-marker, move)
  - Stale doc links inside raw_text (same root cause, separate issue if wanted)
  - A new test, suite or gate (GH-831)
goal: >
  roadmap render emits each row's stored status_marker, so render output and anything that
  re-parses it (roadmap sync, the marathon planner) agree with the ledger.
---

# GH-1897 · roadmap render emits the stored status marker

## Status

| What was just completed | What's next |
|---|---|
| Fixed the 2026-12-21 landing hold: removing a marker from a multi-line entry can no longer create, end or hide an entry (`TESTS-RESULTS/2026-12-09+GH-1897/README.md` section 7). Earlier: implemented, with acceptance checks and base red controls. | Codex re-review of the new head, then landing. |

## Observed problem

`roadmap_render` (`utils/py/releases_app.py:4563`) prints a row's `raw_text` unchanged when it is
non-empty (`:4576`). Only rows without `raw_text` build the marker from `status_marker`
(`:4600-4601`). Writers that change status, such as `roadmap update --accepted-start`
(`:4229-4231`) and `--status-marker`/`move` (`:4242-4244`), set `status_marker` and leave
`raw_text`. On `development@28f710931`, re-parsing the render with sync's parser gives a different
marker from `status_marker` for 151 of 649 rows (plan QA round 3 probe on the pinned blob). Example: GH-1861 is 🚧 /
In progress, but its text still reads 🆕.

## Recon

- `roadmap sync` reads the marker as the first entry of `_ROADMAP_STATUS_MARKERS`, in list order,
  that occurs anywhere in the bullet (`:3570-3574`). Render then sync is a round trip that
  `test/gh423-roadmap-render.sh` covers.
- Consumers of the render: `roadmap render` (stdout) and the marathon planner
  (`utils/py/_marathon_plan.py:903` → `_parse_bullet`, first `KNOWN_EMOJI` in the text). The
  planner acts only on 🟢 (`:1233`), and no row has 🟢 today, so current impact is display and
  round-trip fidelity, not planning decisions.
- Completion through reconcile already rewrites `raw_text` (for example GH-1881: ✅ SHIPPED), so
  stale rows are the ones moved by the other writers.

Triangulate: recon settles the blast radius (one function and its two readers). The disproof
target is "sync of the rendered text still disagrees with `status_marker`", checked across the
whole live ledger. Ponytail picks one render-time substitution over writer changes plus a data
repair.

## Plan

1. In `roadmap_render`, for a row with non-empty `raw_text` and a non-empty `status_marker`:
   if the only known status markers anywhere in the entry are the stored one, emit it unchanged.
   Otherwise remove every `_ROADMAP_STATUS_MARKERS` occurrence that lies **outside protected
   spans**, plus one adjacent space so no double space is left, and insert ` <status_marker>`
   right after the entry's title token. Protected spans are never edited: the bold title, and
   every Markdown link label and target, `[label]` with an optional `(target)`, on any line. The
   title token is the bold title (`_RAW_BOLD_BULLET_RE`), or for a link bullet the leading
   `- [label]` with its optional `(target)`, which covers the bare-label form render accepts at
   `:4586-4589` and sync at `:3562`. Rows without `status_marker` are emitted unchanged.
   Compatibility decision: the rendered view drops stale marker emojis from prose outside links
   (for example "previously 🆕"). Stored `raw_text` is unchanged.
   **Narrowed guarantee (documented exception):** if a protected span itself contains a status
   marker that sync ranks above the stored one, sync still reads the span's marker, because
   titles and link targets are identity and are never rewritten. On the pinned snapshot only
   GH-424 carries a marker in a span (🆕 in its title) and it stores 🆕, so the whole-ledger
   check below still expects 0. (The task branch's own GH-1897 row is the same shape.)
   **Multi-line entries (landing hold, 2026-12-21):** when removing a marker would make a
   continuation line read as a new entry or heading, that line shows the stored marker in place of
   the stale one. The parsed marker still matches and the entry keeps its shape.
2. Use one small marker reader (sync's existing list-order rule at `:3570-3574`) from both sync
   and render, so the two cannot drift apart.

## Acceptance

Manual checks under `TESTS-RESULTS/2026-12-09+GH-1897/` (no new tests, GH-831):

Base and fix both read the same pinned snapshot: `releases.db` at `28f710931`.

1. **Whole-ledger round trip (main path):** render the pinned DB, parse it with sync's own parser
   (`parse_roadmap_ledger`), and compare row by row, as in plan-QA round 1's probe. The entry
   count must equal the row count (649 on the pinned blob, on both sides). Marker disagreements among rows with a non-empty
   `status_marker`: fix **0**; base **151** is the red control. Sync-key disagreements must not
   grow (base 9; fix ≤ 9).
2. **Witnesses (pinned snapshot):** GH-1861 renders 🚧 where base renders 🆕. GH-1881, whose
   Completed marker already matches, is byte-identical to base. The sparse no-`raw_text` path is
   covered by the existing GH-424 fixture in `test/gh423-roadmap-render.sh` (:46-53, :81-84).
3. **Ambiguous and link entries (real parser, `parse_roadmap_ledger`):** with stored ✅,
   `- **GH-1** 🆕 previously 🆕` and `- **GH-1** 🆕 formerly 🚧` re-parse as ✅ on the fix; base
   emits them unchanged and reads 🆕 for both. With stored 🚧, the markerless
   `- [GH-2](PROJECT/X.md)` re-parses as 🚧 with title GH-2 and doc `PROJECT/X.md` (base: no
   marker), and the bare label `- [GH-3] summary` re-parses as 🚧 with title GH-3 (base: no
   marker). Documented exception: with stored ✅, `- [GH-4](PROJECT/🆕.md)` keeps doc path
   `PROJECT/🆕.md` byte-for-byte, and the marker read back is recorded as the exception rather
   than asserted.
4. **Adjacent path:** the marathon planner (`marathon_plan.py --dry-run --format json`, GH off)
   gives the same findings on base and fix, timestamps stripped, since no row is 🟢.
5. Existing suites pass: `test/gh423-roadmap-render.sh`, `test/marathon-plan.sh`,
   `test/gh418-planner-ledger-source.sh`.

## Preflight bet check

- **Outcome sought:** rendered roadmap markers match the ledger.
- **Smallest viable bet:** one render-time substitution through a shared helper. Not built:
  writer changes, a data repair, or doc-link fixes.
- **Alternative rejected:** have every status writer rewrite `raw_text`. That means three or more
  writers plus a repair of 151 rows, and the next new writer would reintroduce the drift.
- **Rollback:** revert the PR. No stored data changes.

## Rating

`rated 30/20/50/80`, 2026-12-09. Severity 20: wrong marker in on-demand render output, no data
loss, and no planner decision affected today. Priority 30: 151 of 649 rows affected, low urgency.
Appeal 50, neutral. Effort 80: one function plus a helper.

## Merge evidence

- PR #1987 merged 2026-12-24 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
