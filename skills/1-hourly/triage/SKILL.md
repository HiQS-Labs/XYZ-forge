---
name: triage
description: >-
  Thin route for /triage: prepare existing GitHub issues through conveyor,
  publish preparation, then hand off to start-task or Jog. Use for /triage
  with issue numbers or URLs; conveyor owns the preparation workflow.
---

# Triage

Load [conveyor](https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/1-hourly/conveyor/SKILL.md)
and follow it for this request. Resolve the local or installed `conveyor` skill by
name first; the link identifies the canonical source. If it cannot be loaded,
report that dependency rather than inventing preparation steps.

Pass the original issue numbers/URLs, repository, selection bounds and operator
constraints unchanged. With no issue or selection scope, use conveyor's input
clarification. Its authorization, holds, review, publication and handoff rules
apply in full.

Conveyor is the sole owner of recon, capture docs, acceptance, contracts, ratings
and preparation publication. Stop at its preparation handoff to `/start-task` or
`/jog`; this invocation does not authorize execution. Preserve its distinction
between prepared awaiting publication/merge and ready-for-pickup.
