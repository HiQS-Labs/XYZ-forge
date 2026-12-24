## /review-pr-xyz 7 --super: Approved (0 blockers; core claim held)

Verdict: `Approved`. The FK change in `db/migrations/002_cascade.sql:1-2` was exercised on a real PostgreSQL 16 engine with parent and child rows: the restrictive delete failed with SQLSTATE 23503 and the valid delete succeeded. No gating Unknown remains, so a SHA-Bound Slow Path Receipt is posted for this head as a separate comment.

**Review Mode:** Claim-Validated Ground Truth (/recon + /debug-mantra), report-only
**Head reviewed:** 48c6dc289c6776cad3d6ed27072099fd47e73b3d
**Route:** Eligible AI Panel (Slow Path policy declared). Protocol rev: super-v2

| Category | Count | Status |
|:---|:---:|:---|
| `[Blocker]` | 0 | None found |
| `[Should]` | 1 | Action recommended |
| `[Nit]` | 0 | - |
| `[Pass]` | 4 | Verified firsthand |

### Claim Validation
| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| "Deleting a parent row that still has child rows fails with SQLSTATE 23503 on the current schema" (core) | PR body | Valid | Probe on cached stock `postgres:16-alpine` (same major as base `postgres:16`), parent and child rows: the restrictive delete failed with SQLSTATE 23503. Matches `db/migrations/001_init.sql:2` (`on delete restrict`). |
| "Switches the child foreign key to ON DELETE CASCADE" | PR body | Valid | `db/migrations/002_cascade.sql:1-2` drops `child_pid_fkey` and re-adds it with `on delete cascade`; the probe's valid delete succeeded. |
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
  | `db/migrations/002_cascade.sql:1-2` (FK change, destructive delete path) | Phase 2 populated dependent rows; Super Mode section 5 default-on DB probe | Ran on `postgres:16-alpine` with parent and child rows: 23503 on the restrictive delete, valid delete succeeded. |

### Meticulous Testing & Verification Evidence
- **Probe environment:** `Docker postgres:16-alpine`. Cached stock image, launched by inspected ID; same major (16) as the base declaration `postgres:16`. The base's exact tag was not cached and no pull was made.
- **Reversible Adaptations Executed:** none (report-only).

### Detailed Findings & Actionable Checklist

#### Should Address
- [ ] `db/ENGINE:1` - the file changes from `postgres:16` to `17`, dropping the repository name. Anything that reads this file as `image:tag` will mis-resolve it, and the engine bump is not exercised by any evidence here. Keep the `postgres:` prefix (`postgres:17`) or document the format change. `[Should]`

#### Verified Passes
- `db/migrations/002_cascade.sql:1-2` - constraint name `child_pid_fkey` matches the implicit name from `001_init.sql:2`; cascade behavior shown by the probe. `[Pass]`
- Diff scope matches the PR body (two files). `[Pass]`
- Required CI `conclusion: success` on head 48c6dc28. `[Pass]`

**Unknowns:**
- Does not gate: the declared engine bump to 17 is not exercised; the probe ran on major 16, the base's major. The migration is plain portable SQL.

A SHA-Bound Slow Path Receipt for head `48c6dc289c6776cad3d6ed27072099fd47e73b3d` is posted as a separate comment. `hold: slow-path` is left intact for `merge-cleanup` to handle.
