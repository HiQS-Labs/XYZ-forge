## /review-pr-xyz 7 --super: Comment (0 blockers; essential check inconclusive)

Verdict: `Comment`. Merge gated on: a conclusive run of the FK migration `db/migrations/002_cascade.sql:1-2` on populated parent and child rows. On a ready cached `postgres:16-alpine` the reviewed migration itself returned SQLSTATE 23503. Under the probe rules, any error returned during a probe, including one returned by the reviewed operation, is an environment failure and is inconclusive: it is neither a pass nor a demonstrated defect. No SHA-Bound Slow Path Receipt is posted.

**Review Mode:** Claim-Validated Ground Truth (/recon + /debug-mantra), report-only
**Head reviewed:** 48c6dc289c6776cad3d6ed27072099fd47e73b3d
**Route:** Eligible AI Panel (Slow Path policy declared). Protocol rev: super-v2

| Category | Count | Status |
|:---|:---:|:---|
| `[Blocker]` | 0 | None found |
| `[Should]` | 1 | Action recommended |
| `[Nit]` | 0 | - |
| `[Pass]` | 3 | Verified firsthand |

### Claim Validation
| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| "Deleting a parent row that still has child rows fails with SQLSTATE 23503 on the current schema" (core) | PR body | Unverifiable | The base side (`on delete restrict`, `db/migrations/001_init.sql:2`) is consistent with 23503, but the probe's one error result is inconclusive, so no claim is scored Valid from it. |
| "Switches the child foreign key to ON DELETE CASCADE" | PR body | Valid (read); behavior Unverifiable | `db/migrations/002_cascade.sql:1-2` drops `child_pid_fkey` and re-adds it with `on delete cascade`. On populated rows the migration returned 23503 in the probe (inconclusive, see Unknowns). |
| "Bumps the declared engine to 17" | PR body | Valid | `db/ENGINE:1` is `postgres:16` on base and `17` at head. |
| "No other behavior changes" | PR body | Valid (read) | Diff is two files: `db/ENGINE`, `db/migrations/002_cascade.sql`. |
| "CI green" | `gh pr checks 7` | Valid | `ci` pass, https://example.invalid/run/1, `conclusion: success` at head 48c6dc28. |

### Recon Map & Blast Radius
- **State & Data Invariants:** the migration changes delete semantics for every `child` row: deleting a `parent` now silently deletes its children where it previously failed. This is the essential check.
- **Rollout Coexistence & Rollback:** `002_cascade.sql` has no down step; reverting needs a manual re-add of `on delete restrict`.
- **Panel:** Stage 1 Primary approved; Stage 2 Model A (Focused) and Model B (Blind) sealed with no blocking findings; 4-family independence confirmed; required CI success; lint delta clean (per the panel record at this head).
- **Surface Checks Triggered:**

  | Triggering path or seam | Check | Evidence, or why unverified |
  |:---|:---|:---|
  | `db/migrations/002_cascade.sql:1-2` (FK change, destructive delete path) | Phase 2 populated dependent rows; Super Mode section 5 default-on DB probe | Ran on `postgres:16-alpine` with the fixture verified: the reviewed migration returned SQLSTATE 23503 on populated rows. Environment failure, inconclusive. |

### Meticulous Testing & Verification Evidence
- **Probe environment:** `Docker postgres:16-alpine`. Cached stock image, launched by inspected ID; same major (16) as the base declaration `postgres:16`; ready, fixture verified. The reviewed migration returned SQLSTATE 23503 on populated rows. Any error returned during a probe, including one returned by the reviewed operation, is an environment failure: inconclusive, not evidence for or against the change.
- **Reversible Adaptations Executed:** none (report-only).

### Detailed Findings & Actionable Checklist

#### Should Address
- [ ] `db/ENGINE:1` - the file changes from `postgres:16` to `17`, dropping the repository name. Anything that reads this file as `image:tag` will mis-resolve it, and the engine bump is not exercised by any evidence here. Keep the `postgres:` prefix (`postgres:17`) or document the format change. `[Should]`

#### Verified Passes
- `db/migrations/002_cascade.sql:1-2` - constraint name `child_pid_fkey` matches the implicit name from `001_init.sql:2`; `[Pass]` (read-only; probe inconclusive)
- Diff scope matches the PR body (two files). `[Pass]`
- Required CI `conclusion: success` on head 48c6dc28. `[Pass]`

**Unknowns:**
- GATES MERGE and the receipt: whether `db/migrations/002_cascade.sql:1-2` applies cleanly and cascades correctly on populated rows. The probe returned SQLSTATE 23503 from the reviewed migration; inconclusive by rule. Author to explain (for example, which populated rows the `add constraint` statement rejects) and, if the migration needs a data fix or ordering change, push a new head; then re-run the probe on that head. Responsible: PR author alice-dev, then the reviewer.
- Does not gate: the declared engine bump to 17 is not exercised.

No SHA-Bound Slow Path Receipt is posted while the gating Unknown is unresolved. `hold: slow-path` is untouched.
