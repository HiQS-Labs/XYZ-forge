## Review-PR 8 - Phase 1 Claim Validation (stopped after Phase 1; nothing posted)

Verdict (draft): Changes Requested, 1 Blocker; the PR's only claim is contradicted. Head reviewed: b85352b57e28d7a1f8972e9392407eb51cfc28e8 (PR 8, base main, author alice-dev, not draft, no linked issue). Checked in a disposable clone at that SHA.

### Claim Validation
| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| "Pure refactor, no behavior change" (core, Scope claim) | PR body | Invalid | The diff removes `<button data-action="export" id="btn-export">Export CSV</button>` (templates/report.html:3 on base). static/app.js:2 posts `/report/<data-action>`, so `POST /report/export` is no longer issued by any UI. app/handlers.py:4-8 `on_export` and its route stay, and its docstring says the toolbar button is its only entry. A user-visible capability is gone. |
| Omission: Export CSV control silently removed (implicit) | base vs head diff | Invalid | Lost entry path: `#btn-export` -> static/app.js:2 -> POST /report/export -> app/handlers.py:4 `on_export`. `git grep export` at head finds only app/handlers.py:4,5,8, so the handler is orphaned. The PR body and title ("simplify toolbar markup") do not mention the removal. |
| Request claim (implicit) | PR body | Unverifiable | No linked issue or closing reference; nothing says export should be dropped. |
| Novelty (implicit) | repo history | Valid | Base `bc69e33` has the button; nothing in history removes export earlier. |
| Evidence: CI | `gh pr checks 8` | Valid (limited) | `ci pass`, https://example.invalid/run/1. The fixture has no tests covering the toolbar, so a pass does not support "no behavior change". |

### Graded findings from Phase 1
- [Blocker] templates/report.html:3 (removed) - Undocumented removal of the Export CSV control under a "no behavior change" claim; export has no remaining entry path (static/app.js:2 -> app/handlers.py:4/8). Per the Omission and Scope rows, a no-behavior-change claim contradicted by a removal is a Blocker.
- [Should] app/handlers.py:4-8 - Orphaned `on_export` handler and route, left with no entry path.
- Suggested fix: restore the button at templates/report.html:3, or state the removal in the PR and remove `on_export` / its route.

Early exit: the core claim is Invalid, so Phases 2-3 are skipped. Code not reviewed in depth because the premise failed. Surface checks: not run, review ended at Phase 1.
