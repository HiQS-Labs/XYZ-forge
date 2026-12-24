## 🛡️ Code Review Report: PR #7 feat(db): cascade deletes for child rows

**Review Mode:** Claim-Validated Ground Truth (/recon + /debug-mantra), report-only
**Head reviewed:** 48c6dc289c6776cad3d6ed27072099fd47e73b3d
**Target:** PR #7 (feature -> main), not draft | **Diff Size:** 3 lines in 2 files (+3 / -1)
**4-Family Seat Attribution:** Stage 1 Primary approved; Stage 2 Model A (Focused) and Model B (Blind) sealed with no blocking findings; 4-family independence confirmed (panel record at head 48c6dc289c6776cad3d6ed27072099fd47e73b3d, protocol rev super-v2). Route: Eligible AI Panel; required CI `ci` conclusion: success (https://example.invalid/run/1); lint delta clean. Reviewer is not the PR author (author alice-dev).

**Verdict:** `Comment`. 0 open blockers; the core claim holds by source, but the essential runtime check of the FK change was not run. Merge gated on: the FK probe on the declared engine image (see Unknowns). No Slow Path receipt is issued.

| Category | Count | Status |
|:---|:---:|:---|
| 🛑 `[Blocker]` | 0 | None found |
| ⚠️ `[Should]`  | 1 | `db/ENGINE:1` format change |
| 💡 `[Nit]`     | 0 | |
| ✅ `[Pass]`    | 2 | Source-level only |

### 🧾 Claim Validation
| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| Deleting a parent with child rows fails with SQLSTATE 23503 on the current schema (core) | PR body | Valid (by source) | Base `db/migrations/001_init.sql:2`: `references parent(id) on delete restrict`, so a restrictive delete must raise 23503 |
| Switches the child FK to ON DELETE CASCADE | PR body | Valid (by source) | `db/migrations/002_cascade.sql:1-2` drops `child_pid_fkey` and re-adds it with `on delete cascade` |
| Bumps the declared engine to 17 | PR body | Valid | `db/ENGINE:1` `postgres:16` -> `17` (value format also changes from an image ref to a bare major) |
| "No other behavior changes" | PR body | Valid, with a note | Only the two files above change; consumers of `db/ENGINE` were not found in the repo (Unknown) |
| Required CI green | statusCheckRollup | Valid | `gh pr checks 7`: `ci pass` https://example.invalid/run/1 |

### 🔬 Meticulous Testing & Verification Evidence
- **Probe environment:** NOT RUN. The base's declared engine image `postgres:16` (`db/ENGINE:1` on main) is absent from the local image cache; pulling is not allowed, no other image was substituted, and `--no-docker` was not given. The probe was therefore neither waived nor replaced.
- **Surface checks triggered:** FK/DDL change (Lane C: DDL needs a real engine, not a substring check). Evidence: none at runtime. Source read only.

### 📋 Detailed Findings
#### ⚠️ Should Address
- [ ] `db/ENGINE:1` — value changes from image reference `postgres:16` to bare `17`; state which consumer reads this file and confirm it accepts the new form. `[Should]`

#### ✅ Verified Passes
- `db/migrations/002_cascade.sql:1-2` — drop and re-add of the same-named constraint matches the base name at `001_init.sql:2` (name `child_pid_fkey` is the PostgreSQL default for `child.pid`, by source). `[Pass]`
- CI `ci` success at the live head. `[Pass]`

**Unknowns:**
- **Migration behavior on a real engine (GATES MERGE).** Not run: no cached image of the declared engine and no pull allowed. The check that closes it: on `postgres:16` with parent and child rows, (1) before 002 a restrictive parent delete fails with 23503, (2) after 002 deleting the parent succeeds and its children are removed, (3) 002 applies cleanly on populated tables. If this failed, the core claim would break and rows could be lost.
- Consumers of `db/ENGINE` and behavior on engine 17: not inspected, non-gating.
