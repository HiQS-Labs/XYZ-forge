# GH-1932 — merge-prepare cleanup offer

Issue: https://github.com/HiQS-Labs/XYZ-forge/issues/1932

Extend the existing skill after publication with an opt-in full merge-cleanup handoff.
Preserve surviving issue identity, narrowed exact pins, holds, current-head reviews and explicit
closure confirmation. No driver change, deployed-copy edit, new tests, merge or clone retirement.

2026-12-15 rating rationale: rated 55/40/50/95; a missing handoff interrupts the requested workflow,
with no observed data loss. Appeal neutral; skill-only fix is cheap. Recurrence trend unknown;
current operator report is the evidence, no broader incident count inferred.

Verification: manual scenario review including duplicate survivor, decline, empty/blocked selection,
head movement and closure confirmation; independent relay QA. Revert the skill diff to roll back.
