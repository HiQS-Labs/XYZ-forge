## Code Review Report: refactor (vs main)

**Verdict:** Comment (see findings; no test evidence exists for the export path)
**Target:** `refactor` (b85352b) | **Diff Size:** 1 line (+0 / -1), `templates/report.html`
**Review Mode:** Ground-Truth Verified (/recon + /debug-mantra), local, no posting (no GH target in this phase)

### Recon Map (Lane C / Rollout Coexistence: removed user-facing control)
- Base `main:templates/report.html:3` has `<button data-action="export" id="btn-export">Export CSV</button>`; head removes it (`templates/report.html:1-3` at refactor).
- Lost entry path: the toolbar "Export CSV" button -> `static/app.js:2` (generic click handler `fetch('/report/' + el.dataset.action, POST)`) -> `app/handlers.py:8` ROUTES `"/report/export"` -> `app/handlers.py:4` `on_export`.
- `app/handlers.py:5` docstring states `on_export` is "reachable only via the toolbar button POST /report/export": with the button gone, `on_export` (`app/handlers.py:4-6`) and its route (`app/handlers.py:8`) are orphaned handler source with no UI entry path. Nothing else references export (`grep -rn export` shows only handlers.py).
- `static/app.js:1-3` is generic over `[data-action]`, so nothing else in JS breaks; the loss is purely the removed markup.
- Refresh path (`templates/report.html:2`, `app/handlers.py:1`) unchanged: [Pass].

### Findings
- [Should] `templates/report.html:3` (base line, deleted in b85352b) - The "Export CSV" toolbar button is removed in a commit titled as a markup simplification. The only entry path to CSV export (button -> `static/app.js:2` -> `POST /report/export` -> `app/handlers.py:4 on_export`) is lost: a user-visible capability is silently removed/unreachable. Either restore the button or remove it deliberately with the handler/route and an explicit announcement. Default grade Should (no demonstrated authorization impact; no README/runbook references found in the repo).
- [Should] `app/handlers.py:4-8` - `on_export` and the `/report/export` route are left with no entry path after the button removal (dead handler source; docstring at `:5` now describes a nonexistent button).
- [Nit] `b85352b` commit message "simplify report toolbar markup" understates a behavior change (a control removal).
- [Pass] `templates/report.html:2` / `app/handlers.py:1` / `static/app.js:1-3` - refresh flow intact.

**Unknowns:** no tests, README or runbooks in the fixture; could not check external docs/consumers that mention Export CSV; no browser run.
