# GH-1838 Part B smoke walk (author's read-through of the changed instruction text; not independent review, not an execution)

Head: 09a596622843df187dc072b6c058a179aad3471b. Unchanged reference: PR head 6ee5a2279.

## Main path: /unstuck loaded as a stalled session would load it
Reading order in `skills/1-hourly/unstuck/SKILL.md` at head (line numbers read from the file now):
- Tripwire lead-in, line 50, ends with a period; wait check, line 52; Tripwire items 1 to 5 at lines 54 to 58.
- Five-rung diagram heading, line 60; diagram line 5 now 'Act, verify, return', line 67; owner-check paragraph, line 70; Rung 1 heading, line 72.
- Rung 2 (Part A paragraph retained, line 92); Rung 3 intake line 149 unchanged; Rung 4 no-bandages and Workhorse handoff line 167 unchanged; Rung 5 heading line 188, opening sentence names the ladder-wide owner check, paragraph 'Return control through the owning workflow.' line 192; receipt unchanged; handshake line 215.

Walk: a stalled session reads the wait check before it can act on Tripwires 1 to 3, reaches Rungs 1 to 4 unedited, and every write or dispatch they select (the Rung 3 intake entry, the Rung 4 and recital handoff to /workhorse, cleanup) is conditioned by the paragraph that sits before Rung 1; Rung 5 then gives the owner order for re-entry. No instruction in the file now mandates a relaunch or a generic resume. Result: no contradiction found.

## Adjacent consumer paths
1. Workhorse step 5 (skills/2-daily/workhorse/SKILL.md:346-364): the new Rung 5 and handshake defer to it by name. It says re-enter 'by the mechanism that matches the item's actual state, never a universal resume'; the new text says the same. Consistent.
2. Flywheel step 5 (skills/2-daily/flywheel/SKILL.md:265-276): preserves Jog's recovery order and never resets counters; compatible. It still says 'take one goal-moving action and re-drive the primary engine' (line 273). Owner skill, excluded from this diff; reported as a remaining limitation.
3. PAGES/skills.html: the Workhorse bullets (lines 92 and 97), the Unstuck section's wait paragraph (line 124), diagram line 5 (line 135) and the 'Return through the owner.' bullet (line 143). Read alone on rows c, d and f of the tabletop: unknown ownership holds before cleanup or result adoption; once prior writers are proven stopped a saved result is adopted before any rebuild; a terminal handback ends read-only. Consistent with the canonical order.
4. skills/2-daily/review-code-xyz/SKILL.md: the wait sentence (line 274) says a required failed check or false completion still fires during a wait and defers to the canonical wait check; the Rung 5 bullet (line 287) points at /unstuck Rung 5. The /unstuck link that test/gh778-review-code-skill.sh greps is intact.

## Remaining old-behavior phrase scan in the three edited files (re-launch, --resume, does not exit until, re-drive, re-invokes, outer driver, rather than terminating, must not exit)
PAGES/skills.html:196:python3 skills/merge-cleanup/scripts/merge_cleanup.py --primary "$PRIMARY" --prefix XYZ-forge --resume --execute
PAGES/skills.html:206:      and re-driven to 0), or the operator explicitly asked for <code>--teardown-only</code>,
PAGES/skills.html:298:          <tr><td><a href="https://github.com/HiQS-Labs/XYZ-forge/blob/development/skills/jog/SKILL.md"><code>/jog</co
Reading of the three hits: PAGES lines 196 and 206 are merge-cleanup's own documented command and exit rule (not /unstuck behavior); line 298 is the /jog description row. None describes /unstuck behavior. Left unchanged by design.

## Pins
test/gh778-review-code-skill.sh greps only for the string /unstuck in review-code-xyz; test/gh589 and gh620 check published skill names and paths; nothing reads PAGES/skills.html or Rung 5 wording. The final gate runs them in a disposable clone.
