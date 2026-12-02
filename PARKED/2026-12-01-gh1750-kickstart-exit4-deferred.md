# Parked 2026-12-01 — Kickstart §1 exit-4 `deferred` guidance vs §6 step 6.3

- **Finding:** `skills/1-hourly/kickstart/SKILL.md` §1 "Unambiguous Landing Path & Exit-Code Handling (KS-09)"
  (~lines 161-171) lets an exit-4 batch record `verdict: deferred` straight away and points to "step 7" for the hosted
  route. §6 step 6.3 says a run that wants a covering hosted `clean` must keep the batch QA-pending, because a recorded
  `deferred` removes it from `--record-sweep`'s newest-pending selection
  (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:3764-3768`). Step 6.3's last sentence already says it governs.
- **Source:** Codex round-1 review, `relay-system/2026-12-01/gh1750-ks-gaps78-final.md` (whole-file sweep finding).
- **Why outside scope:** the #1750 Part A item 1 PR closes Run C (#1695) gaps 7-8 only.
- **Next check:** decide whether §1 KS-09 should point to §6 step 6.3 and reserve `deferred` for a terminal
  disposition with no covering hosted verdict expected.
