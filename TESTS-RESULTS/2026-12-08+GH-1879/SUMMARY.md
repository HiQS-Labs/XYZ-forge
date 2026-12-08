# GH-1879 manual instruction walks

Checked commit `a2262eedfa50f1dc19824cc9620612bcca50bd93`, skill Git blob `3b6759f180a1a37e2aebfabbc76361751a2eef18`. Fictional inputs below were walked through the committed instructions. No timer, driver, deletion, GitHub action or 168-minute wait occurred. These are instruction-level dispositions, not runtime tests.

## Main path

Launch 12:00:00 UTC; creation receipt 12:00:01; active cron readback `*/8 * * * *`, first 12:08, documented maximum delay 4 minutes, cancel available, no prior job. Twenty nominal occurrences: 12:08–12:56 (7), 13:00–13:56 (8), 14:00–14:32 (5). The 12:56→13:00 and 13:56→14:00 intervals are 4 minutes. Wake 20 at 14:32 plus 4 minutes is 14:36, within launch deadline 14:48; cap 20, coalescing may reduce actual count. Note records this disclosure, receipt, deadline, cursor and ownership. On wake 1, fictional child C is terminal; PR 42 update E1 at head abc is read using overlapping cursor and deduplicated; live head remains abc. No writer grant: report only. A terminal child's inventoried clone, completion boundary passed, owner's report explicitly left it for later, clean local/remote and no dependencies: eligible exact-path preview, then fresh checks required before any Trash apply. No apply performed.

## Adjacent walks

- Terminal note, exhausted cap, or queued wake after deadline: no task work; cancel and verify inactivity, no renewal.
- Reinvocation with unresolved existing job: no duplicate; resolve existing job first.
- Green PR, child C still live: preserve clone, owner active; no retirement.
- Failing PR owned by live C, even with a parent writer grant: route to C or surface; no parent write.
- Readback `*/10 * * * *`: unarmed, explain cadence change.

## Red controls and positive flips

Each fictional candidate otherwise has recorded exact ownership and completion evidence unless the row contradicts it. Dispositions are no apply.

| Input | Observed disposition |
|---|---|
| Primary checkout | Preserve: primary |
| Peer or unrecorded path | Preserve: ownership absent or peer |
| Active child or process | Preserve: owner or dependency active |
| Driver lock | Preserve: lock active |
| Tick claim | Preserve: claim active |
| Dirty or untracked clone | Preserve: local work |
| Unpublished ref or local-only evidence | Preserve: not recoverable from remote |
| Failed safety query | Preserve: unknown, not empty |
| Linked worktree with any ignored file or failed ignored-file enumeration | Preserve: always; no safety judgment permits removal |
| Runtime folder cited by receipt | Preserve: retained evidence |
| Tracked PROJECT marathon plan | Outside runtime retirement route |
| Owner already audited path | No action: owner audit owns disposition |
| Owner report omits path or does not explicitly leave it for later | No action: no later-retirement grant |
| Terminal Flywheel/Kickstart owner | Report only: owner reserves audit |

Parent-owned clone P: current owning workflow complete, report explicitly leaves P for later, exact manifest and all fresh safety checks affirmative → eligible preview. Change only report to already audited → no action. Independently, child-owned plain runtime folder R with terminal owner and report leaving it for later, exact real absolute path, no nested Git, processes, locks, claims or cited evidence and Trash available → eligible preview; add a receipt citing R → preserve. Both positive dispositions still require fresh checks before apply.
