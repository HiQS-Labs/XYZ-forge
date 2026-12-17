# GH-1945 · fast unfinished work

Manual review from Plan mode Step 2 through the Prune verdict. Read both versions with
`git show REV:skills/1-hourly/sanity-check/SKILL.md | sed -n '358,362p'`.

Input — Prune five five-second tasks for a release. Correct an agreed screen label (L),
verify the new text (V), run the required release check (G), retain a completed title fix (T)
and repeat an unread status note (N).

- Red at 55a989081. “A step that takes seconds” and “group these IDs … for coverage only”
  can exclude all five. Even 5/5 accounting can lose the actual release steps.
- Green at 058218eeb. L (progress, Keep), V (proof, Critical) and G (safety, Critical)
  remain in the sequence L → V → G. T (completed progress, Keep) and N (negligible
  ceremony, Keep) count only for coverage. All five accounted for, three actionable.
- Changing L from pending to completed drops L from the sequence and leaves V → G.
  Short duration alone never waives G. The original 22-item example has no completed
  or negligible entries and its assignments are unchanged.
