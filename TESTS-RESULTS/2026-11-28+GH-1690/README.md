# GH-1690 manual check: merge-cleanup SKILL.md provenance table

Docs-only change, so no new suite (AGENTS.md, GH-831). This folder records the manual check.

- Base: `012a5e6e3cbd4002316b0869ba614c8b3631bd0c` (`origin/development`). Candidate: the commit that carries this folder; suites ran at `aecf07e51`, which differs from it only by this folder.
- Tooling (manual-check tooling, not a test, no registry entry): `strip_tags.py` holds the 81 reviewed edits and builds the Provenance table; `check.py` audits each edit as a pure deletion (named exceptions: three anchors, the line 322 subject fix, the line 531 history sentence), replays the edits on the pinned base and requires a byte-identical body; `provcheck.py` checks every base tag is in its section's row. Both checkers refuse an unextractable base.
- Results: `provenance.jsonl`; outputs in `outputs/` (`checker-output.txt`, `red-controls.txt`, `edit-list.txt` for human diff review, `suite-*.txt`).
- Decision on line 322 (`GH-1470 also names` -> `the forecast also names`): the parent authorized it on 2026-11-28; no further Codex round (cap spent). See the plan.
