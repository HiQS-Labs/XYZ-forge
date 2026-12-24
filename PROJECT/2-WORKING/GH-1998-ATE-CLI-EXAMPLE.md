---
title: "GH-1998: Run ATE with a separate CLI"
gh_issue: 1998
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1998
created: 2026-12-23
updated: 2026-12-23
doc_type: feedback
goal: Show how a separate settings CLI can detect and replay an unexpected preview write with ATE.
status: In progress
effort: 1
complexity: 1
risk: 1
phases: 1
ratings_provisional: false
owner: operator
branch: docs/XYZ-forge-gh1998-ate-cli-example-2026-12-23
---
# ATE with a separate CLI

Show pairwise coverage of preview/apply, two formats and optional settings in a synthetic directory. Vary arguments with a fixed seed and replay a preview write detected by comparing file bytes.

## Status

| What was just completed | What's next |
|---|---|
| Plan QA passed. The [walkthrough results](../../TESTS-RESULTS/2026-12-23+GH-1998/) cover all 12 pairs and confirm the preview write. [Final QA](../../relay-system/2026-12-23/gh1998-ate-final.md) approved round 3. PR [#1999](https://github.com/HiQS-Labs/XYZ-forge/pull/1999) passed local and hosted checks at 18c99ee. | Verify checks on any updates, then await maintainer merge into `development`. |

## Decision

At c8531ce5c the ATE skill lists the CLIs separately. Neither the grid under utils/ate/grids nor a classifier exit status demonstrates that a successful preview left a file alone. Prior-art #1081 concerns scheduling. Triangulate → reversible, crosses the documented CLI boundary, check the actual output and deliberately make preview write. Private manifest GH-1998.

2026-12-23 rating readback 36/25/50/86. Missing usage guidance costs setup time, with no established runtime damage. Small documentation edit, neutral appeal. No independent recurrence found among ATE/fuzzer title matches Dec 10–23 or Nov 26–Dec 9. Other wording and reopenings may be missed, so trend unknown.

## Plan and acceptance

1. Link one runnable Markdown walkthrough from skills/4-occasional/ate/SKILL.md. In a disposable directory outside the Forge checkout use a tiny synthetic Python settings CLI and a wrapper comparing before/after bytes. Exercise preview and apply, two format versions and an optional setting through adaptive_ate.py (generate and run, nonempty complete pair coverage). Check that apply really changes the expected content.
2. Feed a fixed-seed argument variation from fuzz_engine.py to that wrapper. Demonstrate a deliberate write in an otherwise successful preview, preserve and replay the exact failing case, then show the clean counterpart. Require the byte comparison to fail, not just a matching exit signature. No identifiers, real paths or external dependencies beyond Forge's own prerequisites. No library changes, new suites or runner infrastructure. Revert the docs to undo.
3. Execute the published commands from the reader's entry point and verify both clean and broken behavior. Keep manual evidence under TESTS-RESULTS/2026-12-23+GH-1998. Review against #1998 then run the classified gate before publication to development.
