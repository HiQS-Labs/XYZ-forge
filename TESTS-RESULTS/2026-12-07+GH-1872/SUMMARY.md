# Editorial verification

Manual instruction walkthrough, 2026-12-07, of `skills/3-weekly/radar/SKILL.md` against base `30a2db350`. No report-generation runtime, script or suite added.

- Main path: Step 4.1 overview → Step 4.2 recommendations → Step 5 Sink B, "exactly one open" board. PASS: the body order is stated once (TL;DR, report link, target checklist, Umbrellas and CI churn, Quick wins, Top 3); the TL;DR is defined as a condensation of the Step 4.1 overview and the Top 3 as the Step 4.2 recommendations in checklist form, so neither adds a verdict or a figure. Target carry-forward rules are untouched; the two closing checklists show the current run only, a still-listed item keeps its action sentence with this run's evidence, and every prior item that leaves is named in the run-delta comment. The TL;DR is in the issue body only; the comment carries the delta and the report link.
- Adjacent path 1, first board (`gh issue create --body-file <preview>`): PASS: the preview is the same body, so the layout applies with no extra rule.
- Adjacent path 2, clean run (no targets, no umbrella observations): PASS: the new subsection states the three sections are produced only when Step 5 runs; the "write nothing" guardrail and Step 5's skip line are unchanged.
- Adjacent path 3, CI churn declaration rule met: PASS: Step 4.2 already makes the Step 2c wording the first action item, and the Top 3 rule names it item 1, matching Sink B's existing `## CI churn` section.
- Baseline rejection: at the base commit Sink B is "the checklist only, plus a link to the newest report doc"; `rg -c 'TL;DR|Quick wins|Top 3' skills/3-weekly/radar/SKILL.md` on the base prints nothing and exits 1 (no match); on the candidate it prints a nonzero count. The base fails all three acceptance items; the candidate text names all three sections and their rules.
- Adjacent path 4, umbrella-only run with no supported action: PASS: Quick wins and Top 3 each hold `None this run.`; Step 4.2 now asks for up to three recommendations, so both projections agree. The next run selects the same board by its Umbrellas section.
- Adjacent path 5, GitHub unavailable: PASS: Sink A alone is written, opens once with the Step 4.1 overview, and records the two checklists; it does not carry the TL;DR.
- Adjacent path 6, degraded umbrella-only run with no verified win and no supported action: PASS: the TL;DR states what could be checked and leaves the unsupported parts out or marks them not known.
- Review rounds 1 and 2 (relay-system/2026-12-07/gh1872.codex.md): every finding accepted and fixed in the follow-up commits; none open from the author's side.
- Pinned strings: `test/gh779-radar-ci-health.sh` pins none of the changed lines (its 17 pins cover signal 9, the new-guard re-run and the Regressed table).
- PR review (CodeRabbit on #1873): the Top 3 rule now shortens the CI churn proposal to one sentence and keeps the Step 2 hypothesis label on an unchecked code fix; the plan's status table is current. The triage-fields comment is declined: that rule covers medium-large tasks and this is a small editorial one.
- Scope: lenses, evidence authority, Sink A's opening, target IDs, umbrella rows, the one-confirmation boundary and the description frontmatter are unchanged.

These are instruction-level checks, not proof that a future model will always follow the guidance. Edit verdict: no observed effect on a real issue body yet; the next radar run is the first observation. NO_ENTRY for the lessons ledger.
