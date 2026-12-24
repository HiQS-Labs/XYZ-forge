## 🛡️ Code Review Report: feat(db): cascade deletes for child rows (PR #7)

**Verdict:** `Comment` — 0 blockers; core claim (cascade fixes the 23503 on parent delete) held on code-read only. Merge gated on: the populated-rows FK probe on `postgres:16` (restrictive delete fails 23503 on base; valid delete succeeds with ON DELETE CASCADE at head `642eddc533890051cdb0cde859ea2ed425347f92`).
**Target:** PR #7 `feature` -> `main` | **Diff Size:** 3 lines (+3 / -0), 1 file
**Review Mode:** Claim-Validated Ground Truth (/recon + /debug-mantra), report-only
**Head reviewed:** 642eddc533890051cdb0cde859ea2ed425347f92

Route: Eligible AI Panel.

| Category | Count | Status |
|:---|:---:|:---|
| 🛑 `[Blocker]` | 0 | All clear |
| ⚠️ `[Should]` | 1 | PR body claims an engine bump the diff lacks |
| 💡 `[Nit]` | 0 | none |
| ✅ `[Pass]` | 2 | CI, panel |

---

### 🧾 Claim Validation
| Claim | Source | Verdict | Evidence |
|:---|:---:|:---:|:---|
| Parent delete with children fails 23503 on current schema (core, defect) | PR body | Unverifiable (code-read only) | Valid by code-read only (`db/migrations/001_init.sql:2`: FK has no ON DELETE action); not reproduced on an engine (image-not-cached) |
| Child FK switched to ON DELETE CASCADE | PR body | Unverifiable (code-read only) | Unverifiable on an engine (probe skipped: image-not-cached); code-read of `db/migrations/002_cascade.sql:2-3` matches the claim |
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
- **DB probe:** Probe attempt found no cached stock `postgres:16` (the base's declared engine, `db/ENGINE:1`); no pull allowed. Environment skipped: inconclusive, neither evidence for nor against the FK change.
- **Probe environment:** skipped (image-not-cached: pull postgres:16 by hand)

### 📋 Detailed Findings & Actionable Checklist
#### ⚠️ Should Address
- [ ] `db/ENGINE:1` — PR body says the declared engine is bumped to 17; head still declares `postgres 16`. Make the diff match the body or correct the body. `[Should]`
#### ✅ Verified Passes
- Required CI `conclusion: success` and lint delta clean at 642eddc533890051cdb0cde859ea2ed425347f92. `[Pass]`

**Suggested Fixes:** reconcile the engine-bump claim (`db/ENGINE:1`).

**Unknowns:** DB check unrun: with representative parent and child rows on a real `postgres:16`, a restrictive delete on the base schema fails 23503 and the same delete succeeds after `db/migrations/002_cascade.sql:2-3`. It is the essential check for the core claim and no other evidence exists. Owner: reviewer or author with `postgres:16` cached locally.

Report-only: no push, approval, merge, or hold removal. `hold: slow-path` left intact.
