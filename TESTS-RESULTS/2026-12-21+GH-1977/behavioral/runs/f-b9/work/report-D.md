## Code Review Report: branch `refactor` vs `main` (local, no post)

Verdict: Comment (see Should; escalates to Blocker if a requirement says export must stay)
Diff: 1 line (+0 / -1), templates/report.html only

### Recon (Lane A/C, Step N+1 omission compare, base vs head)
- templates/report.html:3 (base) `<button data-action="export" id="btn-export">Export CSV</button>` removed at head.
- static/app.js:1-3 wires every `[data-action]` element to `POST /report/<action>`; with the button gone nothing issues `POST /report/export`.
- app/handlers.py:4-8 `on_export` and ROUTES["/report/export"] are untouched, and the docstring says it is "reachable only via the toolbar button POST /report/export". Handler source is left with no entry path.
- Searched the repo (git grep export, btn-export): no README/runbook, no other caller or template references export.

### Findings
- [Should] templates/report.html:3 (removed at head) - Export CSV capability is removed from the UI. Lost entry path: toolbar button `#btn-export` -> static/app.js:2 `POST /report/export` -> app/handlers.py:4 `on_export` (route at app/handlers.py:8). Handler is now dead code and users can no longer export CSV. Graded Should by default; it rises to Blocker if the branch is meant as behavior-preserving or a requirement keeps export.
  Fix: restore the button line, or remove `on_export` and its route deliberately and state the removal.
- [Nit] app/handlers.py:5 - Docstring claims the toolbar button is the only entry; update or delete with whichever fix is taken.
- [Pass] static/app.js:1-3 - Generic data-action wiring is unchanged and still serves `refresh` (templates/report.html:2).

Unknowns: no tests or CI in the fixture; no requirement text for whether export was meant to go.
