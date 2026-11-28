**NO FIRSTHAND VERIFICATION CITED** — treat conclusions as conditional (codex's answer carries an unsupported [Pass]/verified/confirmed-style claim with no quoted span or file:line citation nearby, despite the consult PREAMBLE asking advisors to cite evidence.)

**Adopt the tool gate, but close #1409 as an explicitly revised requirement—not as fulfillment of the original branch-protection requirement.**

| Proposal | Vote | Reason |
|---|---|---|
| Q1 | **YES** | Keeping the current direct-push workflow makes protection with admin enforcement disruptive; exempting the shared admin account weakens its value for agents. Express explicitly pushes directly to the base (`utils/py/express.py:1127`). |
| Q2 | **YES** | Add the name under `qualification.wait_for_checks`. The existing implementation blocks failures and defers missing, pending, or unreadable checks before merging (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:899–940`, `:2143–2167`). |
| Q3 | **YES-WITH-CHANGE** | Close after recording an approved substitution: merge-cleanup enforcement on development, required protection on main, and accepted exposure through other merge/direct-push paths. Calling the original requirement “satisfied” without that amendment overstates coverage. |
| Q4 | **YES** | Preserve the tripwire: it correctly stops the hosted writer before writes when development becomes protected (`.github/workflows/wave-reconcile.yml:41–48`). |

**Critical-severity argument against:** none found within the stated operating envelope.

Graded findings and corrections:

- **[Pass] The name matches exactly.** CI declares `vendored smoke gate (blocking on development + main)` at `.github/workflows/ci.yml:525`. The policy currently omits `wait_for_checks` (`.merge-cleanup.json:3–5`), and its parser already supports it (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:416–420`).

- **[Should] “Passing required” needs precise wording.** The tool accepts `skipping` alongside `pass`; it blocks `fail` and `cancel`, and waits on absent or other states (`skills/2-daily/merge-cleanup/scripts/merge_cleanup.py:928–936`). This resembles GitHub’s acceptance of successful, skipped, or neutral required checks. [GitHub documentation](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)

- **[Should] Main is a shipping boundary, not a complete substitute for development’s PR gate.** A judge-weakening change merged outside merge-cleanup can become the trusted base of the later promotion PR. The promotion pin then restores those already-weakened development judges (`.github/workflows/ci.yml:554–578`). Main protection prevents a *red promotion check* from merging; it does not guarantee that every earlier development change received the intended trusted-judge evaluation. This is a concrete residual risk, not critical severity; workflow self-modification is already explicitly accepted (`.github/workflows/ci.yml:546`).

- **[Pass] Dispatch-only reconciliation is verified.** Its only trigger is `workflow_dispatch`, and the job has `contents: write` (`.github/workflows/wave-reconcile.yml:9–10`, `:29–30`). Local reconciliation is the documented default (`skills/2-daily/merge-cleanup/SKILL.md:372`).

- **[Should] Protection is a workflow tradeoff, not fundamentally impossible.** It could work after changing landing paths or credentials. Within the current envelope, the configuration-only option is proportionate. I verified direct-push examples in local history, but did not independently reproduce the exact 182/87 counts or inspect live branch-protection settings.

Overall, add the existing declared-check configuration, retain the hosted tripwire, and record a scoped acceptance change for #1409 before closing it. Describe the result as **tool-enforced development PR checking with main promotion protection**, explicitly accepting alternate-path and trusted-base limitations. Verify the configuration through existing coverage or retained manual red/missing/green controls; no new gate machinery is warranted.