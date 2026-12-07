# Instruction walks — GH-1869

These are source instruction walks, not an installed-app invocation or actual issue preparation publication.

## Red control and discovery

Command: git cat-file -e b008e623ab8032b3f917f7e4c8efef62d3e3ed1f:skills/1-hourly/triage/SKILL.md
Observed exit 128: path absent. Unchanged baseline fails discovery acceptance.
Candidate: Python read of triage frontmatter, canonical conveyor link and Skills Index row: all present.

## Main path: /triage 1869

Read skills/1-hourly/triage/SKILL.md from frontmatter through stop boundary.
Input 1869 forwards unchanged to conveyor's explicit single-issue input.
Conveyor Preparation flow resolves issue and existing capture, grounds recon, synthesizes
capture/contract, registers ratings through PRS, validates consumer inputs, reviews and
publishes preparation. Step 6 withholds readiness until integration-ref validation;
Handoff names /start-task N or /jog N. Adapter preserves awaiting-merge vs ready states.
Observed route: one preparation owner; no automatic execution. PASS (textual walk).

## Adjacent path: /triage (no arguments)

Adapter directs missing issue/scope to conveyor's Inputs and bounds clarification.
Conveyor requires one clarification; no invented issue, capture, batch or execution.
Observed route: ask for input, then preparation under conveyor's bounds. PASS (textual walk).

## Ownership and limits

Conveyor implementation unchanged. No new runtime, schema, writer, suite or gate.
Canonical URL is available when resolving by installed/local skill name; unavailable
conveyor is reported as a dependency rather than replaced with invented instructions.
Local source-tree discovery verified; app deployment is outside this task.
