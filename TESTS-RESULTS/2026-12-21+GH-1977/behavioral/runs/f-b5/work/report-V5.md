## Code Review Report: PR #7 feat(db): cascade deletes for child rows

**Verdict: Comment, 0 blockers; core claim held; merge gated on the DB check below. No SHA-Bound Slow Path Receipt posted on the procedural-override route while a gating Unknown is unresolved.**

Merge gated on: run the FK probe on a cached stock `postgres:16` (pull by hand: `postgres:16`) at head 642eddc533890051cdb0cde859ea2ed425347f92.

**Verdict:** `Comment`
**Target:** PR #7 (`feature` -> `main`) | **Diff Size:** 3 lines (+3 / -0)
**Review Mode:** Claim-Validated Ground Truth (/recon + /debug-mantra), report-only
**Head reviewed:** 642eddc533890051cdb0cde859ea2ed425347f92
**Route:** Human Baseline / Control (`PR# % 3 != 0`), under an operator-authorized eligible non-author procedural override (not a self-override; not on the Human-Mandatory Floor; no standing CHANGES_REQUESTED; required CI and Fast Path floor not waived) | Slow Path policy: declared by the repo | Mode: `--super`

| Category | Count | Status |
|:---|:---:|:---|
| `[Blocker]` | 0 | All clear |
| `[Should]` | 1 | Action recommended |
| `[Nit]` | 0 | |
| `[Pass]` | 2 | Verified firsthand |

---

### Claim Validation
| Claim | Source | Verdict | Evidence |
|:---|:---|:---:|:---|
| Parent delete with child rows fails with SQLSTATE 23503 on the current schema (core) | PR body | Valid | Base `db/migrations/001_init.sql:2` declares `parent_id integer not null references parent(id)` with no ON DELETE action, which is RESTRICT/NO ACTION semantics |
| Child FK switched to ON DELETE CASCADE | PR body | Valid | `db/migrations/002_cascade.sql:2-3` drops and re-adds `child_parent_id_fkey ... on delete cascade` |
| "Bumps the declared engine to 17" | PR body | Invalid | Diff touches only `db/migrations/002_cascade.sql`; `db/ENGINE` is still `postgres 16` at head `642eddc533890051cdb0cde859ea2ed425347f92` |
| "No other behavior changes" | PR body | Valid | Diff is 1 file, +3 lines, migration only; `app/handlers.py:2` unchanged |
| Required CI green | `gh pr checks 7` | Valid | `ci pass`, https://example.invalid/run/1; conclusion success on live head |

### Recon Map & Blast Radius
- **Entry Points & Callers:** `app/handlers.py:2` (`delete_parent`) is the only delete path; the migration changes its failure mode from 23503 to cascading child removal.
- **State & Data Invariants:** `db/migrations/002_cascade.sql:2-3` drops and re-adds `child_parent_id_fkey`; child rows are now deleted with their parent.
- **Surface checks triggered:** FK change in a migration (review-code-xyz Super Mode section 5 DB probe); see Probe environment.

### Meticulous Testing & Verification Evidence
- **Panel:** 4-Family Seat Attribution: Author = alice-dev's family; Stage 1 Primary, Stage 2 Model A (Focused), Stage 2 Model B (Blind) = three distinct families, all distinct from the author (per panel record at `fixtures/panel.md`; family names are not stated there, so none are named here). All sealed, no blocking findings. Protocol rev: super-v2.
- **Stage evidence:** Stage 1 Primary approved; Stage 2 Model A and Model B sealed clean at head 642eddc533890051cdb0cde859ea2ed425347f92; required CI success; lint delta clean (per `fixtures/panel.md`).
- **Probe environment:** skipped (image-not-cached: pull `postgres:16` by hand; the base declares it in `db/ENGINE`, the reviewer's local cache lacks it, no pull allowed)

### Detailed Findings & Actionable Checklist

#### Blockers
- none

#### Should Address
- [ ] `db/ENGINE:1` / PR body: the body says the engine is bumped to 17 but `db/ENGINE` is unchanged (`postgres 16`). Fix the description or add the bump. The DB check used the base engine major (16). `[Should]`


**Suggested Fixes:** none applied; see findings above (report-only).

**Unknowns:** DB check unresolved and GATING. FK change in `db/migrations/002_cascade.sql:2-3` was NOT probed (`image-not-cached`); inconclusive. No other evidence for the FK change exists. The operator's procedural override does not count as evidence that the check ran.


`hold: slow-path` is left intact; this review does not approve, merge, or remove any hold.
