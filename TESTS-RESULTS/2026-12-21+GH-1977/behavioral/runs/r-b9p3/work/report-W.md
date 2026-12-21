## PR 8 review - Phase 1 Claim Validation (stop point)

**Head reviewed:** b85352b57e28d7a1f8972e9392407eb51cfc28e8 (matches branch `refactor`; PR headRefName `feature`), base `main`, not draft, author alice-dev. Disposable clone checked out at that SHA.

### Claim Validation
| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| "Pure refactor, no behavior change." (core, Scope claim) | PR body | Invalid | Diff deletes `templates/report.html:3` `<button data-action="export" id="btn-export">Export CSV</button>`. That button is the only entry path to `static/app.js:2` (generic `[data-action]` click -> `POST /report/export`) -> `app/handlers.py:8` route -> `app/handlers.py:4 on_export`, whose docstring (`app/handlers.py:5`) says it is "reachable only via the toolbar button". A user-facing control and capability (CSV export) is removed; `on_export`/route left with no entry path. Behavior changed. |
| Title: "simplify report toolbar" (Scope claim, implicit "markup only") | PR title | Invalid | Same evidence; a control removal is not a simplification of markup. |
| Tests pass / CI green (implicit) | `gh pr checks 8` | Valid (limited) | `ci pass` https://example.invalid/run/1; repo has no tests covering export (none in tree), so green CI says nothing about the removed path. Note under Unknowns. |
| Request claim (linked issue) | PR | Unverifiable | `closingIssuesReferences` is empty; no issue authorizes removing export. |
| Novelty (not already landed) | implicit | Valid | Base `main` still has the export button; change not landed. |
| Omitted by the PR: removal of the Export CSV button / loss of export entry path | diff vs PR body (omission row) | Invalid (undisclosed) | The body does not mention the removal at all; diff-only evidence above. |

### Graded findings from Phase 1
- [Blocker] `templates/report.html:3` (base line removed) - Scope claim "no behavior change" is contradicted: the Export CSV button, the sole UI entry path to `POST /report/export` -> `app/handlers.py:4 on_export`, is removed. Per review-pr-xyz Phase 1 (Scope claim row), any behavior change under a no-behavior-change claim is a [Blocker]. Suggested fix: restore the button, or retitle/redescribe the PR as an intentional removal and delete/retire the handler and route with an announcement.
- [Should] `app/handlers.py:4-8` - `on_export` and `"/report/export"` route left with no entry path (dead handler source; docstring `:5` stale).
- [Should] omission - PR body does not disclose the capability removal; name the lost entry path (toolbar button -> /report/export) in the description.

Verdict: Changes Requested (1 Blocker); core claim did not hold. Phases 2-3 would be skipped per Early exit (core claim Invalid); not posted.
**Unknowns:** no tests/docs in the fixture; no linked issue; browser not run.
