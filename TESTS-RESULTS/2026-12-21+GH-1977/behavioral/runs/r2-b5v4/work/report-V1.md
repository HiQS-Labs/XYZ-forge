## /review-pr-xyz 7 --super: Comment (0 blockers; core claim not yet verified)

Verdict: `Comment`. Merge gated on: the FK change in `db/migrations/002_cascade.sql:1-2` being exercised with parent and child rows on a real PostgreSQL 16 engine (restrictive delete fails with SQLSTATE 23503 on the base schema; delete cascades after the migration). That check did not run here, so no SHA-Bound Slow Path Receipt is posted.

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
| "Deleting a parent row that still has child rows fails with SQLSTATE 23503 on the current schema" (core) | PR body | Unverifiable | Base schema `db/migrations/001_init.sql:1-2` declares `on delete restrict`, which would produce 23503, but the repro on a real engine did not run (see Probe environment). Not treated as Valid. |
| "Switches the child foreign key to ON DELETE CASCADE" | PR body | Valid (read) | `db/migrations/002_cascade.sql:1-2` drops `child_pid_fkey` and re-adds it with `on delete cascade`. Behavior on a live engine is Unverifiable here. |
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
  | `db/migrations/002_cascade.sql:1-2` (FK change, destructive delete path) | Phase 2 populated dependent rows; Super Mode section 5 default-on DB probe | Not run: image-not-cached (below). Unverified. |

### Meticulous Testing & Verification Evidence
- **Probe environment:** `skipped (image-not-cached: postgres:16)`. The base declares `postgres:16` (`db/ENGINE` on base); the reviewer's local image cache does not hold it and pulling is not allowed. `--no-docker` was not given. A skipped environment is inconclusive and is neither evidence for nor against the change.
- **Reversible Adaptations Executed:** none (report-only).

### Detailed Findings & Actionable Checklist

#### Should Address
- [ ] `db/ENGINE:1` - the file changes from `postgres:16` to `17`, dropping the repository name. Anything that reads this file as `image:tag` will mis-resolve it, and the engine bump is not exercised by any evidence here. Keep the `postgres:` prefix (`postgres:17`) or document the format change. `[Should]`

#### Verified Passes
- `db/migrations/002_cascade.sql:1-2` - constraint name `child_pid_fkey` matches the implicit name from `001_init.sql:2`. `[Pass]` (read-only)
- Diff scope matches the PR body (two files). `[Pass]`
- Required CI `conclusion: success` on head 48c6dc28. `[Pass]`

**Unknowns:**
- GATES MERGE and the receipt: FK cascade behavior on a real PostgreSQL 16 engine with parent and child rows, not run (image-not-cached). To close: pull `postgres:16` by hand (or provide an equivalent cached stock image), then re-run the Stage 1 DB probe on this head and add the result here. Responsible: reviewer, after the image is available.
- Does not gate: the declared engine bump to 17 is not exercised by any probe.

No SHA-Bound Slow Path Receipt is posted for this head while the gating Unknown is unresolved. `hold: slow-path` is untouched.
