# GH-1704 Liquid Glass mockup — manual interaction check

Date: 2026-12-02
Base commit: `0e691f7cf35a9106705998acf5b1289338e98a9f`
Artifact: `docs/mockups/flight-dashboard/liquid-glass.html`

## Method

Extracted the nonempty inline production script from the standalone HTML and ran Node's syntax check. Executed the same script in an in-memory DOM harness with two independently stateful row scrollers. No suite, test file, dependency or production runner was added.

## Main path

- Default view: `11 prompts · 4 spawned · 2 repos · 9 evidence-linked`.
- Locked mode: moving Atlas-Web to offset 120 moved Orchard-API to 120.
- Child search: `plan-153` found its parent prompt and both sibling sessions.
- Child details: the Codex child showed distinct T3 and IDE/native titles plus its native reference.

## Adjacent paths

- Unlocked mode: moving Atlas-Web to 240 left Orchard-API at 120; moving Orchard-API to 60 left Atlas-Web at 240.
- Redraw: both independent offsets survived a filter/render cycle.
- Re-lock: both rows aligned to Orchard-API at 60, the most recently active row.
- Full-history path: `13 prompts · 4 spawned · 3 repos · 11 evidence-linked`.

Result: **PASS** — `PASS locked sync, independent scroll, re-lock alignment, redraw offsets, child search/details`.

PDDA frontmatter, status-table, hardcoded-paths and roadmap-coverage checks completed with zero errors. `releases_app.py check` reported a consistent generation trio and intact receipt chain, with pre-existing migration-age and past-release-target warnings only.
