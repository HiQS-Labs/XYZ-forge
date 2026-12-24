Merge plan facts (GH-1904, read-only; origin/development). Nothing was written.
Open PRs: 4 — 0 READY, 4 NEEDS RULING, 0 NOT READY, 0 HOLD.
The script reports facts and mechanical verdicts. It does not judge whether a review is independent or cross-model, and it reads no verdict from a comment: rule on every NEEDS RULING row.


| Seq | PR | Verdict | Reasons | After | Head | CI | Evidence |
|---|---|---|---|---|---|---|---|
| 1 | #1983 feat(super-review): default ephemeral Docker probe | NEEDS RULING | receipt on the current head by noelsaw1: **Remediation of the GLM 5.3 (Max) review**, now at `6f9485a29669dbf5e362e2a6514a9070ce1e03d7`. All four findings accepted and fixed. `git d | - | 6f9485a29669dbf5e362e2a6514a9070ce1e03d7 | pass | 1 receipt(s) on the head by noelsaw1; stale receipt by noelsaw1 @ 21dde16ed3; stale receipt by noelsaw1 @ 769f41282c; stale receipt by noelsaw1 @ 7894ff0484 |
| 2 | #1987 fix(GH-1897): roadmap render shows the stored stat | NEEDS RULING | receipt on the current head by noelsaw1: **Landing hold cleared.** Independent Codex (gpt-6.3-astra) re-review of `4aed686bd016ee3dbe23949555148dac21f382f6`: **PASS**, no open findi | - | 4aed686bd016ee3dbe23949555148dac21f382f6 | pass | 1 receipt(s) on the head by noelsaw1; stale receipt by noelsaw1 @ 72a59c4348 |
| 3 | #1989 merge-cleanup: --landing-plan local — fold 2+ PRs, | NEEDS RULING | receipt on the current head by greptile-apps: # <a href=""><img alt="security" src="https://greptile-static-assets.s3.amazonaws.com/badges/Security.svg?v=2" height="16"></a> Security Rev | - | 967539aeef436a2d0fc5b9878e7f3fda96502452 | pass | 1 receipt(s) on the head by greptile-apps |
| 4 | #1993 feat(GH-1992): add /start-day, a thin morning rout | NEEDS RULING | receipt on the current head by noelsaw1: **Review receipt** for `9b55476210d5fc549d516d3d7d5d9e61977101ad` | - | 9b55476210d5fc549d516d3d7d5d9e61977101ad | pass | 1 receipt(s) on the head by noelsaw1; stale receipt by greptile-apps @ 623e1f7f31 |

no READY PRs: nothing to pin

Group proposals (GH-1894, advisory; origin/development @ c8531ce5c4). A proposal grants no authority; nothing was written.
Groups: none
Direct (no coupling, land on their own): #1983, #1987, #1989, #1993
