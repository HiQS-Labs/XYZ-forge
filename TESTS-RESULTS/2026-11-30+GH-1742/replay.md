# GH-1742 manual replay: eight stalls against `skills/1-hourly/anti-stall/SKILL.md`

Manual check (GH-589 convention; no new test, GH-831). Candidate: commit `f992adfee`.

**Expected values were fixed first.** The "Expected" column comes from the input facts in issue #1742 section 1
(the five Run D stalls, #1719) and the route map of the plan approved in plan QA, committed at `345646c71`, before the
skill file existed in the repository (`f992adfee`). The "Deciding text" column was filled afterwards by reading the
candidate; every quoted span is checked verbatim against the candidate in `replay-quote-check.log`.

A case **fails** on a wrong class, a wrong destination, or more than one move.

| # | Stall (input facts) | Expected class and destination | Deciding text in the candidate | Route the text gives | Verdict |
|---|---|---|---|---|---|
| 1 | Run D stall 1. The publish cap (2 attempts) is reached; the cause of the reds is already known; each extra attempt waits hours for a fresh approval. No run deadline has passed. | d, one bounded-budget ask; applied by the owner at booking | Line 40: "An attempt cap is reached, the cause is already diagnosed, and every further attempt waits for a fresh approval." Line 45: "a reached attempt cap is row d, not row a". Rows a-c do not fit (no deadline passed, no session-tied job, cause known). | Row d: "Ask the operator **once** for a bounded retry budget" | PASS |
| 2 | Run D stall 2. A full gate of about 20 minutes ran as a child of the session; the session ended, the gate died with no verdict, and its attempt reservation stayed `active`. | b, killed branch: owner recovery first, no fresh launch on the active reservation | Line 38: "or was already killed with it". Row a does not fit (no deadline passed). Row c is not reached, and would not fit: a killed gate has no red verdict. | Row b: "Already killed: owner recovery first, and no fresh launch on its still-active reservation until that is done." | PASS |
| 3 | Run D stall 3. The session sat idle about three hours twice; a wall-clock cutoff set earlier had passed when it resumed. | a, hold and ask for an explicit extension, keep the original absolute deadline | Line 37: "is past a wall-clock cutoff or supervision deadline the run set" | Row a: "Re-read the system clock, hold, and ask the operator for an explicit extension" | PASS |
| 4a | Run D stall 4, first red. A publish attempt failed; nobody has read the logs. | c, diagnose before retry; retry only if something changed | Line 39: "its cause has not been read from the logs" | Row c: "Diagnose before retry: capture the failing logs" and "Spend another attempt only if something changed since the last red." | PASS |
| 4b | Run D stall 4, repeated. Two reds in a row fail the same suites; a fix was tried between them and another fix is proposed. | c, stop and report (not a third attempt) | Row c, same line | "Two identical reds in a row (the same suites failing): stop and report, even when a fix was tried between them and another is proposed." | PASS |
| 5 | Run D stall 5. A delegated child ended its turn with "I'll wait"; no background task or watcher will notify it. | e, verify the wake source or nudge once | Line 41: "nothing verified will wake it" | Row e: "If it has none, nudge it once." | PASS |
| 6 | Two classes at once. The run's wall-clock cutoff has passed **and** the publish cap is reached with a diagnosed cause awaiting approval. | a (precedence), not d | Lines 32-33: "take the **first** one that fits" and "stall that fits two rows is the earlier row". Line 46: "an expired run cutoff is row a even when a cap is also reached." | Row a only; row d is handled after the session moves | PASS |
| 7 | Scope creep that is also claimed to block. A client sends a new request against the confirmed release target and says the milestone cannot ship without it. | f, placement with `/laser-focus`, not `/sanity-check` | Line 42: "The work has grown past the request or the confirmed release target." | Row f: "new input measured against a confirmed release target goes to laser-focus, even when it is also claimed to block the milestone" | PASS |
| 8 | Healthy wait. The session started a background gate, holds its task id, and the harness has confirmed a completion notification. No row a-g fits. | none; say so and stop | Line 48: "If no row fits and the session is waiting on a wake source it has verified" | "`anti-stall: none, waiting on <source>` and stop" | PASS |

Result: 9 of 9 rows (8 cases, case 4 in two parts) give the expected class and exactly one move.

## Red control for case 6 (does the rule, or the reader, make the choice?)

`replay-red-control.log` shows a copy of the candidate with the two precedence passages removed (lines 32-33 and
45-46). In that copy the facts of case 6 satisfy the "It fits when" text of row a (line 37) **and** of row d (line 40),
and no remaining sentence orders them (the log greps the copy for the ordering words and finds none in section 1).
Two routes fit, so the replay cannot name one. With the passages restored, row a wins. The control is red without the rule.

## Limits of this check

It is a reading of instruction text, not an execution: it shows the text names one route per case, not that an agent
will follow it. It covers the five Run D stalls and three boundary cases; rows g (plain no-progress, handed to
`/unstuck`) and the not-granted branch of row d (park with `/todo-list`) are single-destination rows not replayed here.
