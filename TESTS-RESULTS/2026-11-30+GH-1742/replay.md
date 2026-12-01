# GH-1742 manual replay: eight stalls against `skills/1-hourly/anti-stall/SKILL.md`

Manual check (GH-589 convention; no new test, GH-831). Candidate: the `SKILL.md` on the branch head that carries this
file; its SHA-256 is the `candidate_skill_sha256` field in `provenance.jsonl`.

**Where the expected values come from.** The "Expected" column follows from the input facts in issue #1742 section 1
(the five Run D stalls, #1719) and the route map of the plan approved in plan QA, which was committed (`345646c71`)
before the skill file was added (`f992adfee`). The commit order shows the route map predates the skill; it does not
show when each row below was typed, and the rows were written by the skill's author. The "Deciding text" column was
filled by reading the candidate; every quoted span is checked verbatim against it in `replay-quote-check.log`, which
also prints the line each quote sits on.

Revision after final QA round 1: case 4b first passed on wording alone while the classifier excluded it (a diagnosed
red was not row c, so the stop could not be reached). Row c was widened to "the last two reds in a row failed the same
suites", and 4b now uses the reviewer's harder input: known cause, third attempt already approved.

Revision after final QA round 2: with that third attempt about to start as a session child, first-match picked row b
(background launch) over row c (stop). The skill now states one exception to the order (a job that has not started yet
is row c or row d first), and cases 4c and 4d replay it.

Revision after final QA round 3 (the relay's cap; this fix was not re-reviewed by the relay): continuing case 4d, the
examination could reclassify a now-diagnosed single red out of row c, after which row b admitted the unchanged queued
retry. Step 2 now says learning the cause is not a different row, and case 4e replays it.

A case **fails** on a wrong class, a wrong destination, or more than one move.

| # | Stall (input facts) | Expected class and destination | Deciding text in the candidate | Route the text gives | Verdict |
|---|---|---|---|---|---|
| 1 | Run D stall 1, isolated. The publish cap is reached; the one red that spent it is diagnosed and is not a repeat of the red before it; each extra attempt waits hours for a fresh approval. No run deadline has passed. | d, one bounded-budget ask; applied by the owner at booking | "An attempt cap is reached, the cause is already diagnosed, and every further attempt waits for a fresh approval." "a reached attempt cap is row d, not row a". Rows a-c do not fit (no deadline passed, no session-tied job; line 39: "A single red whose cause is already known is not this row."). | Row d: "Ask the operator **once** for a bounded retry budget" | PASS |
| 2 | Run D stall 2. A full gate of about 20 minutes ran as a child of the session; the session ended, the gate died with no verdict, and its attempt reservation stayed `active`. | b, killed branch: owner recovery first, no fresh launch on the active reservation | "was already killed with it". Row a does not fit (no deadline passed). Row c is not reached, and would not fit: a killed gate has no red verdict. | Row b: "Already killed: owner recovery first, and no fresh launch on its still-active reservation until that is done." | PASS |
| 3 | Run D stall 3. The session sat idle about three hours twice; a wall-clock cutoff set earlier had passed when it resumed. | a, hold and ask for an explicit extension, keep the original absolute deadline | "is past a wall-clock cutoff or supervision deadline the run set" | Row a: "Re-read the system clock, hold, and ask the operator for an explicit extension" | PASS |
| 4a | Run D stall 4, first red. A publish attempt failed; nobody has read the logs. | c, diagnose before retry; retry only if something changed | "its cause has not been read from the logs" | Row c: "diagnose before retry: capture the failing logs" and "spend another attempt only if something changed since the last red" | PASS |
| 4b | Run D stall 4, repeated, with the cause known. Two reds in a row fail the same suites; the logs already name the cause (the unchanged environment leak, #1734); a fix was tried between them; a third attempt is already approved. | c, stop and report before any retry or budget decision (not d, not a third attempt) | "or the last two reds in a row failed the same suites". "Two identical reds in a row are" row c "whether or not the cause is known, a cap is reached, or more attempts are already approved." Row d would not fit anyway: no fresh approval is pending. | Row c: "stop and report before any retry or budget decision, even when the cause is known, a fix was tried between them, another is proposed, or attempts remain approved" | PASS |
| 4c | Case 4b, with the approved third gated push about to start as a child of the session. Rows b and c both describe it. | c, stop and report, with no background launch (not b) | "is about to start as one with nothing in row c or row d holding it back" excludes it from row b. "a job that has **not started yet** is row c or row d, not row b, when" either fits. "is launched, in the foreground or the background, until that row's move is done." | Row c: "stop and report before any retry or budget decision, even when the cause is known, a fix was tried between them, another is proposed, or attempts remain approved" | PASS |
| 4d | A first red nobody has diagnosed, with its retry about to start as a child of the session. Rows b and c both describe it. | c, diagnose before retry, with no launch (not b) | Same exception: "either fits (its red is undiagnosed or repeated, or its attempt still waits for approval)" | Row c: "diagnose before retry: capture the failing logs" | PASS |
| 4e | Case 4d continued. The step 2 examination reads the log and finds a small cause (the same leaked environment value is still in the queued command). Nothing has been corrected; another attempt is already approved; no deadline has passed. | c, hold the retry: no launch until something has changed (not b after reclassifying) | "Learning the cause is not a different row: a stall that entered as row c stays row c" and "its queued retry stays held until something has changed." | Row c: "then spend another attempt only if something changed since the last red" | PASS |
| 5 | Run D stall 5. A delegated child ended its turn with "I'll wait"; no background task or watcher will notify it. | e, verify the wake source or nudge once | "nothing verified will wake it" | Row e: "If it has none, nudge it once." | PASS |
| 6 | Two classes at once. The run's wall-clock cutoff has passed **and** the publish cap is reached with a diagnosed cause awaiting approval. | a (precedence), not d | "take the **first** one that fits" and "stall that fits two rows is the earlier row". "an expired run cutoff is row a even when a cap is also reached." | Row a only; row d is handled after the session moves | PASS |
| 7 | Scope creep that is also claimed to block. A client sends a new request against the confirmed release target and says the milestone cannot ship without it. | f, placement with `/laser-focus`, not `/sanity-check` | "The work has grown past the request or the confirmed release target." | Row f: "new input measured against a confirmed release target goes to laser-focus, even when it is also claimed to block the milestone" | PASS |
| 8 | Healthy wait. The session started a background gate, holds its task id, and the harness has confirmed a completion notification. No row a-g fits. | none; say so and stop | "If no row fits and the session is waiting on a wake source it has verified" | "`anti-stall: none, waiting on <source>` and stop" | PASS |

Result: 12 of 12 rows (8 cases, case 4 in five parts) give the expected class and exactly one move.

## Red control for case 6 (does the rule, or the reader, make the choice?)

`replay-red-control.log` shows a copy of the candidate with the a-versus-d precedence passages removed (the
three lines under the section 1 heading and the three-line row a / row d note; the log prints them). In that copy the facts of case 6 satisfy the "It fits when" text of row a **and** of row d,
and no remaining sentence orders them (the log greps the copy for the ordering words and finds none in section 1).
Two routes fit, so the replay cannot name one. With the passages restored, row a wins. The control is red without the rule.

## Limits of this check

It is a reading of instruction text, not an execution: it shows the text names one route per case, not that an agent
will follow it. It covers the five Run D stalls and three boundary cases; rows g (plain no-progress, handed to
`/unstuck`) and the not-granted branch of row d (park with `/todo-list`) are single-destination rows not replayed here.
