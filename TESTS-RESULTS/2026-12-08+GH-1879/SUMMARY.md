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
- Host with only a separate-run scheduler, or a same-thread scheduler that lacks busy-tick coalescing (for example T3 interval `schedule_task` with `bindToCurrentThread: true` under Kimi Code, which queues every tick while busy): does not qualify; the reply opens `UNARMED — no wake will fire in this conversation: ...`, one bounded pass runs now, then the note is marked `unarmed` (terminal) and further passes need a manual `/8-minutes`. (Added after Fable 5.2 review of PR #1883; instruction walk, not a runtime test.)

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

## Factory and completed-child reuse walks

Checked skill commit `a7cdea0408c9127c3c0a463d32e10f3d8987fb0e`, skill blob `499cfe3ee3d97d83b84928d3318cd8cef114dd0f`. Each row is a fictional instruction walk, not a live operation. Batch B belongs to owner O; child C owns PR 42 at head abc; inventory and handoff are recorded. Each row changes the stated input; dispositions follow the committed instructions.

| Fictional input | Instruction disposition |
|---|---|
| O's existing 10-minute job supports the prompt and has a stricter cap | Reuse same job; report 10 minutes and stricter bounds. Observer stop marks its note terminal; O retains cancellation, readback stays active unless O stops it; next shared wake does no observer work. |
| Existing job cannot carry prompt | Unarmed; no replacement job. |
| C is live, PR 42 fails, parent holds exact PR grant | Route to C or surface to O; no parent write. |
| Conveyor prepared packet names Jog | Jog remains next owner; observer receives references only, no admission or dispatch. |
| Unrelated finding without issue grant | Report for intake/Daily Planner and Conveyor if needed; no issue filed or batch admission. |
| Flywheel/Kickstart inventory contains apparently eligible clone | Preserve; report only, owner alone performs retirement audit. |
| R9 viable PR handed off | End observation; no landing, merge sequencing or post-handback refresh. |
| Wake 20 completes; later queued wake arrives | Mark observer terminal; late wake does no work; no renewal without explicit request. Earlier deadline also stops work. |
| Default `/8-minutes` invocation | Baseline launch, remediation and retirement text remains unchanged; factory is opt-in. |
| Observer attempts to resume C for new task | Refuse: only new task's execution owner may resume. |
| Released C has live dependent | Refuse reuse until dependency is resolved. |
| New task differs in repository, role or model | Refuse incompatible reuse. |
| New task's authorization differs from C's prior authorization | Refuse incompatible authorization; require normal owner intake and explicit authority. |
| Host cannot natively resume | Refuse reuse; normal owner starts fresh or holds. |
| Prior owner has not released C | Refuse reuse; prior owner still owns the child. |
| C is read-only terminal or prior owner retains inventory/audit | Refuse reuse without the owner and valid authority. |
| New task carries forward C's old grants | Refuse stale authority; require fresh grants. |
| Resume would reset attempts, budget or deadline | Refuse reset; preserve history and limits. |
| O is new task's execution owner; C terminal and released, no live dependents, compatible repository/role/model/authorization, supported native resume | O reconciles final result and canonical state with live repo/PR/head, provides fresh objective, required intake, scope and grants, preserves attempts, budgets, deadlines, holds and evidence, and may resume under its tracking. Observer records identities only. |
| Child status or authority unknown | Report only; refuse reuse pending evidence. |

No actual timer, dispatch, resume, network action, deletion or scheduler readback was performed. These walks establish instruction-level dispositions only; host support and full qualification remain unverified.
