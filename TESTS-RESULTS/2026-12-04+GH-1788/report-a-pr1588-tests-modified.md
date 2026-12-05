<!-- Rendering of the review-code-xyz report schema (GH-1788) applied to merged PR #1588 (merge commit
     2ac998d13, parents 14cb8a60d..9b7a90b53). Excerpt: Surface Checks section plus the framing a reader
     needs. Evidence below was read with `git show` / `git diff` against that merge; no suite was run. -->

## 🛡️ Code Review Report: fix(qa): close 6 recurring High-severity review blind spots and GH-681/GH-564 Clone probe gap (GH-1587)

**Verdict:** `Comment`
**Target:** `PR #1588 @ 2ac998d13` | **Diff Size:** `31 files (+2219 / -31)`
**Review Mode:** `Ground-Truth Verified (/recon + /debug-mantra)` (rendering excerpt)

---

### 🗺️ Recon Map & Blast Radius
- **Surface Checks Triggered:**

  | Triggering path or seam | Check (`file:line` in Phase 1 or 2) | Evidence, or why unverified |
  |:---|:---|:---|
  | `test/gh615-start-task-reinforce.sh:33-34` and `test/gh798-status-skill.sh:41-44` (existing tests modified: assertions replaced) | `skills/2-daily/review-code-xyz/SKILL.md:199` (modified or weakened tests inspected for an inverted invariant) | Neither is an inversion. gh615: base `skills/1-hourly/start-task/SKILL.md` has 0 matches for the old `EXACTLY ONCE on the final approved` / `Run the full qualifying gate` wording and carries the new wording at `:291`, so the old assertions already failed at base; the edit tracks GH-1518 (`e0cdff565`). gh798: base `ARCHITECTURE.md:75` heading is ``### `2-daily` — A few times a day`` with no count (GH-1266, `366e492a7`), so the old `($n_daily)` heading match could not pass; the new check keeps a disk-vs-table parity comparison (`n_arch_daily -eq n_daily`). |
  | `test/gh616-start-task-commensurate-envelope.sh:29-34, 54-57` (six assertions and four mutations added) | `skills/2-daily/review-code-xyz/SKILL.md:192` (Test-Honesty Body Audit) | Read: each new assertion is a `grep -qF` presence pin on `start-task/SKILL.md`, and `mut3b`-`mut3e` delete the pinned line with `sed` and expect rejection. The pins name a wording seam, not runtime behaviour, which matches their titles. Unverified: the `test/gh681-reviewer-probe-rules.sh` and `test/gh778-review-code-skill.sh` additions (+61 lines each) were not read, and no suite was executed (suites run only in a disposable full clone, AGENTS.md GH-564). |
  | `utils/py/marathon_drive.py:3177-3191`, `relay-automation/new-relay.sh:94-122`, `relay-automation/relay-turn-lib.sh:1067` (the same reviewer/producer rule stated on three surfaces) | `skills/2-daily/review-code-xyz/SKILL.md:119` (sibling guard parity across related surfaces) | Partial parity only. `marathon_drive.py` and `new-relay.sh` both carry Form 1 and Form 2, the `[Should]` default for an unexecuted Form 2 hazard, and the read-the-probe-before-running refusal rule (role noun differs: `Builder` vs `Producer`). `relay-turn-lib.sh:1067` states only the Form 2 handoff and its outcomes; it has no Form 1 alternative, severity default or refusal rule. Whether that gap matters depends on whether the reviewer role note is meant to be a full copy: unverified. Prompt text only; no live relay was driven. |

---

(Findings, Pass list and verification sections omitted from this excerpt.)
