# GH-1838 Part B smoke walk (author's read-through of the changed instruction text; not independent review, not an execution)

Head: 13ddd30a269e20854b67745cde131ed678032bed. Unchanged reference: PR head 6ee5a2279.

## Main path: /unstuck loaded as a stalled session would load it
Reading order in `skills/1-hourly/unstuck/SKILL.md` at head (line numbers read from the file now):
- Tripwire lead-in, line 50, ends with a period; wait check, line 52; Tripwire items 1 to 5 at lines 54 to 58.
- Five-rung diagram heading, line 60; diagram line 5 now 'Act, verify, return', line 67; owner-check paragraph, line 70; Rung 1 heading, line 72.
- Rung 2 (Part A paragraph retained, line 92); Rung 3 intake line 149 unchanged; Rung 4 no-bandages and Workhorse handoff line 167 unchanged; Rung 5 heading line 188, opening sentence names the ladder-wide owner check, paragraph 'Return control through the owning workflow.' line 192; receipt unchanged; handshake line 215.

Walk: a stalled session reads the wait check before it can act on Tripwires 1 to 3, reaches Rungs 1 to 4 unedited, and every write or dispatch they select (the Rung 3 intake entry, the Rung 4 and recital handoff to /workhorse, cleanup) is conditioned by the paragraph that sits before Rung 1; Rung 5 then gives the owner order for re-entry. No instruction in the file now mandates a relaunch or a generic resume. Result: no contradiction found.

## Adjacent consumer paths
1. Workhorse step 5 (skills/2-daily/workhorse/SKILL.md:346-364): the new Rung 5 and handshake defer to it by name. It says re-enter 'by the mechanism that matches the item's actual state, never a universal resume'; the new text says the same. Consistent.
2. Flywheel step 5 (skills/2-daily/flywheel/SKILL.md:265-276): preserves Jog's recovery order and never resets counters; compatible. It still says 'take one goal-moving action and re-drive the primary engine' (line 273). Owner skill, excluded from this diff; reported as a remaining limitation.
3. PAGES/skills.html, two separate reads. (a) The Workhorse section bullets (lines 92 and 97), read alone on a repaired parked marathon lane with no firing confirmation: the bullet says re-entry uses the mechanism matching the item's actual state, never a universal resume, and only when the owner allows it, with a held, parked or terminal parent staying held; Workhorse step 5 says a parked lane stays held until the operator's firing confirmation (skills/2-daily/workhorse/SKILL.md:360-366). Result: hold, zero dispatches. On an owner-authorized nonterminal path the same bullet allows the state-specific re-entry. Final QA round 1 found the earlier wording (which only qualified the mechanism) gave no hold branch; fixed in the same PR and recorded in tabletop row f5. (b) The Unstuck section (wait paragraph line 125, diagram line 5 line 136, 'Return through the owner.' bullet line 144), read alone on tabletop rows c, d and f: unknown ownership holds before cleanup or result adoption; once prior writers are proven stopped a saved result is adopted before any rebuild; a matching terminal handback ends read-only. Consistent with the canonical order.
4. skills/2-daily/review-code-xyz/SKILL.md: the wait sentence (line 274) says a required failed check or false completion still fires during a wait and defers to the canonical wait check; the Rung 5 bullet (line 287) points at /unstuck Rung 5. The /unstuck link that test/gh778-review-code-skill.sh greps is intact.

## Remaining old-behavior phrase scan in the three edited files (re-launch, --resume, does not exit until, re-drive, re-invokes, outer driver, rather than terminating, must not exit)
PAGES/skills.html:196:python3 skills/merge-cleanup/scripts/merge_cleanup.py --primary "$PRIMARY" --prefix XYZ-forge --resume --execute
PAGES/skills.html:206:      and re-driven to 0), or the operator explicitly asked for <code>--teardown-only</code>,
PAGES/skills.html:298:          <tr><td><a href="https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/jog/SKILL.md"><code>/jog</co
Reading of the three hits: PAGES lines 196 and 206 are merge-cleanup's own documented command and exit rule (not /unstuck behavior); line 298 is the /jog description row. None describes /unstuck behavior. Left unchanged by design.

## Pins
test/gh778-review-code-skill.sh greps only for the string /unstuck in review-code-xyz; test/gh589 and gh620 check published skill names and paths; nothing reads PAGES/skills.html or Rung 5 wording. The final gate runs them in a disposable clone.

## Added after final QA round 1 (what the earlier receipt did not record)
- Wait-check placement and tripwire items: see the last section of guard-markers.txt. Five tripwire item openers at both revisions; the wait check sits between the lead-in and item 1 at the head; moving it after item 1 fails the placement check while the phrase is still present.
- Workhorse handoff with an unknown writer: tabletop row c3 (zero repair dispatches, handoff waits for the owner's disposition). Parked marathon lane and posted-handback cases: rows f4 and f5.

## Added after final QA round 2
- PAGES Unstuck section read alone on the structural-repair input (tabletop row f6): the no-bandages bullet now says structural fixes hand off to /workhorse once the owner check allows it, and the Return-through-the-owner bullet puts the owner check before any handoff to /workhorse; on a matching posted Kickstart handback the page yields a read-only terminal report and zero repair handoffs, and on an owner-authorized nonterminal path the handoff proceeds through Workhorse. The recurrence-tripwire bullet's 'escalate to /workhorse' is covered by the same 'before any handoff to /workhorse' clause. The page's chain diagram and prose describe the relationship between skills and carry no instruction.

## Added after final QA round 3
- review-code-xyz Unstuck summary read alone on the f1 and f3 inputs (tabletop row f7): the paragraph after the tripwire list now says that under an owning workflow any write or dispatch the moves below select, including an Easy adaptation from the Autonomous Action Rail used for this recovery, follows the owner check in /unstuck, and the Rung 5 bullet says "Execute the move (after the owner check when it writes or dispatches under an owning workflow)". On a matching posted handback the summary yields a read-only terminal report with zero cleanup writes, zero durable-intake writes and zero dispatches (Kickstart: stop with zero writes); on an owner-authorized nonterminal path the Easy adaptation and the state-specific return proceed. Outside an owning workflow nothing changes for a plain code review.
