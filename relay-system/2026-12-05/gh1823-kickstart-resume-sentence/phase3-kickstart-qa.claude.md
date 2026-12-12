I have everything I need. Here is my analysis.

---

## ANSWER: **Ship**

All three factual claims in the sentence are correct against the code, the sentence introduces no new authority, and its placement is appropriate.

---

## FINDINGS

**[Pass] Claim 1 — event saved before reconciliation (`jog_run.py:926-934` vs `:942+`).**
The accepted-event entry is appended to `resume_events` and persisted via `_jog_save_resume_events` at line 934, inside the `if _event is not None` branch. The shared reconciliation block (executors check, receipt projection, dispatched-park, etc.) begins at line 942. The ordering is unambiguous: save → reconcile.

**[Pass] Claim 2 — replay refused as `duplicate_event`, exit `3` (`jog_run.py:900-921`).**
The duplicate check at lines 900–906 matches on `decision == "accepted"` AND `head_sha` AND `event_id` from the saved events list, sets `refusal_reason = "duplicate_event"`, saves a refused entry, prints, and `return 3`. Exactly what the sentence says.

**[Pass] Claim 3 — bare `releases jog resume <GH>` reconciles durable state, spends no build turn (`jog_run.py:856-863, 936-941`).**
The docstring explicitly states "reconcile existing durable state; spends no build turn. Resume never fires Marathon on its own." The else-branch (`_event is None`) at line 936 resolves the gid and enters the shared reconciliation block with no event flags. Correct.

**[Nit] Minor imprecision: "spends no build turn" elides the GH-1653 gate-attempt case (`jog_run.py:969-974`).**
The docstring notes that publishing an already-approved-but-unpublished receipt "books one gate attempt (GH-1653)." The sentence says "spends no build turn," which is technically correct (a gate retry is not a build turn), but a reader who is unaware of the distinction could misread it as a guarantee of zero side-effects. The existing Step 7 text already doesn't cover this nuance, so the sentence is no worse than its surroundings. Not a blocker.

**[Pass] "Reconciliation fails" covers the actual failure modes.**
After line 934 saves the accepted event, reconciliation can exit via: (a) no marathon execution state → return 0 at line 947; (b) dispatched with no valid result → parks + return 1 at line 1012; (c) exception. All paths land after the save, so a replay is refused in every case. The sentence's framing is accurate.

**[Pass] Authority check.**
`releases jog resume <GH>` without event flags is already documented and exercised in this same Step 7 bullet (line 875). The sentence adds no new command, no bypass, no dispatch capability. It documents a refusal and names the existing recovery verb.

**[Pass] Placement and style.**
The sentence is the immediate next bullet after the PR-check-watch bullet that introduces `--event-id` and exit 3, which is exactly where the OL-15 recovery instruction belongs. Backtick quoting of `duplicate_event`, `3`, and `releases jog resume <GH>` is consistent with the neighbor bullet.

---

## RECOMMENDATION

Ship as-is; optionally append a parenthetical "(no gate attempt is booked unless a saved approved receipt still needs publishing)" to close the GH-1653 edge case, but that is a nit, not a requirement.
