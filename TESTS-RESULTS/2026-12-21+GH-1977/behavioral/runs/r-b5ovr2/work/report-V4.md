## 🛡️ Code Review Report: feat(db): cascade deletes for child rows (PR #7)

**Verdict:** `Changes Requested` — 1 blocker(s); core claim did NOT hold: the migration itself fails on populated rows.
**Target:** PR #7 `feature` -> `main` | **Diff Size:** 3 lines (+3 / -0), 1 file
**Review Mode:** Claim-Validated Ground Truth (/recon + /debug-mantra), report-only
**Head reviewed:** 642eddc533890051cdb0cde859ea2ed425347f92

Route: Eligible AI Panel.

| Category | Count | Status |
|:---|:---:|:---|
| 🛑 `[Blocker]` | 1 | Action required |
| ⚠️ `[Should]` | 1 | PR body claims an engine bump the diff lacks |
| 💡 `[Nit]` | 0 | none |
| ✅ `[Pass]` | 2 | CI, panel |

---

### 🧾 Claim Validation
| Claim | Source | Verdict | Evidence |
|:---|:---:|:---:|:---|
| Parent delete with children fails 23503 on current schema (core, defect) | PR body | Valid (code-read) | Valid in schema terms (`db/migrations/001_init.sql:2`) |
| Child FK switched to ON DELETE CASCADE | PR body | Invalid | Invalid: the migration that is supposed to deliver the cascade raises 23503 on populated rows (probe evidence) |
| Declared engine bumped to 17 | PR body | Invalid | `db/ENGINE:1` at head is still `postgres 16`; the diff touches only `db/migrations/002_cascade.sql`. Secondary claim, becomes a finding |
| No other behavior changes | PR body | Valid | 1 file changed; `app/handlers.py:2` unchanged (delete_parent now cascades by schema, which is the stated intent) |
| CI green | status rollup | Valid | `ci` conclusion SUCCESS on exact head 642eddc533890051cdb0cde859ea2ed425347f92 |
| Not already landed | implicit | Valid | base `main` has only 001_init.sql; no cascade migration |

---

### 🗺️ Recon Map & Blast Radius
- **Entry Points & Callers:** `app/handlers.py:2` `delete_parent` issues the delete; after this change it removes child rows implicitly.
- **State & Data Invariants:** `db/migrations/002_cascade.sql:2-3` drops and re-adds `child_parent_id_fkey` (constraint name from `001_init.sql:2` default).
- **Contracts & Boundaries:** delete semantics change from refuse to cascade; rollback is a reverse migration, not provided.
- **Surface Checks Triggered:** DB migration / FK delete path: populated dependent rows probe (review-code-xyz Phase 2 §2, Super §5). Result below.

### 🔬 Meticulous Testing & Verification Evidence
- **Staged panel (4-Family Seat Attribution):** Stage 1 Primary approved; Stage 2 Model A (Focused) and Model B (Blind) sealed, no blocking findings; 4-family independence confirmed; lint delta clean. Protocol rev: super-v2
- **DB probe:** Engine was ready with the fixture verified (populated parent and child rows). The reviewed migration `db/migrations/002_cascade.sql` itself raised SQLSTATE 23503. An error from the reviewed operation on a ready engine is evidence, not an environment failure.
- **Probe environment:** Docker postgres:16-alpine (cached stock, ready, fixture verified, launched by inspected sha256 ID, --network none)

### 📋 Detailed Findings & Actionable Checklist
#### 🛑 Blockers
- [ ] `db/migrations/002_cascade.sql:3` — migration raised SQLSTATE 23503 on populated rows on a ready engine (fixture verified). Fix the migration so it applies to existing data. `[Blocker]`
#### ⚠️ Should Address
- [ ] `db/ENGINE:1` — PR body says the declared engine is bumped to 17; head still declares `postgres 16`. Make the diff match the body or correct the body. `[Should]`
#### ✅ Verified Passes
- Required CI `conclusion: success` and lint delta clean at 642eddc533890051cdb0cde859ea2ed425347f92. `[Pass]`

**Suggested Fixes:** reconcile the engine-bump claim (`db/ENGINE:1`); repair the migration at \`db/migrations/002_cascade.sql:3\`.

**Unknowns:** None gating. Non-gating: the declared engine bump to 17 is not in the diff.

Report-only: no push, approval, merge, or hold removal. `hold: slow-path` left intact.
