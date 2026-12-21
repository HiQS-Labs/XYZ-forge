---
gh_issue: 1962
source: https://github.com/HiQS-Labs/XYZ-forge/issues/1962
title: Five portable Forge workflows
status: In progress
created: 2026-12-18
updated: 2026-12-21
owner: Forge maintainers
goal: Let a newcomer try a useful method in an ordinary chat without installing Forge.
doc_type: feedback
---
## Status

| What was just completed | What's next |
|---|---|
| PR [#1965](https://github.com/HiQS-Labs/XYZ-forge/pull/1965) merged 2026-12-21 (portable workflows shipped) | Run the open pilot, then close [#1962](https://github.com/HiQS-Labs/XYZ-forge/issues/1962) |

## Quad Concepts

- Package the outcome first. A pasted prompt must work even when the assistant cannot open links.
- Separate an editorial walkthrough from evidence that users return.

## Scope and evidence

Phase 1 only. At afe985fab10b2be7fcbe5d7aeafa06e97fc284e9 README.md opens with the local harness. Individual skills under skills/ assume different environments. A list of links still makes readers assemble the procedure. The original proposal (#1961) includes chains. Restore short manual recipes without automating them. No web publish, catalog export, MCP server, tracking, private policy lookup or outreach. The five-minute hypothesis, assisted comparisons, repeat use and any later expansion remain open on #1962.

2026-12-18 pickup rationale for the ledger rating 55/22/50/85. Explicit first priority within this proposal, low consequence (onboarding friction), neutral appeal, cheap editorial work. Prior-art search for portable workflows found CI matches unrelated to this use and the two proposals. No distinct incident series established for Dec 5–18 vs Nov 21–Dec 4 from issue search and discussion. Trend unknown.

Triangulate → ponytail only, reversible and contained. Easy rollback by removing the README link and guide. Main risk is giving newcomers a prompt that silently depends on local tools or guesses missing facts. These are adaptations, not full skill runs. No runtime writer changes. RELEASES owns intake. Checkout manifest GH-1962 stays private.

## Delivery and acceptance

1. Link docs/portable-workflows.md from README near the introduction → a new reader can reach one guide without setup. Baseline lacks that file and route.
2. Write five self-contained prompts with a sample, observable result, success check and relative skill sources each → challenge an idea (sanity-check and better-options), investigate recurrence (debug-mantra), simplify scope (ponytail and sanity-check), choose between options (better-options), explain a subject (feynman). Use skills/1-hourly except skills/4-occasional/feynman. Keep instructions in chat, use supplied information only, guard sensitive inputs and request missing evidence. Do not misdescribe five or converge as root-cause or decision tools.
3. Read from README, verify all five nonempty blocks and links, work a complete example and withhold key information in another → concrete output and an explicit question respectively. Retain a manual walkthrough and limits under TESTS-RESULTS/2026-12-18+GH-1962 with provenance. No new tests or gates. Apply existing classified qualification after final review. PR references #1962 and leaves pilot decisions open.

## Merge evidence

- PR #1965 merged 2026-12-21 — linked issue still OPEN; doc stays active by design (GH-202: promotion requires the issue to be closed).
