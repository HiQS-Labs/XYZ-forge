<!-- Receipt for PR #1829. Reviewer: Amazon Ergo 1.0 via OpenRouter (openrouter/amazon/ergo-1.0), reasoning effort high, run through the Aider message lane of consult.sh (--models aider). This file is the answer section of review-pr1829-ergo.aider.md, with line wraps joined only; the lane banner and the auto-attached file echoes are left out of this copy. The reviewer is independent of the author (the orchestrator session). The orchestrators disposition of each finding is in the review comment on PR #1829. -->

**Review Mode:** Claim-Validated Ground Truth (/recon + /debug-mantra), report-only

**Head reviewed: 6ca92a0cc30195a99a255be50435939b8939b7d2**

**Verdict: CHANGES REQUESTED — 1 Blocker, 2 Should, 2 Nit; the core claim held.** The base texts did say what claim 1 reports, but the new unattended-qualification wording is broader than the rule it mirrors.

| Grade | Count |
|---|---:|
| [Blocker] | 1 |
| [Should] | 2 |
| [Nit] | 2 |
| [Pass] | 5 |

### Claim Validation

| Claim | Verdict | Evidence |
|---|---|---|
| 1 | **Valid** | Base `GUIDING-PRINCIPLES.md:52`, `README.md:195-197`, and `AGENTS.md:76-77` contain the stated positions. |
| 2 | **Valid** | The supplied diff changes only `AGENTS.md:64-81`, `GUIDING-PRINCIPLES.md:29-39,47-58,76+`, and `README.md:195-198`. No containment, R3, R8, R9, gate, cap, or check text changes. W1 already permits operator-approved raised caps. |
| 3 | **Invalid** | The mechanism exists, but `AGENTS.md:68-69` recognizes only a ceiling in the launch ask’s Authority block. Anti-stall row d also permits a later bounded approval recorded in the run record **or issue** (`anti-stall/SKILL.md:80,96-104`). The workflow owner then sets `LANE_MAX_ATTEMPTS` on `attempt-start`, which `gate_receipt.py:190-193` reads. The recording conditions are not aligned. |
| 4 | **Invalid** | `AGENTS.md:77-80` says recovery “inside the tested contract” is unattended. The Unattended definition additionally requires an already-deployed mechanism whose behavior and limits were **in the acceptance criteria beforehand**. “Tested” does not establish that precondition. |
| 5 | **Valid** | `GUIDING-PRINCIPLES.md:54-58` expressly reserves R3’s boundaries and delegates only “all other decisions.” R3 retains spending/access beyond authorization, design/architecture, and merge policy. Dropping “primary” and “critical” is a wording concern, not silent delegation. |
| 6 | **Valid** | `GUIDING-PRINCIPLES.md:33-39` requires a consult verdict, preserves operator choice, and disclaims blanket bypass. It does not authorize unilateral removal of a canonical control. |
| 7 | **Valid** | `README.md:196-198` is a faithful summary of `GUIDING-PRINCIPLES.md:54-58`; both omit the same two qualifiers. |
| 8 | **Unverifiable** | Visible hits: edited `GUIDING-PRINCIPLES.md:54,80` and `AGENTS.md:78-79`; deferred `kickstart/SKILL.md:742`; point-in-time audit quotations at `GH-453...:226,259`; compatible, specific uses at `GUIDING-PRINCIPLES.md:100,185,200`. Other shown hits are historical records or specific mechanics. The remaining 487 `escalate` hits were not supplied. |
| 9 | **Invalid** | `kickstart/SKILL.md:249-256` and `run_record.py:2-14` define a Kickstart-specific v1 artifact. Neither defines a delegated-decision event or attribution rule for `GUIDING-PRINCIPLES.md:58`. Flywheel’s plan/batch-record handoff (`flywheel/SKILL.md:124-125`) does not fill that gap. |
| 10 | **Invalid** | `kickstart/SKILL.md:742` remains true for agent-assisted repairs and does not say every repair is agent-assisted. Omitting a supervisor-repaired category is a template gap, not a direct contradiction; Flywheel’s general repair reporting (`flywheel/SKILL.md:329`) remains available. |

### Findings

- **[Blocker] `AGENTS.md:77-80`** — The sentence can qualify recovery as unattended without the required prior acceptance coverage. That risks overstating unattended qualification, the central distinction R4 protects.

- **[Should] `AGENTS.md:68-69`** — The launch-Authority-block-only exception is narrower than anti-stall row d’s later, bounded approval path. A reader cannot tell whether an issue-recorded row-d grant lifts the stop.

- **[Should] `GUIDING-PRINCIPLES.md:56-58`** — “Record each one” is mandatory and unbounded, so it can require logging trivial choices—the ceremony this PR seeks to cut. Conversely, the absence of a defined artifact or decision entry makes compliance inconsistent. “As their own” does not identify a field or attribution format.

- **[Nit] `GUIDING-PRINCIPLES.md:54-55`, `README.md:196-197`** — Both drop the operator’s “primary” and “critical” qualifiers without explanation, broadening the reserved category beyond the supplied rewrite.

- **[Nit] `skills/1-hourly/kickstart/SKILL.md:742`** — Deferral is acceptable, but the follow-up should add the new supervisor-repaired disclosure category so the R9 handback template does not under-report it.

- **[Pass] `GUIDING-PRINCIPLES.md:54-58` versus R3** — “All other decisions” cannot reasonably delegate spending, access, design, architecture, or merge policy; R3 expressly reserves them. Routine use of an already-authorized account is not new spending authority.

- **[Pass] `flywheel/SKILL.md:109-110,214`; `gate_receipt.py:190-193`** — No supplied reader makes every spent cap an absolute stop. “No automatic … cap increase” bars unilateral increases; Flywheel separately routes cap increases to the operator. The code merely applies the cap supplied at booking.

- **[Pass] `GUIDING-PRINCIPLES.md:33-39`** — The ceremony consult does not bypass containment, verification, or data-loss protection.

- **[Pass] `README.md:196-198`** — README and GUIDING-PRINCIPLES agree.

- **[Pass] `AGENTS.md:64-81`** — The core historical claim and the no-change claim for the named controls held.

### Suggested fixes

- **`AGENTS.md:77-80`:** “Routine supervisor recovery through an already-deployed mechanism is unattended, reported as supervisor-repaired, only when its behavior and limits were included in the acceptance criteria beforehand. Any other agent repair, a harness change mid-run, or human help is agent-assisted or human-assisted, never unattended, and re-qualifies the affected claims. Preserve failed attempts and candidate/window resets; routine repair cannot redefine acceptance.”

- **`AGENTS.md:68-69`:** “tool caps remain separate, and either exhausted limit stops the next attempt unless the operator has approved a higher ceiling in the launch ask’s Authority block or in a later bounded approval recorded under the owning workflow’s rules, and the workflow owner has applied it through its reservation path.”

- **`GUIDING-PRINCIPLES.md:56-58`:** “Agents are empowered to make all other decisions that align with these principles, the SOP, other operating policies (`AGENTS.md`) and operator-issued project or task overrides. Record each consequential delegated decision as the deciding agent’s own in the owning run record, plan or batch record; routine reversible choices need no separate entry.”

- **Restore the operator’s qualifiers:** “The operator remains the primary decision authority for critical data integrity and system reliability issues, and for the other boundaries R3 lists in #1328.” Make the corresponding README summary change.

- **Kickstart follow-up:** “Disclosures: post-review changes (merge-only delta or repair commits and their review), agent-assisted repairs (R4), supervisor-repaired recoveries, scope wider than prefill, Jog attempt caps reached.”

### Unknowns

The final R4 amendment comment on #1328 and the five receipt files were not supplied. The DRY conclusion is limited to the visible grep hits.
